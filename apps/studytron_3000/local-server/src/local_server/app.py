"""FastAPI application factory: the local storage adapter exposed over HTTP.

Routes implement the same contract described in `skills/ldd/references/storage-adapters.md`
for the `remote` adapter, so the frontend talks to this server exactly as it will
talk to the hosted API later.
"""

from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from local_server.routes import agents, courses, jobs, settings

DEV_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:5173",
]

app = FastAPI(
    title="course-builder local server",
    version="0.1.0",
    description="Serves the course-builder vault (Markdown files) as structured JSON.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=DEV_ORIGINS,
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["*"],
)

app.include_router(router=settings.router)
app.include_router(router=agents.router)
app.include_router(router=courses.router)
app.include_router(router=jobs.router)


@app.get("/", include_in_schema=False)
def hello_world():
    return {"Hello": "World"}
