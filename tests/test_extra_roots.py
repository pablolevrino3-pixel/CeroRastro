import os
from pathlib import Path

from core.models import LeftoverItem
from ui.uninstall_flow import _extra_roots_for


def test_safe_folder_does_not_authorize_its_parent():
    local = Path(os.environ["LOCALAPPDATA"])
    items = [LeftoverItem("folder", str(local / "Docker"))]

    assert _extra_roots_for(items) == ()


def test_docker_config_folder_is_safe_without_authorizing_profile():
    profile = Path(os.environ["USERPROFILE"])
    items = [LeftoverItem("folder", str(profile / ".docker"))]

    assert _extra_roots_for(items) == ()


def test_unsafe_folder_authorizes_only_its_parent():
    items = [LeftoverItem("folder", r"C:\CeroRastroTest\Foo")]

    assert _extra_roots_for(items) == (Path(r"C:\CeroRastroTest"),)


def test_folder_directly_under_profile_is_not_authorized():
    profile = Path(os.environ["USERPROFILE"])
    items = [LeftoverItem("folder", str(profile / "FooApp"))]

    assert _extra_roots_for(items) == ()
