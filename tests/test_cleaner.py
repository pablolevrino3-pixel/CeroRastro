from pathlib import Path

from core.cleaner import CleanCategory, build_categories, clean, measure


def test_measure_sums_all_files(tmp_path):
    (tmp_path / "a.txt").write_bytes(b"x" * 100)
    sub = tmp_path / "sub"
    sub.mkdir()
    (sub / "b.bin").write_bytes(b"y" * 200)

    category = CleanCategory("test", "Test", "", [str(tmp_path)])

    assert measure(category) == 300


def test_clean_removes_contents_but_keeps_root(tmp_path):
    (tmp_path / "a.txt").write_bytes(b"x" * 100)
    sub = tmp_path / "sub"
    sub.mkdir()
    (sub / "b.bin").write_bytes(b"y" * 200)

    category = CleanCategory("test", "Test", "", [str(tmp_path)])
    result = clean(category)

    assert result.freed_bytes == 300
    assert result.failed == []
    assert tmp_path.exists()
    assert list(tmp_path.iterdir()) == []


def test_locked_file_is_reported_and_kept(monkeypatch, tmp_path):
    locked = tmp_path / "locked.txt"
    locked.write_text("x", encoding="utf-8")

    def raise_permission(*args, **kwargs):
        raise PermissionError("locked")

    monkeypatch.setattr("core.cleaner.os.remove", raise_permission)

    category = CleanCategory("test", "Test", "", [str(tmp_path)])
    result = clean(category)

    assert result.failed
    assert locked.exists()


def test_recycle_bin_and_dns_are_special_categories():
    categories = {category.key: category for category in build_categories()}

    assert categories["recyclebin"].special == "recyclebin"
    assert categories["dns"].special == "dns"


def test_build_categories_contains_expected_keys():
    keys = {category.key for category in build_categories()}

    assert {
        "user_temp",
        "windows_temp",
        "browser_cache",
        "recyclebin",
        "thumbnails",
        "crash_dumps",
        "dns",
    } <= keys


def test_measure_ignores_missing_paths(tmp_path):
    category = CleanCategory(
        "test", "Test", "", [str(tmp_path / "missing"), str(tmp_path)]
    )

    assert measure(category) == 0
