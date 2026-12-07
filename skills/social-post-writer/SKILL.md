---
name: social-post-writer
description: Write platform-specific social media posts in Bangla script and English for Facebook, Instagram, LinkedIn and TikTok or Reels short video scripts (hook, beats, on-screen text, voiceover, CTA, timing), and lint each draft with a script that checks caption length limits, the hook before the see-more cut, hashtag counts, non-clickable links in Instagram and TikTok captions, unresolved placeholders, ALL CAPS, engagement-bait phrases that platforms demote and a missing call to action. Use when the user asks to write, rewrite, translate or check a Facebook post, Instagram caption, LinkedIn post, TikTok or Reels script, product launch post, offer post or announcement, in Bangla, English or both.
license: MIT
compatibility: Python 3.10+ standard library only. Offline and read-only.
metadata:
  author: Saizul Amin
  version: "0.1.0"
---

# Social post writer

Write posts that fit each platform instead of pasting one text everywhere, then check
them mechanically before the user posts. Never publish or schedule anything yourself,
never invent statistics, reviews or testimonials, and mark paid partnerships.

Paths below are relative to this skill's folder (in Claude Code: `${CLAUDE_SKILL_DIR}`).

## When to use

- "Write a Facebook post about our Eid offer in Bangla"
- "Turn this announcement into a LinkedIn post", "Instagram caption for this photo"
- "Write a 30-second Reels/TikTok script for our new product"
- "Is this caption too long?", "check my post before I publish"

## When not to use

- Only hooks or many caption variants to test: `social-hooks-captions`
- Picking hashtags: `social-hashtag-research`
- Turning a long article into a series of posts: `social-repurpose-blog`
- Ads with legal claims (health, finance) need human and legal review

## Workflow

1. **Brief.** Confirm: platform(s), goal (sales, reach, leads, hiring), audience, language
   (Bangla script, English, or both; avoid Banglish unless the brand uses it), offer
   details with exact prices and dates, the one action the reader should take, and any
   brand voice notes. Ask for missing facts instead of guessing.
2. **Pick the format** per platform using [references/platform-specs.md](references/platform-specs.md):
   - Facebook: conversational, short paragraphs, price and how to order stated clearly.
   - Instagram: hook line, value in short lines, 3-5 relevant hashtags, "link in bio".
   - LinkedIn: first line under about 200 characters, line breaks, a lesson or opinion,
     no more than 3-5 hashtags, link in the post or first comment.
   - TikTok/Reels script: hook in the first 1-3 seconds, 3-5 beats, on-screen text,
     voiceover, CTA; see the script template in the reference.
3. **Write** one version per platform. For bilingual posts write natural Bangla first and
   a separate English version; do not machine-translate idioms. Use Bangla digits only if
   the brand does.
4. **Lint every draft.**
   ```bash
   python3 scripts/post_lint.py draft.txt --platform instagram
   python3 scripts/post_lint.py - --platform linkedin --json < draft.txt
   python3 scripts/post_lint.py draft.txt --platform facebook --fail-on low
   ```
   Fix every HIGH and MEDIUM finding (length, placeholders, bait, links in Instagram
   captions). LOW findings (CTA, hashtags, caps) are judgement calls; explain them.
5. **Check claims.** Every number, review and "best/first/only" claim must come from the
   user. Add "#ad", "Paid partnership" or the platform's branded content label for sponsored posts.
6. **Deliver** the final text ready to copy, plus the image or video note (what the visual
   should show, alt text for images).

## Output

```text
Instagram (Bangla)
শীতের নতুন কেক মেনু এসে গেছে।
৬টি ফ্লেভার, দাম ৳৬৫০ থেকে শুরু।
অর্ডার করতে প্রোফাইলের লিংকে যান বা ইনবক্স করুন।
#ঢাকার_কেক #homebakerdhaka #wintercake
Alt text: six winter cakes on a wooden table
Lint: 0 findings (142 chars, 3 hashtags, hook 31 chars)
```
