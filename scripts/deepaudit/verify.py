"""Verify internal links, external links, images, and
canonical targets actually resolve."""

from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin

from .net import (
    _fetch_status,
    _probe_url,
    same_origin,
)
from .state import _progress, emit as print, info, report



def run(ctx):
    # ---- Internal link verification ----
    print()
    ctx.links_to_check = sorted(ctx.internal_links)[: ctx.args.max_links]
    print(f"Verifying {len(ctx.links_to_check)} unique internal links (cap {ctx.args.max_links}).")
    checked = []
    with ThreadPoolExecutor(max_workers=ctx.args.workers) as executor:
        for i, result in enumerate(executor.map(
            _fetch_status,
            [(link, ctx.args.timeout, ctx.args.delay) for link in ctx.links_to_check],
        ), 1):
            checked.append(result)
            if i % 25 == 0 or i == len(ctx.links_to_check):
                _progress(i, len(ctx.links_to_check), "internal links checked")
    ctx.broken = [(link, error or status) for link, status, error in checked if status != 200]
    if ctx.broken:
        report("fail", f"{len(ctx.broken)} internal links do not return 200.")
        for link, problem in ctx.broken[:30]:
            print(f"      {link} -> {problem}")
    else:
        report("ok", "Every verified internal link returns 200.")

    # ---- External link verification ----
    print()
    ctx.ext_to_check = sorted(ctx.external_links)[: ctx.args.max_external]
    print(f"Verifying {len(ctx.ext_to_check)} unique external links (cap {ctx.args.max_external}).")
    probed_ext = []
    with ThreadPoolExecutor(max_workers=ctx.args.workers) as executor:
        for i, result in enumerate(executor.map(
            _probe_url,
            [(link, ctx.args.timeout, ctx.args.delay) for link in ctx.ext_to_check],
        ), 1):
            probed_ext.append(result)
            if i % 25 == 0 or i == len(ctx.ext_to_check):
                _progress(i, len(ctx.ext_to_check), "external links checked")
    ctx.ext_broken = []
    ctx.ext_unverified = []
    for link, status, error, _ in probed_ext:
        if status is not None and 200 <= status < 400:
            continue
        if status in (401, 403, 429) or status is None:
            ctx.ext_unverified.append((link, error or status))
        else:
            ctx.ext_broken.append((link, error or status))
    if ctx.ext_broken:
        report("warn", f"{len(ctx.ext_broken)} external links look broken. Check each in a browser.")
        for link, problem in ctx.ext_broken[:20]:
            print(f"      {link} -> {problem}")
    else:
        report("ok", "No verified external link is broken.")
    if ctx.ext_unverified:
        info(f"{len(ctx.ext_unverified)} external {'link' if len(ctx.ext_unverified) == 1 else 'links'} could not be verified (blocked, rate limited, or unreachable from here).")

    # ---- Image verification ----
    print()
    ctx.imgs_to_check = sorted(ctx.image_urls)[: ctx.args.max_images]
    print(f"Verifying {len(ctx.imgs_to_check)} unique same-origin images (cap {ctx.args.max_images}).")
    probed_imgs = []
    with ThreadPoolExecutor(max_workers=ctx.args.workers) as executor:
        for i, result in enumerate(executor.map(
            _probe_url,
            [(link, ctx.args.timeout, ctx.args.delay) for link in ctx.imgs_to_check],
        ), 1):
            probed_imgs.append(result)
            if i % 25 == 0 or i == len(ctx.imgs_to_check):
                _progress(i, len(ctx.imgs_to_check), "images checked")
    ctx.broken_imgs = []
    ctx.unverified_imgs = []
    ctx.big_imgs = []
    for link, status, error, size in probed_imgs:
        if status is not None and 200 <= status < 400 and size > 1_000_000:
            ctx.big_imgs.append((link, size))
        if status is None:
            # No HTTP response at all: a flaky host looks the
            # same as a dead image from here, so report it as
            # unverified rather than broken.
            ctx.unverified_imgs.append((link, error or status))
        elif not (200 <= status < 400):
            ctx.broken_imgs.append((link, error or status))
    if ctx.broken_imgs:
        report("warn", f"{len(ctx.broken_imgs)} images do not load.")
        for link, problem in ctx.broken_imgs[:20]:
            print(f"      {link} -> {problem}")
    else:
        report("ok", "Every verified image loads.")
    if ctx.unverified_imgs:
        info(f"{len(ctx.unverified_imgs)} {'image' if len(ctx.unverified_imgs) == 1 else 'images'} could not be verified (no HTTP response; recheck in a browser before treating them as broken).")
    if ctx.big_imgs:
        report("warn", f"{len(ctx.big_imgs)} {'image is' if len(ctx.big_imgs) == 1 else 'images are'} over 1 MB. Heavy images slow pages for readers and reviewers.")
        for link, size in ctx.big_imgs[:10]:
            print(f"      {size // 1024} KB: {link}")

    # ---- Canonical target verification ----
    # Canonical presence and direction are per-page flags above. This
    # section probes the canonical URL itself: a canonical that points
    # at a dead page is a broken signal. Same-origin targets only,
    # capped, and targets already known good from the crawl are
    # skipped. Unverifiable targets stay unverified, never broken.
    print()
    known_ok = {r["url"].rstrip("/") for r in ctx.ok_pages}
    known_ok |= {r.get("final", "").rstrip("/") for r in ctx.ok_pages}
    ctx.canon_targets = []
    seen_canon = set()
    for r in ctx.ok_pages:
        canon = r.get("canonical") or ""
        if not canon:
            continue
        absolute = urljoin(r["url"], canon).split("#")[0]
        if not same_origin(absolute, ctx.netloc):
            continue
        if absolute.rstrip("/") in known_ok or absolute in seen_canon:
            continue
        seen_canon.add(absolute)
        ctx.canon_targets.append(absolute)
        if len(ctx.canon_targets) >= 50:
            break
    print(f"Verifying {len(ctx.canon_targets)} unique same-origin canonical targets not already known good (cap 50).")
    ctx.canon_broken = []
    ctx.canon_unverified = []
    if ctx.canon_targets:
        probed_canon = []
        with ThreadPoolExecutor(max_workers=ctx.args.workers) as executor:
            for i, result in enumerate(executor.map(
                _probe_url,
                [(link, ctx.args.timeout, ctx.args.delay) for link in ctx.canon_targets],
            ), 1):
                probed_canon.append(result)
                if i % 25 == 0 or i == len(ctx.canon_targets):
                    _progress(i, len(ctx.canon_targets), "canonical targets checked")
        for link, status, error, _ in probed_canon:
            if status is not None and 200 <= status < 400:
                continue
            if status in (401, 403, 429) or status is None:
                ctx.canon_unverified.append((link, error or status))
            else:
                ctx.canon_broken.append((link, error or status))
    if ctx.canon_broken:
        report("warn", f"{len(ctx.canon_broken)} canonical {'URL does' if len(ctx.canon_broken) == 1 else 'URLs do'} not return 200. A canonical that points at a dead page is a broken signal. Check each in a browser.")
        for link, problem in ctx.canon_broken[:20]:
            print(f"      {link} -> {problem}")
    elif ctx.canon_targets:
        report("ok", "Every probed canonical target returns 200.")
    else:
        info("No canonical targets needed probing: every same-origin canonical points at a crawled page or the page itself.")
    if ctx.canon_unverified:
        info(f"{len(ctx.canon_unverified)} canonical {'target' if len(ctx.canon_unverified) == 1 else 'targets'} could not be verified (blocked, rate limited, or unreachable from here).")
