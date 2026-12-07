# AGENTS.md

Guidance for Codex CLI and other coding agents that use or work on this repository.

## Using the skills

The skills live in `skills/<name>/SKILL.md` and follow the Agent Skills format.

1. Pick the skill whose `description` matches the user's request:

   | Request is about | Skill |
   | --- | --- |
   | content calendar, posting schedule, pillars, what to post when | `social-content-calendar` |
   | writing or checking a post, caption, LinkedIn post, Reels/TikTok script | `social-post-writer` |
   | hooks, first lines, caption variants, A/B tests | `social-hooks-captions` |
   | hashtags, branded hashtag, Bangla hashtags | `social-hashtag-research` |
   | turning a blog, article or case study into posts | `social-repurpose-blog` |
   | analytics export, engagement rate, best time or post type, monthly report | `social-performance-review` |

2. Read that `SKILL.md` completely and follow its Workflow section in order.
3. Paths such as `scripts/x.py` and `references/y.md` are relative to the skill folder.
   `${CLAUDE_SKILL_DIR}` in the text means that folder.

## Safety rules (apply to every skill)

- Never publish, schedule, boost or send posts or messages on the user's behalf without
  their explicit confirmation of the final text, account and time.
- Never fabricate statistics, reviews, testimonials, follower counts or results. Every
  number and claim comes from the user or a source they provide.
- Disclose paid or gifted partnerships with the platform's label and #ad or equivalent.
- Respect copyright: only the user's own or licensed images, video and music; customer
  photos and reviews need consent. Credit sources.
- Avoid engagement bait, fake urgency, and sales posts on mourning or remembrance days.
- Platform limits and features change; say so when a number matters and suggest
  checking the platform's help page.
- Analytics exports and customer comments are private; do not upload them anywhere.

## Working on this repository

```bash
pip install -r requirements-dev.txt
python tools/validate_skills.py
ruff check . && ruff format --check .
pytest
```

- Scripts: Python 3.10+ standard library only, `#!/usr/bin/env python3`, `argparse` with
  `--help`, `--json` for structured output, exit 0/1/2 (ok / findings / error).
- Every script needs tests in `tests/`. Use `example.com`, fake brands and invented
  numbers in fixtures; never real customer data.
