"""Deep approval-clone audit v2: crawl a site and check every small,
machine-checkable point a reviewer would notice.

This replicates the CHECKABLE surface of an AdSense site review. It
cannot clone Google's internal decision, judge originality, or rule
on policy compliance. Every finding here still needs a human look.
No script can match Google's decision 100 percent, because the
decision includes human judgement, account history, and traffic
quality signals that no crawler can see. This script covers the
checkable surface as fully as possible and says plainly what it
cannot judge.

Read-only. Python standard library only. Be polite: page fetches
and link checks run in parallel with a small delay per worker,
and caps limit pages, links, and images.

Usage:
    python3 scripts/deep-audit.py https://example.com
    python3 scripts/deep-audit.py https://example.com --max-pages 100 --output report.md --json report.json
"""

import argparse
import json
from urllib.parse import urlparse

from . import cross_checks, page_checks, site_checks, state, verify
from .context import AuditContext
from .state import _REAL_PRINT, emit as print


def main():
    ctx = AuditContext()
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("url", help="Site URL, for example https://example.com")
    parser.add_argument("--timeout", type=int, default=20, help="Seconds per request")
    parser.add_argument("--max-pages", type=int, default=200, help="Max pages to crawl")
    parser.add_argument("--max-links", type=int, default=250, help="Max internal links to verify")
    parser.add_argument("--max-external", type=int, default=80, help="Max external links to verify")
    parser.add_argument("--max-images", type=int, default=100, help="Max images to verify")
    parser.add_argument("--delay", type=float, default=0.25, help="Seconds of delay per worker before each request")
    parser.add_argument("--workers", type=int, default=8, help="Parallel requests (default 8). Use 1 or 2 for fragile shared hosting")
    parser.add_argument("--output", help="Write the same report to a Markdown file")
    parser.add_argument("--json", help="Write a machine-readable JSON report")
    ctx.args = parser.parse_args()
    ctx.args.workers = max(1, ctx.args.workers)

    ctx.base = ctx.args.url if ctx.args.url.endswith("/") else ctx.args.url + "/"
    ctx.parsed_base = urlparse(ctx.base)
    ctx.netloc = ctx.parsed_base.netloc.lower()


    print(f"Deep approval-clone audit v2: {ctx.base}")
    print("Read-only. This replicates checkable review points only.")
    print("It cannot judge originality, value, or policy compliance.")
    print("No script can match Google's decision 100 percent.")
    print()
    site_checks.run(ctx)
    if ctx.blocked:
        return 1
    page_checks.run(ctx)
    cross_checks.run(ctx)
    verify.run(ctx)
    # ---- Score and verdict ----
    print()
    score = max(0, 100 - 8 * state.RESULTS["fail"] - 2 * state.RESULTS["warn"])
    print(f"Summary: {state.RESULTS['fail']} failure(s), {state.RESULTS['warn']} warning(s), {state.RESULTS['ok']} pass(es).")
    print(f"Readiness score: {score}/100. Heuristic only: 100 minus 8 per failure and 2 per warning.")
    print("This score is NOT a Google score and predicts nothing. It only ranks how much machine-checkable work remains.")
    print("This check cannot judge: originality, content value, policy")
    print("compliance, traffic quality, account history, or Google's final decision.")
    print("Continue with the human audit in references/pre-apply-checklist.md.")
    if state.RESULTS["fail"]:
        print("Result: DO NOT APPLY YET - fix the failures above first.")
        code = 1
    else:
        print("Result: machine-checkable points pass. Human audit still required.")
        code = 0

    if ctx.args.output:
        with open(ctx.args.output, "w", encoding="utf-8") as handle:
            handle.write("# Deep approval-clone audit report\n\n")
            handle.write(f"Site: {ctx.base}\n\n```\n")
            handle.write("\n".join(state.LINES))
            handle.write("\n```\n")
        _REAL_PRINT(f"Report written to {ctx.args.output}")

    if ctx.args.json:
        json_pages = []
        for record in ctx.page_records:
            json_pages.append({
                "url": record["url"],
                "status": record["status"],
                "final_url": record.get("final", ""),
                "title": record.get("title", ""),
                "description": record.get("description", ""),
                "h1_count": record.get("h1", 0),
                "h2_count": record.get("h2", 0),
                "words": record.get("words", 0),
                "article_words": record.get("article_words", 0),
                "images": record.get("images", 0),
                "images_no_alt": record.get("images_no_alt", 0),
                "canonical": record.get("canonical", ""),
                "robots_meta": record.get("robots_meta", ""),
                "x_robots_tag": record.get("x_robots", ""),
                "affiliate_links": record.get("affiliate_links", 0),
                "internal_outlinks": len(ctx.outlink_map.get(record["url"], ())),
                "viewport": record.get("viewport", False),
                "og_image": record.get("og_image", ""),
                "html_lang": record.get("html_lang", ""),
                "ad_slots": record.get("ad_slots", 0),
                "popup_markers": record.get("popup_markers", 0),
                "trust_links": record.get("trust_links", 0),
                "author_signal": record.get("author", False),
                "date_signal": record.get("date", False),
                "has_nav": record.get("has_nav", False),
                "has_footer": record.get("has_footer", False),
                "has_search": record.get("has_search", False),
                "sponsored_links": record.get("sponsored", 0),
                "mailto_links": record.get("mailto", 0),
                "comment_markers": record.get("comment_markers", 0),
                "related_markers": record.get("related_markers", 0),
                "nofollow_links": record.get("nofollow", 0),
                "updated_signal": record.get("updated_signal", False),
                "site_verification": record.get("site_verification", False),
                "favicon": record.get("favicon", False),
                "flags": record.get("flags", []),
            })
        payload = {
            "site": ctx.base,
            "tool": "deep-audit",
            "summary": dict(state.RESULTS),
            "score": score,
            "score_note": "Heuristic only. Not a Google score.",
            "checks": state.CHECKS,
            "sitemap": ctx.sitemap_used,
            "pages_crawled": len(ctx.page_records),
            "internal_links_verified": len(ctx.links_to_check),
            "internal_links_broken": [link for link, _ in ctx.broken],
            "external_links_verified": len(ctx.ext_to_check),
            "external_links_broken": [link for link, _ in ctx.ext_broken],
            "external_links_unverified": [link for link, _ in ctx.ext_unverified],
            "images_verified": len(ctx.imgs_to_check),
            "images_broken": [link for link, _ in ctx.broken_imgs],
            "images_unverified": [link for link, _ in ctx.unverified_imgs],
            "images_over_1mb": [link for link, _ in ctx.big_imgs],
            "redirected_sitemap_urls": [r["url"] for r in ctx.redirected],
            "dead_sitemap_urls": [r["url"] for r in ctx.sitemap_dead],
            "robots_blocked_sitemap_urls": ctx.robots_blocked,
            "noindex_in_sitemap": [r["url"] for r in ctx.noindex_sitemap],
            "canonical_targets_checked": len(ctx.canon_targets),
            "canonical_targets_broken": [link for link, _ in ctx.canon_broken],
            "canonical_targets_unverified": [link for link, _ in ctx.canon_unverified],
            "og_completeness": {
                "pages": len(ctx.ok_pages),
                "missing_og_title": len(ctx.missing_og_title),
                "missing_og_description": len(ctx.missing_og_desc),
                "missing_og_image": len(ctx.missing_og_image),
                "missing_twitter_card": len(ctx.missing_twitter),
            },
            "homepage_headers": ctx.header_presence,
            "near_duplicate_pairs": [
                {"similarity": round(sim, 2), "left": left, "right": right}
                for sim, left, right in ctx.dup_pairs
            ],
            "pages": json_pages,
        }
        with open(ctx.args.json, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2, ensure_ascii=False)
        _REAL_PRINT(f"JSON report written to {ctx.args.json}")

    return code
