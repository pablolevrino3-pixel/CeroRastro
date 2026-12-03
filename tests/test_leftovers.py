import shutil
import uuid
import winreg
from pathlib import Path

import pytest

from core.leftovers import _scan_path_entries, scan_leftovers
from core.models import InstalledProgram


def test_matching_appdata_folder_is_detected(tmp_path):
    root = tmp_path / "Local"
    root.mkdir()
    (root / "Foo App").mkdir()

    program = InstalledProgram(name="Foo App")
    items = scan_leftovers(program, search_roots=[root], include_system=False)

    assert any(item.kind == "folder" and item.path.endswith("Foo App") for item in items)


def test_generic_folder_is_not_detected(tmp_path):
    root = tmp_path / "Local"
    root.mkdir()
    (root / "Update").mkdir()
    (root / "Temp").mkdir()

    program = InstalledProgram(name="Update")
    items = scan_leftovers(program, search_roots=[root], include_system=False)

    assert items == []


def test_install_location_is_included(tmp_path):
    install = tmp_path / "Programs" / "Foo App"
    install.mkdir(parents=True)

    program = InstalledProgram(name="Foo App", install_location=str(install))
    items = scan_leftovers(program, search_roots=[], include_system=False)

    assert any(item.kind == "folder" and item.path == str(install) for item in items)


def test_duplicate_paths_are_removed(tmp_path):
    root = tmp_path / "Local"
    root.mkdir()
    install = root / "Foo App"
    install.mkdir()

    program = InstalledProgram(name="Foo App", install_location=str(install))
    items = scan_leftovers(program, search_roots=[root], include_system=False)

    paths = [item.path.casefold() for item in items]
    assert paths.count(str(install).casefold()) == 1


def test_folder_size_is_computed(tmp_path):
    root = tmp_path / "Local"
    root.mkdir()
    folder = root / "Foo App"
    folder.mkdir()
    (folder / "data.bin").write_bytes(b"x" * 1024)

    program = InstalledProgram(name="Foo App")
    items = scan_leftovers(program, search_roots=[root], include_system=False)

    folder_item = next(item for item in items if item.path.endswith("Foo App"))
    assert folder_item.size_bytes >= 1024


def test_microsoft_folder_is_never_included(tmp_path):
    root = tmp_path / "Local"
    microsoft = root / "Microsoft" / "Foo App"
    microsoft.mkdir(parents=True)

    program = InstalledProgram(name="Foo App")
    items = scan_leftovers(program, search_roots=[root], include_system=False)

    assert items == []


def test_program_without_name_returns_empty(tmp_path):
    program = InstalledProgram(name="")
    items = scan_leftovers(program, search_roots=[tmp_path], include_system=False)

    assert items == []

def test_install_location_is_inferred_from_uninstall_string(tmp_path):
    install = tmp_path / "Programs" / "Foo App"
    install.mkdir(parents=True)
    uninstaller = install / "uninstall.exe"
    uninstaller.write_text("", encoding="utf-8")

    program = InstalledProgram(
        name="Foo App", uninstall_string=f'"{uninstaller}" /S'
    )
    items = scan_leftovers(program, search_roots=[], include_system=False)

    assert any(item.kind == "folder" and item.path == str(install) for item in items)


def test_install_location_is_inferred_without_quotes(tmp_path):
    install = tmp_path / "Foo App"
    install.mkdir()
    uninstaller = install / "uninstall.exe"
    uninstaller.write_text("", encoding="utf-8")

    program = InstalledProgram(name="Foo App", uninstall_string=f"{uninstaller} /S")
    items = scan_leftovers(program, search_roots=[], include_system=False)

    assert any(item.kind == "folder" and item.path == str(install) for item in items)


def test_msi_uninstaller_does_not_infer_system32():
    program = InstalledProgram(
        name="Foo", uninstall_string="MsiExec.exe /X{AC76BA86-7AD7-1033-7B44-AC0F074E4100}"
    )
    items = scan_leftovers(program, search_roots=[], include_system=False)

    assert all("System32" not in item.path for item in items)

def test_folder_extending_program_name_is_detected(tmp_path):
    root = tmp_path / "Local"
    root.mkdir()
    (root / "Foo App Data").mkdir()

    program = InstalledProgram(name="Foo App")
    items = scan_leftovers(program, search_roots=[root], include_system=False)

    assert any(item.path.endswith("Foo App Data") for item in items)


def test_docker_vendor_folder_is_detected(tmp_path):
    root = tmp_path / "Local"
    root.mkdir()
    (root / "Docker").mkdir()

    program = InstalledProgram(name="Docker Desktop")
    items = scan_leftovers(program, search_roots=[root], include_system=False)

    assert any(item.path.endswith("Docker") for item in items)


def test_docker_alias_folders_are_detected(tmp_path):
    root = tmp_path / "Local"
    root.mkdir()
    for name in ("Docker", "docker-secrets-engine", ".docker"):
        (root / name).mkdir()

    program = InstalledProgram(name="Docker Desktop")
    items = scan_leftovers(program, search_roots=[root], include_system=False)

    names = {Path(item.path).name for item in items if item.kind == "folder"}
    assert {"Docker", "docker-secrets-engine", ".docker"} <= names


def test_vendor_root_only_selects_the_installed_version(tmp_path):
    root = tmp_path / "Documents"
    vendor = root / "Sports Interactive"
    vendor.mkdir(parents=True)
    (vendor / "Football Manager 27").mkdir()
    (vendor / "Football Manager 2023").mkdir()

    program = InstalledProgram(name="Football Manager 27")
    items = scan_leftovers(program, search_roots=[root], include_system=False)

    names = {Path(item.path).name for item in items if item.kind == "folder"}
    assert "Football Manager 27" in names
    assert "Football Manager 2023" not in names


def test_vendor_root_with_only_one_product_is_removed_whole(tmp_path):
    root = tmp_path / "LocalLow"
    vendor = root / "Sports Interactive"
    vendor.mkdir(parents=True)
    (vendor / "Football Manager 27").mkdir()

    program = InstalledProgram(name="Football Manager 27")
    items = scan_leftovers(program, search_roots=[root], include_system=False)

    assert any(Path(item.path) == vendor for item in items)


def test_short_program_name_does_not_match_longer_folder(tmp_path):
    root = tmp_path / "Local"
    root.mkdir()
    (root / "Foo App").mkdir()

    program = InstalledProgram(name="Foo")
    items = scan_leftovers(program, search_roots=[root], include_system=False)

    assert items == []


def test_single_word_vendor_root_is_not_matched(tmp_path):
    root = tmp_path / "Local"
    root.mkdir()
    (root / "Opera Software").mkdir()

    program = InstalledProgram(name="Opera")
    items = scan_leftovers(program, search_roots=[root], include_system=False)

    assert items == []


def test_uninstall_key_is_included_when_requested():
    key_name = f"CeroRastroTest_{uuid.uuid4().hex}"
    key_path = (
        rf"Software\Microsoft\Windows\CurrentVersion\Uninstall\{key_name}"
    )
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, key_path) as key:
        winreg.SetValueEx(key, "DisplayName", 0, winreg.REG_SZ, "CeroRastroTest")

    try:
        program = InstalledProgram(
            name="CeroRastroTest", hive="HKCU", key_name=key_name
        )
        items = scan_leftovers(
            program,
            search_roots=[],
            include_system=False,
            include_uninstall_key=True,
        )

        assert any(
            item.kind == "registry" and key_name in item.path for item in items
        )
    finally:
        winreg.DeleteKey(winreg.HKEY_CURRENT_USER, key_path)


def test_uninstall_key_is_not_included_by_default():
    key_name = f"CeroRastroTest_{uuid.uuid4().hex}"
    key_path = (
        rf"Software\Microsoft\Windows\CurrentVersion\Uninstall\{key_name}"
    )
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, key_path):
        pass

    try:
        program = InstalledProgram(
            name="CeroRastroTest", hive="HKCU", key_name=key_name
        )
        items = scan_leftovers(program, search_roots=[], include_system=False)

        assert not any(item.kind == "registry" for item in items)
    finally:
        winreg.DeleteKey(winreg.HKEY_CURRENT_USER, key_path)


def test_install_location_outside_allowed_roots_is_included():
    base = Path(r"C:\Users\Public") / f"CeroRastroTest_{uuid.uuid4().hex}"
    install = base / "Foo"
    try:
        install.mkdir(parents=True)
    except OSError:
        pytest.skip("no se pudo crear la carpeta de prueba")

    try:
        program = InstalledProgram(name="Foo", install_location=str(install))
        items = scan_leftovers(program, search_roots=[], include_system=False)

        assert any(
            item.kind == "folder" and item.path == str(install) for item in items
        )
    finally:
        shutil.rmtree(base, ignore_errors=True)


def test_excluded_install_location_is_not_re_added_from_search_root(tmp_path):
    root = tmp_path / "Programs"
    install = root / "Foo App"
    install.mkdir(parents=True)

    program = InstalledProgram(name="Foo App", install_location=str(install))
    items = scan_leftovers(
        program,
        search_roots=[root],
        include_system=False,
        include_install_location=False,
    )

    assert not any(
        item.kind == "folder" and Path(item.path) == install for item in items
    )


def test_install_location_can_be_excluded(tmp_path):
    install = tmp_path / "Programs" / "Foo App"
    install.mkdir(parents=True)

    program = InstalledProgram(name="Foo App", install_location=str(install))
    items = scan_leftovers(
        program,
        search_roots=[],
        include_system=False,
        include_install_location=False,
    )

    assert items == []


def test_vendor_registry_root_is_detected(monkeypatch):
    from core import leftovers as leftovers_module

    def fake_children(_root, path, _view):
        if path.casefold() == "software":
            return ["Sports Interactive"]
        if path.casefold() == r"software\sports interactive":
            return ["Football Manager 27"]
        return []

    monkeypatch.setattr(leftovers_module, "_registry_children", fake_children)
    items = []
    leftovers_module._scan_registry(
        InstalledProgram(name="Football Manager 27"), items, set()
    )

    assert any(
        item.kind == "registry"
        and item.path.endswith("Sports Interactive")
        for item in items
    )


def test_vendor_registry_keeps_only_the_matching_version(monkeypatch):
    from core import leftovers as leftovers_module

    def fake_children(_root, path, _view):
        if path.casefold() == "software":
            return ["Sports Interactive"]
        if path.casefold() == r"software\sports interactive":
            return ["Football Manager 27", "Football Manager 2023"]
        return []

    monkeypatch.setattr(leftovers_module, "_registry_children", fake_children)
    items = []
    leftovers_module._scan_registry(
        InstalledProgram(name="Football Manager 27"), items, set()
    )

    paths = [item.path for item in items]
    assert any(path.endswith(r"Sports Interactive\Football Manager 27") for path in paths)
    assert not any("Football Manager 2023" in path for path in paths)


def test_tiktok_registry_key_is_detected(monkeypatch):
    from core import leftovers as leftovers_module

    def fake_children(_root, path, _view):
        if path.casefold() == "software":
            return ["tiktoklivestudio"]
        return []

    monkeypatch.setattr(leftovers_module, "_registry_children", fake_children)
    items = []
    leftovers_module._scan_registry(
        InstalledProgram(name="TikTok LIVE Studio"), items, set()
    )

    assert any(
        item.kind == "registry" and item.path.endswith("tiktoklivestudio")
        for item in items
    )


def test_tiktok_folder_of_another_app_is_not_matched(tmp_path):
    root = tmp_path / "Local"
    root.mkdir()
    (root / "TikTok").mkdir()

    program = InstalledProgram(name="TikTok LIVE Studio")
    items = scan_leftovers(program, search_roots=[root], include_system=False)

    assert items == []


def test_docker_firewall_rule_is_detected(monkeypatch):
    from core import leftovers as leftovers_module

    monkeypatch.setattr(
        leftovers_module,
        "_run_powershell",
        lambda _script: [
            {"Name": "{rule-1}", "DisplayName": "Docker Desktop Backend"},
            {"Name": "{rule-2}", "DisplayName": "Otra regla del sistema"},
        ],
    )
    items = []
    leftovers_module._scan_firewall_rules(
        InstalledProgram(name="Docker Desktop"), items, set()
    )

    assert [item.path for item in items] == ["{rule-1}"]
    assert items[0].kind == "firewall"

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
        "core.leftovers.PATH_SCOPES",
        {scope: (winreg.HKEY_CURRENT_USER, key_path, "PATH de prueba")},
    )
    return key_path, scope


def test_dead_path_entry_is_detected(monkeypatch):
    key_path, scope = _temporary_path_scope(
        monkeypatch, r"C:\CeroRastroNoExiste\Foo App;C:\Windows\System32"
    )
    try:
        items = []
        _scan_path_entries(InstalledProgram(name="Foo App"), items, set(), [])

        assert len(items) == 1
        assert items[0].kind == "path"
        assert items[0].path == r"C:\CeroRastroNoExiste\Foo App"
        assert items[0].scope == scope
    finally:
        winreg.DeleteKey(winreg.HKEY_CURRENT_USER, key_path)


def test_live_path_entry_is_not_detected(monkeypatch, tmp_path):
    live = tmp_path / "Foo App"
    live.mkdir()
    key_path, _scope = _temporary_path_scope(monkeypatch, str(live))
    try:
        items = []
        _scan_path_entries(InstalledProgram(name="Foo App"), items, set(), [])

        assert items == []
    finally:
        winreg.DeleteKey(winreg.HKEY_CURRENT_USER, key_path)


def test_protected_path_entry_is_not_detected(monkeypatch):
    key_path, _scope = _temporary_path_scope(monkeypatch, r"C:\Windows\System32")
    try:
        items = []
        _scan_path_entries(InstalledProgram(name="System32"), items, set(), [])

        assert items == []
    finally:
        winreg.DeleteKey(winreg.HKEY_CURRENT_USER, key_path)
