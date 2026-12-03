"""Cross-page findings: duplicates, thin pages, taxonomy
and template signals, the P1-P10 summary, orphans."""

import datetime
import re
from collections import Counter
from urllib.parse import urlparse

from .constants import (
    DISCLOSURE_PHRASES,
)
from .net import (
    parse_robots_disallows,
    robots_disallows,
)
from .state import emit as print, info, report
from .text import jaccard, shingle_set



def run(ctx):
    # ---- Cross-page findings ----
    print()
    print("Cross-page findings:")
    ctx.ok_pages = [r for r in ctx.page_records if r["status"] == 200 and "words" in r]
    failed_pages = [r for r in ctx.page_records if r["status"] != 200 or "words" not in r]
    if failed_pages:
        report("fail", f"{len(failed_pages)} sitemap URLs did not return a readable 200 page.")
        for r in failed_pages[:20]:
            print(f"      {r['url']} -> {r['status']}")
    else:
        report("ok", "Every crawled sitemap URL returned a readable 200 page.")

    titles = Counter(r.get("title", "") for r in ctx.ok_pages if r.get("title"))
    dup_titles = [t for t, c in titles.items() if c > 1]
    if dup_titles:
        report("warn", f"{len(dup_titles)} duplicate titles found.")
        for t in dup_titles[:10]:
            print(f"      {t[:100]}")
    else:
        report("ok", "No duplicate titles found.")

    descs = Counter(r.get("description", "") for r in ctx.ok_pages if r.get("description"))
    dup_descs = [d for d, c in descs.items() if c > 1]
    if dup_descs:
        report("warn", f"{len(dup_descs)} duplicate meta descriptions found.")
    else:
        report("ok", "No duplicate meta descriptions found.")

    thin = [r for r in ctx.ok_pages if r["words"] < 200]
    if thin:
        report("warn", f"{len(thin)} pages under 200 words (thin-content risk, human must judge value).")
        for r in thin[:20]:
            print(f"      {r['words']} words: {r['url']}")
    else:
        report("ok", "No crawled page is under 200 words.")

    thin_article = [r for r in ctx.ok_pages if 0 < r["article_words"] < 200]
    if thin_article:
        info(f"{len(thin_article)} pages have under 200 words inside article or main content.")
        for r in thin_article[:10]:
            print(f"      {r['article_words']} article words: {r['url']}")

    no_h1 = [r for r in ctx.ok_pages if r["h1"] == 0]
    if no_h1:
        report("fail", f"{len(no_h1)} pages have no H1.")
        for r in no_h1[:20]:
            print(f"      {r['url']}")
    multi_h1 = [r for r in ctx.ok_pages if r["h1"] > 1]
    if multi_h1:
        report("warn", f"{len(multi_h1)} pages have more than one H1.")
        for r in multi_h1[:20]:
            print(f"      {r['h1']} H1s: {r['url']}")

    no_h2 = [r for r in ctx.ok_pages if r["h2"] == 0]
    if no_h2:
        info(f"{len(no_h2)} pages have no H2 headings (structure signal only).")

    alt_total = sum(r["images_no_alt"] for r in ctx.ok_pages)
    if alt_total:
        report("warn", f"{alt_total} images across the site have no alt text.")
    else:
        report("ok", "Every image found has alt text.")
    dims_total = sum(r["images_no_dims"] for r in ctx.ok_pages)
    if dims_total:
        info(f"{dims_total} images have no width and height attributes (layout shift signal).")

    noindex_pages = [r for r in ctx.ok_pages if "noindex" in r["robots_meta"].lower()]
    if noindex_pages:
        report("warn", f"{len(noindex_pages)} crawled pages carry noindex.")
        for r in noindex_pages[:20]:
            print(f"      {r['url']}")

    header_noindex = [r for r in ctx.ok_pages if "noindex" in r.get("x_robots", "").lower()]
    if header_noindex:
        report("warn", f"{len(header_noindex)} crawled pages carry noindex through the X-Robots-Tag header. A header noindex hides the page from review just like a meta tag, and it is invisible in the page HTML.")
        for r in header_noindex[:20]:
            print(f"      {r['url']}")

    aff_pages = [r for r in ctx.ok_pages if r.get("affiliate_links")]
    aff_nodisclosure = [r for r in aff_pages
                        if not any(p in r["lowered"] for p in DISCLOSURE_PHRASES)]
    if aff_nodisclosure:
        report("warn", f"{len(aff_nodisclosure)} pages carry affiliate links with no disclosure wording. Practice heuristic, not a Google rule. A short visible disclosure near the top of the page is the honest fix. See references/affiliate-content.md.")
        for r in aff_nodisclosure[:10]:
            print(f"      {r['url']}")
    elif aff_pages:
        info(f"{len(aff_pages)} pages carry affiliate links and disclosure wording was found on each. Read one to confirm the disclosure is visible, not buried.")

    no_lang = [r for r in ctx.ok_pages if not r["html_lang"]]
    if no_lang:
        report("warn", f"{len(no_lang)} pages have no html lang attribute.")
    no_canonical = [r for r in ctx.ok_pages if not r["canonical"]]
    if no_canonical:
        report("warn", f"{len(no_canonical)} pages have no canonical link.")
    no_og = [r for r in ctx.ok_pages if not r["og_image"]]
    if no_og:
        report("warn", f"{len(no_og)} pages have no og:image (share preview signal).")
    no_trust_links = [r for r in ctx.ok_pages if r["trust_links"] == 0]
    if no_trust_links and ctx.trust_paths:
        report("warn", f"{len(no_trust_links)} pages link to no trust page. Check footer navigation on every template.")
    ld_types = Counter(t for r in ctx.ok_pages for t in r["ld_types"])
    if ld_types:
        info(f"Structured data types found: {', '.join(f'{t} x{c}' for t, c in ld_types.most_common(8))}.")
    else:
        info("No JSON-LD @type values found (structured data is optional).")
    ad_pages = [r for r in ctx.ok_pages if r["ad_slots"] or r["ad_script"]]
    if ad_pages:
        info(f"{len(ad_pages)} pages carry ad code markers, {sum(r['ad_slots'] for r in ctx.ok_pages)} ad slots in total.")
    popup_pages = [r for r in ctx.ok_pages if r["popup_markers"]]
    if popup_pages:
        info(f"{len(popup_pages)} pages have popup or modal markers. Review manually for interstitial behaviour.")

    no_date = [r for r in ctx.ok_pages if not r["date"]]
    if no_date:
        info(f"{len(no_date)} pages show no <time> element (date signal).")
    no_author = [r for r in ctx.ok_pages if not r["author"]]
    if no_author:
        info(f"{len(no_author)} pages show no author or byline signal in markup.")

    # P3 title-template concentration: a site whose articles nearly
    # all open with the same two title words reads as one repeated
    # template. Heuristic only; the fix is varied formats over time,
    # never retitling history in bulk. See references/low-value-content-fix-plan.md.
    article_pages = [r for r in ctx.ok_pages if r.get("is_article")]
    if len(article_pages) >= 5:
        def title_prefix(title):
            words = re.findall(r"[a-z]+", title.lower())
            return " ".join(words[:2]) if len(words) >= 2 else ""
        prefixes = Counter(p for p in (title_prefix(r.get("title", ""))
                                        for r in article_pages) if p)
        if prefixes:
            top_prefix, top_count = prefixes.most_common(1)[0]
            share = top_count / len(article_pages)
            if share >= 0.4:
                report("warn", f"P3: {top_count} of {len(article_pages)} article titles open with '{top_prefix}' ({share:.0%}). Heavy title-template concentration is a low-value-content risk signal. The fix is varied formats on a steady schedule from now on, not bulk retitling. See references/low-value-content-fix-plan.md.")
            else:
                info(f"P3: most common article title opening is '{top_prefix}' on {top_count} of {len(article_pages)} articles ({share:.0%}), below the 40% template-concentration heuristic.")

    # P4 taxonomy hygiene from sitemap membership: tag archives that
    # rival the article count signal tag sprawl (many single-use
    # tags). True single-use counts need a CMS export; this is the
    # crawl-visible half. See references/low-value-content-fix-plan.md.
    cat_archives = [u for u in ctx.sitemap_urls if "/category/" in urlparse(u).path.lower()]
    tag_archives = [u for u in ctx.sitemap_urls if "/tag/" in urlparse(u).path.lower()]
    info(f"P4: sitemap lists {len(cat_archives)} category archives and {len(tag_archives)} tag archives against {len(article_pages)} article pages found in the crawl.")
    if article_pages and len(tag_archives) >= len(article_pages):
        report("warn", f"P4: {len(tag_archives)} tag archives in the sitemap rival the {len(article_pages)} article pages. That pattern usually means many single-use tags. Merge single-use tags into kept topics, delete empty terms, and noindex tag archives. Confirm true single-use counts from a CMS export. See references/low-value-content-fix-plan.md.")

    # P1-P10 summary: pages flagged per fix-plan point, so the
    # audit output feeds the fix batches directly. P8 (figure and
    # claim consistency) and P10 (steady publishing before review)
    # are human and process checks no crawl can settle.
    print()
    print("P1-P10 fix-plan summary (references/low-value-content-fix-plan.md; heuristics, not Google rules):")
    for point, label in (
        ("P1", "possible truncated articles"),
        ("P2", "long articles with no H2 subheadings"),
        ("P5", "articles with under 3 in-article internal links"),
        ("P6", "articles with no external citation links"),
        ("P7", "articles with no author byline signal"),
        ("P9", "pages with image alt or dimension gaps"),
    ):
        flagged = [r for r in ctx.ok_pages
                   if any(f.startswith(point + ":") for f in r["flags"])]
        print(f"      {point}: {len(flagged)} pages flagged — {label}.")
        for r in flagged[:10]:
            print(f"            {r['url']}")
    info("P8 (figure and claim consistency across posts) and P10 (2-3 weeks of steady varied publishing before requesting review) are human and process checks. Work them from references/low-value-content-fix-plan.md.")

    # Sitemap hygiene cross-checks: redirects, robots blocks, and
    # noindex membership. Heuristic only, never Google rules.
    sitemap_norm = {u.rstrip("/") for u in ctx.sitemap_urls}
    ctx.redirected = [r for r in ctx.ok_pages
                  if r["url"].rstrip("/") in sitemap_norm
                  and r.get("final", "").rstrip("/") != r["url"].rstrip("/")]
    if ctx.redirected:
        report("warn", f"{len(ctx.redirected)} sitemap {'URL redirects' if len(ctx.redirected) == 1 else 'URLs redirect'} to a different final URL. Sitemaps should list final URLs, so crawlers and reviewers land directly. Heuristic only, not a Google rule.")
        for r in ctx.redirected[:20]:
            print(f"      {r['url']} -> {r['final']}")
    else:
        info("No crawled sitemap URL redirects to a different final URL.")

    ctx.robots_blocked = []
    if ctx.robots_status == 200 and ctx.robots_body:
        robots_rules = parse_robots_disallows(ctx.robots_body)
        for page_url in ctx.pages:
            if page_url.rstrip("/") not in sitemap_norm:
                continue
            parsed_page = urlparse(page_url)
            full_path = parsed_page.path or "/"
            if parsed_page.query:
                full_path += "?" + parsed_page.query
            if robots_disallows(robots_rules, full_path):
                ctx.robots_blocked.append(page_url)
    if ctx.robots_blocked:
        report("warn", f"{len(ctx.robots_blocked)} sitemap {'URL matches' if len(ctx.robots_blocked) == 1 else 'URLs match'} a robots.txt Disallow rule for User-agent *. A blocked URL cannot be crawled for review. Approximate parse of the star agent group only; read robots.txt in a browser to confirm.")
        for u in ctx.robots_blocked[:20]:
            print(f"      {u}")
    elif ctx.robots_status == 200:
        info("No sitemap URL matches a robots.txt Disallow rule for User-agent * (approximate parse).")
    # If robots.txt could not be fetched, the check is unverified and
    # stays silent here: the site-level section already reported it.

    ctx.noindex_sitemap = [r for r in ctx.ok_pages
                       if r["url"].rstrip("/") in sitemap_norm
                       and ("noindex" in r["robots_meta"].lower()
                            or "noindex" in r.get("x_robots", "").lower())]
    if ctx.noindex_sitemap:
        report("warn", f"{len(ctx.noindex_sitemap)} noindexed {'page is' if len(ctx.noindex_sitemap) == 1 else 'pages are'} still listed in the sitemap. Remove them from the sitemap or remove the noindex. A noindexed page in the sitemap sends a mixed signal to crawlers.")
        for r in ctx.noindex_sitemap[:20]:
            print(f"      {r['url']}")
    else:
        info("No noindexed page is listed in the sitemap.")

    ctx.sitemap_dead = [r for r in ctx.page_records
                        if r["url"].rstrip("/") in sitemap_norm
                        and isinstance(r.get("status"), int)
                        and r["status"] >= 400]
    if ctx.sitemap_dead:
        report("warn", f"{len(ctx.sitemap_dead)} sitemap {'URL returns' if len(ctx.sitemap_dead) == 1 else 'URLs return'} an HTTP error. A sitemap that lists dead pages sends crawlers and reviewers to missing content. Regenerate the sitemap or restore the pages.")
        for r in ctx.sitemap_dead[:20]:
            print(f"      HTTP {r['status']}: {r['url']}")
    else:
        info("No sitemap URL returns an HTTP error.")

    # Open Graph and Twitter completeness: information only, counts
    # only. Share preview signals, never a fail or a warn.
    ctx.missing_og_title = [r for r in ctx.ok_pages if not r["og_title"]]
    ctx.missing_og_desc = [r for r in ctx.ok_pages if not r["og_description"]]
    ctx.missing_og_image = [r for r in ctx.ok_pages if not r["og_image"]]
    ctx.missing_twitter = [r for r in ctx.ok_pages if not r["twitter_card"]]
    info(f"Open Graph and Twitter completeness: {len(ctx.missing_og_title)} of {len(ctx.ok_pages)} pages lack og:title, {len(ctx.missing_og_desc)} lack og:description, {len(ctx.missing_og_image)} lack og:image, {len(ctx.missing_twitter)} lack twitter:card. Share preview signals only, never a review rule.")

    # Deep trust and completeness signals
    print()
    print("Deep trust signals (reviewer-eye checks, not Google rules):")
    h1_texts_all = Counter(
        r["h1_texts"][0].strip().lower()
        for r in ctx.ok_pages if r["h1_texts"] and r["h1_texts"][0].strip()
    )
    dup_h1 = [h for h, c in h1_texts_all.items() if c > 1]
    if dup_h1:
        report("warn", f"{len(dup_h1)} H1 texts repeat across pages. Each page deserves its own heading.")
        for h in dup_h1[:10]:
            print(f"      {h[:100]}")
    else:
        info("No H1 text repeats across pages.")
    canon_urls = Counter(r["canonical"] for r in ctx.ok_pages if r["canonical"])
    dup_canon = [c for c, n in canon_urls.items() if n > 1]
    if dup_canon:
        report("warn", f"{len(dup_canon)} canonical URLs are shared by more than one page.")
        for c in dup_canon[:10]:
            print(f"      {c}")
    linked_targets = set()
    for targets in ctx.outlink_map.values():
        linked_targets |= targets
    norm = lambda u: u.rstrip("/")
    sitemap_set = {norm(u) for u in ctx.sitemap_urls}
    orphans = [r for r in ctx.ok_pages
               if norm(r["url"]) in sitemap_set
               and norm(r["url"]) != norm(ctx.base)
               and norm(r["url"]) not in {norm(t) for t in linked_targets}]
    if orphans:
        report("warn", f"{len(orphans)} sitemap {'page receives' if len(orphans) == 1 else 'pages receive'} no internal link from any crawled page (orphan risk). Link them from menus, archives, or related posts.")
        for r in orphans[:15]:
            print(f"      {r['url']}")
    else:
        info("Every crawled sitemap page receives at least one internal link.")
    discovered = {norm(u) for u in ctx.internal_links}
    not_in_sitemap = sorted(discovered - sitemap_set - {norm(ctx.base)})
    if not_in_sitemap:
        info(f"{len(not_in_sitemap)} discovered internal URLs are not in the sitemap. Tag, author, and pagination URLs are often excluded on purpose.")
        for u in not_in_sitemap[:10]:
            print(f"      {u}")
    sponsored_total = sum(r["sponsored"] for r in ctx.ok_pages)
    if sponsored_total:
        info(f"{sponsored_total} links carry rel=sponsored. Affiliate disclosure must be visible on those pages.")
    word_counts = sorted(r["words"] for r in ctx.ok_pages)
    if word_counts:
        median_words = word_counts[len(word_counts) // 2]
        shortest = min(ctx.ok_pages, key=lambda r: r["words"])
        info(f"Median page length is {median_words} words. Shortest page: {shortest['words']} words ({shortest['url']}).")
    home_record = next((r for r in ctx.ok_pages if norm(r["url"]) == norm(ctx.base)), None)
    if home_record:
        structure = []
        structure.append("navigation" if home_record["has_nav"] else "NO navigation element")
        structure.append("footer" if home_record["has_footer"] else "NO footer element")
        structure.append("site search" if home_record["has_search"] else "no site search")
        info(f"Homepage structure: {', '.join(structure)}.")
    thin_archives = [r for r in ctx.ok_pages
                     if ("/category/" in r["url"] or "/tag/" in r["url"])
                     and r["article_words"] < 50]
    if thin_archives:
        report("warn", f"{len(thin_archives)} category or tag {'page has' if len(thin_archives) == 1 else 'pages have'} under 50 article words. Empty archives look unfinished to a reviewer.")
        for r in thin_archives[:10]:
            print(f"      {r['article_words']} article words: {r['url']}")

    # Homepage gates and trust depth
    if home_record:
        if "noindex" in home_record["robots_meta"].lower():
            report("fail", "Homepage carries noindex. A noindexed homepage cannot be reviewed or ranked. Remove it before applying.")
        if home_record["site_verification"]:
            info("Homepage carries a google-site-verification meta tag (Search Console ownership signal).")
        home_links = ctx.outlink_map.get(home_record["url"], set())

        def _is_content_link(u):
            path = urlparse(u).path
            if path in ctx.trust_paths or path.rstrip("/") == "":
                return False
            return not any(seg in path for seg in ("/category/", "/tag/", "/author/", "/page/", "/feed"))

        content_links = [u for u in home_links if _is_content_link(u)]
        info(f"Homepage links to {len(content_links)} content URLs (posts or pages). A homepage that shows no content reads as a shell.")
        current_year = str(datetime.datetime.now().year)
        if current_year not in ctx.home_body:
            info("Current year not found in homepage HTML. A stale footer year is a small staleness signal.")
    thin_trust = [r for r in ctx.ok_pages
                  if urlparse(r["url"]).path in ctx.trust_paths and r["words"] < 100]
    if thin_trust:
        report("warn", f"{len(thin_trust)} trust {'page has' if len(thin_trust) == 1 else 'pages have'} under 100 words. Short trust pages read as placeholders.")
        for r in thin_trust[:10]:
            print(f"      {r['words']} words: {r['url']}")
    no_favicon = [r for r in ctx.ok_pages if not r["favicon"]]
    if no_favicon:
        info(f"{len(no_favicon)} pages have no favicon link (browser tab and bookmark signal).")
    social_domains = ("facebook.com", "instagram.com", "youtube.com",
                      "x.com", "twitter.com", "linkedin.com", "pinterest.com")
    social_links = [u for u in ctx.external_links
                    if any(urlparse(u).netloc.lower().endswith(d) for d in social_domains)]
    if social_links:
        platforms = {urlparse(u).netloc.lower() for u in social_links}
        info(f"{len(social_links)} links point to social platforms across {len(platforms)} domains. A visible social presence supports trust.")
    else:
        info("No links to major social platforms were found. A visible social presence supports trust.")
    contact_record = next((r for r in ctx.ok_pages
                           if "contact" in urlparse(r["url"]).path), None)
    if contact_record:
        if contact_record["mailto"]:
            info("Contact page lists an email address.")
        else:
            info("Contact page shows no email link. A form alone is fine, but an email address adds trust.")
    comment_pages = [r for r in ctx.ok_pages if r["comment_markers"]]
    if comment_pages:
        info(f"{len(comment_pages)} pages show comment form markers (reader engagement signal).")
    related_pages = [r for r in ctx.ok_pages if r["related_markers"]]
    if related_pages:
        info(f"{len(related_pages)} pages show related-content markers (internal linking signal).")
    nofollow_total = sum(r["nofollow"] for r in ctx.ok_pages)
    if nofollow_total:
        info(f"{nofollow_total} links carry rel=nofollow.")
    updated_pages = [r for r in ctx.ok_pages if r["updated_signal"]]
    if updated_pages:
        info(f"{len(updated_pages)} pages show updated or modified markers (freshness signal).")
    out_counts = [len(v) for v in ctx.outlink_map.values()]
    if out_counts:
        info(f"Pages link out to {sum(out_counts) / len(out_counts):.0f} internal URLs on average (lowest {min(out_counts)}).")
    ok_urls = {r["url"] for r in ctx.ok_pages}
    dead_ends = sorted(u for u in ok_urls if not ctx.outlink_map.get(u))
    if dead_ends:
        report("warn", f"{len(dead_ends)} crawled pages link to no other internal page (navigation dead end). Readers and crawlers reach a dead end. Add related links, breadcrumb links, or menu links.")
        for u in dead_ends[:10]:
            print(f"      {u}")

    # Near-duplicate content on article text
    print()
    print("Near-duplicate check (article text, shingle similarity):")
    ctx.dup_pairs = []
    shingle_cache = {}
    for record in ctx.ok_pages:
        if record["article_words"] >= 50:
            shingle_cache[record["url"]] = shingle_set(record["article_text"])
    urls = list(shingle_cache)
    for i in range(len(urls)):
        for j in range(i + 1, len(urls)):
            sim = jaccard(shingle_cache[urls[i]], shingle_cache[urls[j]])
            if sim >= 0.75:
                ctx.dup_pairs.append((sim, urls[i], urls[j]))
    if ctx.dup_pairs:
        report("warn", f"{len(ctx.dup_pairs)} page {'pair shares' if len(ctx.dup_pairs) == 1 else 'pairs share'} over 75 percent article text. Shared template text can inflate this. Read both pages of each pair.")
        for sim, left, right in sorted(ctx.dup_pairs, reverse=True)[:15]:
            print(f"      {sim:.0%}: {left} <-> {right}")
    else:
        report("ok", "No page pair shares over 75 percent article text.")
