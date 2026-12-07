---
name: social-performance-review
description: Review social media performance from exported CSV files (Meta Business Suite for Facebook and Instagram, LinkedIn page analytics, TikTok and similar) with a script that detects the columns, computes engagement and engagement rate per post (by reach, impressions or views), ranks top and bottom posts, averages by platform, post type, weekday and hour, and writes data-based recommendations as Markdown or JSON. Use when the user asks how their posts performed, for a monthly social media report, which content works best, the best time or day to post, engagement rate, or shares an analytics or insights export CSV.
license: MIT
compatibility: Python 3.10+ standard library only. Offline and read-only; the export stays on the machine.
metadata:
  author: Saizul Amin
  version: "0.1.0"
---

# Social performance review

Turn an analytics export into a short, honest report: what worked, what did not, and what
to change next month. Report what the data shows and how much data there is; small
samples produce patterns that are not real.

Paths below are relative to this skill's folder (in Claude Code: `${CLAUDE_SKILL_DIR}`).

## When to use

- "How did our Instagram posts do last month?" with an export attached
- "Which post type works best for us?", "best time to post for our page?"
- Monthly client reports for agencies

## When not to use

- Paid ads results (ROAS, CPC, CPA): use the ads manager reports
- Planning next month's posts: use the findings, then `social-content-calendar`

## Workflow

1. **Get exports.** Ask for per-post CSVs, not account summaries. Where to find them is in
   [references/exports-and-metrics.md](references/exports-and-metrics.md). Ask the date
   range and which account each file is from.
2. **Run the review.**
   ```bash
   python3 scripts/performance_review.py posts.csv --platform facebook
   python3 scripts/performance_review.py instagram=ig.csv linkedin=li.csv --json
   python3 scripts/performance_review.py export.csv --dayfirst --top 5
   ```
   Dates are read month-first (as Meta exports them); use `--dayfirst` for 03/11/2026 =
   3 November. Rows without reach, impressions or views are counted but not rated.
3. **Sanity-check.** Compare totals with what the user sees in the app. If engagement rates
   look too high, the file may mix reach and impressions across platforms; compare like
   with like and say which denominator each platform used.
4. **Interpret.** Read the top and bottom posts themselves (topic, hook, visual), not only
   the numbers. Separate signals (a type that wins consistently across 5+ posts) from
   noise (one viral post). Saves and shares usually signal more value than likes.
5. **Recommend 3-5 actions** for next month, each tied to a number from the report
   ("Reels averaged 10.4% vs photos 3.3% across 5 posts: move one photo slot per week to Reels").
6. **Deliver** the report table and actions. Do not share the export or customer comments
   outside the conversation.

## Output

```text
Facebook, 1-30 Nov: 7 posts (6 rated), median engagement rate 4.34% (by reach)
Top: "How we bake sourdough in 5 steps" (Reel) 12.2%, 260 saves
Bottom: "Price list November" (link) 0.8%
By type: reels 10.36% (2), photos 3.32% (3), links 0.8% (1)
Actions: 1) one more Reel per week  2) put prices in an image post, not a link
3) post at 20:00-21:30, where every top post landed  4) re-test with 4 more weeks of data
```
