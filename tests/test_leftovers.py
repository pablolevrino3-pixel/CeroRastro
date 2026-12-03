import shutil
import uuid
import winreg
from pathlib import Path

import pytest

from core.leftovers import scan_leftovers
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


def test_folder_that_is_prefix_of_program_is_not_matched(tmp_path):
    root = tmp_path / "Local"
    root.mkdir()
    (root / "Docker").mkdir()

    program = InstalledProgram(name="Docker Desktop")
    items = scan_leftovers(program, search_roots=[root], include_system=False)

    assert items == []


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
