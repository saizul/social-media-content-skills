import json

from conftest import FIXTURES, load_script, run_script

SKILL, SCRIPT = "social-hashtag-research", "hashtag_tool.py"
ht = load_script(SKILL, SCRIPT)


def test_parse_count():
    assert ht.parse_count("2.1M") == 2_100_000
    assert ht.parse_count("12k") == 12_000
    assert ht.parse_count("1,234") == 1234
    assert ht.parse_count("৮৫০০০") == 85000
    assert ht.parse_count("") is None and ht.parse_count("lots") is None


def test_tiers():
    assert ht.tier(5_000_000) == "broad" and ht.tier(200_000) == "mid" and ht.tier(500) == "niche"
    assert ht.tier(None) == "unknown"


def test_analyse_fixture():
    lines = (FIXTURES / "hashtags.txt").read_text(encoding="utf-8").splitlines()
    r = ht.analyse(lines, ["#ExampleBakery"], "instagram")
    tags = {t["tag"]: t for t in r["tags"]}
    assert "#dhakafood" in r["duplicates"]
    assert "#2026" in r["invalid"] and "#eid!sale" in r["invalid"]
    assert tags["#DhakaFood"]["tier"] == "broad"
    assert tags["#ঢাকার_খাবার"]["tier"] == "niche" and tags["#ঢাকার_খাবার"]["bangla"]
    assert tags["#ExampleBakery"]["tier"] == "branded"
    assert "#mirpur" in tags and "#bakery" in tags
    rec = r["recommended"]
    assert len(rec) == 5 and rec[0] == "#ExampleBakery"
    assert sum(1 for t in rec if tags[t]["tier"] == "broad") <= 1
    assert rec.index("#homebakerdhaka") < rec.index("#cakeBD")


def test_platform_sizes_and_missing_branded():
    r = ht.analyse(["#a,10", "#b,20", "#c,30", "#d,40"], ["mybrand"], "linkedin")
    assert r["set_size"] == 3 and r["recommended"][0] == "#mybrand"
    assert ht.analyse(["#a", "#b"], [""], "facebook")["recommended"] == ["#a", "#b"]


def test_cli():
    r = run_script(SKILL, SCRIPT, str(FIXTURES / "hashtags.txt"), "--branded", "ExampleBakery", "--json")
    assert r.returncode == 1
    data = json.loads(r.stdout)
    assert data["platform"] == "instagram" and data["duplicates"]
    clean = run_script(SKILL, SCRIPT, "-", "--platform", "tiktok", stdin="#a\n#b\n")
    assert clean.returncode == 0 and "recommended set (4)" in clean.stdout
    assert run_script(SKILL, SCRIPT, "/nope.txt").returncode == 2
