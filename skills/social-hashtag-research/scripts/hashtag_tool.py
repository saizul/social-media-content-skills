#!/usr/bin/env python3
"""Normalise, dedupe, tier and size a hashtag list for one platform.

Input: a text or CSV file with one hashtag per line, optionally followed by the post count
you saw in the app (``#dhakafood,850000``). Bangla hashtags are supported. Tags are tiered
broad (1M+ posts), mid (100k-1M), niche (under 100k) or unknown, and a recommended set is
picked with branded tags first, then niche, mid and broad, sized for the platform.

Exit codes: 0 = ok, 1 = invalid or duplicate tags found, 2 = error.
"""

from __future__ import annotations

import argparse
import json
import re
import sys

PLATFORM_SET_SIZE = {"instagram": 5, "tiktok": 4, "linkedin": 3, "facebook": 2, "youtube": 3}
VALID_RE = re.compile(r"^[A-Za-z0-9_ঀ-৿]+$")
BN_DIGITS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")


def parse_count(raw: str) -> int | None:
    raw = raw.strip().lower().translate(BN_DIGITS).replace(",", "").replace(" ", "")
    if not raw:
        return None
    mult = 1
    if raw.endswith("k"):
        mult, raw = 1_000, raw[:-1]
    elif raw.endswith("m"):
        mult, raw = 1_000_000, raw[:-1]
    elif raw.endswith("b"):
        mult, raw = 1_000_000_000, raw[:-1]
    try:
        return int(float(raw) * mult)
    except ValueError:
        return None


def tier(count: int | None) -> str:
    if count is None:
        return "unknown"
    if count >= 1_000_000:
        return "broad"
    if count >= 100_000:
        return "mid"
    return "niche"


def normalise(raw: str) -> str:
    tag = raw.strip().lstrip("#").strip()
    tag = re.sub(r"\s+", "", tag)
    return tag


def analyse(lines: list[str], branded: list[str], platform: str) -> dict:
    branded_keys = {normalise(b).lower() for b in branded if b.strip()}
    seen: dict[str, dict] = {}
    duplicates, invalid = [], []
    for line in lines:
        if not line.strip() or line.strip().lower().startswith(("tag,", "hashtag,")):
            continue
        parts = line.split(",", 1) if "," in line else [line]
        for piece in [parts[0]] if len(parts) > 1 else line.split():
            tag = normalise(piece)
            if not tag:
                continue
            count = parse_count(parts[1]) if len(parts) > 1 else None
            if not VALID_RE.match(tag) or tag.isdigit() or len(tag) > 40:
                invalid.append(piece.strip())
                continue
            key = tag.lower()
            if key in seen:
                duplicates.append("#" + tag)
                continue
            seen[key] = {
                "tag": "#" + tag,
                "posts": count,
                "tier": "branded" if key in branded_keys else tier(count),
                "bangla": bool(re.search(r"[ঀ-৿]", tag)),
            }
    for b in branded_keys - set(seen):
        seen[b] = {"tag": "#" + b, "posts": None, "tier": "branded", "bangla": bool(re.search(r"[ঀ-৿]", b))}
    tags = list(seen.values())
    size = PLATFORM_SET_SIZE[platform]
    order = {"branded": 0, "niche": 1, "mid": 2, "unknown": 3, "broad": 4}
    ranked = sorted(tags, key=lambda t: (order[t["tier"]], t["posts"] if t["posts"] is not None else 0))
    picked: list[dict] = []
    # Guarantee a mix: at most one branded tag and at most one broad tag in the set.
    for t in ranked:
        if len(picked) >= size:
            break
        if t["tier"] in ("branded", "broad") and any(p["tier"] == t["tier"] for p in picked):
            continue
        picked.append(t)
    for t in ranked:  # fill if the mix rule left room
        if len(picked) >= size:
            break
        if t not in picked:
            picked.append(t)
    counts: dict[str, int] = {}
    for t in tags:
        counts[t["tier"]] = counts.get(t["tier"], 0) + 1
    return {
        "platform": platform,
        "set_size": size,
        "recommended": [t["tag"] for t in picked],
        "tags": tags,
        "tier_counts": counts,
        "duplicates": duplicates,
        "invalid": invalid,
    }


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("path", help="file with one hashtag per line (optionally 'tag,post_count'), or - for stdin")
    p.add_argument("--platform", choices=sorted(PLATFORM_SET_SIZE), default="instagram")
    p.add_argument("--branded", default="", help="comma-separated branded hashtags to always consider")
    p.add_argument("--json", action="store_true", help="print JSON")
    args = p.parse_args(argv)
    try:
        if args.path == "-":
            text = sys.stdin.read()
        else:
            with open(args.path, encoding="utf-8-sig") as fh:
                text = fh.read()
    except OSError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    result = analyse(text.splitlines(), args.branded.split(","), args.platform)
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(f"{args.platform}: recommended set ({result['set_size']}): " + " ".join(result["recommended"]))
        print("tiers: " + ", ".join(f"{k} {v}" for k, v in sorted(result["tier_counts"].items())))
        for t in result["tags"]:
            posts = f"{t['posts']:,}" if t["posts"] is not None else "?"
            print(f"  {t['tag']:<30} {t['tier']:<8} {posts}")
        if result["duplicates"]:
            print("duplicates: " + ", ".join(result["duplicates"]))
        if result["invalid"]:
            print("invalid (punctuation, digits only or too long): " + ", ".join(result["invalid"]))
    return 1 if result["duplicates"] or result["invalid"] else 0


if __name__ == "__main__":
    sys.exit(main())
