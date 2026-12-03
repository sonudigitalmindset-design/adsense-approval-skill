"""Text similarity helpers for near-duplicate detection."""

import hashlib
import re


def shingle_set(text, size=8, cap=400):
    words = re.findall(r"[a-z0-9]+", text.lower())
    if len(words) < size:
        return set()
    hashes = set()
    for i in range(len(words) - size + 1):
        chunk = " ".join(words[i:i + size])
        hashes.add(int(hashlib.md5(chunk.encode()).hexdigest()[:8], 16))
    if len(hashes) > cap:
        ordered = sorted(hashes)
        step = len(ordered) / cap
        hashes = {ordered[int(i * step)] for i in range(cap)}
    return hashes


def jaccard(left, right):
    if not left or not right:
        return 0.0
    return len(left & right) / len(left | right)


