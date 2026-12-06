import pytest

from app import create_app


@pytest.fixture
def client(tmp_path):
    return create_app(str(tmp_path / "test.db")).test_client()


def test_health(client):
    assert client.get("/health").get_json() == {"status": "ok"}


def test_home_page(client):
    r = client.get("/")
    assert r.status_code == 200 and b"SecureNotes" in r.data


def test_info(client):
    assert client.get("/api/info").get_json()["name"] == "SecureNotes"


def test_create_and_list(client):
    r = client.post("/api/notes", json={"title": "Courses", "content": "Pain, lait"})
    assert r.status_code == 201
    notes = client.get("/api/notes").get_json()
    assert len(notes) == 1 and notes[0]["title"] == "Courses"


def test_delete(client):
    note_id = client.post("/api/notes", json={"title": "A"}).get_json()["id"]
    assert client.delete(f"/api/notes/{note_id}").status_code == 204
    assert client.get("/api/notes").get_json() == []


def test_delete_missing(client):
    assert client.delete("/api/notes/999").status_code == 404


@pytest.mark.parametrize("payload", [{}, {"title": "  "}, {"title": "x" * 81}, {"title": "ok", "content": "y" * 501}])
def test_create_invalid(client, payload):
    assert client.post("/api/notes", json=payload).status_code == 400


def test_sql_injection_is_stored_as_text(client):
    evil = "'; DROP TABLE notes; --"
    assert client.post("/api/notes", json={"title": evil}).status_code == 201
    notes = client.get("/api/notes").get_json()
    assert notes[0]["title"] == evil


def test_security_headers(client):
    h = client.get("/").headers
    assert "default-src 'self'" in h["Content-Security-Policy"]
    assert h["X-Content-Type-Options"] == "nosniff"
    assert h["X-Frame-Options"] == "DENY"
