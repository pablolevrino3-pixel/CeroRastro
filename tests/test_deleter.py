import os
import uuid
import winreg
from pathlib import Path

import pytest

from core.deleter import delete_items, delete_registry_key
from core.models import LeftoverItem


def test_delete_folder_permanently(tmp_path):
    folder = Path(os.environ["LOCALAPPDATA"]) / f"CeroRastroTest_{uuid.uuid4().hex}"
    folder.mkdir()
    (folder / "file.txt").write_text("data", encoding="utf-8")

    result = delete_items([LeftoverItem("folder", str(folder), 4, "prueba")])

    assert result.deleted == 1
    assert result.failed == []
    assert not folder.exists()


def test_protected_path_is_refused_and_remains(tmp_path):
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
