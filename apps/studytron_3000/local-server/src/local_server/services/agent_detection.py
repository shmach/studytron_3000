"""Choose an installed agent on the first run, so the student does not have to."""

import logging

from local_server.services.agent_locator import find_executable
from local_server.services.agents import AGENTS, AgentId
from local_server.services.settings_store import settings_store

logger = logging.getLogger(__name__)


def detect_agent() -> AgentId | None:
    """The first installed agent, in the order of the `AGENTS` registry."""
    return next((agent_id for agent_id in AGENTS if find_executable(agent_id)), None)


def choose_initial_agent() -> None:
    """Save the first installed agent, unless one was already chosen.

    Finding none saves nothing, so the next start tries again.
    """
    if not settings_store.needs_agent():
        return

    agent_id = detect_agent()
    if agent_id is None:
        logger.warning("No supported agent CLI was found on this machine")
        return

    try:
        settings_store.update(agent=agent_id)
    except OSError as exc:
        # Detection is a convenience: failing to save it must not stop the server.
        logger.warning("Could not save the detected agent %s: %s", agent_id, exc)
        return
    logger.info("Detected agent: %s", agent_id)
