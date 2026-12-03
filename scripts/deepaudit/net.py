"""Network helpers: fetching, sitemap and robots parsing.

Standard library only. Fetches retry once after a
transient failure; workers sleep a small delay per
request to stay polite.
"""

import http.client
import re
import ssl
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from urllib.parse import urljoin, urlparse

from . import state
from .constants import USER_AGENT


def fetch(url, timeout):
    """GET a URL, retrying once after a transient failure.

    Returns (status, final_url, body_text, error, headers, elapsed).
    Chunked reads keep the partial body when a host closes early.
    """
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    ctx = ssl.create_default_context()
    last_error = ""
    for attempt in range(2):
        started = time.time()
        try:
            with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
                status = resp.status
                final_url = resp.geturl()
                headers = {k.lower(): v for k, v in resp.headers.items()}
                chunks = []
                total = 0
                saw_incomplete = False
                try:
                    while total < 3_000_000:
                        chunk = resp.read(65536)
                        if not chunk:
                            break
                        chunks.append(chunk)
                        total += len(chunk)
                except http.client.IncompleteRead as exc:
                    chunks.append(exc.partial)
                    total += len(exc.partial)
                    saw_incomplete = True
                try:
                    expected = int(headers.get("content-length", "0"))
                except ValueError:
                    expected = 0
                if (saw_incomplete or (expected > 0 and total < expected)) and attempt == 0:
                    # Truncated body: retry for the full response
                    # instead of analysing a partial page. The
                    # IncompleteRead flag matters for chunked
                    # responses, which carry no Content-Length.
                    last_error = f"incomplete read ({total} of {expected} bytes)"
                    time.sleep(2)
                    continue
                raw = b"".join(chunks)
                body = raw.decode("utf-8", errors="replace")
                return status, final_url, body, None, headers, time.time() - started
        except urllib.error.HTTPError as exc:
            elapsed = time.time() - started
            headers = {k.lower(): v for k, v in exc.headers.items()} if exc.headers else {}
            if exc.code >= 500 and attempt == 0:
                last_error = f"HTTP {exc.code}"
                time.sleep(2)
                continue
            return exc.code, exc.geturl(), "", f"HTTP {exc.code}", headers, elapsed
        except Exception as exc:  # noqa: BLE001 - report any fetch failure
            last_error = str(exc)
            if attempt == 0:
                time.sleep(2)
                continue
            return None, url, "", last_error, {}, time.time() - started
    return None, url, "", last_error, {}, 0.0


def head_or_get(url, timeout):
    """Lightweight check for a link or image.

    Returns (status, error, size_bytes). HEAD first, GET fallback
    on 405/501. A status of None means the check itself failed.
    size_bytes comes from the Content-Length header when the
    server sends one, else 0.
    """
    ctx = ssl.create_default_context()
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(
            url, headers={"User-Agent": USER_AGENT}, method=method
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
                try:
                    size = int(resp.headers.get("content-length", "0"))
                except ValueError:
                    size = 0
                if method == "GET":
                    resp.read(65536)
                return resp.status, None, size
        except urllib.error.HTTPError as exc:
            if exc.code in (405, 501) and method == "HEAD":
                continue
            return exc.code, f"HTTP {exc.code}", 0
        except Exception as exc:  # noqa: BLE001 - report any failure
            return None, str(exc), 0
    return None, "unreachable", 0


def _fetch_named(job):
    """Fetch one labelled URL. Runs inside the worker pool."""
    label, url, timeout, delay = job
    time.sleep(delay)
    return label, fetch(url, timeout)


def _probe_trust(job):
    """Probe one trust-page slug. Runs inside the worker pool."""
    name, slug, base, timeout, delay = job
    time.sleep(delay)
    status, _, _, _, _, _ = fetch(urljoin(base, slug), timeout)
    return name, slug, status


def _fetch_page(job):
    """Fetch one sitemap page. Runs inside the worker pool."""
    page_url, timeout, delay = job
    time.sleep(delay)
    status, final_url, body, error, headers, _ = fetch(page_url, timeout)
    return status, final_url, body, error, headers


def _fetch_status(job):
    """Fetch one link for verification. Runs inside the worker pool."""
    url, timeout, delay = job
    time.sleep(delay)
    status, _, _, error, _, _ = fetch(url, timeout)
    return url, status, error


def _probe_url(job):
    """HEAD/GET probe for one link or image. Runs inside the worker pool."""
    url, timeout, delay = job
    time.sleep(delay)
    status, error, size = head_or_get(url, timeout)
    return url, status, error, size




def local_name(tag):
    return tag.rsplit("}", 1)[-1]


def collect_sitemap_urls(sitemap_url, timeout, seen, depth=0):
    """Return page URLs from a sitemap or sitemap index."""
    if depth > 2 or sitemap_url in seen:
        return []
    seen.add(sitemap_url)
    root = None
    for _ in range(3):
        status, _, body, _, _, _ = fetch(sitemap_url, timeout)
        if status != 200 or not body:
            time.sleep(1)
            continue
        try:
            root = ET.fromstring(body)
            break
        except ET.ParseError:
            # Truncated sitemap body: refetch instead of
            # silently dropping every URL in the file.
            time.sleep(1)
            continue
    if root is None:
        # Never silently drop a sitemap file: the caller
        # reports this so an incomplete crawl is visible.
        state.SITEMAP_ERRORS.append(sitemap_url)
        return []
    urls = []
    kind = local_name(root.tag)
    if kind == "sitemapindex":
        for child in root:
            loc = None
            for part in child:
                if local_name(part.tag) == "loc":
                    loc = (part.text or "").strip()
            if loc:
                urls.extend(collect_sitemap_urls(loc, timeout, seen, depth + 1))
    elif kind == "urlset":
        for child in root:
            for part in child:
                if local_name(part.tag) == "loc" and part.text:
                    urls.append(part.text.strip())
                if local_name(part.tag) == "lastmod" and part.text:
                    state.SITEMAP_LASTMODS.append(part.text.strip())
    return urls


def same_origin(url, base_netloc):
    try:
        return urlparse(url).netloc.lower() == base_netloc
    except ValueError:
        return False


def parse_robots_disallows(robots_body):
    """Approximate parse of robots.txt rules for User-agent *.

    Returns a list of (is_allow, pattern) rules from groups that name
    the * agent. Groups naming only specific crawlers (Googlebot,
    Mediapartners-Google) are not parsed: this is a documented
    approximation, and a human must read robots.txt for the full
    picture. A robots.txt that cannot be fetched means unverified,
    never blocked: the caller skips this check in that case.
    """
    groups = []
    agents = []
    group_rules = []
    seen_rule = False
    for raw_line in robots_body.splitlines():
        line = raw_line.split("#", 1)[0].strip()
        if ":" not in line:
            continue
        key, _, value = line.partition(":")
        key = key.strip().lower()
        value = value.strip()
        if key == "user-agent":
            if seen_rule:
                groups.append((agents, group_rules))
                agents, group_rules = [], []
                seen_rule = False
            agents.append(value.lower())
        elif key in ("disallow", "allow"):
            seen_rule = True
            group_rules.append((key == "allow", value))
    if agents or group_rules:
        groups.append((agents, group_rules))
    applicable = []
    for group_agents, group_rules in groups:
        if "*" in group_agents:
            applicable.extend(group_rules)
    return applicable


def robots_rule_matches(pattern, path):
    """Prefix match with * as a wildcard and a trailing $ as an anchor.

    An empty pattern matches nothing: an empty Disallow allows
    everything, following the robots.txt convention.
    """
    if not pattern:
        return False
    anchored = pattern.endswith("$")
    core = pattern[:-1] if anchored else pattern
    regex = re.escape(core).replace(r"\*", ".*")
    if anchored:
        return re.fullmatch(regex, path) is not None
    return re.match(regex, path) is not None


def robots_disallows(rules, path):
    """Longest-match decision over one path.

    The longest matching rule wins. On an equal-length tie, Allow
    wins, following Google's documented robots.txt behaviour. This
    is an approximation of full crawler parsing.
    """
    best_len = -1
    best_allow = True
    for is_allow, pattern in rules:
        if not pattern or not robots_rule_matches(pattern, path):
            continue
        if len(pattern) > best_len or (len(pattern) == best_len and is_allow):
            best_len = len(pattern)
            best_allow = is_allow
    return best_len >= 0 and not best_allow


def clean_link(href, page_url):
    if not href:
        return None
    href = href.strip()
    if href.startswith(("#", "mailto:", "tel:", "javascript:")):
        return None
    absolute = urljoin(page_url, href)
    parsed = urlparse(absolute)
    if parsed.scheme not in ("http", "https"):
        return None
    return absolute.split("#")[0]


