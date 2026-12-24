"""Environment variables for the agent CLIs this server starts."""

import os
import sys


def agent_env() -> dict[str, str]:
    """A copy of the environment without the library path PyInstaller sets on Linux.

    The packaged server runs with `LD_LIBRARY_PATH` pointing to its own bundled libraries. An
    agent that inherits it could load those instead of the system ones and crash. PyInstaller
    keeps the user's original value, if there was one, in `LD_LIBRARY_PATH_ORIG`.
    """
    env = dict(os.environ)
    if sys.platform != "linux" or not getattr(sys, "frozen", False):
        return env

    original = env.pop("LD_LIBRARY_PATH_ORIG", None)
    if original is None:
        env.pop("LD_LIBRARY_PATH", None)
    else:
        env["LD_LIBRARY_PATH"] = original
    return env
