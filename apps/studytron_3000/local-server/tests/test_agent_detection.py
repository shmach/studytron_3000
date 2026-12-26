import json

import pytest
from fastapi.testclient import TestClient
from local_server.app import app
from local_server.services import agent_locator
from local_server.services.agent_detection import choose_initial_agent, detect_agent
from local_server.services.settings_store import settings_store


@pytest.fixture
def install_only(monkeypatch):
    """Pretend that only the given executables are on the `PATH`."""

    def install(*executables):
        monkeypatch.setattr(
            agent_locator.shutil,
            "which",
            lambda name: f"/bin/{name}" if name in executables else None,
        )

    return install


class TestDetectAgent:
    def test_claude_comes_first_when_both_are_installed(self, install_only):
        install_only("agy", "claude")

        assert detect_agent() == "claude"

    def test_antigravity_when_claude_is_missing(self, install_only):
        install_only("agy")

        assert detect_agent() == "antigravity"

    def test_none_when_nothing_is_installed(self, install_only):
        install_only()

        assert detect_agent() is None


class TestChooseInitialAgent:
    def test_saves_the_agent_found(self, install_only):
        install_only("agy")

        choose_initial_agent()

        assert settings_store.get().agent == "antigravity"

    def test_keeps_the_agent_already_chosen(self, install_only):
        settings_store.update(agent="claude")
        install_only("agy")

        choose_initial_agent()

        assert settings_store.get().agent == "claude"

    def test_still_runs_when_only_the_vault_was_chosen(self, install_only):
        settings_store.update(vault_path="/vault")
        install_only("agy")

        choose_initial_agent()

        settings = settings_store.get()
        assert settings.agent == "antigravity"
        assert settings.vault_path == "/vault"

    def test_nothing_installed_saves_nothing_so_the_next_start_retries(
        self, install_only
    ):
        install_only()
        choose_initial_agent()
        assert not settings_store.path.exists()

        install_only("agy")
        choose_initial_agent()
        assert settings_store.get().agent == "antigravity"

    @pytest.mark.parametrize(
        "content", ["{not json", json.dumps({"agent": "emacs", "vault_path": "/v"})]
    )
    def test_an_unreadable_file_is_left_untouched(self, content):
        settings_store.path.write_text(content, encoding="utf-8")

        choose_initial_agent()

        assert settings_store.path.read_text(encoding="utf-8") == content

    def test_failing_to_save_does_not_raise(self, monkeypatch):
        def fail(**kwargs):
            raise PermissionError("read-only folder")

        monkeypatch.setattr(settings_store, "update", fail)

        choose_initial_agent()


class TestServerStart:
    def test_the_agent_is_chosen_before_the_first_request(self, install_only):
        install_only("agy")

        # Only the `with` form of `TestClient` runs the lifespan of the app.
        with TestClient(app) as client:
            assert client.get("/settings").json()["agent"] == "antigravity"

    def test_the_server_starts_without_any_agent(self, install_only):
        install_only()

        with TestClient(app) as client:
            assert client.get("/health").status_code == 200
            assert client.get("/settings").json()["agent"] == "claude"
