"""
Find a agent's executable, even if the app wasn't started from the terminal
"""

import logging
import os
import shutil
from pathlib import Path

from local_server.services.agents import AGENTS, AgentId
from local_server.services.settings_store import settings_store

logger = logging.getLogger(__name__)


def known_install_dirs() -> list[Path]:
    home = Path.home()
    if os.name != "nt":
        return [
            home / ".local" / "bin",
            Path("/usr/local/bin"),
            Path("/opt/homebrew/bin"),
        ]

    roaming = Path(os.environ.get("APPDATA", home / "AppData" / "Roaming"))
    local = Path(os.environ.get("LOCALAPPDATA", home / "AppData" / "Local"))
    return [
        home / ".local" / "bin",  # Claude code
        roaming / "npm",  # npm global packages
        local / "Microsoft" / "Winget" / "Links",  # Winget
        local / "agy" / "bin",  # Antigravity CLI
    ]


def configured_path(agent_id: AgentId) -> str | None:
    """The path set in `settings.json`, used only if really points to the agent"""
    raw = settings_store.get().agent_paths.get(agent_id)
    if raw is None:
        return None

    path = Path(raw)

    expected_name = AGENTS[agent_id].executable
    if path.is_absolute() and path.is_file() and path.stem.lower() == expected_name:
        return str(path)

    logger.warning("Ignoring invalid configured path for %s: %s", agent_id, raw)
    return None


def find_in_known_dirs(agent_id: AgentId) -> str | None:
    directories = known_install_dirs()
    if not directories:
        return None
    search_path = os.pathsep.join(str(directory) for directory in directories)
    return shutil.which(AGENTS[agent_id].executable, path=search_path)


def find_executable(agent_id: AgentId) -> str | None:
    return (
        configured_path(agent_id)
        or shutil.which(AGENTS[agent_id].executable)
        or find_in_known_dirs(agent_id)
    )
