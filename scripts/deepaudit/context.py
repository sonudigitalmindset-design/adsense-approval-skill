"""The audit context: values shared between audit phases."""


class AuditContext:
    """Mutable state passed from phase to phase.

    Site checks fill the homepage, robots, and trust fields;
    page checks fill the crawl records; cross checks and
    verification read them and add their own results.
    """

    def __init__(self):
        self.args = None
        self.base = ""
        self.parsed_base = None
        self.netloc = ""
        self.blocked = False
        self.home_body = ""
        self.home_headers = {}
        self.robots_status = None
        self.robots_body = ""
        self.sitemap_urls = []
        self.sitemap_used = None
        self.trust_found = {}
        self.trust_paths = set()
        self.pages = []
        self.page_records = []
        self.ok_pages = []
        self.internal_links = set()
        self.external_links = set()
        self.image_urls = set()
        self.outlink_map = {}
        self.links_to_check = []
        self.broken = []
        self.ext_to_check = []
        self.ext_broken = []
        self.ext_unverified = []
        self.imgs_to_check = []
        self.broken_imgs = []
        self.unverified_imgs = []
        self.big_imgs = []
        self.redirected = []
        self.robots_blocked = []
        self.noindex_sitemap = []
        self.canon_targets = []
        self.canon_broken = []
        self.canon_unverified = []
        self.missing_og_title = []
        self.missing_og_desc = []
        self.missing_twitter = []
        self.header_presence = {}
        self.dup_pairs = []
