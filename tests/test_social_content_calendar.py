import csv
import io
import json

import pytest

from conftest import FIXTURES, load_script, run_script

SKILL, SCRIPT = "social-content-calendar", "calendar_builder.py"
cb = load_script(SKILL, SCRIPT)


def test_parse_platforms():
    assert cb.parse_platforms("facebook:4, instagram:3") == {"facebook": 4, "instagram": 3}
    with pytest.raises(ValueError):
        cb.parse_platforms("facebook")
    with pytest.raises(ValueError):
        cb.parse_platforms("facebook:0")
    with pytest.raises(ValueError):
        cb.parse_platforms("")


def test_parse_month():
    assert cb.parse_month("2026-12") == (2026, 12)
    with pytest.raises(ValueError):
        cb.parse_month("12-2026")


def test_post_counts_and_balanced_pillars():
    rows = cb.build(2026, 11, {"facebook": 4, "linkedin": 2}, ["tips", "product", "behind the scenes"], [])
    fb = [r for r in rows if r["platform"] == "facebook"]
    li = [r for r in rows if r["platform"] == "linkedin"]
    # November 2026 has 30 days: about 4.3 weeks
    assert 15 <= len(fb) <= 19
    assert 7 <= len(li) <= 10
    counts = cb.pillar_counts(rows)["facebook"]
    assert max(counts.values()) - min(counts.values()) <= 1
    assert all(r["date"].startswith("2026-11") for r in rows)
    assert rows == sorted(rows, key=lambda r: (r["date"], r["time"], r["platform"]))
    # no platform posts twice on one day
    assert len({r["date"] for r in fb}) == len(fb)


def test_preferred_days_used():
    rows = cb.build(2026, 11, {"linkedin": 1}, ["a"], [])
    # LinkedIn prefers Tuesday when the week has one
    full_weeks = [r for r in rows if r["weekday"] == "Tue"]
    assert len(full_weeks) >= 3


def test_events_pinned_and_filtered():
    events = cb.read_events((FIXTURES / "events.csv").read_text(), 2026, 12)
    assert [e["name"] for e in events] == ["Victory Day", "Christmas"]
    rows = cb.build(2026, 12, {"facebook": 3, "instagram": 2}, ["tips", "offers"], events)
    victory = [r for r in rows if r["date"] == "2026-12-16"]
    assert {r["platform"] for r in victory} == {"facebook", "instagram"}
    assert all(r["pillar"] == "event" and r["event"] == "Victory Day" for r in victory)
    with pytest.raises(ValueError):
        cb.read_events("16/12/2026,Victory Day\n", 2026, 12)


def test_unknown_platform_gets_defaults():
    rows = cb.build(2026, 11, {"threads": 2}, ["a", "b"], [])
    assert rows and all(r["time"] == "20:00" and r["format"] == "post" for r in rows)


def test_cli_csv_json_markdown(tmp_path):
    r = run_script(
        SKILL,
        SCRIPT,
        "--month",
        "2026-12",
        "--platforms",
        "facebook:4,tiktok:3",
        "--pillars",
        "tips,offers,stories",
        "--events",
        str(FIXTURES / "events.csv"),
        "--format",
        "csv",
    )
    assert r.returncode == 0
    rows = list(csv.DictReader(io.StringIO(r.stdout)))
    assert rows[0].keys() >= {"date", "platform", "pillar", "status"}
    assert any(x["event"] == "Victory Day" for x in rows)
    j = run_script(SKILL, SCRIPT, "--month", "2026-12", "--platforms", "facebook:2", "--pillars", "a", "--json")
    data = json.loads(j.stdout)
    assert data["month"] == "2026-12" and data["pillar_counts"]["facebook"]["a"] == len(data["posts"])
    md = run_script(SKILL, SCRIPT, "--month", "2026-12", "--platforms", "instagram:3", "--pillars", "a,b")
    assert md.stdout.startswith("# Content calendar 2026-12") and "Posts per pillar" in md.stdout
    out = tmp_path / "cal.csv"
    w = run_script(
        SKILL,
        SCRIPT,
        "--month",
        "2026-12",
        "--platforms",
        "instagram:3",
        "--pillars",
        "a",
        "--format",
        "csv",
        "--out",
        str(out),
    )
    assert w.returncode == 0 and out.read_text().startswith("date,weekday")


def test_cli_errors():
    assert (
        run_script(SKILL, SCRIPT, "--month", "2026/12", "--platforms", "facebook:2", "--pillars", "a").returncode == 2
    )
    assert (
        run_script(SKILL, SCRIPT, "--month", "2026-12", "--platforms", "facebook:2", "--pillars", " , ").returncode == 2
    )
    assert (
        run_script(
            SKILL, SCRIPT, "--month", "2026-12", "--platforms", "facebook:2", "--pillars", "a", "--events", "/nope.csv"
        ).returncode
        == 2
    )
