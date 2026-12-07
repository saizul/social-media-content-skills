import json

from conftest import load_script, run_script

SKILL, SCRIPT = "social-post-writer", "post_lint.py"
pl = load_script(SKILL, SCRIPT)


def checks(text, platform):
    return {f["check"] for f in pl.lint(text, platform)["findings"]}


GOOD = "Three ways to keep bread fresh for a week.\n\nWrap it in cloth, freeze slices, and never refrigerate it.\n\nSave this for your next bake. #homebaking #breadtips"


def test_clean_post():
    r = pl.lint(GOOD, "instagram")
    assert r["findings"] == []
    assert r["stats"]["hashtags"] == 2 and r["stats"]["script"] == "english"


def test_length_limit():
    assert "length" in checks("Save this. " + "a" * 2300, "instagram")
    assert "length" not in checks("Save this. " + "a" * 2300, "linkedin")
    assert "length" in checks("Save this. " + "a" * 3100, "linkedin")


def test_hook_truncation():
    long_hook = "This is a very long opening line " * 5 + "\nSave this."
    assert "hook" in checks(long_hook, "instagram")
    assert "hook" not in checks(long_hook, "linkedin")


def test_hashtags():
    many = "Save this.\n" + " ".join(f"#tag{i}" for i in range(31))
    r = pl.lint(many, "instagram")
    assert any(f["check"] == "hashtags" and f["severity"] == "high" for f in r["findings"])
    some = "Save this.\n" + " ".join(f"#tag{i}" for i in range(8))
    assert any(f["check"] == "hashtags" and f["severity"] == "low" for f in pl.lint(some, "linkedin")["findings"])
    dupes = "Save this. #Dhaka #dhaka"
    assert any("duplicate" in f["message"] for f in pl.lint(dupes, "facebook")["findings"])


def test_bangla_hashtags_and_script():
    r = pl.lint("ঈদের অর্ডার নেওয়া শুরু। ইনবক্স করুন। #ঈদ_অফার", "facebook")
    assert r["stats"]["hashtags"] == 1 and r["stats"]["script"] == "bangla"
    assert r["findings"] == []


def test_links_not_clickable_on_instagram():
    text = "New menu is live. Order at https://example.com/menu"
    assert "link" in checks(text, "instagram")
    assert "link" in checks(text, "tiktok")
    assert "link" not in checks(text, "facebook")


def test_placeholders():
    found = pl.lint("Hi {name}, order now at [link]. TODO add price", "facebook")["findings"]
    assert sum(f["check"] == "placeholder" for f in found) == 3


def test_caps_and_exclamations():
    assert "caps" in checks("HUGE SALE TODAY ONLY order now", "facebook")
    assert "caps" not in checks("Read our HTML and JSON guide, order now", "facebook")
    assert "tone" in checks("Order now!!!!", "facebook")


def test_engagement_bait():
    assert "engagement-bait" in checks("Comment YES if you want the recipe", "facebook")
    assert "engagement-bait" in checks("Tag 3 friends who love cake and order", "instagram")
    assert "engagement-bait" in checks("Share if you agree. Follow us", "facebook")
    assert "engagement-bait" in checks("৩ জন বন্ধুকে ট্যাগ করুন এবং অর্ডার করুন", "facebook")
    assert "engagement-bait" not in checks("What is your favourite cake? Tell us in the comments.", "facebook")


def test_missing_cta():
    assert "cta" in checks("A quiet morning at the bakery.", "instagram")
    assert "cta" not in checks("সকালের রুটি তৈরি। অর্ডার করতে মেসেজ দিন।", "facebook")


def test_empty():
    assert pl.lint("   ", "instagram")["findings"][0]["check"] == "empty"


def test_cli(tmp_path):
    f = tmp_path / "post.txt"
    f.write_text(GOOD, encoding="utf-8")
    ok = run_script(SKILL, SCRIPT, str(f), "--platform", "instagram")
    assert ok.returncode == 0 and "no findings" in ok.stdout
    bad = run_script(
        SKILL, SCRIPT, "-", "--platform", "instagram", "--json", stdin="Comment YES at https://example.com"
    )
    data = json.loads(bad.stdout)
    assert bad.returncode == 1 and data["platform"] == "instagram"
    low_only = run_script(SKILL, SCRIPT, "-", "--platform", "facebook", stdin="A quiet morning.")
    assert low_only.returncode == 0 and "[LOW] cta" in low_only.stdout
    strict = run_script(SKILL, SCRIPT, "-", "--platform", "facebook", "--fail-on", "low", stdin="A quiet morning.")
    assert strict.returncode == 1
    assert run_script(SKILL, SCRIPT, str(tmp_path / "missing.txt"), "--platform", "facebook").returncode == 2
