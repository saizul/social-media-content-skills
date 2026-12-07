---
name: social-hooks-captions
description: Generate several hook and caption variants for one social media post or short video in Bangla script and English, each labelled with its formula (curiosity gap, problem-agitate, number list, contrarian, story, question, before-after, Bangla proverb or idiom), plus a simple A/B test plan to compare them. Use when the user asks for hooks, opening lines, headline or caption options, variations to test, a better first line, a scroll-stopping intro for Reels or TikTok, or says a post got low reach and wants alternative versions.
license: MIT
compatibility: No scripts. Works in any agent that reads Markdown.
metadata:
  author: Saizul Amin
  version: "0.1.0"
---

# Hooks and captions

The first line decides whether anyone reads the rest. This skill produces honest, specific
variants to test, not clickbait. A hook must be kept by the post: if the hook promises
"3 mistakes", the post shows three mistakes.

Paths below are relative to this skill's folder (in Claude Code: `${CLAUDE_SKILL_DIR}`).

## When to use

- "Give me 10 hooks for this Reel", "better first line for this LinkedIn post"
- "Caption options for this product photo in Bangla and English"
- "This post flopped, write alternatives we can test"

## When not to use

- Writing the full post body per platform: `social-post-writer`
- Hashtags: `social-hashtag-research`
- Ad headlines with regulated claims (finance, health): needs human review

## Workflow

1. **Get the core message** in one sentence: who it is for, the one useful thing, and
   the proof the user actually has (a real number, a real customer story).
2. **Write variants across formulas** from [references/hook-formulas.md](references/hook-formulas.md):
   at least five different formulas, not five rewordings of one. For each give the
   formula name, the hook, and for video the first on-screen text.
3. **Respect the cut.** Keep hooks under about 125 characters for Instagram and Facebook,
   under about 200 for LinkedIn, and speakable in 3 seconds for video.
4. **Language.** Write Bangla variants in natural Bangla script (not translated English);
   English variants in plain English. Mark which audience each fits.
5. **Filter.** Remove anything that is engagement bait, fear-mongering, a fake number, a
   promise the post does not keep, or that mocks a group of people.
6. **A/B plan.** Recommend 2-3 variants to test: same visual, same time slot on comparable
   days, one variable changed, judged on a metric decided in advance (saves, 3-second hold,
   link clicks), with at least a few hundred impressions each before calling a winner.

## Output

```text
Core message: home bakers lose orders by hiding the price.
| # | Formula | Hook (Bangla) | Hook (English) |
| 1 | Problem | দাম ইনবক্সে? অর্ধেক ক্রেতা চলে যায়। | Price in inbox only? You are losing buyers. |
| 2 | Number | ৩টি ভুল যা আপনার কেক বিক্রি কমাচ্ছে | 3 mistakes cutting your cake orders |
| 3 | Contrarian | বেশি পোস্ট করলেই বিক্রি বাড়ে না | Posting more will not fix your sales |
Test first: 1 vs 2 on Reels, same video, judged on saves after 48 hours.
```
