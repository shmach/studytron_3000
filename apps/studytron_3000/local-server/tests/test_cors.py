from fastapi.testclient import TestClient
from local_server.app import DEV_ORIGINS, EXTRA_ORIGINS_ENV, app, get_allowed_origins

TAURI_ORIGIN = "http://tauri.localhost"


def _preflight(origin: str):
    """The request a browser sends before a cross-origin call, to ask if it is allowed."""
    return TestClient(app).options(
        "/agents",
        headers={"Origin": origin, "Access-Control-Request-Method": "GET"},
    )


class TestGetAllowedOrigins:
    def test_defaults_to_the_dev_origins(self, monkeypatch):
        monkeypatch.delenv(EXTRA_ORIGINS_ENV, raising=False)

        assert get_allowed_origins() == DEV_ORIGINS

    def test_adds_the_origins_from_the_environment(self, monkeypatch):
        monkeypatch.setenv(EXTRA_ORIGINS_ENV, f"{TAURI_ORIGIN},tauri://localhost")

        assert get_allowed_origins() == [
            *DEV_ORIGINS,
            TAURI_ORIGIN,
            "tauri://localhost",
        ]

    def test_ignores_spaces_and_empty_entries(self, monkeypatch):
        monkeypatch.setenv(EXTRA_ORIGINS_ENV, f" {TAURI_ORIGIN} , ,")

        assert get_allowed_origins() == [*DEV_ORIGINS, TAURI_ORIGIN]


class TestCorsMiddleware:
    def test_accepts_a_dev_origin(self):
        response = _preflight(DEV_ORIGINS[0])

        assert response.status_code == 200
        assert response.headers["access-control-allow-origin"] == DEV_ORIGINS[0]

    def test_refuses_an_unknown_origin(self):
        response = _preflight("http://evil.example")

        assert response.status_code == 400
        assert "access-control-allow-origin" not in response.headers
