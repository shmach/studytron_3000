"""FastAPI application factory: the local storage adapter exposed over HTTP.

Routes implement the same contract described in `skills/ldd/references/storage-adapters.md`
for the `remote` adapter, so the frontend talks to this server exactly as it will
talk to the hosted API later.
"""

import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from local_server.routes import agents, courses, health, jobs, settings
from local_server.services.agent_detection import choose_initial_agent

DEV_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:5173",
]

EXTRA_ORIGINS_ENV = "STUDYTRON_CORS_ORIGINS"


def get_allowed_origins() -> list[str]:
    """Origins the browser may call this server from: the dev ones plus any extras.

    The desktop app serves the client from the WebView (`http://tauri.localhost` on Windows,
    `tauri://localhost` on macOS/Linux), not from `localhost:3000`, so Tauri passes its origin
    in `STUDYTRON_CORS_ORIGINS` (comma separated). Read on every call so tests can change it.
    """
    raw = os.environ.get(EXTRA_ORIGINS_ENV, "")
    extras = [origin.strip() for origin in raw.split(",") if origin.strip()]
    return [*DEV_ORIGINS, *extras]


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Run once when the server starts, not on import: tests and the OpenAPI export import
    this module too, and must not write to the student's settings."""
    choose_initial_agent()
    yield


app = FastAPI(
    title="course-builder local server",
    version="0.1.0",
    description="Serves the course-builder vault (Markdown files) as structured JSON.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=get_allowed_origins(),
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["*"],
)

app.include_router(router=health.router)
app.include_router(router=settings.router)
app.include_router(router=agents.router)
app.include_router(router=courses.router)
app.include_router(router=jobs.router)


@app.get("/", include_in_schema=False)
def hello_world():
    return {"Hello": "World"}
