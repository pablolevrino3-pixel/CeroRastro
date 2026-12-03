import sys

from core.models import InstalledProgram
from core.uninstaller import (
    _prepare_arguments,
    build_uninstall_command,
    resolve_uninstall_command,
    run_uninstaller,
)


def test_quoted_path_with_spaces_is_preserved():
    command = '"C:\\Program Files\\Foo App\\uninstall.exe" /S'
    program = InstalledProgram(name="Foo App", uninstall_string=command)

    assert build_uninstall_command(program) == command


def test_missing_uninstall_string_returns_none():
    program = InstalledProgram(name="Foo App")

    assert build_uninstall_command(program) is None


def test_msi_repair_command_is_converted_to_uninstall():
    program = InstalledProgram(
        name="Foo App",
        uninstall_string="MsiExec.exe /I{AC76BA86-7AD7-1033-7B44-AC0F074E4100}",
    )

    assert (
        build_uninstall_command(program)
        == "MsiExec.exe /X{AC76BA86-7AD7-1033-7B44-AC0F074E4100}"
    )


def test_quiet_uninstall_string_is_used_as_fallback():
    program = InstalledProgram(
        name="Foo App", quiet_uninstall_string='"C:\\Foo\\uninstall.exe" /quiet'
    )

    assert build_uninstall_command(program) == '"C:\\Foo\\uninstall.exe" /quiet'


def test_msi_with_space_is_converted():
    program = InstalledProgram(
        name="Foo App",
        uninstall_string="MsiExec.exe /I {AC76BA86-7AD7-1033-7B44-AC0F074E4100}",
    )

    assert (
        build_uninstall_command(program)
        == "MsiExec.exe /X {AC76BA86-7AD7-1033-7B44-AC0F074E4100}"
    )


def test_missing_executable_returns_minus_one():
    program = InstalledProgram(
        name="Foo App", uninstall_string=r"C:\NoExiste\nope.exe /S"
    )

    assert run_uninstaller(program) == -1
    assert resolve_uninstall_command(program) is None


def test_run_uninstaller_returns_exit_code_and_ticks():
    program = InstalledProgram(
        name="Foo",
        uninstall_string=f'"{sys.executable}" -c "import sys; sys.exit(3)"',
    )
    ticks = []

    code = run_uninstaller(program, on_tick=lambda: ticks.append(1))

    assert code == 3
    assert ticks


def test_shell_interpreter_is_refused():
    program = InstalledProgram(name="Foo", uninstall_string="cmd.exe /c exit 3")

    assert run_uninstaller(program) == -1


def test_winget_gets_unattended_flags():
    arguments = _prepare_arguments(
        r"C:\Users\Foo\AppData\Local\Microsoft\WindowsApps\winget.EXE",
        ["uninstall", "--product-code", "OWASP.Amass"],
    )

    assert "--silent" in arguments
    assert "--accept-source-agreements" in arguments
    assert "--disable-interactivity" in arguments


def test_non_winget_arguments_are_not_changed():
    arguments = _prepare_arguments(
        r"C:\Program Files\Foo\uninstall.exe", ["/S"]
    )

    assert arguments == ["/S"]
