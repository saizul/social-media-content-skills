---
name: social-repurpose-blog
description: Repurpose a blog post or article (Markdown or HTML file) into social media content with a script that extracts the title, headings, key sentences, numbers and stats, quotable lines and links, then sketches an Instagram or LinkedIn carousel, a LinkedIn post, a short video script and a Facebook post, in English or Bangla. Use when the user asks to turn a blog, article, newsletter, case study or website page into social posts, carousels, threads or Reels and TikTok scripts, or wants a week of posts from one piece of content.
license: MIT
compatibility: Python 3.10+ standard library only. Offline; reads a local file, never fetches URLs.
metadata:
  author: Saizul Amin
  version: "0.1.0"
---

# Repurpose a blog post

One good article can feed a week of posts. The script finds the raw material (structure,
numbers, strong lines); you shape it into platform-native posts that each stand alone and
link back to the article. Only use the user's own content, or content they have the right
to reuse, and keep every statistic exactly as the article states it.

Paths below are relative to this skill's folder (in Claude Code: `${CLAUDE_SKILL_DIR}`).

## When to use

- "Turn this blog post into social media posts"
- "Make a LinkedIn carousel from our case study"
- "Give me a week of content from this article", "Reels script from this blog"

## When not to use

- Writing a single post from scratch: `social-post-writer`
- Planning the whole month: `social-content-calendar` (use repurposed posts as rows)

## Workflow

1. **Get the article as a file.** Ask the user to save the page (HTML) or the Markdown
   source. If the user only has a URL, ask them to paste or save the text; the script
   does not fetch URLs.
2. **Extract.**
   ```bash
   python3 scripts/blog_to_outline.py post.md
   python3 scripts/blog_to_outline.py post.html --json --top 8
   ```
   Front matter, code blocks, navigation, footers and scripts are ignored. Exit 1 means
   no headings or key sentences were found (the file may be mostly images or a PDF export).
3. **Choose the angles.** From headings, stats and quotables pick 4-6 posts, each with one
   idea. Use [references/repurposing-recipes.md](references/repurposing-recipes.md) for
   formats: carousel, LinkedIn text post, short video, Facebook post, quote card, poll.
4. **Write** each post for its platform (follow `social-post-writer` conventions if that
   skill is installed), translating to Bangla where the audience needs it. Each post must
   make sense without reading the article.
5. **Schedule suggestion.** Spread them over 1-2 weeks; put the link in the posts where
   links work (Facebook, LinkedIn) and "link in bio" for Instagram and TikTok.
6. **Deliver** the posts plus a source note: which section and number each post uses.

## Output

```text
Source: "How small shops in Dhaka can double repeat orders" (620 words, 3 headings)
1. Carousel (Instagram/LinkedIn, 5 slides): cover + 3 steps + save slide
2. LinkedIn post, hook: "In our survey of 120 shops, 64% never sent a follow-up message."
3. Reel (30s): hook stat, 3 beats from the headings, CTA "full guide in bio"
4. Facebook post (Bangla): thank-you message tip, link to the article
5. Quote card: "Your second sale is cheaper than your first."
Stats used: 64% (para 1), 2x in three months (section 1), ৳50 off (section 2)
```
