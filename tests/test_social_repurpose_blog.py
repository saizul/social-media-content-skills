import json

from conftest import FIXTURES, load_script, run_script

SKILL, SCRIPT = "social-repurpose-blog", "blog_to_outline.py"
bo = load_script(SKILL, SCRIPT)


def test_markdown_post():
    r = bo.extract((FIXTURES / "blog-post.md").read_text(encoding="utf-8"))
    assert r["format"] == "markdown"
    assert r["title"] == "How small shops in Dhaka can double repeat orders"
    assert r["headings"] == ["Send a thank-you within 24 hours", "Offer a reason to come back", "Track what works"]
    assert any("64%" in s for s in r["stats"])
    assert any("৳50" in s for s in r["stats"])
    assert r["quotables"][0] == "Your second sale is cheaper than your first."
    assert {lk["url"] for lk in r["links"]} == {"https://example.com/guide", "https://example.com/template"}
    assert not any("code is ignored" in s for s in r["key_sentences"] + r["stats"])
    assert r["plan"]["carousel"][0].startswith("Cover: How small shops")
    assert len(r["plan"]["carousel"]) == 5
    assert "64%" in r["plan"]["linkedin_post"]["hook"]


def test_html_bangla_post():
    r = bo.extract((FIXTURES / "blog-post.html").read_text(encoding="utf-8"))
    assert r["format"] == "html"
    assert r["title"].startswith("ফেসবুক পেজে")
    assert r["headings"] == ["দাম পোস্টেই লিখুন", "Reply within an hour"]
    assert any("৭০%" in s for s in r["stats"])
    assert "ক্রেতা অপেক্ষা করে না।" in r["quotables"]
    assert r["links"] == [{"text": "our reply guide", "url": "https://example.com/reply"}]
    text = json.dumps(r, ensure_ascii=False)
    assert "ignore me" not in text and "Home About" not in text and "Copyright" not in text


def test_bangla_sentence_split():
    s = bo.sentences(["প্রথম বাক্য। দ্বিতীয় বাক্য। Third one."])
    assert [x[2] for x in s] == ["প্রথম বাক্য।", "দ্বিতীয় বাক্য।", "Third one."]


def test_title_fallback_to_html_title():
    r = bo.extract("<html><head><title>Only title</title></head><body><p>Short.</p></body></html>")
    assert r["title"] == "Only title"


def test_cli(tmp_path):
    md = run_script(SKILL, SCRIPT, str(FIXTURES / "blog-post.md"))
    assert md.returncode == 0 and "## Repurposing plan" in md.stdout and "Carousel:" in md.stdout
    js = run_script(SKILL, SCRIPT, str(FIXTURES / "blog-post.html"), "--json", "--top", "2")
    data = json.loads(js.stdout)
    assert js.returncode == 0 and len(data["key_sentences"]) <= 2
    empty = run_script(SKILL, SCRIPT, "-", stdin="ok")
    assert empty.returncode == 1
    assert run_script(SKILL, SCRIPT, str(tmp_path / "missing.md")).returncode == 2
