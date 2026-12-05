import os
from pathlib import Path

from core.commandline import resolve_executable


def test_bare_command_is_resolved_from_path(tmp_path, monkeypatch):
    executable = tmp_path / "winget.exe"
    executable.write_text("", encoding="utf-8")
    monkeypatch.setenv(
        "PATH", str(tmp_path) + os.pathsep + os.environ.get("PATH", "")
    )

    resolved = resolve_executable(
        ["winget", "uninstall", "--product-code", "OWASP.Amass"]
    )

    assert resolved is not None
    assert Path(resolved[0]).name.casefold() == "winget.exe"
    assert resolved[1] == ["uninstall", "--product-code", "OWASP.Amass"]


def test_shell_interpreter_is_still_rejected():
    assert resolve_executable(["cmd.exe", "/c", "dir"]) is None


def test_missing_executable_is_rejected():
    assert resolve_executable([r"C:\NoExiste\foo.exe", "/S"]) is None
