import ctypes

from core.elevation import is_admin, relaunch_as_admin


def test_is_admin_returns_bool():
    assert isinstance(is_admin(), bool)


def test_relaunch_as_admin_uses_runas_and_reports_success(monkeypatch):
    monkeypatch.setattr("core.elevation.is_admin", lambda: False)
    calls = {}

    def fake_shell_execute(hwnd, operation, file, params, directory, show):
        calls["operation"] = operation
        calls["file"] = file
        return 42

    monkeypatch.setattr(ctypes.windll.shell32, "ShellExecuteW", fake_shell_execute)

    assert relaunch_as_admin() is True
    assert calls["operation"] == "runas"


def test_relaunch_as_admin_reports_failure(monkeypatch):
    monkeypatch.setattr("core.elevation.is_admin", lambda: False)
    monkeypatch.setattr(ctypes.windll.shell32, "ShellExecuteW", lambda *args: 5)

    assert relaunch_as_admin() is False


def test_relaunch_as_admin_does_nothing_when_already_admin(monkeypatch):
    monkeypatch.setattr("core.elevation.is_admin", lambda: True)
    monkeypatch.setattr(
        ctypes.windll.shell32,
        "ShellExecuteW",
        lambda *args: (_ for _ in ()).throw(AssertionError("must not relaunch")),
    )

    assert relaunch_as_admin() is True
