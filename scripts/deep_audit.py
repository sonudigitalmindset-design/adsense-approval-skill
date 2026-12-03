#!/usr/bin/env python3
"""Deep approval-clone audit: crawl a site and check every
small, machine-checkable point a reviewer would notice.

Read-only, Python standard library only. The work lives in
the deepaudit package beside this file: site_checks,
page_checks, cross_checks, and verify phases over a shared
context. This script is the command-line entry point.

Usage:
    python3 scripts/deep_audit.py https://example.com
    python3 scripts/deep_audit.py https://example.com --max-pages 100 --output report.md --json report.json
"""

import sys

from deepaudit.main import main

if __name__ == "__main__":
    sys.exit(main())
