"""Site-level checks: HTTPS, homepage, robots, ads.txt,
sitemap presence, trust pages, consent and ad markers."""

import re
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin, urlparse

from .constants import (
    AD_NETWORK_MARKERS,
    CMP_MARKERS,
    TRUST_SLUGS,
)
from .net import (
    _fetch_named,
    _probe_trust,
    fetch,
)
from .state import emit as print, info, report



def run(ctx):
    # ---- Site-level checks ----
    if ctx.parsed_base.scheme == "https":
        report("ok", "Site URL uses HTTPS.")
    else:
        report("fail", "Site URL is not HTTPS. Move the whole site to HTTPS.")

    status, final_url, ctx.home_body, error, ctx.home_headers, elapsed = fetch(ctx.base, ctx.args.timeout)
    if status != 200:
        report("fail", f"Homepage did not return HTTP 200 ({error or status}). Fix hosting first.")
        print()
        print("Result: BLOCKER - homepage unreachable.")
        ctx.blocked = True; return
    report("ok", f"Homepage returns HTTP 200 (final URL: {final_url}).")
    info(f"Homepage fetch took {elapsed:.1f}s, body {len(ctx.home_body)} chars.")
    if elapsed > 3.0:
        report("warn", "Homepage response is slow (over 3s). Speed is a user experience signal, not a Google rule.")
    if "strict-transport-security" in ctx.home_headers:
        report("ok", "HSTS header present on the homepage response.")
    else:
        info("No HSTS header on the homepage response (optional hardening).")
    if "x-content-type-options" in ctx.home_headers:
        info("X-Content-Type-Options header present.")
    else:
        info("No X-Content-Type-Options header (optional hardening).")
    # Cache and security headers: information only, never a fail or
    # warn. Presence or absence is a hosting signal, not a review rule.
    ctx.header_presence = {
        "cache_control": "cache-control" in ctx.home_headers,
        "cdn_cache": any(h in ctx.home_headers for h in
                         ("cf-cache-status", "x-cache", "age", "x-served-by")),
        "content_security_policy": "content-security-policy" in ctx.home_headers,
        "x_frame_options": "x-frame-options" in ctx.home_headers,
    }
    if ctx.header_presence["cache_control"]:
        info(f"Homepage Cache-Control: {ctx.home_headers['cache-control'][:80]}.")
    else:
        info("No Cache-Control header on the homepage response (caching signal only).")
    if ctx.header_presence["cdn_cache"]:
        present = [h for h in ("cf-cache-status", "x-cache", "age", "x-served-by")
                   if h in ctx.home_headers]
        info(f"Homepage CDN or cache headers present: {', '.join(present)}.")
    else:
        info("No CDN or cache headers seen on the homepage response (information only).")
    if ctx.header_presence["content_security_policy"]:
        info("Content-Security-Policy header present on the homepage response.")
    else:
        info("No Content-Security-Policy header (information only, not a review rule).")
    if ctx.header_presence["x_frame_options"]:
        info(f"X-Frame-Options header present: {ctx.home_headers['x-frame-options']}.")
    else:
        info("No X-Frame-Options header (information only, not a review rule).")
    if "noindex" in ctx.home_headers.get("x-robots-tag", "").lower():
        report("fail", "Homepage carries noindex through the X-Robots-Tag header. A noindexed homepage cannot be reviewed or ranked. Remove it before applying.")

    # Fetch the independent site-level URLs in parallel, then
    # report them in order below so the output stays stable.
    if ctx.netloc.startswith("www."):
        alt_host = ctx.netloc[4:]
    else:
        alt_host = "www." + ctx.netloc
    alt_url = f"{ctx.parsed_base.scheme}://{alt_host}/"
    nonsense = urljoin(ctx.base, "/this-page-does-not-exist-adsense-audit-12345/")
    site_jobs = [
        ("robots", urljoin(ctx.base, "/robots.txt")),
        ("ads", urljoin(ctx.base, "/ads.txt")),
        ("nonsense", nonsense),
        ("feed", urljoin(ctx.base, "/feed/")),
        ("page2", urljoin(ctx.base, "/page/2/")),
        ("alt", alt_url),
    ]
    if ctx.parsed_base.scheme == "https":
        site_jobs.append(("http", "http://" + ctx.parsed_base.netloc + "/"))
    with ThreadPoolExecutor(max_workers=ctx.args.workers) as executor:
        site_results = dict(executor.map(
            _fetch_named,
            [(label, url, ctx.args.timeout, ctx.args.delay) for label, url in site_jobs],
        ))

    # HTTP to HTTPS redirect
    if ctx.parsed_base.scheme == "https":
        status, final_url, _, error, _, _ = site_results["http"]
        if status == 200 and final_url.startswith("https://"):
            report("ok", "HTTP version redirects to HTTPS.")
        elif status == 200:
            report("warn", "HTTP version serves content without redirecting to HTTPS.")
        else:
            info(f"HTTP version check: {error or status} (redirect behaviour unclear).")

    # www consistency
    status, final_url, _, _, _, _ = site_results["alt"]
    if status == 200 and urlparse(final_url).netloc.lower() == ctx.netloc:
        report("ok", f"Alternate host {alt_host} redirects to the canonical host.")
    elif status == 200:
        report("warn", f"Alternate host {alt_host} serves content instead of redirecting. Pick one canonical host.")
    else:
        info(f"Alternate host {alt_host} did not return 200 ({status}). Check the redirect in a browser.")

    # robots.txt, deep
    status, _, robots, _, _, _ = site_results["robots"]
    ctx.robots_status = status
    ctx.robots_body = robots
    if status == 200:
        if re.search(r"User-agent:\s*\*\s*\nDisallow:\s*/\s*$", robots, re.M):
            report("fail", "robots.txt disallows all crawling.")
        else:
            report("ok", "robots.txt exists and does not block all crawling.")
        lowered_robots = robots.lower()
        if "mediapartners-google" in lowered_robots:
            blocked = bool(re.search(
                r"user-agent:\s*mediapartners-google\s*\n(?:.*\n)?\s*disallow:\s*/\s*$",
                robots, re.I | re.M))
            if blocked:
                report("fail", "robots.txt blocks the AdSense crawler (Mediapartners-Google).")
            else:
                info("robots.txt names Mediapartners-Google without a root block.")
        if "sitemap:" in lowered_robots:
            report("ok", "robots.txt names a sitemap.")
        else:
            report("warn", "robots.txt does not name a sitemap. Add a Sitemap line.")
    elif status == 404:
        report("warn", "No robots.txt found (HTTP 404).")
    else:
        report("warn", f"Could not verify robots.txt ({status}). Check it in a browser.")

    # ads.txt, deep validation
    status, _, ads_txt, _, _, _ = site_results["ads"]
    if status == 200:
        google_lines = []
        malformed = []
        reseller = 0
        for line in ads_txt.splitlines():
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            parts = [p.strip() for p in stripped.split(",")]
            if len(parts) >= 3 and parts[2].upper() == "RESELLER":
                reseller += 1
            if parts and parts[0].lower() == "google.com":
                google_lines.append(parts)
                if len(parts) < 3 or not re.fullmatch(r"pub-\d{16}", parts[1] or ""):
                    malformed.append(stripped)
        if google_lines and not malformed:
            ids = {p[1] for p in google_lines}
            if len(ids) > 1:
                report("warn", f"ads.txt has Google lines with {len(ids)} different publisher IDs. Keep only the account's own line.")
            elif google_lines[0][2].upper() == "DIRECT" and len(google_lines[0]) > 3 and google_lines[0][3] == "f08c47fec0942fa0":
                report("ok", "ads.txt Google line is well formed: DIRECT with the certification ID.")
            else:
                report("warn", "ads.txt Google line found but the relationship or certification ID looks off. Copy the line from the account.")
        elif google_lines:
            report("warn", f"ads.txt has {len(malformed)} malformed Google line(s). Copy the line from the account.")
        else:
            report("warn", "ads.txt exists but no Google publisher line was found.")
        if reseller:
            info(f"ads.txt has {reseller} RESELLER line(s). Each reseller is another party in the chain. Keep only resellers actually used.")
    elif status == 404:
        report("warn", "No ads.txt found (HTTP 404). Publish it after signup.")
    else:
        report("warn", f"Could not verify ads.txt ({status}). Check it in a browser.")

    # 404 behaviour, feed, pagination
    status, _, _, _, _, _ = site_results["nonsense"]
    if status == 404:
        report("ok", "A nonsense URL returns HTTP 404 (no soft 404).")
    elif status == 200:
        report("warn", "A nonsense URL returns HTTP 200 (soft 404). Missing pages should return 404.")
    else:
        info(f"Nonsense URL check returned {status}.")

    status, _, feed_body, _, _, _ = site_results["feed"]
    if status == 200 and ("<rss" in feed_body[:2000] or "<?xml" in feed_body[:2000]):
        info("RSS feed found at /feed/.")
    else:
        info("No RSS feed found at /feed/ (optional).")

    status, _, _, _, _, _ = site_results["page2"]
    if status == 200:
        info("Archive pagination /page/2/ returns 200.")
    elif status == 404:
        info("No /page/2/ archive page (fine for a small site).")
    else:
        info(f"/page/2/ check returned {status}.")

    # ---- Trust pages ----
    print()
    print("Trust pages:")
    ctx.trust_found = {}
    trust_jobs = [(name, slug) for name, slugs in TRUST_SLUGS.items() for slug in slugs]
    with ThreadPoolExecutor(max_workers=ctx.args.workers) as executor:
        trust_status = {}
        for name, slug, probed in executor.map(
            _probe_trust,
            [(name, slug, ctx.base, ctx.args.timeout, ctx.args.delay) for name, slug in trust_jobs],
        ):
            trust_status[(name, slug)] = probed
    for name, slugs in TRUST_SLUGS.items():
        found = next((slug for slug in slugs if trust_status.get((name, slug)) == 200), None)
        ctx.trust_found[name] = found
        if found:
            report("ok", f"{name}: found at {found}")
        elif name in ("about", "contact", "privacy"):
            report("fail", f"{name}: no common page found. Publish one before applying.")
        else:
            report("warn", f"{name}: no common page found. Add one if the niche needs it.")

    # Fetch the found trust-page bodies in parallel, then run
    # the disclosure and depth checks in order below.
    body_jobs = [(name, urljoin(ctx.base, ctx.trust_found[name]))
                 for name in ("privacy", "about", "contact") if ctx.trust_found[name]]
    with ThreadPoolExecutor(max_workers=ctx.args.workers) as executor:
        trust_bodies = dict(executor.map(
            _fetch_named,
            [(name, url, ctx.args.timeout, ctx.args.delay) for name, url in body_jobs],
        ))

    # Privacy disclosure keywords
    if ctx.trust_found["privacy"]:
        status, _, privacy_body, _, _, _ = trust_bodies["privacy"]
        if status == 200:
            lowered = privacy_body.lower()
            print("Privacy disclosure check:")
            for label, words in [
                ("cookies", ["cookie"]),
                ("Google", ["google"]),
                ("advertising", ["advertis"]),
                ("third parties", ["third part", "third-part"]),
                ("opt-out or Ads Settings", ["opt out", "opt-out", "ads settings"]),
            ]:
                if any(w in lowered for w in words):
                    report("ok", f"Privacy page mentions {label}.")
                else:
                    report("warn", f"Privacy page does not mention {label}. Check the wording.")

    # About depth and contact form: trust signals a reviewer reads.
    if ctx.trust_found["about"]:
        status, _, about_body, _, _, _ = trust_bodies["about"]
        if status == 200:
            about_words = len(re.findall(r"\S+", re.sub(r"<[^>]+>", " ", about_body)))
            if about_words < 100:
                report("warn", f"About page is very short (about {about_words} words of page text). A reviewer looks for a real story here.")
            else:
                info(f"About page has about {about_words} words of page text.")
    if ctx.trust_found["contact"]:
        status, _, contact_body, _, _, _ = trust_bodies["contact"]
        if status == 200:
            if "<form" in contact_body.lower():
                info("Contact page contains a form.")
            else:
                info("Contact page has no form. Email or social links can serve instead. Verify a visitor can reach the owner.")

    # CMP and ad network markers on the homepage
    print()
    print("Consent and ad code signals (homepage HTML):")
    home_lower = ctx.home_body.lower()
    found_cmps = [name for name, markers in CMP_MARKERS.items()
                  if any(m in home_lower for m in markers)]
    if found_cmps:
        report("ok", f"Consent platform marker(s) found: {', '.join(found_cmps)}. Verify the banner renders for a new visitor.")
    else:
        report("warn", "No consent platform marker found on the homepage. Consent handling may be missing; verify for EEA, UK, and Swiss visitors.")
    found_networks = [name for name, markers in AD_NETWORK_MARKERS.items()
                      if any(m in home_lower for m in markers)]
    if found_networks:
        info(f"Ad code marker(s) found: {', '.join(found_networks)}.")
    else:
        info("No ad code marker found on the homepage (expected before approval).")
