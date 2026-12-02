import os
from pathlib import Path

from core.safety import is_protected_registry, is_safe_path, normalize_name


def test_protected_windows_paths_are_rejected():
    assert is_safe_path(Path(r"C:\Windows\System32")) is False
    assert is_safe_path(Path(r"C:\Program Files")) is False
    assert is_safe_path(Path(r"C:\Program Files (x86)")) is False


def test_program_files_subfolder_is_allowed():
    assert is_safe_path(Path(r"C:\Program Files\Foo")) is True


def test_appdata_subfolder_is_allowed_but_microsoft_is_not():
    local = Path(os.environ["LOCALAPPDATA"])
    assert is_safe_path(local / "Foo") is True
    assert is_safe_path(local / "Microsoft" / "Foo") is False


def test_path_traversal_is_rejected():
    assert is_safe_path(Path(r"C:\Program Files\Foo\..\..\Windows")) is False


def test_documents_are_not_an_allowed_root():
    profile = Path(os.environ["USERPROFILE"])
    assert is_safe_path(profile / "Documents" / "foo.txt") is False


def test_desktop_shortcut_is_allowed():
    profile = Path(os.environ["USERPROFILE"])
    assert is_safe_path(profile / "Desktop" / "Foo.lnk") is True


def test_registry_protection():
    assert is_protected_registry(r"HKLM\SYSTEM\CurrentControlSet") is True
    assert is_protected_registry(r"HKLM\SOFTWARE\Microsoft\Windows") is True
    assert is_protected_registry(r"HKCU\Software\Foo") is False
    assert (
        is_protected_registry(
            r"HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\Foo"
        )
        is False
    )


def test_normalize_name_removes_noise():
    normalized = normalize_name("Foo App (x64) v1.2, Inc.")
    assert "foo app" in normalized
    assert "(" not in normalized
