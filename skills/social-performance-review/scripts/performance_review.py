#!/usr/bin/env python3
"""Review social media post performance from exported CSV files.

Reads Meta Business Suite (Facebook and Instagram), LinkedIn page and TikTok post exports,
or any CSV with similar headers, detects the columns, computes engagement and engagement
rate per post, ranks top and bottom posts, averages by post type, weekday and hour, and
prints data-based recommendations as Markdown or JSON.

Engagement = reactions/likes + comments + shares/reposts + saves. Engagement rate uses reach
when present, else impressions, else video views (the denominator is reported).

Exit codes: 0 = report built, 1 = no usable rows, 2 = error.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import io
import json
import re
import statistics
import sys
from pathlib import Path

COLUMNS = {
    "date": [
        "publish time",
        "published",
        "publish date",
        "date published",
        "post time",
        "created",
        "created date",
        "date",
        "time",
        "posted",
    ],
    "platform": ["platform", "network", "channel"],
    "type": ["post type", "content type", "media type", "type", "format"],
    "text": ["title", "post title", "update title", "caption", "message", "description", "post", "text", "video title"],
    "link": ["permalink", "post link", "link", "url", "post id", "id"],
    "reach": ["reach", "accounts reached", "unique impressions"],
    "impressions": ["impressions", "total impressions"],
    "views": ["video views", "views", "plays", "3-second video views"],
    "reactions": ["reactions", "likes", "total reactions", "reactions and likes"],
    "comments": ["comments", "total comments"],
    "shares": ["shares", "reposts", "total shares"],
    "saves": ["saves", "total saves"],
    "clicks": ["clicks", "link clicks", "total clicks"],
}
NUMERIC = ["reach", "impressions", "views", "reactions", "comments", "shares", "saves", "clicks"]
DATE_FORMATS = [
    "%Y-%m-%d %H:%M:%S",
    "%Y-%m-%d %H:%M",
    "%Y-%m-%dT%H:%M:%S",
    "%Y-%m-%dT%H:%M",
    "%Y-%m-%d",
    "%m/%d/%Y %H:%M",
    "%m/%d/%Y %I:%M %p",
    "%m/%d/%Y",
    "%b %d, %Y %I:%M %p",
    "%b %d, %Y %H:%M",
    "%b %d, %Y",
    "%d %b %Y",
]
WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def norm(h: str) -> str:
    return " ".join(re.sub(r"[^a-z0-9 -]", " ", h.lower()).split())


def map_columns(headers: list[str]) -> dict[str, str]:
    normed = {norm(h): h for h in headers}
    found: dict[str, str] = {}
    used: set[str] = set()
    for field, names in COLUMNS.items():
        for name in names:
            if name in normed and normed[name] not in used:
                found[field] = normed[name]
                used.add(normed[name])
                break
    return found


def parse_number(raw) -> float:
    if raw is None:
        return 0.0
    s = str(raw).strip().replace(",", "").replace("%", "")
    if s in ("", "-", "--", "n/a", "N/A"):
        return 0.0
    mult = 1
    if s[-1:].lower() == "k":
        mult, s = 1_000, s[:-1]
    elif s[-1:].lower() == "m":
        mult, s = 1_000_000, s[:-1]
    try:
        return float(s) * mult
    except ValueError:
        return 0.0


def parse_date(raw: str, dayfirst: bool = False) -> dt.datetime | None:
    s = " ".join(str(raw or "").replace("Z", "").split())
    if not s:
        return None
    s = re.sub(r"[+-]\d{2}:?\d{2}$", "", s).strip()
    formats = DATE_FORMATS
    if dayfirst:
        formats = [f.replace("%m/%d", "%d/%m") for f in DATE_FORMATS]
    for f in formats:
        try:
            return dt.datetime.strptime(s, f)
        except ValueError:
            continue
    return None


def read_posts(text: str, platform: str = "", dayfirst: bool = False) -> list[dict]:
    lines = text.splitlines()
    # Some exports start with a description row; find the first row that maps a metric column.
    start = 0
    for i, line in enumerate(lines[:10]):
        cols = map_columns(next(csv.reader([line])) if line.strip() else [])
        if any(k in cols for k in NUMERIC) and ("date" in cols or "text" in cols or "link" in cols):
            start = i
            break
    reader = csv.DictReader(io.StringIO("\n".join(lines[start:])))
    cols = map_columns(reader.fieldnames or [])
    if not any(k in cols for k in NUMERIC):
        raise ValueError("no metric columns found (reach, impressions, views, likes/reactions, comments, shares)")
    posts = []
    for row in reader:
        if not any((v or "").strip() for v in row.values() if isinstance(v, str)):
            continue
        p = {k: parse_number(row.get(cols[k])) if k in cols else 0.0 for k in NUMERIC}
        when = parse_date(row.get(cols["date"], ""), dayfirst) if "date" in cols else None
        p.update(
            {
                "date": when.isoformat(timespec="minutes") if when else "",
                "weekday": WEEKDAYS[when.weekday()] if when else "",
                "hour": when.hour if when and (when.hour or when.minute) else None,
                "platform": (row.get(cols["platform"]) if "platform" in cols else "") or platform or "unknown",
                "type": ((row.get(cols["type"]) if "type" in cols else "") or "unknown").strip().lower(),
                "text": " ".join(str(row.get(cols["text"], "") if "text" in cols else "").split())[:80],
                "link": (row.get(cols["link"]) if "link" in cols else "") or "",
            }
        )
        p["platform"] = p["platform"].strip().lower()
        p["engagement"] = p["reactions"] + p["comments"] + p["shares"] + p["saves"]
        for denom in ("reach", "impressions", "views"):
            if p[denom] > 0:
                p["denominator"] = denom
                p["engagement_rate"] = round(100 * p["engagement"] / p[denom], 2)
                break
        else:
            p["denominator"] = ""
            p["engagement_rate"] = None
        posts.append(p)
    return posts


def group_avg(posts: list[dict], key: str, order: list | None = None) -> list[dict]:
    groups: dict = {}
    for p in posts:
        k = p.get(key)
        if k in (None, "") or p["engagement_rate"] is None:
            continue
        groups.setdefault(k, []).append(p["engagement_rate"])
    rows = [{key: k, "posts": len(v), "avg_engagement_rate": round(statistics.mean(v), 2)} for k, v in groups.items()]
    if order:
        rows.sort(key=lambda r: order.index(r[key]) if r[key] in order else 99)
    else:
        rows.sort(key=lambda r: (-r["avg_engagement_rate"], str(r[key])))
    return rows


def review(posts: list[dict], top: int = 3, min_group: int = 2) -> dict:
    rated = [p for p in posts if p["engagement_rate"] is not None]
    ranked = sorted(rated, key=lambda p: -p["engagement_rate"])
    by_type = group_avg(rated, "type")
    by_weekday = group_avg(rated, "weekday", WEEKDAYS)
    by_hour = sorted(group_avg(rated, "hour"), key=lambda r: r["hour"])
    by_platform = group_avg(rated, "platform")
    totals = {k: int(sum(p[k] for p in posts)) for k in NUMERIC + ["engagement"]}
    median = round(statistics.median([p["engagement_rate"] for p in rated]), 2) if rated else None
    recs: list[str] = []
    solid_types = [r for r in by_type if r["posts"] >= min_group and r["type"] != "unknown"]
    if len(solid_types) >= 2 and solid_types[-1]["avg_engagement_rate"] > 0:
        best, worst = solid_types[0], solid_types[-1]
        ratio = best["avg_engagement_rate"] / worst["avg_engagement_rate"]
        if ratio >= 1.3:
            recs.append(
                f"{best['type']} posts average {best['avg_engagement_rate']}% vs {worst['type']} "
                f"{worst['avg_engagement_rate']}% ({ratio:.1f}x); shift some {worst['type']} slots to {best['type']}."
            )
    solid_days = sorted([r for r in by_weekday if r["posts"] >= min_group], key=lambda r: -r["avg_engagement_rate"])
    if len(solid_days) >= 2:
        recs.append(
            f"Best weekday so far: {solid_days[0]['weekday']} ({solid_days[0]['avg_engagement_rate']}%); "
            f"weakest: {solid_days[-1]['weekday']} ({solid_days[-1]['avg_engagement_rate']}%)."
        )
    solid_hours = sorted([r for r in by_hour if r["posts"] >= min_group], key=lambda r: -r["avg_engagement_rate"])
    if solid_hours:
        recs.append(
            f"Best posting hour so far: {solid_hours[0]['hour']:02d}:00 ({solid_hours[0]['avg_engagement_rate']}%)."
        )
    savers = [p for p in rated if p["saves"] + p["shares"] > 0 and p["engagement"] > 0]
    if savers:
        best_save = max(savers, key=lambda p: (p["saves"] + p["shares"]) / p["engagement"])
        if (best_save["saves"] + best_save["shares"]) / best_save["engagement"] >= 0.3:
            recs.append(
                f"'{best_save['text'] or best_save['link'] or best_save['date']}' earned a high share of saves/shares; "
                "make more posts like it (useful, reference-style content)."
            )
    if len(rated) < 10:
        recs.append(
            f"Only {len(rated)} posts with a reach/impressions figure; treat patterns as early signals, not proof."
        )
    if len(rated) < len(posts):
        recs.append(f"{len(posts) - len(rated)} post(s) had no reach, impressions or views and were not rated.")
    return {
        "posts": len(posts),
        "rated_posts": len(rated),
        "totals": totals,
        "median_engagement_rate": median,
        "top": ranked[:top],
        "bottom": list(reversed(ranked[-top:])) if len(ranked) > top else [],
        "by_platform": by_platform,
        "by_type": by_type,
        "by_weekday": by_weekday,
        "by_hour": by_hour,
        "recommendations": recs,
    }


def _post_line(p: dict) -> str:
    label = p["text"] or p["link"] or "(no title)"
    rate = f"{p['engagement_rate']}% ({p['denominator']})"
    return f"| {p['date'][:16]} | {p['platform']} | {p['type']} | {label} | {rate} | {int(p['engagement'])} |"


def to_markdown(r: dict) -> str:
    t = r["totals"]
    out = [
        "# Social media performance review",
        "",
        f"{r['posts']} posts ({r['rated_posts']} rated). Median engagement rate: {r['median_engagement_rate']}%.",
        f"Totals: reach {t['reach']:,}, impressions {t['impressions']:,}, views {t['views']:,}, "
        f"engagement {t['engagement']:,}, clicks {t['clicks']:,}.",
        "",
    ]
    for label, posts in (("Top posts", r["top"]), ("Bottom posts", r["bottom"])):
        if posts:
            out += [
                f"## {label}",
                "",
                "| Date | Platform | Type | Post | ER | Engagement |",
                "| --- | --- | --- | --- | --- | --- |",
            ]
            out += [_post_line(p) for p in posts] + [""]
    for label, key, rows in (
        ("By platform", "platform", r["by_platform"]),
        ("By post type", "type", r["by_type"]),
        ("By weekday", "weekday", r["by_weekday"]),
        ("By hour", "hour", r["by_hour"]),
    ):
        if rows:
            out += [f"## {label}", "", f"| {key} | posts | avg ER |", "| --- | --- | --- |"]
            out += [f"| {x[key]} | {x['posts']} | {x['avg_engagement_rate']}% |" for x in rows] + [""]
    out += ["## Recommendations", ""] + [
        f"- {x}" for x in r["recommendations"] or ["Not enough data for patterns yet."]
    ]
    return "\n".join(out) + "\n"


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("files", nargs="+", help="CSV exports; prefix with platform= to label one, e.g. instagram=ig.csv")
    p.add_argument("--platform", default="", help="platform label for files without a platform column or prefix")
    p.add_argument(
        "--dayfirst", action="store_true", help="read 03/11/2026 as 3 November (default month first, as Meta exports)"
    )
    p.add_argument("--top", type=int, default=3, help="how many top and bottom posts to show")
    p.add_argument("--json", action="store_true", help="print JSON")
    args = p.parse_args(argv)
    posts: list[dict] = []
    try:
        for spec in args.files:
            platform = args.platform
            path = spec
            if "=" in spec and not Path(spec).exists():
                platform, path = spec.split("=", 1)
            with open(path, encoding="utf-8-sig") as fh:
                posts += read_posts(fh.read(), platform, args.dayfirst)
    except (OSError, ValueError, csv.Error) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    r = review(posts, args.top)
    if args.json:
        print(json.dumps(r, indent=2, ensure_ascii=False))
    else:
        sys.stdout.write(to_markdown(r))
    return 0 if r["rated_posts"] else 1


if __name__ == "__main__":
    sys.exit(main())
