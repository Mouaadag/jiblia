import functools
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

import pytest


class Site:
    """A local web site, so that tests go through the real yt-dlp without the network."""

    def __init__(self, root, url):
        self.root = root
        self.url = url

    def add_video(self, name, title, content=b"video"):
        (self.root / f"{name}.mp4").write_bytes(content)
        (self.root / f"{name}.html").write_text(
            f"<html><head><title>{title}</title></head>"
            f'<body><video src="/{name}.mp4"></video></body></html>',
            encoding="utf-8",
        )
        return f"{self.url}/{name}.html"


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


@pytest.fixture
def site(tmp_path, monkeypatch):
    for name in ("no_proxy", "NO_PROXY"):
        monkeypatch.setenv(name, "127.0.0.1")
    root = tmp_path / "site"
    root.mkdir()
    server = ThreadingHTTPServer(
        ("127.0.0.1", 0), functools.partial(QuietHandler, directory=str(root))
    )
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield Site(root, f"http://127.0.0.1:{server.server_port}")
    server.shutdown()
    server.server_close()


@pytest.fixture
def out(tmp_path):
    return tmp_path / "out"
