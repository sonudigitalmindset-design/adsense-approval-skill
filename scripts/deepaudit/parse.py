"""HTML parsing: collect the small points from one page."""

import re
from html.parser import HTMLParser

from .constants import POPUP_KEYWORDS


class _PageParser(HTMLParser):
    """Collect the small points from one HTML page."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title_parts = []
        self.in_title = False
        self.title_done = False
        self.metas = {}
        self.h1_texts = []
        self.in_h1 = False
        self.h1_parts = []
        self.h2_count = 0
        self.images = []
        self.links = []
        self.article_links = []
        self.canonical = None
        self.ld_json_count = 0
        self.ld_types = []
        self.in_ld_json = False
        self.ld_buffer = []
        self.skip_depth = 0
        self.content_depth = 0
        self.text_parts = []
        self.article_parts = []
        self.author_signal = False
        self.date_signal = False
        self.html_lang = ""
        self.has_charset = False
        self.has_favicon = False
        self.ad_slots = 0
        self.ad_script = False
        self.popup_markers = 0
        self.has_nav = False
        self.has_footer = False
        self.has_form = False
        self.has_search = False
        self.sponsored_count = 0
        self.mailto_count = 0
        self.comment_markers = 0
        self.related_markers = 0
        self.nofollow_count = 0
        self.updated_signal = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "html":
            self.html_lang = attrs.get("lang", "")
        if tag == "meta" and "charset" in attrs:
            self.has_charset = True
        if tag in ("script", "style"):
            self.skip_depth += 1
            if attrs.get("type") == "application/ld+json":
                self.ld_json_count += 1
                self.in_ld_json = True
                self.ld_buffer = []
            src = attrs.get("src", "")
            if "pagead2.googlesyndication.com" in src or "adsbygoogle" in src:
                self.ad_script = True
        if tag in ("article", "main"):
            self.content_depth += 1
        if tag == "title" and not self.title_done:
            self.in_title = True
        if tag == "meta":
            key = (attrs.get("name") or attrs.get("property") or "").lower()
            if key and key not in self.metas:
                self.metas[key] = attrs.get("content", "")
        if tag == "h1":
            self.in_h1 = True
            self.h1_parts = []
        if tag == "h2":
            self.h2_count += 1
        if tag == "img":
            self.images.append(
                (attrs.get("src", ""), attrs.get("alt"),
                 bool(attrs.get("width") and attrs.get("height")))
            )
        if tag == "a" and attrs.get("href"):
            self.links.append(attrs["href"])
            if self.content_depth > 0:
                self.article_links.append(attrs["href"])
            rel = attrs.get("rel", "").lower()
            if "sponsored" in rel:
                self.sponsored_count += 1
            if "nofollow" in rel:
                self.nofollow_count += 1
            if attrs["href"].lower().startswith("mailto:"):
                self.mailto_count += 1
        if tag == "nav":
            self.has_nav = True
        if tag == "footer":
            self.has_footer = True
        if tag == "form":
            self.has_form = True
            form_marks = (attrs.get("class", "") + " " + attrs.get("id", "")
                          + " " + attrs.get("role", "")).lower()
            if "search" in form_marks:
                self.has_search = True
        if tag == "input" and attrs.get("type", "").lower() == "search":
            self.has_search = True
        if tag == "link":
            rel = attrs.get("rel", "").lower()
            if rel == "canonical":
                self.canonical = attrs.get("href")
            if "icon" in rel:
                self.has_favicon = True
        if tag == "ins" and "adsbygoogle" in attrs.get("class", "").lower():
            self.ad_slots += 1
        if tag == "time":
            self.date_signal = True
        cls = (attrs.get("class", "") + " " + attrs.get("id", "")).lower()
        if "author" in cls or "byline" in cls:
            self.author_signal = True
        if attrs.get("rel") == "author":
            self.author_signal = True
        if "comment-form" in cls or "respond" in cls:
            self.comment_markers += 1
        if "related" in cls:
            self.related_markers += 1
        if "updated" in cls or "modified" in cls:
            self.updated_signal = True
        if any(k in cls for k in POPUP_KEYWORDS):
            self.popup_markers += 1

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.skip_depth = max(0, self.skip_depth - 1)
            if self.in_ld_json and tag == "script":
                self.in_ld_json = False
                joined = " ".join(self.ld_buffer)
                for match in re.findall(r'"@type"\s*:\s*"([^"]+)"', joined):
                    self.ld_types.append(match)
        if tag in ("article", "main"):
            self.content_depth = max(0, self.content_depth - 1)
        if tag == "title":
            self.in_title = False
            self.title_done = True
        if tag == "h1":
            self.in_h1 = False
            self.h1_texts.append(" ".join(self.h1_parts).strip())

    def handle_data(self, data):
        if self.in_title:
            self.title_parts.append(data.strip())
        if self.in_h1:
            self.h1_parts.append(data.strip())
        if self.in_ld_json:
            self.ld_buffer.append(data)
        if self.skip_depth == 0:
            self.text_parts.append(data)
            if self.content_depth > 0:
                self.article_parts.append(data)


