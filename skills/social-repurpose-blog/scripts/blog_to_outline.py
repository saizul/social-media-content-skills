#!/usr/bin/env python3
"""Extract the reusable parts of a blog post (Markdown or HTML) to seed social posts.

Pulls the title, headings, key sentences, sentences with numbers or stats, quotable lines
and links, then sketches a repurposing plan: carousel slides, a LinkedIn post, a short
video script and a Facebook post. Works with English and Bangla (sentences ending in the
dari '।' are split too). Standard library only; reads local files, never fetches URLs.

Exit codes: 0 = ok, 1 = nothing usable found, 2 = error.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from html.parser import HTMLParser

SENT_SPLIT = re.compile(r"(?<=[.!?।])\s+")
NUMBER_RE = re.compile(r"[0-9০-৯]")
STAT_RE = re.compile(
    r"%|\bpercent\b|শতাংশ|৳|\bTk\b|\bBDT\b|\$|\b\d[\d,.]*\s*(x|times|k|m|lakh|crore|million|billion)\b|লাখ|কোটি", re.I
)
STRONG_RE = re.compile(
    r"\b(never|always|most|best|worst|mistake|secret|truth|simple|stop|start|why|how)\b|ভুল|সবচেয়ে|কখনো|সহজ|কেন|কীভাবে",
    re.I,
)


class _HTML(HTMLParser):
    BLOCK = {"p", "li", "blockquote", "h1", "h2", "h3", "h4", "title", "td"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title = ""
        self.headings: list[tuple[int, str]] = []
        self.paragraphs: list[str] = []
        self.quotes: list[str] = []
        self.links: list[dict] = []
        self.stack: list[str] = []
        self.buf: list[str] = []
        self.skip = 0
        self.href: str | None = None
        self.link_text: list[str] = []

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "nav", "footer", "aside"):
            self.skip += 1
        elif tag in self.BLOCK:
            self.stack.append(tag)
            self.buf = []
        elif tag == "a":
            self.href = dict(attrs).get("href")
            self.link_text = []
        elif tag == "br":
            self.buf.append(" ")

    def handle_endtag(self, tag):
        if tag in ("script", "style", "nav", "footer", "aside"):
            self.skip = max(0, self.skip - 1)
        elif tag == "a" and self.href:
            self.links.append({"text": " ".join("".join(self.link_text).split()), "url": self.href})
            self.href = None
        elif tag in self.BLOCK and self.stack and self.stack[-1] == tag:
            self.stack.pop()
            text = " ".join("".join(self.buf).split())
            self.buf = []
            if not text:
                return
            if tag == "title":
                self.title = self.title or text
            elif tag == "h1":
                self.title = text
            elif tag in ("h2", "h3", "h4"):
                self.headings.append((int(tag[1]), text))
            elif tag == "blockquote":
                self.quotes.append(text)
            else:
                self.paragraphs.append(text)

    def handle_data(self, data):
        if self.skip:
            return
        self.buf.append(data)
        if self.href is not None:
            self.link_text.append(data)


def parse_html(text: str) -> dict:
    h = _HTML()
    h.feed(text)
    h.close()
    return {"title": h.title, "headings": h.headings, "paragraphs": h.paragraphs, "quotes": h.quotes, "links": h.links}


MD_LINK = re.compile(r"(?<!!)\[([^\]]+)\]\((\S+?)(?:\s+\"[^\"]*\")?\)")


def parse_markdown(text: str) -> dict:
    title, headings, paragraphs, quotes, links = "", [], [], [], []
    text = re.sub(r"^---\n.*?\n---\n", "", text, flags=re.S)  # front matter
    text = re.sub(r"```.*?```", "", text, flags=re.S)  # code blocks
    for m in MD_LINK.finditer(text):
        links.append({"text": m.group(1), "url": m.group(2)})
    for block in re.split(r"\n\s*\n", text):
        lines = [ln.rstrip() for ln in block.strip().splitlines() if ln.strip()]
        para: list[str] = []
        for ln in lines:
            hm = re.match(r"^(#{1,6})\s+(.*)$", ln)
            if hm:
                level, value = len(hm.group(1)), clean_md(hm.group(2))
                if level == 1 and not title:
                    title = value
                else:
                    headings.append((level, value))
            elif ln.lstrip().startswith(">"):
                quotes.append(clean_md(ln.lstrip()[1:]))
            elif re.match(r"^\s*([-*+]|\d+[.)])\s+", ln):
                paragraphs.append(clean_md(re.sub(r"^\s*([-*+]|\d+[.)])\s+", "", ln)))
            else:
                para.append(clean_md(ln))
        if para:
            paragraphs.append(" ".join(para))
    return {
        "title": title,
        "headings": headings,
        "paragraphs": [p for p in paragraphs if p],
        "quotes": quotes,
        "links": links,
    }


def clean_md(s: str) -> str:
    s = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", s)
    s = MD_LINK.sub(r"\1", s)
    s = re.sub(r"[*_`]{1,3}([^*_`]+)[*_`]{1,3}", r"\1", s)
    return " ".join(s.split())


def sentences(paragraphs: list[str]) -> list[tuple[int, int, str]]:
    out = []
    for pi, p in enumerate(paragraphs):
        for si, s in enumerate(SENT_SPLIT.split(p)):
            s = s.strip()
            if s:
                out.append((pi, si, s))
    return out


def extract(text: str, kind: str = "auto", top: int = 6) -> dict:
    if kind == "auto":
        kind = "html" if re.search(r"<(p|h[1-6]|div|article|html|body)\b", text, re.I) else "markdown"
    doc = parse_html(text) if kind == "html" else parse_markdown(text)
    heading_words = {w.lower() for _, h in doc["headings"] for w in re.findall(r"\w{4,}", h)}
    sents = sentences(doc["paragraphs"])
    scored = []
    for pi, si, s in sents:
        words = s.split()
        if not 6 <= len(words) <= 40:
            continue
        score = 0.0
        score += 2 if si == 0 else 0
        score += 2 if STAT_RE.search(s) else (1 if NUMBER_RE.search(s) else 0)
        score += 1 if STRONG_RE.search(s) else 0
        score += min(2, sum(1 for w in re.findall(r"\w{4,}", s.lower()) if w in heading_words) * 0.5)
        score -= pi * 0.02  # earlier is slightly better
        scored.append((score, pi, si, s))
    key = [s for _, _, _, s in sorted(scored, key=lambda x: (-x[0], x[1], x[2]))[:top]]
    stats = [s for _, _, s in sents if STAT_RE.search(s) or (NUMBER_RE.search(s) and len(s.split()) >= 5)]
    quotables = list(doc["quotes"])
    for _, _, s in sents:
        n = len(s.split())
        if 5 <= n <= 22 and STRONG_RE.search(s) and s not in quotables:
            quotables.append(s)
    headings = [h for _, h in doc["headings"]]
    title = doc["title"] or (headings[0] if headings else "")
    plan = make_plan(title, headings, key, stats, quotables)
    words = sum(len(p.split()) for p in doc["paragraphs"])
    return {
        "format": kind,
        "title": title,
        "word_count": words,
        "headings": headings,
        "key_sentences": key,
        "stats": stats[:10],
        "quotables": quotables[:8],
        "links": doc["links"],
        "plan": plan,
    }


def make_plan(title, headings, key, stats, quotables) -> dict:
    hook = stats[0] if stats else (quotables[0] if quotables else (key[0] if key else title))
    slides = (
        [f"Cover: {title}"] + [f"Slide: {h}" for h in headings[:8]] + ["Last slide: save this and read the full post"]
    )
    return {
        "carousel": slides,
        "linkedin_post": {
            "hook": hook,
            "points": (headings or key)[:5],
            "cta": "link to the full post in the comments or post",
        },
        "short_video": {
            "hook_0_3s": hook,
            "beats": (headings or key)[:3],
            "cta": "follow for part 2 / full post in bio",
        },
        "facebook_post": {"opening": key[0] if key else title, "points": key[1:4], "cta": "read more at the link"},
    }


def to_markdown(r: dict) -> str:
    out = [f"# {r['title'] or '(no title)'}", "", f"{r['word_count']} words, {len(r['headings'])} headings", ""]
    for label, items in (
        ("Headings", r["headings"]),
        ("Key sentences", r["key_sentences"]),
        ("Stats and numbers", r["stats"]),
        ("Quotable lines", r["quotables"]),
    ):
        out.append(f"## {label}")
        out += [f"- {x}" for x in items] or ["- (none)"]
        out.append("")
    out.append("## Links")
    out += [f"- {lk['text']}: {lk['url']}" for lk in r["links"]] or ["- (none)"]
    plan = r["plan"]
    out += ["", "## Repurposing plan", "", "Carousel:"]
    out += [f"{i}. {s}" for i, s in enumerate(plan["carousel"], 1)]
    out += ["", f"LinkedIn hook: {plan['linkedin_post']['hook']}"]
    out += [f"- {x}" for x in plan["linkedin_post"]["points"]]
    out += ["", f"Short video hook (0-3s): {plan['short_video']['hook_0_3s']}"]
    out += [f"- beat: {x}" for x in plan["short_video"]["beats"]]
    out += ["", f"Facebook opening: {plan['facebook_post']['opening']}"]
    return "\n".join(out) + "\n"


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("path", help="blog post file (.md, .markdown, .html, .txt), or - for stdin")
    p.add_argument("--format", choices=["auto", "markdown", "html"], default="auto", help="input format")
    p.add_argument("--top", type=int, default=6, help="number of key sentences (default 6)")
    p.add_argument("--json", action="store_true", help="print JSON")
    args = p.parse_args(argv)
    try:
        if args.path == "-":
            text = sys.stdin.read()
        else:
            with open(args.path, encoding="utf-8-sig") as fh:
                text = fh.read()
    except OSError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    r = extract(text, args.format, args.top)
    if args.json:
        print(json.dumps(r, indent=2, ensure_ascii=False))
    else:
        sys.stdout.write(to_markdown(r))
    return 0 if (r["key_sentences"] or r["headings"]) else 1


if __name__ == "__main__":
    sys.exit(main())
