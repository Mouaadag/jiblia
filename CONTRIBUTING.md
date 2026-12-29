# Contributing to Jiblia

You need [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/mouaadag/jiblia.git
cd jiblia
uv run jiblia --help
```

Before opening a pull request:

```bash
uv run ruff check .
uv run ruff format .
uv run pytest
```

The tests run the real yt-dlp against a local web server, so they need no network access.

## Where things go

All the code is in `src/jiblia/cli.py`. Jiblia translates its few options into yt-dlp arguments
and passes everything else through. Before adding an option, check that yt-dlp does not already
have it: if it does, it works as is.

A site that does not download is almost always a yt-dlp matter. Try `yt-dlp URL` first, and report
it [there](https://github.com/yt-dlp/yt-dlp/issues) if it fails too.

## Bug reports

Include the output of `jiblia --version`, the full command and its output with `--verbose`.
Remove any cookie or password from it.
