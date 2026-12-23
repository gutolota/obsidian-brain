"""The optional embedding service speaks the OpenAI /v1/embeddings shape over a Unix socket."""
import json
import os
import shutil
import socketserver
import subprocess
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler
from pathlib import Path

import pytest

SCRIPT = Path(__file__).parents[1] / "scripts" / "knowledge_base.py"
pytestmark = pytest.mark.skipif(not hasattr(socketserver, "UnixStreamServer"), reason="needs Unix sockets")


class Handler(BaseHTTPRequestHandler):
    rows = None  # override to simulate a broken service

    def address_string(self):
        return "unix"

    def log_message(self, *args):
        pass

    def reply(self, payload):
        body = json.dumps(payload).encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        self.reply({"model": "fake-model"})

    def do_POST(self):
        texts = json.loads(self.rfile.read(int(self.headers["Content-Length"])))["input"]
        rows = [{"index": i, "embedding": [3.0, 4.0]} for i in range(len(texts))]
        self.reply({"data": rows[::-1] if self.rows is None else self.rows})


@pytest.fixture
def embed_socket():
    folder = tempfile.mkdtemp(dir="/tmp")  # macOS caps socket paths at 104 bytes
    path = os.path.join(folder, "e.sock")
    server = socketserver.ThreadingUnixStreamServer(path, Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield path
    server.shutdown()
    server.server_close()
    shutil.rmtree(folder)


def run(db, *args, socket_path):
    env = {**os.environ, "OBSIDIAN_BRAIN_EMBED_SOCKET": socket_path}
    return subprocess.run([sys.executable, str(SCRIPT), "--db", str(db), *args], capture_output=True, text=True, env=env)


def make_vault(tmp_path):
    vault = tmp_path / "vault"
    vault.mkdir()
    (vault / "Nota.md").write_text("# Nota\n\nconteúdo\n", encoding="utf-8")
    return vault


def test_auto_uses_configured_socket(tmp_path, embed_socket):
    db = tmp_path / "k.db"
    built = run(db, "build", str(make_vault(tmp_path)), socket_path=embed_socket)
    assert built.returncode == 0, built.stderr
    payload = json.loads(built.stdout)
    assert payload["embedding_backend"] == "remote"
    assert payload["embedding_model"] == "fake-model"
    assert payload["embedding_dimensions"] == "2"

    found = run(db, "search", "conteúdo", socket_path=embed_socket)
    assert found.returncode == 0, found.stderr
    assert json.loads(found.stdout)["results"][0]["vector_score"] == 1.0


def test_missing_socket_fails_with_a_clear_message(tmp_path):
    result = run(tmp_path / "k.db", "build", str(make_vault(tmp_path)), "--backend", "remote", socket_path="/nonexistent.sock")
    assert result.returncode != 0
    assert "embedding service unavailable" in result.stderr


@pytest.mark.parametrize(
    "rows",
    [[], [{"index": 0}], [{"index": 0, "embedding": []}], [{"index": 0, "embedding": ["x"]}]],
)
def test_bad_reply_keeps_the_existing_index(tmp_path, embed_socket, monkeypatch, rows):
    db, vault = tmp_path / "k.db", make_vault(tmp_path)
    assert run(db, "build", str(vault), socket_path=embed_socket).returncode == 0
    monkeypatch.setattr(Handler, "rows", rows)

    broken = run(db, "build", str(vault), socket_path=embed_socket)

    assert broken.returncode != 0
    assert "embedding service" in broken.stderr and "Traceback" not in broken.stderr
    monkeypatch.setattr(Handler, "rows", None)
    found = run(db, "search", "conteúdo", socket_path=embed_socket)
    assert len(json.loads(found.stdout)["results"]) == 1
