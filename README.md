# social-media-content-skills

[![CI](https://github.com/saizul/social-media-content-skills/actions/workflows/ci.yml/badge.svg)](https://github.com/saizul/social-media-content-skills/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/saizul/social-media-content-skills?sort=semver)](https://github.com/saizul/social-media-content-skills/releases)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Stars](https://img.shields.io/github/stars/saizul/social-media-content-skills?style=social)](https://github.com/saizul/social-media-content-skills/stargazers)

**Agent Skills that help Claude Code, Codex and other agents plan, write and review social media content in Bangla and English: a balanced monthly calendar, platform-specific posts and video scripts, hook variants, hashtag sets, blog repurposing and a performance report from your analytics export.**

Small businesses, Facebook-commerce sellers, agencies and freelancers in Bangladesh and
elsewhere post every day on Facebook, Instagram, LinkedIn and TikTok, usually without a
content plan or a look at what actually worked. These six skills give an AI agent a
repeatable workflow for each step, and four small scripts do the parts that must be exact:
dates and pillar balance, character limits and truncation, hashtag clean-up, and
engagement-rate maths.

- **Platform-aware.** Caption limits, the "see more" cut, hashtag counts, non-clickable
  Instagram links and engagement-bait phrases that platforms demote.
- **Bangla and English.** Bangla script posts and hashtags, the dari (।) sentence end,
  Bangla digits in counts, Bangladesh dates (21 February, Pohela Boishakh, Victory Day, Eid).
- **Honest by default.** No invented stats or testimonials, paid partnerships disclosed,
  only licensed images and music, and nothing is posted or scheduled by the agent.
- **Offline and tested.** Standard-library Python 3.10+, no API keys, no scraping; unit
  tests on Python 3.10-3.13 in CI plus a validator for the skill format.

## Skills

| Skill | What it does | Try asking |
| --- | --- | --- |
| [social-content-calendar](skills/social-content-calendar/SKILL.md) | Monthly calendar per platform with weekly post counts, evenly rotated content pillars, default posting times and pinned event days; CSV, Markdown or JSON | "Make a December content calendar for our Facebook and Instagram, 4 and 3 posts a week" |
| [social-post-writer](skills/social-post-writer/SKILL.md) | Facebook, Instagram, LinkedIn posts and TikTok/Reels scripts in Bangla and English, linted for limits, hook length, hashtags, links, placeholders, caps, bait and CTA | "Write an Instagram caption in Bangla for our winter cake menu" |
| [social-hooks-captions](skills/social-hooks-captions/SKILL.md) | Hook and caption variants across 12 formulas (curiosity, problem, number, contrarian, story, Bangla idiom) plus an A/B test plan | "Give me 8 hooks for this Reel, Bangla and English" |
| [social-hashtag-research](skills/social-hashtag-research/SKILL.md) | Cleans and tiers a hashtag list (branded, niche, mid, broad), Bangla tags supported, and picks a right-sized set per platform | "Which hashtags should a home bakery in Dhaka use?" |
| [social-repurpose-blog](skills/social-repurpose-blog/SKILL.md) | Extracts headings, key sentences, stats, quotes and links from a Markdown or HTML post and sketches a carousel, LinkedIn post, video script and Facebook post | "Turn this blog post into a week of posts" |
| [social-performance-review](skills/social-performance-review/SKILL.md) | Reads Meta Business Suite, LinkedIn and TikTok CSV exports; engagement rate, top and bottom posts, averages by type, weekday and hour, recommendations | "Here is our November Instagram export, what should we change?" |

## Examples

```bash
# Calendar: 4 Facebook and 3 Instagram posts a week, pillars rotated, events pinned
python3 skills/social-content-calendar/scripts/calendar_builder.py --month 2026-12 \
  --platforms facebook:4,instagram:3 --pillars "tips,product,behind the scenes" \
  --events events.csv --format csv --out calendar.csv

# Lint a draft before posting
python3 skills/social-post-writer/scripts/post_lint.py draft.txt --platform instagram

# Clean a hashtag list and pick a set
python3 skills/social-hashtag-research/scripts/hashtag_tool.py tags.txt --platform instagram --branded ExampleBakery

# Raw material for repurposing
python3 skills/social-repurpose-blog/scripts/blog_to_outline.py post.md

# Performance report from exports
python3 skills/social-performance-review/scripts/performance_review.py facebook=fb.csv linkedin=li.csv
```

Sample lint (from a draft with a link and engagement bait):

```text
instagram: 77 chars, 2 hashtags, hook 77 chars, english
[LOW] hashtags: duplicate hashtags: #cake  fix: remove duplicates
[MEDIUM] link: links in instagram captions are not clickable: https://example.com/menu
[MEDIUM] engagement-bait: comment-bait ("comment YES"); platforms demote engagement bait
```

Sample review (from `tests/fixtures/meta-export.csv`):

```text
7 posts (6 rated). Median engagement rate: 4.34%.
| reels  | 2 | 10.36% |
| photos | 3 | 3.32%  |
| links  | 1 | 0.8%   |
- reels posts average 10.36% vs photos 3.32% (3.1x); shift some photos slots to reels.
- Best posting hour so far: 21:00 (10.36%).
```

## Install

### Claude Code: plugin marketplace (recommended)

```text
/plugin marketplace add saizul/social-media-content-skills
/plugin install social-media-content-skills@social-media-content-skills
```

Plugin skills are namespaced, e.g. `/social-media-content-skills:social-post-writer`. Claude also picks them up
when your request matches a skill's description.

### Claude Code: copy the skills

```bash
git clone https://github.com/saizul/social-media-content-skills.git
mkdir -p ~/.claude/skills && cp -r social-media-content-skills/skills/* ~/.claude/skills/
```

Each release has one zip per skill and an all-skills zip under
[Releases](https://github.com/saizul/social-media-content-skills/releases).

### Codex CLI

```bash
git clone https://github.com/saizul/social-media-content-skills.git
mkdir -p ~/.agents/skills && cp -r social-media-content-skills/skills/* ~/.agents/skills/
```

[AGENTS.md](AGENTS.md) explains how Codex and other agents should use these skills.

### Any other agent

The skills follow the open [Agent Skills format](https://agentskills.io/specification): a
folder with `SKILL.md`, `scripts/` and `references/`. Every script also works on its own
with `--help`. The hooks skill has no script and works in any chat that can read Markdown.

## How skills work

At startup the agent loads only each skill's `name` and `description`. When a request
matches, it reads that `SKILL.md` and follows its workflow; `references/` is read only when
a step points to it. Scripts run as normal commands, so their output is exact and repeatable.

## FAQ

**Will the agent post for me?**
No. The skills produce plans and drafts. Publishing and scheduling stay with you (or your
scheduling tool, after you approve the content).

**Does it need my Facebook or Instagram login or an API key?**
No. Analytics come from CSV files you export yourself; nothing is fetched or uploaded.

**Are the platform limits always current?**
Platforms change limits and features often. The numbers are in
`skills/social-post-writer/references/platform-specs.md` and in one table in
`post_lint.py`; check the platform's help pages when a limit matters.

**Can it write Banglish?**
It writes Bangla script and English by default; ask for Banglish if your brand uses it.

## Roadmap

Ideas for new skills and checks (good first contributions):

- `social-ad-copy` - Meta and TikTok ad variants with policy checks
- `social-community-replies` - comment and inbox reply templates in Bangla and English
- `social-influencer-brief` - creator briefs with disclosure rules
- YouTube description and chapters lint in `post_lint.py`
- Bangla month names and Bangla calendar dates in `calendar_builder.py`

## Contributing

New checks, anonymised sample exports and fixes are welcome. See
[CONTRIBUTING.md](CONTRIBUTING.md):

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt
python tools/validate_skills.py && ruff check . && ruff format --check . && pytest
```

Please follow the [Code of Conduct](CODE_OF_CONDUCT.md) and report security issues privately
as described in [SECURITY.md](SECURITY.md). Facebook, Instagram, LinkedIn, TikTok and
YouTube are trademarks of their owners; this project is independent.

## Author

Built by Saizul Amin - [saizul.com](https://saizul.com/).

## License

[MIT](LICENSE) (c) Saizul Amin
