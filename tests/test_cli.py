import json
import shutil
import subprocess
from pathlib import Path

import pytest
import yt_dlp

from jiblia import cli


def answer(monkeypatch, *lines):
    """Simulate a user typing lines in a terminal, then Ctrl+D."""
    replies = iter(lines)

    def fake_input(prompt=""):
        try:
            return next(replies)
        except StopIteration:
            raise EOFError from None

    monkeypatch.setattr("builtins.input", fake_input)
    monkeypatch.setattr("sys.stdin.isatty", lambda: True)


def translate(*argv):
    """Return what yt-dlp understands from a jiblia command line."""
    options, extra = cli.build_parser().parse_known_args(argv)
    return yt_dlp.parse_options(cli.to_yt_dlp_args(options, extra))


def saved(out):
    return sorted(path.read_bytes() for path in out.rglob("*.mp4"))


# Downloads


def test_download(site, out, capsys):
    url = site.add_video("a", "Holiday")
    assert cli.main([url, "-o", str(out)]) == 0
    files = [path for path in out.rglob("*") if path.is_file()]
    assert len(files) == 1
    assert files[0].name.startswith("Holiday")
    stdout = capsys.readouterr().out
    assert "Downloading: Holiday" in stdout
    assert "Saved: " in stdout


def test_same_title_keeps_both_videos(site, out):
    first = site.add_video("a", "Vlog", b"first")
    second = site.add_video("b", "Vlog", b"second")
    assert cli.main([first, second, "-o", str(out)]) == 0
    assert saved(out) == [b"first", b"second"]


@pytest.mark.parametrize("title", ["long " * 80, "été " * 80])
def test_very_long_title(site, out, title):
    assert cli.main([site.add_video("a", title), "-o", str(out)]) == 0
    assert saved(out) == [b"video"]


def test_batch_file(site, out, tmp_path):
    urls = [site.add_video("a", "A", b"a"), site.add_video("b", "B", b"b")]
    batch = tmp_path / "urls.txt"
    batch.write_text("\n".join(urls))
    assert cli.main(["-a", str(batch), "-o", str(out)]) == 0
    assert saved(out) == [b"a", b"b"]


def test_failure_is_reported_and_does_not_stop_other_urls(site, out, capsys):
    url = site.add_video("a", "Good")
    assert cli.main([f"{site.url}/missing.html", url, "-o", str(out)]) == 1
    assert saved(out) == [b"video"]
    stderr = capsys.readouterr().err
    assert "404" in stderr
    assert "jiblia --update" in stderr


def test_print_does_not_download(site, out, capsys):
    url = site.add_video("a", "Holiday")
    assert cli.main([url, "-o", str(out), "--print", "title"]) == 0
    assert "Holiday" in capsys.readouterr().out
    assert not saved(out)


def test_dump_json_is_clean(site, out, capsys):
    assert cli.main([site.add_video("a", "Holiday"), "-o", str(out), "-j"]) == 0
    assert json.loads(capsys.readouterr().out)["title"].startswith("Holiday")


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="needs ffmpeg")
def test_audio(site, out):
    source = site.root / "sound.mp4"
    subprocess.run(
        ["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", "sine=d=1", str(source)], check=True
    )
    url = site.add_video("a", "Song", source.read_bytes())
    assert cli.main([url, "-o", str(out), "--audio"]) == 0
    assert [path.suffix for path in out.rglob("*") if path.is_file()] == [".mp3"]


# File names


def file_name(info, **params):
    ydl = yt_dlp.YoutubeDL({"outtmpl": {"default": cli.OUTPUT_TEMPLATE}, **params})
    return Path(ydl.prepare_filename({"title": "Clip", "id": "x1", "ext": "mp4", **info}))


@pytest.mark.parametrize(
    ("info", "expected"),
    [
        ({}, "Clip [x1].mp4"),
        ({"playlist_title": "Mix", "playlist_index": 3}, "Playlist - Mix/03 - Clip [x1].mp4"),
    ],
)
def test_output_template(info, expected):
    assert file_name(info) == Path(expected)


@pytest.mark.parametrize("windows", [False, True])
def test_playlist_title_cannot_leave_the_output_directory(windows):
    # yt-dlp writes this folder differently on Windows, where names cannot end with a dot.
    name = file_name({"playlist_title": "..", "playlist_index": 3}, windowsfilenames=windows)
    assert len(name.parts) == 2
    assert name.parts[0].startswith("Playlist - .")


# Options


@pytest.mark.parametrize("flag", ["-o=/x", "-out=/x", "--output=/x"])
def test_output_spellings(flag):
    options, _ = cli.build_parser().parse_known_args([flag])
    assert options.output == "/x"


def test_yt_dlp_options_pass_through():
    parsed = translate("https://a.test/1", "--format", "best", "--no-overwrites", "-S", "size")
    assert parsed.urls == ["https://a.test/1"]
    assert parsed.ydl_opts["format"] == "best"
    assert parsed.ydl_opts["overwrites"] is False
    assert parsed.ydl_opts["format_sort"] == ["size"]


def test_own_options():
    parsed = translate("https://a.test/1", "--quality", "720", "--subs", "fr,en", "--playlist")
    assert parsed.ydl_opts["format_sort"] == ["res:720"]
    assert parsed.ydl_opts["subtitleslangs"] == ["fr", "en"]
    assert parsed.ydl_opts["writesubtitles"] is True
    assert parsed.ydl_opts["noplaylist"] is False


def test_without_ffmpeg(monkeypatch, capsys):
    monkeypatch.setattr(shutil, "which", lambda name: None)
    assert translate("https://a.test/1").ydl_opts["format"] == "b"
    assert "ffmpeg not found" in capsys.readouterr().err
    assert translate("https://a.test/1", "--format", "18").ydl_opts["format"] == "18"
    assert translate("https://a.test/1", "--audio").ydl_opts["format"] == "bestaudio/best"


def test_only_the_video_by_default():
    assert translate("https://a.test/1").ydl_opts["noplaylist"] is True


def test_unknown_option(capsys):
    assert cli.main(["https://a.test/1", "--nonsense"]) == 2
    assert "--nonsense" in capsys.readouterr().err


# URLs


def test_clean_url():
    assert cli.clean_url(r"https://a.test/watch\?v\=1\&b\=2") == "https://a.test/watch?v=1&b=2"
    assert cli.clean_url(r"re:a\?b") == r"re:a\?b"


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        ("https://www.youtube.com/watch?v=a&list=PL1", True),
        ("https://youtu.be/a?list=PL1", True),
        ("https://www.youtube.com/watch?v=a", False),
        ("https://www.youtube.com/playlist?list=PL1", False),
        ("https://notyoutube.com/watch?v=a&list=PL1", False),
        ("https://a.test/my-series?list=1", False),
        ("https://[broken", False),
    ],
)
def test_is_video_in_playlist(url, expected):
    assert cli.is_video_in_playlist(url) is expected


# Interactive mode


def test_interactive(site, out, monkeypatch):
    first = site.add_video("a", "A", b"a")
    second = site.add_video("b", "B", b"b")
    answer(monkeypatch, first, second, "")
    assert cli.main(["-o", str(out)]) == 0
    assert saved(out) == [b"a", b"b"]


def test_interactive_asks_about_the_playlist(monkeypatch):
    calls = []
    monkeypatch.setattr(cli, "run_yt_dlp", lambda args: calls.append(args) or 0)
    url = "https://www.youtube.com/watch?v=a&list=PL1"
    answer(monkeypatch, url, "y", url, "n")
    assert cli.main([]) == 0
    assert "--yes-playlist" in calls[0]
    assert "--no-playlist" in calls[1]


def test_no_url_and_no_terminal(monkeypatch, capsys):
    monkeypatch.setattr("sys.stdin.isatty", lambda: False)
    assert cli.main([]) == 2
    assert "no URL given" in capsys.readouterr().err


# Update


def test_update(monkeypatch):
    calls = []

    def fake_run(command, check):
        calls.append(command)
        return subprocess.CompletedProcess(command, 0)

    monkeypatch.setattr(shutil, "which", lambda name: f"/bin/{name}")
    monkeypatch.setattr(subprocess, "run", fake_run)
    assert cli.main(["--update"]) == 0
    assert calls == [["/bin/uv", "tool", "upgrade", "jiblia"]]
