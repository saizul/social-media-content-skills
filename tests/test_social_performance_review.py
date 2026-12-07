import json

import pytest

from conftest import FIXTURES, load_script, run_script

SKILL, SCRIPT = "social-performance-review", "performance_review.py"
pr = load_script(SKILL, SCRIPT)


def test_column_mapping():
    cols = pr.map_columns(
        ["Post ID", "Publish time", "Post type", "Reach", "Reactions", "Comments", "Shares", "Saves", "Link clicks"]
    )
    assert cols["date"] == "Publish time" and cols["type"] == "Post type" and cols["clicks"] == "Link clicks"
    assert cols["link"] == "Post ID"
    li = pr.map_columns(["Post title", "Date", "Impressions", "Likes", "Reposts"])
    assert li["reactions"] == "Likes" and li["shares"] == "Reposts" and li["text"] == "Post title"


def test_numbers_and_dates():
    assert pr.parse_number("1,234") == 1234 and pr.parse_number("1.5K") == 1500 and pr.parse_number("--") == 0
    assert pr.parse_number("12%") == 12 and pr.parse_number("abc") == 0
    assert pr.parse_date("11/03/2026 20:15").day == 3
    assert pr.parse_date("03/11/2026 20:15", dayfirst=True).month == 11
    assert pr.parse_date("2026-11-03T20:15:00+06:00").hour == 20
    assert pr.parse_date("Nov 3, 2026 8:15 PM").hour == 20
    assert pr.parse_date("") is None and pr.parse_date("someday") is None


def test_meta_export():
    posts = pr.read_posts((FIXTURES / "meta-export.csv").read_text(), "facebook")
    assert len(posts) == 7
    first = posts[0]
    assert first["engagement"] == 250 and first["engagement_rate"] == 6.25 and first["denominator"] == "reach"
    assert first["weekday"] == "Tue" and first["hour"] == 20 and first["type"] == "photos"
    assert posts[-1]["engagement_rate"] is None
    r = pr.review(posts)
    assert r["posts"] == 7 and r["rated_posts"] == 6
    assert r["top"][0]["text"].startswith("How we bake sourdough")
    assert r["bottom"][0]["text"] in ("Weekend opening hours", "Price list November")
    types = {x["type"]: x for x in r["by_type"]}
    assert types["reels"]["avg_engagement_rate"] > types["photos"]["avg_engagement_rate"]
    recs = " ".join(r["recommendations"])
    assert "reels posts average" in recs and "photos" in recs
    assert "not rated" in recs and "early signals" in recs


def test_linkedin_export_with_preamble_row():
    posts = pr.read_posts((FIXTURES / "linkedin-export.csv").read_text(), "linkedin")
    assert len(posts) == 3
    assert posts[0]["denominator"] == "impressions" and posts[0]["engagement"] == 108
    assert posts[0]["hour"] is None and posts[0]["platform"] == "linkedin"
    assert posts[0]["clicks"] == 60


def test_no_metrics_raises():
    with pytest.raises(ValueError):
        pr.read_posts("name,colour\na,b\n")


def test_views_denominator():
    posts = pr.read_posts("Video title,Date,Video views,Likes,Comments,Shares\nClip,2026-11-03,1000,50,5,5\n", "tiktok")
    assert posts[0]["denominator"] == "views" and posts[0]["engagement_rate"] == 6.0


def test_cli_multiple_files():
    r = run_script(
        SKILL,
        SCRIPT,
        f"facebook={FIXTURES / 'meta-export.csv'}",
        f"linkedin={FIXTURES / 'linkedin-export.csv'}",
        "--json",
    )
    assert r.returncode == 0
    data = json.loads(r.stdout)
    assert data["posts"] == 10 and {x["platform"] for x in data["by_platform"]} == {"facebook", "linkedin"}
    md = run_script(SKILL, SCRIPT, str(FIXTURES / "meta-export.csv"), "--platform", "instagram")
    assert md.stdout.startswith("# Social media performance review") and "## Recommendations" in md.stdout
    assert "| instagram |" in md.stdout


def test_cli_errors(tmp_path):
    assert run_script(SKILL, SCRIPT, str(tmp_path / "none.csv")).returncode == 2
    bad = tmp_path / "bad.csv"
    bad.write_text("name,colour\na,b\n")
    assert run_script(SKILL, SCRIPT, str(bad)).returncode == 2
    empty = tmp_path / "empty.csv"
    empty.write_text("Title,Date,Reach,Likes\nA,2026-11-03,,4\n")
    assert run_script(SKILL, SCRIPT, str(empty)).returncode == 1
