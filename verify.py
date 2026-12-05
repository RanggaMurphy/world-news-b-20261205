#!/usr/bin/env python3
"""Independent checker for the 5 December 2026 entry.

Re-reads sources.json and the built files and verifies the edition's
own rules without importing render.py: story and tier counts, region
totals, certainty labels, pin coverage, market tickers, the owner
file, and the entry image itself. Exits non-zero on any failure.
"""

import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FAILURES = []


def check(cond, msg):
    """Record a failure unless the condition holds."""
    if not cond:
        FAILURES.append(msg)
    return cond


def main():
    """Run every check and report the result."""
    with open(os.path.join(HERE, "sources.json"), encoding="utf-8") as fh:
        data = json.load(fh)
    stories = data["stories"]

    check(len(stories) == 37, "story count is %d, expected 37"
          % len(stories))
    tiers = {"feature": 0, "grid": 0, "brief": 0}
    for s in stories:
        tiers[s["tier"]] = tiers.get(s["tier"], 0) + 1
    check(tiers == {"feature": 3, "grid": 10, "brief": 24},
          "tier split is %s" % tiers)
    check([s["number"] for s in stories] == list(range(1, 38)),
          "story numbers are not 1-37 in order")

    counts = {}
    for s in stories:
        counts[s["region"]] = counts.get(s["region"], 0) + 1
    for r in data["regions"]:
        check(counts.get(r["name"], 0) == r["count"],
              "region %s: counted %d, listed %d"
              % (r["name"], counts.get(r["name"], 0), r["count"]))
    check(len(data["regions"]) == 7, "region count is %d, expected 7"
          % len(data["regions"]))

    for s in stories:
        check(s["certainty"] in ("CONFIRMED", "OFFICIAL", "REPORTED",
                                  "CLAIM"),
              "story %d has bad certainty label %r"
              % (s["number"], s["certainty"]))
        check(len(s["facts"]) >= 1, "story %d has no facts" % s["number"])
        check(len(s["urls"]) >= 1, "story %d has no source URL"
              % s["number"])
        check(s["headline"] and len(s["headline"]) <= 70,
              "story %d headline too long" % s["number"])
    pins = [s for s in stories if s.get("pin")]
    check(len(pins) == 13, "pin count is %d, expected 13" % len(pins))
    for s in pins:
        check(-180 <= s["pin"]["lon"] <= 180, "story %d bad longitude"
              % s["number"])
        check(-90 <= s["pin"]["lat"] <= 90, "story %d bad latitude"
              % s["number"])
        check(s["tier"] in ("feature", "grid"),
              "story %d has a pin but is a brief" % s["number"])

    check(len(data["markets"]["tickers"]) == 8, "ticker count is %d"
          % len(data["markets"]["tickers"]))
    for t in data["markets"]["tickers"]:
        check(t["date_label"] in ("4 Dec", "~01:00 UTC 5 Dec"),
              "ticker %s has bad date label %r"
              % (t["name"], t["date_label"]))
    check(len(data["numbers"]) == 6, "numbers strip has %d items"
          % len(data["numbers"]))
    check(len(data["timeline"]) == 6, "timeline has %d stamps"
          % len(data["timeline"]))
    check(len(data["date_check"]["excluded"]) == 2,
          "date check names %d exclusions"
          % len(data["date_check"]["excluded"]))

    owner_path = os.path.join(HERE, ".makefun", "owner.json")
    check(os.path.isfile(owner_path), ".makefun/owner.json is missing")
    if os.path.isfile(owner_path):
        with open(owner_path, encoding="utf-8") as fh:
            owner = json.load(fh)
        check(owner.get("wallet") ==
              "ASk3KK8zuSouwb5xZrDvjLeNbZbFpE1tKAmYhZGbxPmx",
              "owner wallet mismatch")

    entry = os.path.join(HERE, "entry.png")
    check(os.path.isfile(entry), "entry.png is missing")
    if os.path.isfile(entry):
        from PIL import Image
        img = Image.open(entry)
        check(img.size == (1024, 1024), "entry.png is %s" % (img.size,))

    if FAILURES:
        print("verify: %d failure(s)" % len(FAILURES))
        for msg in FAILURES:
            print(" - " + msg)
        return 1
    print("verify: all checks passed (37 stories, 7 regions, 13 pins)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
