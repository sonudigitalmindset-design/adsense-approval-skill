#!/usr/bin/env python3
"""Quick AdSense readiness check: the basics, in under a minute.

Fetches the homepage and a small set of common URLs and reports
what a reviewer would find first: HTTPS, title and mobile
signals, demo content, consent markers, robots.txt, sitemap,
ads.txt, and the five trust pages.

This is the quick subset of the deep audit. It shares the
deepaudit package's fetching, parsing, constants, and report
format, so the two scripts can never disagree about slugs,
markers, or labels. It is a starting point, not a verdict: it
cannot judge content quality, originality, or policy
compliance. Follow it with scripts/deep-audit.py and the human
checklist in references/pre-apply-checklist.md.

Read-only, Python standard library only.

Usage:
    python3 scripts/quick-check.py https://example.com
    python3 scripts/quick-check.py https://example.com --output report.md --json report.json
"""

import argparse
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin, urlparse

from deepaudit import state
from deepaudit.constants import (
    CMP_MARKERS,
    PLACEHOLDER_STRINGS,
    SITEMAP_CANDIDATES,
    TRUST_SLUGS,
)
from deepaudit.net import _probe_trust, fetch
from deepaudit.parse import _PageParser
from deepaudit.state import _REAL_PRINT, emit as print, info, report

NONSENSE_PATH = "/this-page-does-not-exist-adsense-audit-12345/"


def check_homepage(base, parsed, timeout):
    """HTTPS, homepage fetch, and the homepage signals.

    Returns the homepage body, or None when the homepage is
    unreachable and the run must stop.
    """
    print()
    print("Homepage:")
    if parsed.scheme == "https":
        report("ok", "Site URL uses HTTPS.")
    else:
        report("warn", "Site URL is HTTP. Check that it redirects to HTTPS.")

    status, final_url, body, error, _headers, _elapsed = fetch(base, timeout)
    if status != 200:
        report("fail", f"Homepage did not return HTTP 200 ({error or status}). Fix hosting before applying.")
        return None
    report("ok", f"Homepage returns HTTP 200 (final URL: {final_url}).")

    page = _PageParser()
    page.feed(body)
    title = " ".join(page.title_parts).strip()
    if title:
        report("ok", f"Homepage title: {title[:100]}")
    else:
        report("warn", "Homepage has no <title> text.")
    if "viewport" in page.metas:
        report("ok", "Viewport meta tag present (mobile layout signal).")
    else:
        report("warn", "No viewport meta tag found. Check mobile layout.")
    if "noindex" in page.metas.get("robots", "").lower():
        report("fail", "Homepage carries noindex. A noindexed homepage cannot be reviewed or ranked. Remove it before applying.")
    if page.html_lang:
        report("ok", f"HTML lang attribute present (lang={page.html_lang}).")
    else:
        report("warn", "No HTML lang attribute found.")
    if page.has_favicon:
        report("ok", "Favicon link present.")
    else:
        report("warn", "No favicon link found.")
    words = len(re.findall(r"\S+", " ".join(page.text_parts)))
    info(f"Homepage visible text is about {words} words (rough count).")

    lowered = " ".join(page.text_parts).lower()
    for marker in PLACEHOLDER_STRINGS:
        if marker in lowered:
            report("warn", f"Demo/placeholder marker found on homepage: '{marker}'. Remove before applying.")

    home_lower = body.lower()
    if any(m in home_lower for markers in CMP_MARKERS.values() for m in markers):
        report("ok", "Consent platform marker found on the homepage. Verify the banner renders for a new visitor.")
    else:
        report("warn", "No consent platform marker found on the homepage. Check consent handling for EEA, UK, and Swiss visitors.")
    return body


def check_redirect_and_404(base, parsed, timeout):
    """HTTP-to-HTTPS redirect and 404 behaviour."""
    if parsed.scheme == "https":
        status, final_url, _body, error, _headers, _elapsed = fetch(
            f"http://{parsed.netloc}/", timeout)
        if status == 200 and final_url.startswith("https://"):
            report("ok", "HTTP version redirects to HTTPS.")
        elif status == 200:
            report("warn", "HTTP version serves content without redirecting to HTTPS.")
        else:
            report("warn", f"Could not verify the HTTP to HTTPS redirect ({error or status}).")
    elif parsed.scheme == "http":
        status, final_url, _body, _error, _headers, _elapsed = fetch(base, timeout)
        if status == 200 and final_url.startswith("https://"):
            report("ok", "HTTP redirects to HTTPS.")

    status, _final, _body, _error, _headers, _elapsed = fetch(
        urljoin(base, NONSENSE_PATH), timeout)
    if status == 404:
        report("ok", "A nonsense URL returns HTTP 404 (no soft 404).")
    elif status == 200:
        report("warn", "A nonsense URL returns HTTP 200 (soft 404). Missing pages should return 404.")
    else:
        report("warn", f"Could not verify 404 behaviour ({status}).")


def check_robots(base, timeout):
    """robots.txt presence, root block, crawler block, sitemap line."""
    status, _final, robots, error, _headers, _elapsed = fetch(
        urljoin(base, "/robots.txt"), timeout)
    if status == 200:
        if re.search(r"User-agent:\s*\*\s*\nDisallow:\s*/\s*$", robots, re.M):
            report("fail", "robots.txt disallows all crawling. Googlebot cannot review the site.")
        else:
            report("ok", "robots.txt exists and does not block all crawling.")
        if re.search(r"user-agent:\s*mediapartners-google\s*\n(?:.*\n)?\s*disallow:\s*/\s*$", robots, re.I | re.M):
            report("fail", "robots.txt blocks the AdSense crawler (Mediapartners-Google).")
        if "sitemap:" in robots.lower():
            report("ok", "robots.txt names a sitemap.")
        else:
            report("warn", "robots.txt does not name a sitemap. Add a Sitemap line.")
    elif status == 404:
        report("warn", "No robots.txt found (HTTP 404). Add one and check it does not block Googlebot.")
    else:
        report("warn", f"Could not verify robots.txt ({error or status}). Open it in a browser to check.")


def check_sitemap(base, timeout, workers):
    """First common sitemap URL that returns 200, probed in parallel."""
    jobs = [(path, urljoin(base, path), timeout, 0) for path in SITEMAP_CANDIDATES]
    with ThreadPoolExecutor(max_workers=workers) as executor:
        statuses = dict(executor.map(_probe_sitemap, jobs))
    found = next((p for p in SITEMAP_CANDIDATES if statuses.get(p) == 200), None)
    if found:
        report("ok", f"Sitemap found at {found}. Submit it in Search Console.")
    else:
        report("warn", "No common sitemap URL found. Publish a sitemap.")


def _probe_sitemap(job):
    path, url, timeout, _delay = job
    status, _final, _body, _error, _headers, _elapsed = fetch(url, timeout)
    return path, status


def check_ads_txt(base, timeout):
    """ads.txt presence and the Google line's shape."""
    status, _final, ads_txt, error, _headers, _elapsed = fetch(
        urljoin(base, "/ads.txt"), timeout)
    if status == 200 and "google.com" in ads_txt and "pub-" in ads_txt:
        google_lines = []
        malformed = False
        for line in ads_txt.splitlines():
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            parts = [p.strip() for p in stripped.split(",")]
            if parts and parts[0].lower() == "google.com":
                google_lines.append(parts)
                if len(parts) < 3 or not re.fullmatch(r"pub-\d{16}", parts[1] or ""):
                    malformed = True
        if google_lines and not malformed:
            first = google_lines[0]
            if first[2].upper() == "DIRECT" and len(first) > 3 and first[3] == "f08c47fec0942fa0":
                report("ok", "ads.txt Google line is well formed: DIRECT with the certification ID.")
            else:
                report("warn", "ads.txt Google line found but the relationship or certification ID looks off. Copy the line from the account.")
        else:
            report("warn", "ads.txt Google line is malformed. Copy the line from the account.")
    elif status == 200:
        report("warn", "ads.txt exists but no Google publisher line was found. Add the line from AdSense.")
    elif status == 404:
        report("warn", "No ads.txt found (HTTP 404). Publish it at the site root after signup.")
    else:
        report("warn", f"Could not verify ads.txt ({error or status}). Open it in a browser to check.")


def check_trust_pages(base, timeout, workers):
    """Probe every trust slug in parallel; report in slug order."""
    print()
    print("Trust pages (first matching slug that returns 200):")
    jobs = [(name, slug, base, timeout, 0)
            for name, slugs in TRUST_SLUGS.items() for slug in slugs]
    with ThreadPoolExecutor(max_workers=workers) as executor:
        probed = {(name, slug): status
                  for name, slug, status in executor.map(_probe_trust, jobs)}
    for name, slugs in TRUST_SLUGS.items():
        found = next((slug for slug in slugs if probed.get((name, slug)) == 200), None)
        if found:
            report("ok", f"{name}: found at {found}")
        elif name in ("about", "contact", "privacy"):
            report("fail", f"{name}: no common page found. Publish one before applying.")
        else:
            report("warn", f"{name}: no common page found. Add one if the niche needs it.")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Quick AdSense readiness check: homepage, site files, and trust pages.")
    parser.add_argument("site", help="Site URL, e.g. https://example.com")
    parser.add_argument("--timeout", type=int, default=15, help="Seconds per request")
    parser.add_argument("--workers", type=int, default=8,
                        help="Parallel requests for sitemap and trust probes (default 8)")
    parser.add_argument("--output", help="Write the same report to a Markdown file")
    parser.add_argument("--json", help="Write a machine-readable JSON report")
    args = parser.parse_args(argv)
    args.workers = max(1, args.workers)

    site = args.site if args.site.startswith(("http://", "https://")) else "https://" + args.site
    parsed = urlparse(site)
    base = f"{parsed.scheme}://{parsed.netloc}/"

    print(f"AdSense readiness check: {base}")
    print("Read-only check. This is not an approval verdict.")

    body = check_homepage(base, parsed, args.timeout)
    if body is None:
        print()
        print("Result: BLOCKER - homepage unreachable.")
        return 1

    print()
    print("Site files:")
    check_redirect_and_404(base, parsed, args.timeout)
    check_robots(base, args.timeout)
    check_sitemap(base, args.timeout, args.workers)
    check_ads_txt(base, args.timeout)
    check_trust_pages(base, args.timeout, args.workers)

    fails = state.RESULTS["fail"]
    warns = state.RESULTS["warn"]
    oks = state.RESULTS["ok"]
    print()
    print(f"Summary: {fails} blocker(s), {warns} warning(s), {oks} pass(es).")
    if fails:
        print("Result: DO NOT APPLY YET - fix the blockers, then run the full checklist in references/pre-apply-checklist.md.")
        code = 1
    else:
        print("Result: basic checks pass. Continue with the human content and policy audit before applying.")
        code = 0

    if args.output:
        with open(args.output, "w", encoding="utf-8") as handle:
            handle.write("# AdSense readiness check report\n\n")
            handle.write(f"Site: {base}\n\n```\n")
            handle.write("\n".join(state.LINES))
            handle.write("\n```\n")
        _REAL_PRINT(f"Report written to {args.output}")

    if args.json:
        payload = {
            "site": base,
            "tool": "quick-check",
            "summary": dict(state.RESULTS),
            "checks": state.CHECKS,
        }
        with open(args.json, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2, ensure_ascii=False)
        _REAL_PRINT(f"JSON report written to {args.json}")

    return code


if __name__ == "__main__":
    sys.exit(main())
