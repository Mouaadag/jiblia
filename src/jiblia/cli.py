"""Command line interface.

Jiblia only knows a handful of options. It translates them into yt-dlp
arguments and leaves everything else (URLs included) untouched, so any yt-dlp
option works and yt-dlp's own messages and exit codes reach the user.
"""

import argparse
import re
import shutil
import subprocess
import sys
from importlib.metadata import version
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import yt_dlp

DEFAULT_OUTPUT = "~/Downloads"

# Videos of a playlist go to their own numbered folder. The "Playlist - " prefix
# also stops a playlist named ".." from escaping the output directory. The id
# keeps two videos with the same title apart, and lengths are capped in bytes
# because file systems reject names over 255.
OUTPUT_TEMPLATE = (
    "%(playlist_title&Playlist - {}|.).100B/"
    "%(playlist_index&{:02d} - |)s%(title).150B [%(id).50B].%(ext)s"
)

FAILURE_HINT = (
    "\nDownload failed or incomplete. Sites change often: if this one used to work, "
    "run 'jiblia --update' and try again."
)

EPILOG = """\
examples:
  jiblia                                   ask for URLs interactively
  jiblia URL [URL ...]                     download one or more videos
  jiblia URL -o ~/Movies --quality 720     pick the folder and the resolution
  jiblia URL --audio                       extract the sound as mp3
  jiblia -a urls.txt                       download every URL listed in a file
  jiblia URL --cookies-from-browser firefox

Any other option is passed to yt-dlp: https://github.com/yt-dlp/yt-dlp#usage-and-options
"""


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="jiblia",
        usage="jiblia [URL ...] [options] [yt-dlp options]",
        description="Download videos from 1000+ sites, powered by yt-dlp.",
        epilog=EPILOG,
        formatter_class=argparse.RawDescriptionHelpFormatter,
        allow_abbrev=False,
    )
    parser.add_argument(
        "-o",
        "-out",
        "--output",
        metavar="DIR",
        default=DEFAULT_OUTPUT,
        help=f"output directory (default: {DEFAULT_OUTPUT})",
    )
    parser.add_argument(
        "--playlist",
        action="store_true",
        help="download the whole playlist when the URL is a video inside one",
    )
    parser.add_argument("--audio", action="store_true", help="save the audio only, as mp3")
    parser.add_argument(
        "--quality",
        type=int,
        metavar="HEIGHT",
        help="maximum resolution, e.g. 720 (or the closest one available)",
    )
    parser.add_argument(
        "--subs", metavar="LANGS", help="also save subtitles, e.g. fr,en (includes automatic ones)"
    )
    parser.add_argument(
        "-U", "--update", action="store_true", help="update jiblia and yt-dlp, then exit"
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"jiblia {version('jiblia')} (yt-dlp {yt_dlp.version.__version__})",
    )
    return parser


def clean_url(text: str) -> str:
    """Undo the backslashes some shells add when a URL is pasted."""
    if not re.match(r"https?:", text):
        return text
    return re.sub(r"\\([?=&])", r"\1", text)


def is_video_in_playlist(url: str) -> bool:
    """Tell whether a YouTube URL points to a video and to a playlist at once."""
    try:
        parts = urlsplit(url)
    except ValueError:
        return False
    host = parts.hostname or ""
    if host == "youtu.be":
        has_video = len(parts.path) > 1
    elif host == "youtube.com" or host.endswith(".youtube.com"):
        has_video = "v" in parse_qs(parts.query)
    else:
        return False
    return has_video and "list" in parse_qs(parts.query)


def has_ffmpeg(extra: list[str]) -> bool:
    return bool(shutil.which("ffmpeg")) or any(arg.startswith("--ffmpeg-location") for arg in extra)


def to_yt_dlp_args(options: argparse.Namespace, extra: list[str]) -> list[str]:
    """Translate jiblia options; extra comes last so that it can override them."""
    args = [
        "--quiet",
        "--paths",
        f"home:{Path(options.output).expanduser().absolute()}",
        "--output",
        OUTPUT_TEMPLATE,
        "--yes-playlist" if options.playlist else "--no-playlist",
    ]
    if sys.stdout.isatty():
        args.append("--progress")
    # yt-dlp's own --print means "print and do not download": ours would undo that.
    if not any(arg.startswith(("-O", "--print")) for arg in extra):
        args += ["--print", "before_dl:Downloading: %(title)s"]
        args += ["--print", "after_move:Saved: %(filepath)s"]
    if options.audio:
        args += ["--extract-audio", "--audio-format", "mp3"]
    elif not has_ffmpeg(extra):
        # Without ffmpeg, yt-dlp would leave picture and sound in two separate files.
        print(
            "ffmpeg not found: using files that need no merging, often of lower quality.",
            file=sys.stderr,
        )
        args += ["--format", "b"]
    if options.quality:
        args += ["--format-sort", f"res:{options.quality}"]
    if options.subs:
        args += ["--write-subs", "--write-auto-subs", "--sub-langs", options.subs]
    return args + extra


def run_yt_dlp(args: list[str]) -> int:
    """Run yt-dlp in this process and return its exit code."""
    try:
        yt_dlp.main(args)
    except SystemExit as stop:
        if isinstance(stop.code, str):  # a final message, e.g. "Interrupted by user"
            print(stop.code, file=sys.stderr)
            return 1
        if stop.code == 1:
            print(FAILURE_HINT, file=sys.stderr)
        return stop.code or 0
    return 0


def download(options: argparse.Namespace, extra: list[str]) -> int:
    return run_yt_dlp(to_yt_dlp_args(options, extra))


def ask_yes_no(question: str) -> bool:
    while True:
        answer = input(f"{question} (y/n): ").strip().lower()
        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no"):
            return False


def interactive(options: argparse.Namespace) -> int:
    """Ask for URLs until the user enters an empty line. Return the last exit code."""
    print(f"Saving to {Path(options.output).expanduser().absolute()}")
    playlist_flag = options.playlist
    code = 0
    while True:
        try:
            url = clean_url(input("\nVideo URL (Enter to quit): ").strip())
            if not url:
                return code
            options.playlist = playlist_flag or (
                is_video_in_playlist(url) and ask_yes_no("Download the entire playlist?")
            )
        except EOFError:
            print()
            return code
        code = download(options, ["--", url])


def update() -> int:
    uv = shutil.which("uv")
    if not uv:
        print("uv not found: update jiblia with the tool you installed it with.", file=sys.stderr)
        return 1
    return subprocess.run([uv, "tool", "upgrade", "jiblia"], check=False).returncode


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    # Whatever follows "--" is a URL, even if it looks like an option.
    split = argv.index("--") if "--" in argv else len(argv)
    parser = build_parser()
    options, extra = parser.parse_known_args(argv[:split])
    extra = [clean_url(arg) for arg in extra] + argv[split:]

    try:
        if options.update:
            return update()
        if extra:
            if not options.playlist and any(map(is_video_in_playlist, extra)):
                print(
                    "Only the video is downloaded: add --playlist for the entire playlist.",
                    file=sys.stderr,
                )
            return download(options, extra)
        if sys.stdin.isatty():
            return interactive(options)
    except KeyboardInterrupt:
        print("\nInterrupted.", file=sys.stderr)
        return 130

    parser.print_usage(sys.stderr)
    print("jiblia: error: no URL given", file=sys.stderr)
    return 2
