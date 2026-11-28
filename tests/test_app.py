import os
import sys

import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from app import app  # noqa: E402


@pytest.fixture
def client(tmp_path):
    app.config["TESTING"] = True
    app.config["DB_PATH"] = str(tmp_path / "test.db")
    with app.test_client() as c:
        yield c


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.get_json()["status"] == "ok"


def test_create_and_list(client):
    r = client.post("/api/notes", json={"title": "Hello", "body": "World"})
    assert r.status_code == 201
    notes = client.get("/api/notes").get_json()
    assert len(notes) == 1
    assert notes[0]["title"] == "Hello"


def test_title_required(client):
    r = client.post("/api/notes", json={"body": "no title"})
    assert r.status_code == 400


def test_delete(client):
    note_id = client.post("/api/notes", json={"title": "Temp"}).get_json()["id"]
    assert client.delete(f"/api/notes/{note_id}").status_code == 204
    assert client.delete(f"/api/notes/{note_id}").status_code == 404


def test_ui_add(client):
    r = client.post("/add", data={"title": "From UI", "body": "x"}, follow_redirects=True)
    assert r.status_code == 200
    assert b"From UI" in r.data
