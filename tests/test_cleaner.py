import subprocess
from pathlib import Path

import pytest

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


def test_cleaner_does_not_follow_junctions(tmp_path):
    target = tmp_path / "target"
    target.mkdir()
    (target / "keep.txt").write_text("keep", encoding="utf-8")

    root = tmp_path / "cache"
    root.mkdir()
    link = root / "link"
    completed = subprocess.run(
        ["cmd.exe", "/c", "mklink", "/J", str(link), str(target)],
        capture_output=True,
        text=True,
    )
    if completed.returncode != 0:
        pytest.skip("no se pudo crear la union")

    category = CleanCategory("test", "Test", "", [str(root)])
    clean(category)

    assert (target / "keep.txt").exists()


def test_cleaner_keeps_its_own_runtime_folder(monkeypatch, tmp_path):
    import sys

    runtime = tmp_path / "_MEI12345"
    runtime.mkdir()
    (runtime / "python313.dll").write_text("dll", encoding="utf-8")
    (tmp_path / "other.txt").write_text("x", encoding="utf-8")

    monkeypatch.setattr(sys, "_MEIPASS", str(runtime), raising=False)

    category = CleanCategory("test", "Test", "", [str(tmp_path)])
    result = clean(category)

    assert (runtime / "python313.dll").exists()
    assert not (tmp_path / "other.txt").exists()
    assert any("CeroRastro" in failure for failure in result.failed)


def test_measure_does_not_count_own_runtime(monkeypatch, tmp_path):
    import sys

    runtime = tmp_path / "_MEI12345"
    runtime.mkdir()
    (runtime / "big.bin").write_bytes(b"x" * 500)
    (tmp_path / "other.txt").write_text("x" * 10, encoding="utf-8")

    monkeypatch.setattr(sys, "_MEIPASS", str(runtime), raising=False)

    category = CleanCategory("test", "Test", "", [str(tmp_path)])

    assert measure(category) == 10


def test_cleaner_refuses_root_junction(tmp_path):
    target = tmp_path / "target"
    target.mkdir()
    (target / "keep.txt").write_text("keep", encoding="utf-8")

    root = tmp_path / "cache"
    completed = subprocess.run(
        ["cmd.exe", "/c", "mklink", "/J", str(root), str(target)],
        capture_output=True,
        text=True,
    )
    if completed.returncode != 0:
        pytest.skip("no se pudo crear la union")

    category = CleanCategory("test", "Test", "", [str(root)])
    result = clean(category)

    assert (target / "keep.txt").exists()
    assert result.failed
