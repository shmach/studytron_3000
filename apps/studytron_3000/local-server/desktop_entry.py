import argparse
import os

import uvicorn
from main import app


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="StudyTRON 3000 local server")
    parser.add_argument(
        "--port", type=int, default=int(os.environ.get("STUDYTRON_PORT", "8000"))
    )

    return parser.parse_args()


def main() -> None:
    args = parse_args()
    uvicorn.run(app, host="127.0.0.1", port=args.port, log_level="info")


if __name__ == "__main__":
    main()
