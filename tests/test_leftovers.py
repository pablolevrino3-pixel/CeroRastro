from pathlib import Path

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
