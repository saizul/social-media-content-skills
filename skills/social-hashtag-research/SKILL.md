---
name: social-hashtag-research
description: Research and build hashtag sets for Instagram, TikTok, LinkedIn, Facebook and YouTube in English and Bangla, with a script that normalises a candidate list, removes duplicates and invalid tags, tiers each tag as broad, mid, niche or branded from post counts the user saw in the app, and picks a right-sized mixed set per platform. Use when the user asks which hashtags to use, for hashtag research or a hashtag strategy, a branded hashtag, Bangla hashtags, why hashtags are not bringing reach, or wants to clean up a long hashtag list.
license: MIT
compatibility: Python 3.10+ standard library only. Offline; no hashtag data is fetched, counts come from the user.
metadata:
  author: Saizul Amin
  version: "0.1.0"
---

# Hashtag research

Hashtags today help platforms classify a post more than they bring reach on their own.
The goal is a few accurate tags, not thirty generic ones. The script never fetches data
from a platform; the user (or you, from what the user shares) reads post counts in the app.

Paths below are relative to this skill's folder (in Claude Code: `${CLAUDE_SKILL_DIR}`).

## When to use

- "What hashtags should I use for my Dhaka bakery page?"
- "Clean up this list of 40 hashtags", "make a branded hashtag for our campaign"
- "Should I use Bangla hashtags?", "how many hashtags on LinkedIn?"

## When not to use

- Writing the caption itself: `social-post-writer`
- Measuring whether hashtags changed reach: `social-performance-review` (compare posts)

## Workflow

1. **Understand the post and audience**: topic, location, language, who should find it.
2. **Collect candidates** with [references/hashtag-guide.md](references/hashtag-guide.md):
   topic tags, location tags (city, area), community tags, Bangla tags, and one branded
   tag. Ask the user to search each candidate in Instagram or TikTok and note the post
   count and whether the top posts are relevant (and not spam or adult content). Drop
   tags whose top posts are unrelated or that show "recent posts are hidden" (restricted).
3. **Run the tool** on a file with one tag per line, optionally `tag,post_count`:
   ```bash
   python3 scripts/hashtag_tool.py tags.txt --platform instagram --branded ExampleBakery
   python3 scripts/hashtag_tool.py tags.txt --platform linkedin --json
   ```
   Counts accept `12k`, `2.1M`, commas and Bangla digits. Exit 1 means duplicates or
   invalid tags (punctuation, digits only) were found and dropped.
4. **Review the set.** The recommended set puts branded first, then niche, mid and at most
   one broad tag, sized per platform (Instagram 5, TikTok 4, LinkedIn 3, YouTube 3,
   Facebook 2). Swap tags if a niche tag is off-topic.
5. **Deliver** 2-3 rotating sets (do not paste the identical block on every post), where
   to place them (end of caption), and a note to check a set's effect after 2-4 weeks.

## Output

```text
Instagram set A: #ExampleBakery #homebakerdhaka #ঢাকার_খাবার #cakeBD #DhakaFood
Set B (rotate): #ExampleBakery #mirpurfood #customcakedhaka #বাড়ির_কেক #DhakaFood
Dropped: #dhakafood (duplicate), #2026 (digits only), #food (too broad, 500M posts)
Branded: #ExampleBakery is unused elsewhere; use it on every post and in the bio.
```
