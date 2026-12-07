#!/usr/bin/env python3
"""Lint a social media post draft (Bangla or English) against one platform's limits and habits.

Checks: caption length limit, hook length before the "see more" cut, hashtag count, links
that are not clickable (Instagram captions), unresolved placeholders, ALL CAPS shouting,
engagement-bait phrases that platforms demote, and a missing call to action.

Exit codes: 0 = clean (below --fail-on), 1 = findings at or above --fail-on, 2 = error.
"""

from __future__ import annotations

import argparse
import json
import re
import sys

# Limits change; verify against references/platform-specs.md and the platform's help pages.
PLATFORMS = {
    "instagram": {"limit": 2200, "hook": 125, "max_tags": 30, "ideal_tags": 5, "links_clickable": False},
    "facebook": {"limit": 63206, "hook": 125, "max_tags": None, "ideal_tags": 3, "links_clickable": True},
    "linkedin": {"limit": 3000, "hook": 210, "max_tags": None, "ideal_tags": 5, "links_clickable": True},
    "tiktok": {"limit": 4000, "hook": 100, "max_tags": None, "ideal_tags": 5, "links_clickable": False},
}
SEVERITY = {"low": 1, "medium": 2, "high": 3}

HASHTAG_RE = re.compile(r"(?<![\w#])#([\wঀ-৿]+)")
URL_RE = re.compile(r"https?://\S+|\bwww\.\S+", re.I)
PLACEHOLDER_RE = re.compile(
    r"\{\{?\s*[\w .-]+\s*\}?\}|\[(?:link|name|url|brand|product|price|date|insert[^\]]*)\]"
    r"|\bTODO\b|\bTBD\b|\bXXX\b|<[A-Za-z ]+>",
    re.I,
)
CAPS_RE = re.compile(r"\b[A-Z]{4,}\b")
CAPS_OK = {
    "HTTP",
    "HTTPS",
    "NASA",
    "SAAS",
    "UNESCO",
    "UNICEF",
    "BRAC",
    "DESCO",
    "WASA",
    "BTRC",
    "FAQS",
    "ASAP",
    "HTML",
    "JSON",
    "AWS",
}

BAIT = [
    (r"\bcomment\s+[\"']?(yes|no|amen|done|\d+|[A-Z]{2,})\b[\"']?", 'comment-bait ("comment YES")'),
    (r"\btag\s+(a|\d+|two|three|five|your)\s+(friends?|people|someone)", 'tag-bait ("tag 3 friends")'),
    (r"\b(share|like)\s+(this\s+)?if\s+you", 'share/like-bait ("share if you agree")'),
    (r"\b(react|vote)\s+with\b|\blike\s+for\s+\w+\s*,?\s*(love|share|comment)\s+for\b", "vote-by-reacting bait"),
    (r"\btype\s+[\"']?(amen|yes)\b", "type-amen bait"),
    (r"(\d+|তিন|পাঁচ)\s*জন\s*(বন্ধু|বন্ধুকে)\s*ট্যাগ", "tag-bait (Bangla)"),
    (r"কমেন্টে?\s*(হ্যাঁ|yes|লিখুন\s*['\"]?হ্যাঁ)", "comment-bait (Bangla)"),
    (r"শেয়ার\s*(করুন|করো)\s*যদি", "share-bait (Bangla)"),
]
CTA = re.compile(
    r"\b(link in bio|comment|save|share|follow|visit|sign ?up|register|book|order|shop|buy|dm|message|inbox|"
    r"download|learn more|read more|read the|try|call|join|subscribe|watch|apply|contact|whatsapp)\b|"
    r"অর্ডার|ইনবক্স|মেসেজ|কল করুন|ভিজিট|সেভ|ফলো|লিংক|লিঙ্ক|যোগাযোগ|বুক করুন|জানুন|কমেন্ট|শেয়ার|রেজিস্টার|কিনুন|দেখুন",
    re.I,
)


def first_line(text: str) -> str:
    for line in text.strip().splitlines():
        if line.strip():
            return line.strip()
    return ""


def lint(text: str, platform: str) -> dict:
    spec = PLATFORMS[platform]
    findings: list[dict] = []

    def add(sev, check, msg, fix):
        findings.append({"severity": sev, "check": check, "message": msg, "fix": fix})

    body = text.strip()
    n = len(body)
    tags = HASHTAG_RE.findall(body)
    urls = URL_RE.findall(body)
    bangla = len(re.findall(r"[ঀ-৿]", body))
    latin = len(re.findall(r"[A-Za-z]", body))

    if not body:
        add("high", "empty", "the draft is empty", "write the post")
        return {"platform": platform, "stats": {"chars": 0}, "findings": findings}
    if n > spec["limit"]:
        add(
            "high",
            "length",
            f"{n} characters; {platform} allows {spec['limit']}",
            f"cut {n - spec['limit']} characters",
        )
    hook = first_line(body)
    if len(hook) > spec["hook"]:
        add(
            "medium",
            "hook",
            f"first line is {len(hook)} characters; around {spec['hook']} show before 'see more'",
            "put the hook in a short first line and break the line after it",
        )
    if spec["max_tags"] and len(tags) > spec["max_tags"]:
        add("high", "hashtags", f"{len(tags)} hashtags; {platform} allows {spec['max_tags']}", "keep the best 3-5")
    elif len(tags) > spec["ideal_tags"]:
        add(
            "low",
            "hashtags",
            f"{len(tags)} hashtags; {spec['ideal_tags']} or fewer relevant tags usually work better on {platform}",
            "keep the most specific ones",
        )
    dupes = sorted({t.lower() for t in tags if [x.lower() for x in tags].count(t.lower()) > 1})
    if dupes:
        add("low", "hashtags", "duplicate hashtags: " + ", ".join("#" + d for d in dupes), "remove duplicates")
    if urls and not spec["links_clickable"]:
        add(
            "medium",
            "link",
            f"links in {platform} captions are not clickable: {urls[0]}",
            "say 'link in bio' or use a link sticker, and keep the URL out of the caption",
        )
    for m in PLACEHOLDER_RE.finditer(body):
        add("high", "placeholder", f"unresolved placeholder '{m.group(0)}'", "fill it in or remove it")
    caps = [w for w in CAPS_RE.findall(body) if w not in CAPS_OK]
    if len(caps) >= 3:
        add("low", "caps", "ALL CAPS words read as shouting: " + ", ".join(caps[:5]), "use sentence case")
    for pattern, label in BAIT:
        if re.search(pattern, body, re.I):
            add(
                "medium", "engagement-bait", f"{label}; platforms demote engagement bait", "ask a real question instead"
            )
    if not CTA.search(body):
        add("low", "cta", "no call to action found", "end with one clear next step (save, comment, visit, order)")
    if body.count("!") > 3:
        add("low", "tone", f"{body.count('!')} exclamation marks", "keep one at most")

    stats = {
        "chars": n,
        "words": len(body.split()),
        "hashtags": len(tags),
        "links": len(urls),
        "hook_chars": len(hook),
        "script": "bangla" if bangla > latin else ("english" if latin else "other"),
    }
    return {"platform": platform, "stats": stats, "findings": findings}


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("path", help="draft text file, or - for stdin")
    p.add_argument("--platform", required=True, choices=sorted(PLATFORMS))
    p.add_argument("--fail-on", choices=["low", "medium", "high"], default="medium", help="exit 1 at this severity")
    p.add_argument("--json", action="store_true", help="print JSON")
    args = p.parse_args(argv)
    try:
        if args.path == "-":
            text = sys.stdin.read()
        else:
            with open(args.path, encoding="utf-8") as fh:
                text = fh.read()
    except OSError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    result = lint(text, args.platform)
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        s = result["stats"]
        print(
            f"{args.platform}: {s.get('chars', 0)} chars, {s.get('hashtags', 0)} hashtags, "
            f"hook {s.get('hook_chars', 0)} chars, {s.get('script', '-')}"
        )
        for f in result["findings"]:
            print(f"[{f['severity'].upper()}] {f['check']}: {f['message']}  fix: {f['fix']}")
        if not result["findings"]:
            print("no findings")
    worst = max((SEVERITY[f["severity"]] for f in result["findings"]), default=0)
    return 1 if worst >= SEVERITY[args.fail_on] else 0


if __name__ == "__main__":
    sys.exit(main())
