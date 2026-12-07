---
name: social-content-calendar
description: Plan a monthly social media content calendar for Facebook, Instagram, LinkedIn, TikTok and YouTube with a script that spreads each platform's weekly post count over the month on sensible weekdays, rotates content pillars evenly, adds default posting times for Bangladesh audiences, pins event days (Pohela Boishakh, Eid, 21 February, Victory Day, sales days) from a CSV, and exports CSV, Markdown or JSON. Use when the user asks for a content calendar, posting schedule, monthly or weekly content plan, social media plan for a brand, shop or page, content pillars, or what to post on which day in Bangla or English.
license: MIT
compatibility: Python 3.10+ standard library only. Offline; writes only the file named with --out.
metadata:
  author: Saizul Amin
  version: "0.1.0"
---

# Social content calendar

Turn "we should post more" into a dated plan: which platform, which day, which pillar,
which format. The script handles the arithmetic and balance; you supply the strategy
and the actual topic ideas. Never publish or schedule posts on the user's behalf; the
calendar is a plan for the user to approve.

Paths below are relative to this skill's folder (in Claude Code: `${CLAUDE_SKILL_DIR}`).

## When to use

- "Make a content calendar for December for our Facebook and Instagram"
- "How often should we post on LinkedIn, and on which days?"
- "Plan posts around Eid and Victory Day", "monthly content plan for a bakery page"
- Agencies preparing a monthly plan for client approval

## When not to use

- Writing the posts themselves: `social-post-writer`
- Deciding what worked last month: run `social-performance-review` first, then plan
- Paid ad media plans and budgets (outside this skill)

## Workflow

1. **Gather the brief.** Ask for: business and audience, goal for the month (sales,
   awareness, leads, hiring), platforms and realistic capacity (posts per week the team
   can actually produce), 3-5 content pillars, languages (Bangla, English or both),
   key dates and campaigns. Suggest pillars from
   [references/pillars-and-cadence.md](references/pillars-and-cadence.md) if the user has none.
2. **Collect event dates.** Eid and other lunar dates move every year and depend on moon
   sighting, so ask the user to confirm them. Write a CSV with `date,name` rows
   (YYYY-MM-DD). Fixed national days are listed in the reference.
3. **Build the skeleton.**
   ```bash
   python3 scripts/calendar_builder.py --month 2026-12 \
     --platforms facebook:4,instagram:3,linkedin:2,tiktok:3 \
     --pillars "tips,product,behind the scenes,customer stories" \
     --events events.csv --format csv --out calendar-2026-12.csv
   python3 scripts/calendar_builder.py --month 2026-12 --platforms facebook:3 --pillars "tips,offers" --json
   ```
   Weeks start on Saturday. Partial weeks at the start and end of the month get a
   pro-rated number of posts. Every event day gets one post per platform.
4. **Fill in topics.** For each row write a concrete topic (not "tips" but "3 ways to keep
   bread fresh"), match the format to the platform, and spread promotional posts: keep
   offers to about one in five posts unless the month is a sale campaign.
5. **Adjust times** if the user has data (Meta Business Suite and LinkedIn show when
   followers are online). The default times are starting points only.
6. **Present** the calendar as a table, the pillar balance, and a list of assets needed
   (photos, videos, designs) with due dates two days before each post.

## Output

```text
| Date | Day | Time | Platform | Pillar | Format | Topic |
| 2026-12-01 | Tue | 09:30 | linkedin | tips | text post | 3 pricing mistakes small shops make |
| 2026-12-03 | Thu | 21:00 | instagram | product | carousel | Winter cake menu, 6 slides |
| 2026-12-16 | Wed | 20:00 | facebook | event | image post | Victory Day tribute (no sales offer) |
Pillars on facebook: tips 5, product 4, behind the scenes 4, customer stories 4, event 1
Assets needed: 9 photos, 4 short videos, 3 carousel designs
```
