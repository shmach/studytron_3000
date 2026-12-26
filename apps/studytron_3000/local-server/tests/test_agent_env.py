import asyncio
import subprocess
import sys

import pytest
from local_server.services import agent_check, agent_locator, local_process
from local_server.services.agent_env import agent_env


@pytest.fixture
def packaged_on_linux(monkeypatch):
    monkeypatch.setattr(sys, "platform", "linux")
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setenv("LD_LIBRARY_PATH", "/app/_internal")
    monkeypatch.delenv("LD_LIBRARY_PATH_ORIG", raising=False)


def test_removes_the_bundled_library_path(packaged_on_linux):
    assert "LD_LIBRARY_PATH" not in agent_env()


def test_restores_the_original_library_path(packaged_on_linux, monkeypatch):
    monkeypatch.setenv("LD_LIBRARY_PATH_ORIG", "/user/lib")

    env = agent_env()

    assert env["LD_LIBRARY_PATH"] == "/user/lib"
    assert "LD_LIBRARY_PATH_ORIG" not in env


def test_keeps_the_library_path_when_not_packaged(packaged_on_linux, monkeypatch):
    monkeypatch.setattr(sys, "frozen", False, raising=False)

    assert agent_env()["LD_LIBRARY_PATH"] == "/app/_internal"


def test_both_agent_calls_use_the_clean_environment(monkeypatch):
    clean = {"CLEAN": "1"}
    envs = []

    def fake_run(command, **kwargs):
        envs.append(kwargs["env"])
        text = kwargs.get("text", False)
        return subprocess.CompletedProcess(command, 0, "1.0" if text else b"{}", "")

    monkeypatch.setattr(agent_locator.shutil, "which", lambda name: name)
    monkeypatch.setattr(subprocess, "run", fake_run)
    monkeypatch.setattr(agent_check, "agent_env", lambda: clean)
    monkeypatch.setattr(local_process, "agent_env", lambda: clean)

    agent_check.check_agent("claude")
    asyncio.run(local_process.LocalProcess(prompt="hi").run(cwd="."))

    assert envs == [clean, clean]
