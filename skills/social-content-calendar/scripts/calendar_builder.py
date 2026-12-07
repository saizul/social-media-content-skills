#!/usr/bin/env python3
"""Build a balanced monthly social media content calendar (CSV, Markdown or JSON).

Spreads each platform's weekly post count over the month on preferred weekdays, rotates
content pillars evenly per platform, adds default posting times and pins event days
(Pohela Boishakh, Eid, Victory Day...) from an optional CSV of date,name rows.

Exit codes: 0 = calendar built, 2 = usage or input error.
"""

from __future__ import annotations

import argparse
import calendar
import csv
import datetime as dt
import io
import json
import sys

# Preferred weekdays (0 = Monday) in order of priority, and a default local posting time.
# Defaults are starting points for Bangladesh audiences; replace them with the account's own data.
PLATFORM_DEFAULTS = {
    "facebook": {"days": [4, 6, 1, 3, 5, 0, 2], "time": "20:00"},
    "instagram": {"days": [3, 5, 0, 2, 4, 6, 1], "time": "21:00"},
    "linkedin": {"days": [1, 2, 3, 0, 4, 6, 5], "time": "09:30"},
    "tiktok": {"days": [4, 5, 6, 2, 0, 3, 1], "time": "21:30"},
    "youtube": {"days": [5, 2, 6, 3, 0, 4, 1], "time": "19:00"},
}
FORMATS = {
    "facebook": ["image post", "short video", "link post", "carousel"],
    "instagram": ["carousel", "reel", "single image", "reel"],
    "linkedin": ["text post", "document carousel", "image post"],
    "tiktok": ["short video"],
    "youtube": ["short", "long video"],
}


def parse_platforms(spec: str) -> dict[str, int]:
    out: dict[str, int] = {}
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if ":" not in part:
            raise ValueError(f"platform '{part}' needs a posts-per-week count, e.g. {part}:3")
        name, count = part.split(":", 1)
        name = name.strip().lower()
        n = int(count)
        if not 0 < n <= 14:
            raise ValueError(f"{name}: posts per week must be 1-14")
        out[name] = n
    if not out:
        raise ValueError("no platforms given")
    return out


def parse_month(value: str) -> tuple[int, int]:
    try:
        d = dt.datetime.strptime(value, "%Y-%m")
    except ValueError as exc:
        raise ValueError(f"month must be YYYY-MM, got '{value}'") from exc
    return d.year, d.month


def read_events(text: str, year: int, month: int) -> list[dict]:
    events = []
    for row in csv.reader(io.StringIO(text)):
        if not row or not row[0].strip() or row[0].strip().lower() == "date":
            continue
        try:
            d = dt.date.fromisoformat(row[0].strip())
        except ValueError as exc:
            raise ValueError(f"event date must be YYYY-MM-DD, got '{row[0]}'") from exc
        if (d.year, d.month) == (year, month):
            events.append({"date": d.isoformat(), "name": (row[1] if len(row) > 1 else "event").strip()})
    return events


def pick_days(week_days: list[dt.date], count: int, preferred: list[int]) -> list[dt.date]:
    """Choose ``count`` dates from one (possibly partial) week, by weekday preference."""
    by_wd = {d.weekday(): d for d in week_days}
    chosen = [by_wd[wd] for wd in preferred if wd in by_wd][:count]
    return sorted(chosen)


def build(year: int, month: int, platforms: dict[str, int], pillars: list[str], events: list[dict]) -> list[dict]:
    if not pillars:
        raise ValueError("give at least one pillar")
    weeks = calendar.Calendar(firstweekday=5).monthdatescalendar(year, month)  # weeks start Saturday (BD work week)
    event_by_date = {e["date"]: e["name"] for e in events}
    rows: list[dict] = []
    for platform, per_week in platforms.items():
        prefs = PLATFORM_DEFAULTS.get(platform, {"days": [1, 3, 5, 0, 2, 4, 6], "time": "20:00"})
        fmts = FORMATS.get(platform, ["post"])
        dates: list[dt.date] = []
        for week in weeks:
            in_month = [d for d in week if d.month == month]
            # Pro-rate partial weeks so a 2-day week does not get a full week of posts.
            n = round(per_week * len(in_month) / 7) if len(in_month) < 7 else per_week
            dates += pick_days(in_month, n, prefs["days"])
        # Event days always get a post on every platform.
        for iso in event_by_date:
            d = dt.date.fromisoformat(iso)
            if d not in dates:
                dates.append(d)
        dates.sort()
        k = 0
        for i, d in enumerate(dates):
            iso = d.isoformat()
            event = event_by_date.get(iso, "")
            if event:
                pillar = "event"
            else:
                pillar = pillars[k % len(pillars)]
                k += 1
            rows.append(
                {
                    "date": iso,
                    "weekday": d.strftime("%a"),
                    "time": prefs["time"],
                    "platform": platform,
                    "pillar": pillar,
                    "format": fmts[i % len(fmts)],
                    "event": event,
                    "topic": "",
                    "status": "idea",
                }
            )
    rows.sort(key=lambda r: (r["date"], r["time"], r["platform"]))
    return rows


def pillar_counts(rows: list[dict]) -> dict[str, dict[str, int]]:
    out: dict[str, dict[str, int]] = {}
    for r in rows:
        out.setdefault(r["platform"], {}).setdefault(r["pillar"], 0)
        out[r["platform"]][r["pillar"]] += 1
    return out


FIELDS = ["date", "weekday", "time", "platform", "pillar", "format", "event", "topic", "status"]


def to_csv(rows: list[dict]) -> str:
    buf = io.StringIO()
    wr = csv.DictWriter(buf, fieldnames=FIELDS, lineterminator="\n")
    wr.writeheader()
    wr.writerows(rows)
    return buf.getvalue()


def to_markdown(rows: list[dict], year: int, month: int) -> str:
    lines = [f"# Content calendar {year}-{month:02d}", "", "| Date | Day | Time | Platform | Pillar | Format | Event |"]
    lines.append("| --- | --- | --- | --- | --- | --- | --- |")
    for r in rows:
        lines.append(
            "| " + " | ".join(r[k] for k in ("date", "weekday", "time", "platform", "pillar", "format", "event")) + " |"
        )
    lines += ["", "Posts per pillar:"]
    for platform, counts in pillar_counts(rows).items():
        lines.append(f"- {platform}: " + ", ".join(f"{p} {n}" for p, n in counts.items()))
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--month", required=True, help="YYYY-MM")
    p.add_argument("--platforms", required=True, help="posts per week, e.g. facebook:4,instagram:3,linkedin:2")
    p.add_argument("--pillars", required=True, help="comma-separated content pillars, rotated evenly")
    p.add_argument("--events", help="CSV file with date,name rows (YYYY-MM-DD); dates outside the month are ignored")
    p.add_argument("--format", choices=["csv", "markdown"], default="markdown", help="text output format")
    p.add_argument("--json", action="store_true", help="print JSON")
    p.add_argument("--out", help="write the output to this file instead of stdout")
    args = p.parse_args(argv)
    try:
        year, month = parse_month(args.month)
        platforms = parse_platforms(args.platforms)
        pillars = [x.strip() for x in args.pillars.split(",") if x.strip()]
        events = []
        if args.events:
            with open(args.events, encoding="utf-8-sig") as fh:
                events = read_events(fh.read(), year, month)
        rows = build(year, month, platforms, pillars, events)
    except (ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.json:
        text = json.dumps(
            {"month": f"{year}-{month:02d}", "posts": rows, "pillar_counts": pillar_counts(rows)},
            indent=2,
            ensure_ascii=False,
        )
    elif args.format == "csv":
        text = to_csv(rows)
    else:
        text = to_markdown(rows, year, month)
    if args.out:
        with open(args.out, "w", encoding="utf-8", newline="") as fh:
            fh.write(text)
        print(f"wrote {len(rows)} posts to {args.out}")
    else:
        sys.stdout.write(text if text.endswith("\n") else text + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
