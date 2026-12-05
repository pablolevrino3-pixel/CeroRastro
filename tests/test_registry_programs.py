from core.models import InstalledProgram
from core.registry_programs import (
    programs_signature,
    entry_to_program,
    format_size,
    list_installed_programs,
    parse_install_date,
)


def test_parse_install_date_formats_yyyymmdd():
    assert parse_install_date("20260131") == "31/01/2026"


def test_parse_install_date_handles_empty_and_invalid():
    assert parse_install_date("") == ""
    assert parse_install_date("nope") == "nope"


def test_format_size_uses_spanish_decimal_comma():
    assert format_size(2048) == "2,0 MB"
    assert format_size(1024 * 1024) == "1,0 GB"
    assert format_size(0) == "—"


def test_entry_to_program_reads_all_fields():
    values = {
        "DisplayName": "Foo App",
        "DisplayVersion": "1.2",
        "Publisher": "Foo Inc.",
        "InstallLocation": '"C:\\Program Files\\Foo"',
        "UninstallString": '"C:\\Program Files\\Foo\\uninstall.exe"',
        "EstimatedSize": 2048,
        "InstallDate": "20260131",
    }

    program = entry_to_program(values, "HKLM64", "Foo")

    assert program is not None
    assert program.name == "Foo App"
    assert program.version == "1.2"
    assert program.publisher == "Foo Inc."
    assert program.install_location == r"C:\Program Files\Foo"
    assert program.estimated_size_kb == 2048
    assert program.install_date == "31/01/2026"
    assert program.can_uninstall is True


def test_entry_to_program_skips_system_component():
    assert entry_to_program({"DisplayName": "Foo", "SystemComponent": 1}, "HKLM64", "Foo") is None


def test_entry_to_program_skips_noremove_entries():
    assert (
        entry_to_program(
            {"DisplayName": "Foo", "NoRemove": 1}, "HKLM64", "Foo"
        )
        is None
    )


def test_entry_to_program_skips_updates_and_child_entries():
    assert entry_to_program({"DisplayName": "Foo Update", "ReleaseType": "Update"}, "HKLM64", "Foo") is None
    assert entry_to_program({"DisplayName": "KB123", "ParentKeyName": "Windows"}, "HKLM64", "KB123") is None


def test_program_without_uninstall_string_is_listed_but_cannot_uninstall():
    program = entry_to_program({"DisplayName": "Foo"}, "HKLM64", "Foo")

    assert program is not None
    assert program.can_uninstall is False


def test_list_installed_programs_returns_programs():
    programs = list_installed_programs()

    assert isinstance(programs, list)
    assert programs, "la enumeración no devolvió ningún programa"
    assert all(isinstance(program, InstalledProgram) for program in programs)
    assert any(program.name.strip() for program in programs)

def test_programs_signature_detects_list_changes():
    first = InstalledProgram(name="Foo", version="1.0")
    same = InstalledProgram(name="Foo", version="1.0")
    other = InstalledProgram(name="Bar")

    assert programs_signature([first]) == programs_signature([same])
    assert programs_signature([first]) != programs_signature([first, other])
    assert programs_signature([first]) != programs_signature(
        [InstalledProgram(name="Foo", version="2.0")]
    )
