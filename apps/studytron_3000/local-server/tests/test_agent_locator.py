import os
import shutil
import subprocess
from pathlib import Path

from local_server.services import agent_check, agent_locator
from local_server.services.settings_store import settings_store

EXECUTABLE_NAME = "claude.exe" if os.name == "nt" else "claude"
# Captured at import time, before the autouse fixture replaces `which` with a fake.
REAL_WHICH = shutil.which


def _fake_executable(folder: Path, name: str = EXECUTABLE_NAME) -> Path:
    path = folder / name
    path.write_text("")
    path.chmod(0o755)
    return path


def test_finds_the_agent_outside_the_path(tmp_path, monkeypatch):
    executable = _fake_executable(tmp_path)
    # Restore the real `which`, so the lookup runs against an empty PATH.
    monkeypatch.setattr(agent_locator.shutil, "which", REAL_WHICH)
    monkeypatch.setenv("PATH", "")
    monkeypatch.setattr(agent_locator, "known_install_dirs", lambda: [tmp_path])

    assert Path(agent_locator.find_executable("claude")) == executable


def test_configured_path_wins(tmp_path):
    executable = _fake_executable(tmp_path)
    settings_store.path.write_text(
        f'{{"agent_paths": {{"claude": "{executable.as_posix()}"}}}}'
    )

    assert Path(agent_locator.find_executable("claude")) == executable


def test_configured_path_to_another_program_is_ignored(tmp_path):
    other = _fake_executable(tmp_path, "other.exe")
    settings_store.path.write_text(
        f'{{"agent_paths": {{"claude": "{other.as_posix()}"}}}}'
    )

    assert agent_locator.configured_path("claude") is None


def test_version_check_does_not_inherit_stdin(monkeypatch):
    calls = []

    def fake_run(command, **kwargs):
        calls.append(kwargs)
        return subprocess.CompletedProcess(command, 0, "1.0.0", "")

    monkeypatch.setattr(agent_check.subprocess, "run", fake_run)

    agent_check.check_agent("claude")

    assert calls[0]["stdin"] == subprocess.DEVNULL
