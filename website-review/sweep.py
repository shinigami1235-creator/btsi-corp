# -*- coding: utf-8 -*-
"""Run audit.js across many pages and many widths, and report what repeats.

    python sweep.py https://example.com / /about/ /contact/

A fault that only exists between two breakpoints is the normal kind, so this
walks ten widths rather than the two everybody checks. One colour pair usually
explains dozens of failing elements, so failures are grouped by cause.

Needs Playwright:  pip install playwright  &&  playwright install chromium
"""
import collections
import json
import os
import re
import sys

WIDTHS = [360, 390, 414, 560, 768, 860, 1080, 1200, 1440, 1920]

# How long to let the page settle before measuring. Raise it if a measurement
# disagrees with what a screenshot of the same page shows.
SETTLE_MS = 1000

NETWORK_NOISE = re.compile(
    r"ERR_TUNNEL_CONNECTION_FAILED|ERR_NAME_NOT_RESOLVED|ERR_INTERNET_DISCONNECTED"
    r"|ERR_CONNECTION_|net::ERR_BLOCKED|Failed to load resource", re.I)

# Text over a photograph has no computed background colour worth measuring, so
# name those containers here and judge them by eye instead.
SKIP_SELECTORS = []

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    base = sys.argv[1].rstrip("/")
    paths = sys.argv[2:] or ["/"]

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("Playwright is not installed. Run:\n"
              "  pip install playwright\n"
              "  playwright install chromium")
        return 1

    with open(os.path.join(HERE, "audit.js"), encoding="utf-8") as f:
        audit_src = f.read()

    pairs = collections.defaultdict(list)
    targets = collections.defaultdict(list)
    overflow, errors = [], []
    headings = []
    max_sizes = max_spacing = 0
    checked = 0

    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for path in paths:
            for width in WIDTHS:
                page = browser.new_page(viewport={"width": width, "height": 900})
                found = []
                page.on("pageerror", lambda e: found.append(str(e)))
                # A resource that cannot be reached from wherever this runs is
                # a fact about the network, not about the page. Only script
                # errors are worth reporting.
                page.on("console", lambda m: found.append(m.text)
                        if m.type == "error" and not NETWORK_NOISE.search(m.text) else None)
                page.goto(base + path, wait_until="domcontentloaded")
                # Long enough for scroll reveals and counters to finish. Taken
                # too early, a measurement catches an element mid-animation: at
                # 200ms a 101px row on that site reported as 22px, and at 700ms
                # one row still did.
                page.wait_for_timeout(SETTLE_MS)
                page.evaluate(audit_src)
                r = page.evaluate("auditPage(%s)" % json.dumps({"skip": SKIP_SELECTORS}))
                checked += 1

                for p in r["contrastPairs"]:
                    pairs[(p["colour"], p["background"])].append((path, width, p["worst"], p["count"], p["example"]))
                for t in r["smallTargets"]:
                    targets[t["text"]].append((t["width"], t["height"]))
                if r["horizontalOverflow"] > 0:
                    overflow.append((path, width, r["horizontalOverflow"]))
                if r["headings"] != 1:
                    headings.append((path, width, r["headings"]))
                if found:
                    errors.append((path, width, found[0][:110]))
                max_sizes = max(max_sizes, r["distinctTextSizes"])
                max_spacing = max(max_spacing, r["distinctSpacing"])
                page.close()
        browser.close()

    print("%d page and width combinations checked\n" % checked)

    print("CONTRAST, %d failing colour pair(s)" % len(pairs))
    for (colour, bg), hits in sorted(pairs.items(), key=lambda kv: -sum(h[3] for h in kv[1])):
        print("   %s on %s" % (colour, bg))
        print("      worst %.2f, %d element(s), first seen on %s at %dpx, e.g. %r"
              % (min(h[2] for h in hits), sum(h[3] for h in hits),
                 hits[0][0], hits[0][1], hits[0][4]))
    if not pairs:
        print("   none")

    print("\nTARGETS under 24px: %d" % len(targets))
    for text, sizes in list(targets.items())[:12]:
        w, h = sizes[0]
        print("   %-40s %dx%d" % (text, w, h))

    print("\nHORIZONTAL OVERFLOW: %d" % len(overflow))
    for path, width, px in overflow[:12]:
        print("   %-30s %4dpx wide, overflows by %dpx" % (path, width, px))

    print("\nPAGES WITHOUT EXACTLY ONE h1: %d" % len(headings))
    for path, width, n in headings[:8]:
        print("   %-30s %4dpx has %d" % (path, width, n))

    print("\nCONSOLE ERRORS: %d" % len(errors))
    for path, width, msg in errors[:8]:
        print("   %-30s %4dpx  %s" % (path, width, msg))

    print("\nSCALE")
    print("   most distinct text sizes on a page: %d" % max_sizes)
    print("   most distinct spacing values on a page: %d" % max_spacing)
    print("   About nine sizes is a scale someone chose from. Twenty and up")
    print("   means new ones were being invented. Spacing is the same")
    print("   argument, with the caveat in README.md: snapping all of it")
    print("   moves layout that has already been approved.")

    return 1 if (pairs or overflow or errors or headings) else 0


if __name__ == "__main__":
    sys.exit(main())
