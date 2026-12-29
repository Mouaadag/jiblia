# Jiblia

Download videos from YouTube, TikTok, X, Instagram, Reddit, Vimeo and
[1000+ other sites](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md)
with one short command. Jiblia is a thin layer of sensible defaults on top of
[yt-dlp](https://github.com/yt-dlp/yt-dlp).

## Installation

You need [uv](https://docs.astral.sh/uv/getting-started/installation/), which takes care
of Python, yt-dlp and the JavaScript runtime that YouTube requires:

```bash
uv tool install git+https://github.com/mouaadag/jiblia
```

[ffmpeg](https://ffmpeg.org/) is strongly recommended: without it, quality is limited and
`--audio` does not work. Install it with `brew install ffmpeg` (macOS),
`sudo apt install ffmpeg` (Debian/Ubuntu) or `winget install ffmpeg` (Windows).

**Coming from a version before 4.0?** Use the script below instead: it replaces the old command.

```bash
curl -fsSL https://raw.githubusercontent.com/mouaadag/jiblia/main/install.sh | sh
```

## Usage

```bash
# Ask for URLs one after the other
jiblia

# Download one or more videos to ~/Downloads
jiblia "https://vimeo.com/123456789" "https://youtu.be/VIDEO_ID"

# Choose the folder and limit the resolution
jiblia "URL" -o ~/Movies --quality 720

# Audio only, as mp3
jiblia "URL" --audio

# With subtitles
jiblia "URL" --subs fr,en

# Every URL listed in a file, one per line
jiblia -a urls.txt

# Private content you can see in your browser
jiblia "URL" --cookies-from-browser firefox
```

| Option | Effect |
|--------|--------|
| `-o`, `-out`, `--output DIR` | Output directory (default: `~/Downloads`) |
| `--playlist` | Download the whole playlist when the URL is a video inside one |
| `--audio` | Save the audio only, as mp3 |
| `--quality HEIGHT` | Maximum resolution, or the closest one available |
| `--subs LANGS` | Also save subtitles, automatic ones included |
| `-U`, `--update` | Update Jiblia and yt-dlp |

### Playlists

The URL of a playlist downloads all of it, into its own folder with numbered files. The URL of
a video *inside* a playlist downloads that video only, unless you add `--playlist`.

### yt-dlp options

Any other option goes to yt-dlp, for example `--format`, `--download-archive` or `--no-quiet`
to see every step. See the
[full list](https://github.com/yt-dlp/yt-dlp#usage-and-options). Two differences:

- `-o`/`--output` is a directory, not a file name template.
- yt-dlp's configuration files are ignored. To use one, add `--config-locations PATH`.

### In scripts

Nothing is asked when a URL is given. The exit code is 0 on success and non-zero if
any download failed; the others still go through.

## Troubleshooting

**A site stopped working.** Sites change often and yt-dlp follows: run `jiblia --update`.

**`jiblia` is not found.** Run `uv tool update-shell`, then open a new terminal.

## Development

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[MIT](LICENSE). Only download content you have the right to download.
