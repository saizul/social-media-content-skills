# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.1.0] - 2026-12-07

### Added

- `social-content-calendar`: monthly calendar builder with per-platform weekly counts, even pillar rotation, default posting times, pro-rated partial weeks and pinned event days; CSV, Markdown and JSON
- `social-post-writer`: platform-specific posts and short video scripts in Bangla and English; `post_lint.py` checks length, hook before the see-more cut, hashtags, non-clickable links, placeholders, caps, engagement bait and missing CTA
- `social-hooks-captions`: hook and caption variants across 12 formulas with an A/B test plan
- `social-hashtag-research`: hashtag guide and `hashtag_tool.py` to normalise, dedupe, tier and size hashtag sets (Bangla supported)
- `social-repurpose-blog`: `blog_to_outline.py` extracts headings, key sentences, stats, quotes and links from Markdown or HTML and sketches carousel, LinkedIn, video and Facebook posts
- `social-performance-review`: `performance_review.py` reads Meta Business Suite, LinkedIn and TikTok exports and reports engagement rates, top and bottom posts, averages by type, weekday and hour, and recommendations
- Skill validator, plugin manifests, CI on Python 3.10-3.13 and release workflow.

[Unreleased]: https://github.com/saizul/social-media-content-skills/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/saizul/social-media-content-skills/releases/tag/v0.1.0
