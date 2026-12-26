import argparse
import os
import sys
import threading

import uvicorn
from main import app


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="StudyTRON 3000 local server")
    parser.add_argument(
        "--port", type=int, default=int(os.environ.get("STUDYTRON_PORT", "8000"))
    )
    parser.add_argument(
        "--exit-when-stdin-closes",
        action="store_true",
        help="Stop the server when stdin reaches EOF (the desktop app died or closed the pipe).",
    )

    return parser.parse_args()


def exit_when_stdin_closes() -> None:
    """Block until the parent closes the pipe (or dies 'o'), then stop the whole process."""
    sys.stdin.buffer.read()
    os._exit(0)


def start_parent_watchdog() -> None:
    threading.Thread(target=exit_when_stdin_closes, daemon=True).start()


def main() -> None:
    args = parse_args()
    if args.exit_when_stdin_closes:
        start_parent_watchdog()
    uvicorn.run(app, host="127.0.0.1", port=args.port, log_level="info")


if __name__ == "__main__":
    main()
