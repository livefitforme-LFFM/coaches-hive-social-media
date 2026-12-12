#!/usr/bin/env python3
"""Check that a remixed script does not copy the source video's words.

The 5% rule in this profile keeps an outlier's hook mechanism and rough body
structure and rewrites every word. This check enforces the "rewrites every
word" half. It compares the remix with the source transcript or caption and
fails when they share a long run of words or too many five-word phrases.

    originality_check.py --source source.txt --remix remix.txt \\
        [--max-run 7] [--max-5gram-share 0.10] [--own-content]

`--own-content` is for remixing the owner's own outlier: the owner may reuse
their own words, so the check reports overlap without failing.

Standard library only. Reads two files, makes no network call.
Exit 0 pass, 5 fail, 2 bad input.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

# Runs made only of these words are ordinary English, not copying.
COMMON = set("""a an and are as at be but by can do does for from have here how i if in into is it its
just like me my no not of on or our so that the their them then there these they this to up us was we
what when which who why will with you your yours i'm it's don't you're that's here's""".split())


def words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9']+", text.lower())


def longest_shared_run(a: list[str], b: list[str]) -> tuple[int, str]:
    """Longest common contiguous word run (dynamic programming, O(len a * len b))."""
    best, end = 0, 0
    prev = [0] * (len(b) + 1)
    for i in range(1, len(a) + 1):
        cur = [0] * (len(b) + 1)
        ai = a[i - 1]
        for j in range(1, len(b) + 1):
            if ai == b[j - 1]:
                cur[j] = prev[j - 1] + 1
                if cur[j] > best:
                    run = a[i - cur[j]:i]
                    if not all(w in COMMON for w in run):
                        best, end = cur[j], i
        prev = cur
    return best, " ".join(a[end - best:end]) if best else ""


def ngrams(ws: list[str], n: int) -> set[tuple[str, ...]]:
    return {tuple(ws[i:i + n]) for i in range(len(ws) - n + 1) if not all(w in COMMON for w in ws[i:i + n])}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--source", required=True, help="source transcript or caption, plain text")
    ap.add_argument("--remix", required=True, help="the remixed script, plain text")
    ap.add_argument("--max-run", type=int, default=7, help="longest shared run of words allowed")
    ap.add_argument("--max-5gram-share", type=float, default=0.10, help="share of remix 5-grams allowed in the source")
    ap.add_argument("--own-content", action="store_true", help="the source is the owner's own video")
    a = ap.parse_args(argv)
    try:
        src, rmx = (Path(p).read_text(encoding="utf-8") for p in (a.source, a.remix))
    except OSError as exc:
        print(json.dumps({"status": "bad input", "error": str(exc)}))
        return 2
    sw, rw = words(src), words(rmx)
    if len(rw) < 10:
        print(json.dumps({"status": "bad input", "error": "remix has fewer than 10 words"}))
        return 2
    run, phrase = longest_shared_run(rw, sw)
    r5, s5 = ngrams(rw, 5), ngrams(sw, 5)
    share = round(len(r5 & s5) / len(r5), 3) if r5 else 0.0
    shared = sorted(" ".join(g) for g in (r5 & s5))[:10]
    too_close = run > a.max_run or share > a.max_5gram_share
    result = {
        "check": "originality",
        "result": "pass" if (not too_close or a.own_content) else "fail",
        "own_content": a.own_content,
        "longest_shared_run_words": run,
        "longest_shared_run": phrase,
        "shared_5gram_share": share,
        "shared_5grams_sample": shared,
        "limits": {"max_run": a.max_run, "max_5gram_share": a.max_5gram_share},
        "note": ("Structure may match the source. Words may not. Rewrite the flagged phrases in the owner's voice."
                 if too_close and not a.own_content else
                 "Owner's own content: overlap reported, not blocked." if a.own_content else
                 "No copied phrasing found above the limits."),
    }
    print(json.dumps(result, indent=2))
    return 0 if result["result"] == "pass" else 5


if __name__ == "__main__":
    sys.exit(main())
