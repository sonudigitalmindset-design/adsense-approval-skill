"""Keyword lists, markers, and thresholds for the deep audit.

Every list here is a heuristic tripwire for human attention,
never a Google rule. Keep the lists short and obvious.
"""

import re


USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0 Safari/537.36 "
    "AdSenseDeepAudit/2.0"
)

TRUST_SLUGS = {
    "about": ["/about/", "/about-us/", "/about", "/about-us"],
    "contact": ["/contact/", "/contact-us/", "/contact", "/contact-us"],
    "privacy": ["/privacy-policy/", "/privacy/", "/privacy-policy", "/privacy"],
    "terms": [
        "/terms-and-conditions/",
        "/terms/",
        "/terms-of-service/",
        "/terms-and-conditions",
        "/terms-of-service",
    ],
    "disclaimer": ["/disclaimer/", "/disclaimer"],
}

SITEMAP_CANDIDATES = [
    "/sitemaps.xml",
    "/sitemap.xml",
    "/sitemap_index.xml",
    "/wp-sitemap.xml",
]

PLACEHOLDER_STRINGS = [
    "lorem ipsum",
    "hello world",
    "sample page",
    "just another wordpress",
    "under construction",
    "coming soon",
    "default post",
]

# Heuristic only. A match means a human must read the page, never an
# automatic verdict. Keep this list short and obvious. Matching uses
# word boundaries so "specialist" never trips the "cialis" entry.
REVIEW_PHRASES = [
    "viagra",
    "cialis",
    "online casino",
    "earn money by clicking",
    "click to earn",
    "make money fast",
    "free download crack",
    "buy followers",
    "buy traffic",
    "paid to click",
]

REVIEW_PATTERNS = [
    (phrase, re.compile(r"\b" + re.escape(phrase) + r"\b"))
    for phrase in REVIEW_PHRASES
]

# Copyright-risk signals. A match is a read-the-page flag only.
# Legitimate discussion of these topics is not a violation.
COPYRIGHT_SIGNALS = [
    "watch online free",
    "free movie download",
    "download full movie",
    "cracked apk",
    "free pdf download",
]

COPYRIGHT_PATTERNS = [
    (phrase, re.compile(r"\b" + re.escape(phrase) + r"\b"))
    for phrase in COPYRIGHT_SIGNALS
]

SKIP_LINK_SUFFIXES = (
    ".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".ico",
    ".css", ".js", ".pdf", ".zip", ".mp3", ".mp4", ".xml",
)

CMP_MARKERS = {
    "Complianz": ["complianz", "cmplz-"],
    "Cookiebot": ["cookiebot"],
    "OneTrust": ["onetrust", "optanon"],
    "TrustArc": ["trustarc"],
    "Funding Choices": ["fundingchoices", "funding-choices"],
    "CookieAdmin": ["cookieadmin"],
    "CookieYes": ["cookieyes", "cky-"],
    "Iubenda": ["iubenda"],
    "Termly": ["termly"],
    "Osano": ["osano"],
}

AD_NETWORK_MARKERS = {
    "AdSense": ["adsbygoogle", "ca-pub-", "pagead2.googlesyndication.com"],
    "Google Ad Manager": ["doubleclick.net", "googletagservices.com"],
    "Amazon": ["amazon-adsystem.com"],
    "Media.net": ["media.net"],
    "Ezoic": ["ezoic"],
    "Mediavine": ["mediavine"],
    "AdThrive": ["adthrive"],
    "Monumetric": ["monumetric"],
    "Taboola": ["taboola"],
    "Outbrain": ["outbrain"],
    "PropellerAds": ["propellerads"],
}

POPUP_KEYWORDS = (
    "popup", "modal", "interstitial", "exit-intent", "exitintent",
    "newsletter-popup", "leadbox", "optin-modal",
)

# Domain markers for affiliate networks and large affiliate programs.
# A match means the page links out through an affiliate channel, not
# that the link is paid. The disclosure check below is a practice
# heuristic, never a Google rule. Editorial links to ordinary shops
# are deliberately not in this list.
AFFILIATE_DOMAINS = (
    "amazon.", "amzn.to", "flipkart.",
    "impact.com", "shareasale", "cj.com", "awin.com",
    "clickbank", "digistore24", "jvzoo", "skimlinks",
    "partnerize", "tradedoubler",
)

# Wording that tells a reader the page may earn from its links.
# Any one phrase counts as a disclosure signal. A human must still
# judge whether the disclosure is visible, not buried.
DISCLOSURE_PHRASES = (
    "affiliate", "commission", "we may earn", "paid link",
    "sponsored link", "amazon associate", "affiliate disclosure",
    "earn a commission", "at no extra cost",
)
