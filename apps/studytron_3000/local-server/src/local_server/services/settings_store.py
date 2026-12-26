"""The app's own settings, kept in a JSON file outside the vault.

The vault is the source of truth for the student's study; these are settings of the app
itself (which agent to run, where the vault is). The vault path cannot live inside the vault,
so the file sits in the user's config folder.
"""

import json
import logging
import os
import threading
from pathlib import Path

from platformdirs import user_config_dir
from pydantic import BaseModel, Field, ValidationError

from local_server.services.agents import AgentId
from local_server.utils.atomic_write import read_text_exact, write_text_atomic

logger = logging.getLogger(__name__)

MAX_RECENT_VAULT_PATHS = 5
# Used while no agent was chosen, neither by the student nor by the first-run detection.
FALLBACK_AGENT: AgentId = "claude"


class Settings(BaseModel):
    # `None` means "not chosen yet": the first-run detection may still fill it in.
    agent: AgentId | None = None
    # `None` means "not chosen in the app yet": the `VAULT_PATH` environment variable decides.
    vault_path: str | None = None
    recent_vault_paths: list[str] = Field(default_factory=list)
    agent_paths: dict[AgentId, str] = Field(default_factory=dict)


def default_settings_path() -> Path:
    return Path(user_config_dir("studytron", appauthor=False)) / "settings.json"


class SettingsStore:
    def __init__(self, path: Path):
        self.path = path
        # Updates read the file, change it and write it back; the lock keeps two requests
        # from undoing each other (same reasoning as the curriculum write lock).
        self._lock = threading.Lock()

    def _read(self) -> Settings:
        """Read the file, raising if it is broken. A missing file is just a first run."""
        try:
            return Settings.model_validate_json(read_text_exact(self.path))
        except FileNotFoundError:
            return Settings()

    def get(self) -> Settings:
        """Read the settings. A missing or broken file means the defaults, never a crash."""
        try:
            return self._read()
        except (ValidationError, ValueError, OSError) as exc:
            logger.warning("Ignoring unreadable settings file %s: %s", self.path, exc)
            return Settings()

    def agent(self) -> AgentId:
        """The agent in use: the one chosen, else the fallback."""
        return self.get().agent or FALLBACK_AGENT

    def needs_agent(self) -> bool:
        """Whether no agent was chosen yet.

        A broken file answers `False`: saving an agent would replace the whole file, losing
        whatever the student could still recover from it.
        """
        try:
            return self._read().agent is None
        except (ValidationError, ValueError, OSError):
            return False

    def vault_path(self) -> str | None:
        """The vault in use: the one chosen in the app, else the `VAULT_PATH` variable."""
        return self.get().vault_path or os.getenv("VAULT_PATH") or None

    def update(
        self, *, agent: AgentId | None = None, vault_path: str | None = None
    ) -> Settings:
        """Change the given fields (`None` leaves a field alone) and return the result."""
        with self._lock:
            settings = self.get()
            if agent is not None:
                settings.agent = agent
            if vault_path is not None:
                settings.vault_path = vault_path
                recent = [p for p in settings.recent_vault_paths if p != vault_path]
                settings.recent_vault_paths = [vault_path, *recent][
                    :MAX_RECENT_VAULT_PATHS
                ]

            self.path.parent.mkdir(parents=True, exist_ok=True)
            write_text_atomic(
                self.path,
                json.dumps(settings.model_dump(), indent=2, ensure_ascii=False),
            )
            return settings


settings_store = SettingsStore(default_settings_path())
