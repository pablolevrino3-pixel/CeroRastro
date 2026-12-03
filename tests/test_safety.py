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


def test_system_subfolders_of_program_files_are_rejected():
    for name in (
        "Common Files",
        "WindowsApps",
        "Windows Defender",
        "Internet Explorer",
        "Windows NT",
        "Microsoft",
    ):
        assert is_safe_path(Path(r"C:\Program Files") / name) is False
        assert is_safe_path(Path(r"C:\Program Files") / name / "Sub") is False


def test_software_hive_root_is_protected():
    assert is_protected_registry(r"HKLM\SOFTWARE") is True
    assert is_protected_registry(r"HKCU\Software") is True


def test_desktop_only_allows_shortcuts():
    profile = Path(os.environ["USERPROFILE"])
    assert is_safe_path(profile / "Desktop" / "carpeta") is False
    assert is_safe_path(profile / "Desktop" / "Foo.lnk") is True


def test_registry_only_allows_software_hive():
    for key in (
        r"HKLM\HARDWARE",
        r"HKLM\COMPONENTS",
        r"HKLM\BCD00000000",
        r"HKCU\Control Panel",
        r"HKCU\Keyboard Layout",
        r"HKLM\SOFTWARE\WOW6432Node\Microsoft\Windows",
        r"HKCU\Software\Classes",
    ):
        assert is_protected_registry(key) is True


def test_protected_services_and_tasks():
    from core.safety import is_protected_service, is_protected_task

    assert is_protected_service("wuauserv") is True
    assert is_protected_service("WinDefend") is True
    assert is_protected_service("FooSvc") is False
    assert is_protected_task(r"\Microsoft\Windows\Defrag\ScheduledDefrag") is True
    assert is_protected_task(r"\Foo\Bar") is False


def test_winget_package_folder_is_allowed_but_not_its_parents():
    local = Path(os.environ["LOCALAPPDATA"])
    package = (
        local
        / "Microsoft"
        / "WinGet"
        / "Packages"
        / "OWASP.Amass_Microsoft.Winget.Source_8wekyb3d8bbwe"
    )

    assert is_safe_path(package) is True
    assert is_safe_path(package.parent) is False
    assert is_safe_path(package.parent.parent) is False
    assert is_safe_path(package / "subcarpeta") is False


def test_extra_root_allows_the_install_folder_but_not_the_root():
    assert is_safe_path(Path(r"C:\Games\Foo"), extra_roots=(Path(r"C:\Games"),))
    assert not is_safe_path(Path(r"C:\Games"), extra_roots=(Path(r"C:\Games"),))
    assert not is_safe_path(Path(r"C:\Games\Foo"))


def test_extra_root_does_not_override_system_protection():
    assert not is_safe_path(
        Path(r"C:\Windows\System32\foo"), extra_roots=(Path(r"C:\Windows"),)
    )
    assert not is_safe_path(
        Path(r"C:\Program Files\Common Files\foo"),
        extra_roots=(Path(r"C:\Program Files"),),
    )
