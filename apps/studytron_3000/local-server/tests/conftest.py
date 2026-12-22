import json
import shutil
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from local_server.app import app
from local_server.routes import courses, jobs
from local_server.services import agent_locator
from local_server.services.job_store import JobStore
from local_server.services.settings_store import settings_store

# The parser package already ships real courses as fixtures; reuse them instead of copying.
FIXTURES_DIR = (
    Path(__file__).parents[4] / "packages" / "course-parser" / "tests" / "fixtures"
)
SLUG = "java-para-quem-programa"


@pytest.fixture(autouse=True)
def isolated_settings(tmp_path_factory, monkeypatch):
    """Point the settings store at a throw-away file and forget `VAULT_PATH`, so no test can
    read or write the real settings or the real vault. The file lives outside the test's
    vault folder, which would otherwise list it among the courses."""
    monkeypatch.setattr(
        settings_store, "path", tmp_path_factory.mktemp("settings") / "settings.json"
    )
    monkeypatch.delenv("VAULT_PATH", raising=False)
    return settings_store


@pytest.fixture(autouse=True)
def agents_installed(monkeypatch):
    """Pretend every agent CLI is on the `PATH`, so no test depends on this machine's install.
    A test of the "not installed" case replaces this with its own `which`."""
    monkeypatch.setattr(agent_locator.shutil, "which", lambda name: f"/bin/{name}")


@pytest.fixture(autouse=True)
def no_known_install_dirs(monkeypatch):
    """Keep tests independent from the agents installed on this machine."""
    monkeypatch.setattr(agent_locator, "known_install_dirs", list)


@pytest.fixture
def vault_dir(tmp_path, isolated_settings):
    """A throw-away vault, chosen as the vault in use."""
    shutil.copytree(FIXTURES_DIR / SLUG, tmp_path / SLUG)
    isolated_settings.update(vault_path=str(tmp_path))
    return tmp_path


@pytest.fixture(autouse=True)
def fresh_job_store(monkeypatch):
    """Jobs live in a module-level singleton; give every test an empty one so a job left
    running by one test cannot block another.

    Each route module imported the store by name, so both references are replaced, with the
    same new instance. Returns it so tests can create jobs directly."""
    store = JobStore()
    monkeypatch.setattr(courses, "job_store", store)
    monkeypatch.setattr(jobs, "job_store", store)
    return store


@pytest.fixture
def client(vault_dir):
    return TestClient(app)


# Topic 1.1 of the fixture has a lesson, an exercise set and an attempt; they are copied to
# other topic ids to fake what the skill would write.
_SAMPLE_FILES = {
    "lesson": "lessons/1-1-jvm-jdk-modelo-de-execucao.md",
    "exercises": "exercises/1-1-jvm-jdk-modelo-de-execucao.md",
}


@pytest.fixture
def fake_cli(monkeypatch, vault_dir):
    """Replace the real agent CLI. `fake_cli(...)` returns the list of prompts it receives.

    `writes` is what the fake "skill" puts in the vault for `topic_id`: `"lesson"`,
    `"exercises"` or `None` (writes nothing). `raises` makes the CLI fail with that exception (after `writes`, if both are given).
    """

    def install(
        *,
        writes=None,
        topic_id="1.2",
        result="Done.",
        is_error=False,
        raises=None,
    ):
        prompts: list[str] = []

        async def fake_run(self, cwd):
            prompts.append(self.prompt)
            if writes is not None:
                # Read the sample from the fixtures, not from the vault copy, which a test
                # may have changed.
                sample = (FIXTURES_DIR / SLUG / _SAMPLE_FILES[writes]).read_bytes()
                text = sample.decode("utf-8").replace(
                    'topic: "1.1"', f'topic: "{topic_id}"'
                )
                folder = "lessons" if writes == "lesson" else "exercises"
                path = (
                    vault_dir / SLUG / folder / f"{topic_id.replace('.', '-')}-fake.md"
                )
                path.write_bytes(text.encode("utf-8"))
            # Raised after the write, so a test can fake a CLI that wrote its file and then
            # hung until the timeout.
            if raises is not None:
                raise raises
            return json.dumps(
                {"type": "result", "is_error": is_error, "result": result}
            )

        monkeypatch.setattr(courses.LocalProcess, "run", fake_run)
        return prompts

    return install
