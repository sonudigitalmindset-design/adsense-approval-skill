"""Shared run state and report output for the deep audit.

report() records a check outcome; info() prints a fact
without judging it. LINES captures every emitted line so
--output can write the same report to a file.
"""

import sys


SITEMAP_LASTMODS = []
SITEMAP_ERRORS = []

RESULTS = {"fail": 0, "warn": 0, "ok": 0}
CHECKS = []

LINES = []
_REAL_PRINT = print


def emit(text=""):
    LINES.append(str(text))
    _REAL_PRINT(text)


def report(level, message):
    RESULTS[level] += 1
    CHECKS.append({"level": level, "message": message})
    label = {"ok": "[OK]  ", "warn": "[WARN]", "fail": "[FAIL]"}[level]
    emit(f"{label} {message}")


def info(message):
    emit(f"      {message}")


def _progress(done, total, label):
    """One progress line on stderr, so the run never looks stuck.

    Stderr stays out of the --output report file, which keeps
    only the findings. Progress goes to the terminal only.
    """
    _REAL_PRINT(f"  ... {done}/{total} {label}", file=sys.stderr)

