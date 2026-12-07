# Contributing to social-media-content-skills

Thank you for helping! New checks, new skills, fixes, anonymised sample exports and
clearer docs are all welcome. Comment on an issue before you start so nobody else picks
the same one.

## Good first issues

1. post_lint.py: YouTube title and description checks (`--platform youtube`)
2. post_lint.py: Banglish detection and a `--language` option
3. calendar_builder.py: Bangla month and weekday names in Markdown output
4. calendar_builder.py: `--slots` to override default posting times per platform
5. performance_review.py: YouTube Studio export columns
6. performance_review.py: month-over-month comparison of two exports
7. blog_to_outline.py: read `.docx` drafts
8. New skill: ad copy variants with Meta ad policy checks (see roadmap)

## Development setup

```bash
git clone https://github.com/saizul/social-media-content-skills.git
cd social-media-content-skills
python -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt
python tools/validate_skills.py
ruff check . && ruff format --check .
pytest
```

## Write a new skill

1. Copy `templates/skill/` to `skills/<your-skill>/` and rename it in the frontmatter.
2. Write the description with a clear "Use when ..." sentence.
3. Keep `SKILL.md` under 400 lines; move detail to `references/`.
4. Add the skill to `.claude-plugin/marketplace.json` and add tests for its script.

## Quality bar

- Scripts are offline and standard-library only; they never post, fetch or log in.
- Findings say what is wrong and how to fix it.
- No real customer data, comments or analytics in fixtures; use invented brands and numbers.
- Platform limits cite where they came from and note that they change.

## Pull request process

Run the validator, ruff and pytest locally, update `CHANGELOG.md` under *Unreleased*, and
describe what you tested in the PR.
