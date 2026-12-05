import os
import shutil
import subprocess
import uuid
import winreg
from pathlib import Path

import pytest

from core.deleter import delete_items, delete_registry_key
from core.models import LeftoverItem


def test_delete_folder_permanently():
    folder = Path(os.environ["LOCALAPPDATA"]) / f"CeroRastroTest_{uuid.uuid4().hex}"
    folder.mkdir()
    (folder / "file.txt").write_text("data", encoding="utf-8")

    result = delete_items([LeftoverItem("folder", str(folder), 4, "prueba")])

    assert result.deleted == 1
    assert result.failed == []
    assert not folder.exists()


def test_protected_path_is_refused_and_remains():
    target = Path(r"C:\Windows\System32")

    result = delete_items([LeftoverItem("folder", str(target), 0, "protegido")])

    assert result.deleted == 0
    assert result.failed
    assert target.exists()


def test_delete_registry_key_removes_test_key():
    name = f"CeroRastroTest_{uuid.uuid4().hex}"
    key_path = rf"HKCU\Software\{name}"

    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, rf"Software\{name}") as key:
        winreg.SetValueEx(key, "x", 0, winreg.REG_SZ, "1")

    delete_registry_key(key_path)

    with pytest.raises(FileNotFoundError):
        winreg.OpenKey(winreg.HKEY_CURRENT_USER, rf"Software\{name}")


def test_protected_registry_key_is_refused():
    result = delete_items(
        [LeftoverItem("registry", r"HKLM\SYSTEM\CurrentControlSet", 0, "protegido")]
    )

    assert result.deleted == 0
    assert result.failed


def test_firewall_rule_is_deleted(monkeypatch):
    calls = []

    class Completed:
        returncode = 0
        stderr = ""
        stdout = ""

    def fake_run(args, **kwargs):
        calls.append(args)
        return Completed()

    monkeypatch.setattr("core.deleter.subprocess.run", fake_run)
    result = delete_items(
        [LeftoverItem("firewall", "{rule-1}", 0, "Regla de firewall")]
    )

    assert result.deleted == 1
    assert result.failed == []
    assert "Remove-NetFirewallRule" in calls[0][-1]


def test_locked_file_is_scheduled_for_reboot(monkeypatch, tmp_path):
    target = tmp_path / "locked.txt"
    target.write_text("x", encoding="utf-8")

    def raise_permission(*args, **kwargs):
        raise PermissionError("locked")

    monkeypatch.setattr("core.deleter.os.remove", raise_permission)
    monkeypatch.setattr("core.deleter._schedule_delete_on_reboot", lambda path: True)

    result = delete_items([LeftoverItem("file", str(target), 1, "bloqueado")])

    assert result.pending_reboot == [str(target)]
    assert result.deleted == 0


def test_junction_inside_folder_is_not_followed(tmp_path):
    target = tmp_path / "target"
    target.mkdir()
    (target / "keep.txt").write_text("keep", encoding="utf-8")

    victim = Path(os.environ["LOCALAPPDATA"]) / f"CeroRastroJunction_{uuid.uuid4().hex}"
    victim.mkdir()
    link = victim / "link"
    completed = subprocess.run(
        ["cmd.exe", "/c", "mklink", "/J", str(link), str(target)],
        capture_output=True,
        text=True,
    )
    if completed.returncode != 0:
        pytest.skip("no se pudo crear la union")

    result = delete_items([LeftoverItem("folder", str(victim), 0, "prueba")])

    assert result.deleted == 1
    assert (target / "keep.txt").exists()


def test_junction_is_removed_without_touching_its_target(tmp_path):
    target = tmp_path / "target"
    target.mkdir()
    (target / "keep.txt").write_text("keep", encoding="utf-8")
    link = tmp_path / "link"
    completed = subprocess.run(
        ["cmd.exe", "/c", "mklink", "/J", str(link), str(target)],
        capture_output=True,
        text=True,
    )
    if completed.returncode != 0:
        pytest.skip("no se pudo crear la union")

    result = delete_items([LeftoverItem("folder", str(link), 0, "prueba")])

    assert result.deleted == 1
    assert not link.exists()
    assert (target / "keep.txt").exists()


def test_folder_outside_allowed_roots_is_deleted_with_extra_root():
    base = Path(r"C:\Users\Public") / f"CeroRastroTest_{uuid.uuid4().hex}"
    folder = base / "Foo"
    try:
        folder.mkdir(parents=True)
    except OSError:
        pytest.skip("no se pudo crear la carpeta de prueba")
    (folder / "x.txt").write_text("x", encoding="utf-8")

    try:
        result = delete_items(
            [LeftoverItem("folder", str(folder), 1, "prueba")],
            extra_roots=(base,),
        )

        assert result.deleted == 1
        assert not folder.exists()
    finally:
        shutil.rmtree(base, ignore_errors=True)


def test_readonly_folder_is_deleted():
    import stat

    folder = Path(os.environ["LOCALAPPDATA"]) / f"CeroRastroRO_{uuid.uuid4().hex}"
    folder.mkdir()
    target = folder / "ro.txt"
    target.write_text("x", encoding="utf-8")
    os.chmod(target, stat.S_IREAD)

    result = delete_items([LeftoverItem("folder", str(folder), 0, "solo lectura")])

    assert result.deleted == 1
    assert not folder.exists()

def _temporary_path_scope(monkeypatch, value):
    name = f"CeroRastroPath_{uuid.uuid4().hex}"
    key_path = rf"Software\{name}"
    scope = rf"HKCU\{key_path}\Path"
    key = winreg.CreateKey(winreg.HKEY_CURRENT_USER, key_path)
    try:
        winreg.SetValueEx(key, "Path", 0, winreg.REG_EXPAND_SZ, value)
    finally:
        key.Close()
    monkeypatch.setattr(
        "core.deleter.PATH_SCOPES",
        {scope: (winreg.HKEY_CURRENT_USER, key_path, "PATH de prueba")},
    )
    monkeypatch.setattr("core.deleter._broadcast_environment_change", lambda: None)
    return key_path, scope


def _read_test_path(key_path):
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_READ) as key:
        return winreg.QueryValueEx(key, "Path")


def test_path_entry_is_removed_and_rest_is_preserved(monkeypatch):
    original = r"C:\Ghost\Foo App;C:\Windows\System32;%USERPROFILE%\bin"
    key_path, scope = _temporary_path_scope(monkeypatch, original)
    try:
        result = delete_items(
            [LeftoverItem("path", r"C:\Ghost\Foo App", 0, "muerta", scope=scope)]
        )

        assert result.deleted == 1
        assert result.failed == []
        value, kind = _read_test_path(key_path)
        assert value == r"C:\Windows\System32;%USERPROFILE%\bin"
        assert kind == winreg.REG_EXPAND_SZ
    finally:
        winreg.DeleteKey(winreg.HKEY_CURRENT_USER, key_path)


def test_path_entry_removes_only_one_duplicate(monkeypatch):
    entry = r"C:\Ghost\Foo App"
    key_path, scope = _temporary_path_scope(
        monkeypatch,
        f"{entry};C:\\Windows\\System32;{entry};%USERPROFILE%\\bin",
    )
    try:
        result = delete_items(
            [LeftoverItem("path", entry, 0, "muerta", scope=scope)]
        )

        assert result.deleted == 1
        assert result.failed == []
        value, kind = _read_test_path(key_path)
        assert value == f"C:\\Windows\\System32;{entry};%USERPROFILE%\\bin"
        assert kind == winreg.REG_EXPAND_SZ
    finally:
        winreg.DeleteKey(winreg.HKEY_CURRENT_USER, key_path)


def test_protected_path_entry_is_refused(monkeypatch):
    key_path, scope = _temporary_path_scope(monkeypatch, r"C:\Windows\System32")
    try:
        result = delete_items(
            [LeftoverItem("path", r"C:\Windows\System32", 0, "protegida", scope=scope)]
        )

        assert result.deleted == 0
        assert result.failed
        value, _kind = _read_test_path(key_path)
        assert value == r"C:\Windows\System32"
    finally:
        winreg.DeleteKey(winreg.HKEY_CURRENT_USER, key_path)


def test_unknown_path_scope_is_refused():
    result = delete_items(
        [
            LeftoverItem(
                "path",
                r"C:\Ghost\Foo App",
                0,
                "muerta",
                scope=r"HKCU\Environment\Path2",
            )
        ]
    )

    assert result.deleted == 0
    assert result.failed
