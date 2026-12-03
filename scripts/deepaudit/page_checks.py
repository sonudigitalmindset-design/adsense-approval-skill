"""Crawl the sitemap and run the per-page checks:
titles, headings, word counts, images, P1-P10 flags."""

import datetime
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin, urlparse

from . import state
from .constants import (
    AFFILIATE_DOMAINS,
    COPYRIGHT_PATTERNS,
    DISCLOSURE_PHRASES,
    PLACEHOLDER_STRINGS,
    REVIEW_PATTERNS,
    SITEMAP_CANDIDATES,
    SKIP_LINK_SUFFIXES,
)
from .net import (
    _fetch_page,
    clean_link,
    collect_sitemap_urls,
    same_origin,
)
from .parse import _PageParser
from .state import _progress, emit as print, info, report



def run(ctx):
    # ---- Crawl the sitemap ----
    print()
    ctx.sitemap_urls = []
    ctx.sitemap_used = None
    seen = set()
    for candidate in SITEMAP_CANDIDATES:
        candidate_url = urljoin(ctx.base, candidate)
        found = collect_sitemap_urls(candidate_url, ctx.args.timeout, seen)
        if found:
            ctx.sitemap_used = candidate
            ctx.sitemap_urls = found
            break
        time.sleep(ctx.args.delay)
    if ctx.sitemap_used:
        report("ok", f"Sitemap found at {ctx.sitemap_used} with {len(ctx.sitemap_urls)} URLs.")
    else:
        report("warn", "No common sitemap URL returned URLs. Only the homepage will be checked.")
        ctx.sitemap_urls = [ctx.base]
    if state.SITEMAP_ERRORS:
        report("warn", f"{len(state.SITEMAP_ERRORS)} sitemap files could not be read after retries, so pages may be missing from this crawl. Re-run the audit: {' '.join(state.SITEMAP_ERRORS)}")

    if state.SITEMAP_LASTMODS:
        parsed_dates = []
        for raw in state.SITEMAP_LASTMODS:
            try:
                parsed = datetime.datetime.fromisoformat(raw.replace("Z", "+00:00"))
            except ValueError:
                continue
            if parsed.tzinfo is None:
                # Date-only lastmod values are valid sitemaps. Treat
                # them as UTC so the age math below never crashes.
                parsed = parsed.replace(tzinfo=datetime.timezone.utc)
            parsed_dates.append(parsed)
        if parsed_dates:
            newest = max(parsed_dates)
            age_days = (datetime.datetime.now(datetime.timezone.utc) - newest).days
            info(f"Sitemap newest lastmod: {newest.date()} ({age_days} days ago).")
            if age_days > 90:
                report("warn", "Sitemap newest lastmod is over 90 days old. Check that new pages are added to the sitemap.")
            oldest = min(parsed_dates)
            info(f"Sitemap oldest lastmod: {oldest.date()}.")
            span_days = (newest - oldest).days
            info(f"Sitemap content spans {span_days} days from oldest to newest lastmod.")
            if 30 < age_days <= 90:
                info("No sitemap update in over 30 days. Regular posting is a trust signal, not a Google rule.")

    # Keep same-origin HTML-ish URLs, dedupe, cap.
    ctx.pages = []
    seen_pages = set()
    excluded = 0
    for raw in ctx.sitemap_urls:
        clean = raw.split("#")[0]
        if clean in seen_pages or not same_origin(clean, ctx.netloc):
            excluded += 1
            continue
        if clean.lower().endswith(SKIP_LINK_SUFFIXES):
            excluded += 1
            continue
        if "/feed" in clean.lower() or "wp-admin" in clean.lower():
            excluded += 1
            continue
        seen_pages.add(clean)
        ctx.pages.append(clean)
        if len(ctx.pages) >= ctx.args.max_pages:
            break
    if ctx.base.rstrip("/") + "/" not in seen_pages and ctx.base not in seen_pages:
        ctx.pages.insert(0, ctx.base)
    print(f"Crawling {len(ctx.pages)} pages with {ctx.args.workers} parallel workers (cap {ctx.args.max_pages}, {excluded} sitemap URLs excluded as non-HTML or off-site).")

    ctx.trust_paths = {urlparse(urljoin(ctx.base, slug)).path for slug in ctx.trust_found.values() if slug}

    # ---- Per-page checks ----
    print()
    print("Per-page points (status, words, article words, H1, images missing alt, flags):")
    ctx.page_records = []
    ctx.internal_links = set()
    ctx.external_links = set()
    ctx.image_urls = set()
    ctx.outlink_map = {}
    # Fetch all pages in parallel, then analyse them in sitemap
    # order so the report reads the same as a sequential run.
    fetched = []
    with ThreadPoolExecutor(max_workers=ctx.args.workers) as executor:
        for i, result in enumerate(executor.map(
            _fetch_page,
            [(page_url, ctx.args.timeout, ctx.args.delay) for page_url in ctx.pages],
        ), 1):
            fetched.append(result)
            if i % 10 == 0 or i == len(ctx.pages):
                _progress(i, len(ctx.pages), "pages fetched")
    for page_url, (status, final_url, body, error, headers) in zip(ctx.pages, fetched):
        record = {"url": page_url, "status": status, "final": final_url, "flags": []}
        if status != 200 or not body:
            record["flags"].append(f"HTTP {error or status}")
            ctx.page_records.append(record)
            print(f"[FAIL] {page_url} -> {error or status}")
            continue
        if final_url.rstrip("/") != page_url.rstrip("/"):
            record["flags"].append(f"redirects to {final_url}")
        parser_html = _PageParser()
        try:
            parser_html.feed(body)
        except Exception:  # noqa: BLE001 - malformed HTML must not stop the crawl
            pass
        title = " ".join(parser_html.title_parts).strip()
        record["title"] = title
        record["description"] = parser_html.metas.get("description", "")
        record["h1"] = len(parser_html.h1_texts)
        record["h1_texts"] = parser_html.h1_texts
        record["h2"] = parser_html.h2_count
        text = " ".join(parser_html.text_parts)
        article_text = " ".join(parser_html.article_parts)
        record["words"] = len(re.findall(r"\S+", text))
        record["article_words"] = len(re.findall(r"\S+", article_text))
        record["article_text"] = article_text
        record["lowered"] = text.lower()
        record["images"] = len(parser_html.images)
        record["images_no_alt"] = sum(1 for _, alt, _ in parser_html.images if alt is None or alt.strip() == "")
        record["images_no_dims"] = sum(1 for _, _, dims in parser_html.images if not dims)

        record["images_alt_len"] = sum(
            1 for _, alt, _ in parser_html.images
            if alt and alt.strip() and not 3 <= len(alt.split()) <= 20
        )
        record["canonical"] = parser_html.canonical
        record["robots_meta"] = parser_html.metas.get("robots", "")
        record["x_robots"] = headers.get("x-robots-tag", "")
        record["viewport"] = "viewport" in parser_html.metas
        record["og_title"] = parser_html.metas.get("og:title", "")
        record["og_description"] = parser_html.metas.get("og:description", "")
        record["og_image"] = parser_html.metas.get("og:image", "")
        record["twitter_card"] = parser_html.metas.get("twitter:card", "")
        record["ld_json"] = parser_html.ld_json_count
        record["ld_types"] = parser_html.ld_types
        record["author"] = parser_html.author_signal
        record["date"] = parser_html.date_signal
        record["html_lang"] = parser_html.html_lang
        record["charset"] = parser_html.has_charset
        record["favicon"] = parser_html.has_favicon
        record["ad_slots"] = parser_html.ad_slots
        record["ad_script"] = parser_html.ad_script
        record["popup_markers"] = parser_html.popup_markers
        record["has_nav"] = parser_html.has_nav
        record["has_footer"] = parser_html.has_footer
        record["has_form"] = parser_html.has_form
        record["has_search"] = parser_html.has_search
        record["sponsored"] = parser_html.sponsored_count
        record["mailto"] = parser_html.mailto_count
        record["comment_markers"] = parser_html.comment_markers
        record["related_markers"] = parser_html.related_markers
        record["nofollow"] = parser_html.nofollow_count
        record["updated_signal"] = parser_html.updated_signal
        record["site_verification"] = "google-site-verification" in parser_html.metas
        record["mixed"] = (
            len(re.findall(r'''(?:src|href)="http://''', body))
            if final_url.lower().startswith("https://") else 0
        )
        record["trust_links"] = 0
        record["affiliate_links"] = 0
        record["external_links_count"] = 0
        article_internal = set()
        for href in parser_html.article_links:
            clean = clean_link(href, page_url)
            if not clean or not same_origin(clean, ctx.netloc):
                continue
            if clean.lower().endswith(SKIP_LINK_SUFFIXES):
                continue
            if "/feed" in clean.lower() or "wp-admin" in clean.lower():
                continue
            if clean.rstrip("/") != page_url.rstrip("/"):
                article_internal.add(clean)
        record["article_internal_links"] = len(article_internal)
        ctx.outlink_map[page_url] = set()
        for href in parser_html.links:
            clean = clean_link(href, page_url)
            if not clean:
                continue
            if urlparse(clean).path in ctx.trust_paths:
                record["trust_links"] += 1
            if same_origin(clean, ctx.netloc):
                if clean.lower().endswith(SKIP_LINK_SUFFIXES):
                    continue
                if "/feed" in clean.lower() or "wp-admin" in clean.lower():
                    continue
                ctx.internal_links.add(clean)
                if clean.rstrip("/") != page_url.rstrip("/"):
                    ctx.outlink_map[page_url].add(clean)
            else:
                ctx.external_links.add(clean)
                record["external_links_count"] += 1
                host = urlparse(clean).netloc.lower()
                if any(marker in host for marker in AFFILIATE_DOMAINS):
                    record["affiliate_links"] += 1
        for src, _, _ in parser_html.images:
            clean = clean_link(src, page_url)
            if clean and same_origin(clean, ctx.netloc):
                ctx.image_urls.add(clean)
        flags = record["flags"]
        if not title:
            flags.append("no title")
        elif len(title) < 10:
            flags.append("title too short")
        elif len(title) > 70:
            flags.append("title long")
        title_words = re.findall(r"[a-z0-9]+", title.lower())
        stopwords = {"the", "a", "an", "and", "or", "of", "to", "in",
                     "on", "for", "with", "my", "i", "how", "vs", "is"}
        title_counts = Counter(w for w in title_words if w not in stopwords)
        if title_counts and title_counts.most_common(1)[0][1] >= 4:
            flags.append("title repeats a word 4+ times (read for stuffing)")
        if not record["description"]:
            flags.append("no meta description")
        elif len(record["description"]) < 50:
            flags.append("description short")
        elif len(record["description"]) > 160:
            flags.append("description long")
        if title and record["description"] and title.lower() == record["description"].lower():
            flags.append("description identical to title")
        if record["h1"] == 0:
            flags.append("no H1")
        elif record["h1"] > 1:
            flags.append(f"{record['h1']} H1s")
        if any(not h for h in parser_html.h1_texts):
            flags.append("empty H1")
        if record["words"] < 200:
            flags.append(f"thin ({record['words']} words)")
        if record["images_no_alt"]:
            flags.append(f"{record['images_no_alt']} images without alt")
        if "noindex" in record["robots_meta"].lower():
            flags.append("noindex")
        if "noindex" in record["x_robots"].lower():
            flags.append("X-Robots-Tag noindex header")
        if not record["viewport"]:
            flags.append("no viewport")
        if not record["html_lang"]:
            flags.append("no html lang attribute")
        if not record["charset"]:
            flags.append("no charset meta")
        if not record["og_image"]:
            flags.append("no og:image")
        if not record["canonical"]:
            flags.append("no canonical")
        if record["mixed"]:
            flags.append(f"{record['mixed']} mixed-content refs")
        if record["ad_slots"] >= 6:
            flags.append(f"{record['ad_slots']} ad slots (check ad-to-content balance)")
        if record["popup_markers"]:
            flags.append(f"{record['popup_markers']} popup or modal markers (review manually)")
        if ctx.trust_paths and record["trust_links"] == 0:
            flags.append("no trust-page links on this page")
        for phrase in PLACEHOLDER_STRINGS:
            if phrase in record["lowered"]:
                flags.append(f"placeholder text: {phrase}")
        for phrase, pattern in REVIEW_PATTERNS:
            if pattern.search(record["lowered"]):
                flags.append(f"REVIEW phrase: {phrase}")
        for phrase, pattern in COPYRIGHT_PATTERNS:
            if pattern.search(record["lowered"]):
                flags.append(f"REVIEW copyright signal: {phrase}")
        if record["canonical"]:
            canon_path = urllib.parse.unquote(urlparse(record["canonical"]).path).rstrip("/")
            final_path = urllib.parse.unquote(urlparse(final_url).path).rstrip("/")
            if canon_path != final_path:
                flags.append("canonical points elsewhere")
        if record["affiliate_links"]:
            if not any(p in record["lowered"] for p in DISCLOSURE_PHRASES):
                flags.append("affiliate links without disclosure wording (review manually)")
            if record["sponsored"] == 0 and record["nofollow"] == 0:
                flags.append("affiliate links with no sponsored or nofollow qualification (review manually)")
        # P1-P10 low-value-content fix-plan flags (references/low-value-content-fix-plan.md).
        # Practice heuristics from a field fix run, never Google rules.
        # An "article page" here is a heuristic: 300+ content words,
        # not the homepage, not a category/tag/author archive.
        content_words = record["article_words"] or record["words"]
        page_path = urlparse(page_url).path.lower()
        is_article = (
            content_words >= 300
            and page_url.rstrip("/") != ctx.base.rstrip("/")
            and "/category/" not in page_path
            and "/tag/" not in page_path
            and "/author/" not in page_path
        )
        record["is_article"] = is_article
        if is_article:
            body_text = (article_text or text).strip()
            if body_text and (body_text[-1].isalnum() or body_text[-1] in ",;:"):
                flags.append("P1: article text may be truncated (ends without sentence punctuation, read the ending)")
            if record["h2"] == 0:
                flags.append("P2: no H2 subheadings on a long article")
            if record["article_internal_links"] < 3:
                flags.append(f"P5: only {record['article_internal_links']} in-article internal links (fix standard is 3+)")
            if record["external_links_count"] == 0:
                flags.append("P6: no external citation links (review claims manually)")
            if not record["author"]:
                flags.append("P7: no author byline signal")
        if record["images_no_dims"]:
            flags.append(f"P9: {record['images_no_dims']} images without width/height")
        if record["images_alt_len"]:
            flags.append(f"P9: {record['images_alt_len']} images with very short or long alt text (read them)")
        flag_text = ("; ".join(flags)) if flags else "clean"
        mark = "FAIL" if any(f in flag_text for f in ("no title", "no H1", "thin (", "placeholder")) else ("WARN" if flags else "OK")
        print(f"[{mark}] {page_url} | {record['words']} words | article {record['article_words']} | H1:{record['h1']} | alt-missing:{record['images_no_alt']} | {flag_text}")
        ctx.page_records.append(record)
