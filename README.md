# 🌐 Jiblia - Universal Video Downloader

A powerful command-line tool for downloading videos from **1000+ platforms** using yt-dlp. Simple, fast, and works everywhere.

```
📺 YouTube | 🎤 TikTok | 🐦 Twitter | 📷 Instagram
👥 Facebook | 🤖 Reddit | 🟣 Twitch | 🎬 Vimeo + 1000+ more!
```

## ✨ Features

- 🌍 **Universal Support**: Download from 1000+ platforms via yt-dlp
- 📁 **Smart Defaults**: Automatically saves to ~/Downloads/ 
- 🎵 **Playlist Support**: Download entire playlists with organized folder structure
- 🎯 **Interactive Mode**: Easy-to-use prompts for URLs and options
- 🚀 **Fast & Reliable**: Built on battle-tested yt-dlp
- 📊 **Progress Tracking**: Real-time download progress with statistics
- 🔧 **Flexible Output**: Choose custom download locations
- 🛡️ **Error Handling**: Graceful fallbacks and helpful error messages
- 🎨 **Platform Detection**: Automatic optimization for different platforms

## 🚀 Quick Start

### One-Line Installation

```bash
curl -fsSL https://raw.githubusercontent.com/yourusername/jiblia/main/install.sh | bash
```

### Manual Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/yourusername/jiblia.git
   cd jiblia
   ```

2. **Run the installer**:
   ```bash
   ./install.sh
   ```

3. **Start downloading**:
   ```bash
   jiblia
   ```

## 📖 Usage

### Interactive Mode
```bash
jiblia
```
Prompts you for a URL and uses ~/Downloads/ as default location.

### Direct Download
```bash
jiblia "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
```

### Custom Output Directory
```bash
jiblia "https://youtube.com/watch?v=..." -out="/path/to/folder"
```

### Download Entire Playlist
```bash
jiblia "https://youtube.com/playlist?list=PLrAXtmRdnEQy..." --playlist
```

### Playlist to Custom Directory
```bash
jiblia "https://youtube.com/playlist?list=PLrAXtmRdnEQy..." --playlist -out="/path/to/folder"
```

### Interactive with Custom Directory
```bash
jiblia -out="/path/to/folder"
```

## 🌐 Supported Platforms

Jiblia supports **all platforms that yt-dlp supports**, including:

| Platform | Status | Notes |
|----------|--------|-------|
| 📺 **YouTube** | ✅ Full Support | Videos, playlists, live streams, channels |
| 🎤 **TikTok** | ✅ Full Support | All public videos |
| 🐦 **Twitter/X** | ✅ Full Support | Videos and GIFs |
| 📷 **Instagram** | ✅ Full Support | Posts, stories, reels |
| 👥 **Facebook** | ✅ Full Support | Public videos |
| 🤖 **Reddit** | ✅ Full Support | Video posts |
| 🟣 **Twitch** | ✅ Full Support | VODs and clips |
| 🎬 **Vimeo** | ✅ Full Support | All public videos |
| 📱 **And 1000+ more!** | ✅ | [Full list here](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md) |

## 🛠️ Requirements

- **Python 3.6+** (automatically checked during installation)
- **yt-dlp** (automatically installed)
- **ffmpeg** (recommended for best quality video merging)

### Installing ffmpeg (optional but recommended)

**macOS** (Homebrew):
```bash
brew install ffmpeg
```

**Ubuntu/Debian**:
```bash
sudo apt install ffmpeg
```

**Windows** (Chocolatey):
```bash
choco install ffmpeg
```

## 📁 Directory Structure

```
jiblia/
├── bin/
│   ├── jiblia          # Main executable script
│   └── script.py       # Python downloader logic
├── docs/               # Documentation
├── examples/           # Usage examples
├── install.sh          # Installation script
├── README.md           # This file
└── LICENSE             # License information
```

## ⚙️ Configuration

### Default Download Location

By default, jiblia saves files to `~/Downloads/`. You can:

1. **Use -out flag**: `jiblia "URL" -out="/custom/path"`
2. **Set during interactive mode**: Choose custom path when prompted

### Platform-Specific Options

Jiblia automatically optimizes downloads based on the platform:

- **YouTube**: Downloads best quality video+audio, includes subtitles
- **TikTok**: Optimized for mobile video formats
- **Twitter**: Handles video tweets and GIFs
- **Instagram**: Works with posts, stories, and reels

## 🔧 Advanced Usage

### Playlist Features

🎵 **Smart Playlist Detection**: Automatically detects playlist URLs and asks if you want to download the entire playlist

🗂️ **Organized Downloads**: Creates a folder with the playlist name and numbers each video (01, 02, 03...)

📝 **Flexible Options**: 
- Use `--playlist` flag to force playlist download
- Interactive prompts when playlist URLs are detected
- Single video download from playlist URLs (just say "no" when prompted)

**Playlist URL Examples:**
```bash
# YouTube playlists
jiblia "https://youtube.com/playlist?list=PLrAXtmRdnEQy..." --playlist

# Video in playlist (will ask if you want full playlist)
jiblia "https://youtube.com/watch?v=VIDEO_ID&list=PLAYLIST_ID"
```

### Environment Variables

- `JIBLIA_EXEC_DIR`: Set by jiblia to remember execution directory

### Command Line Options

All yt-dlp options can be passed through:

```bash
# Download specific format
jiblia "URL" --format "best[height<=720]"

# Download playlist (creates folder with playlist name)
jiblia "https://youtube.com/playlist?list=..." --playlist -out="~/Music"

# Download single video from playlist (ignores other videos)
jiblia "https://youtube.com/watch?v=abc&list=xyz"
```

## 🐛 Troubleshooting

### Common Issues

**1. Command not found: jiblia**
```bash
# Make sure ~/.local/bin is in your PATH
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc
```

**2. Permission denied**
```bash
# Make sure the script is executable
chmod +x ~/.jiblia/jiblia
```

**3. yt-dlp not found**
```bash
# Install yt-dlp manually
brew install yt-dlp
# or
pipx install yt-dlp
```

**4. FFmpeg warnings**
```bash
# Install ffmpeg for best quality
brew install ffmpeg  # macOS
sudo apt install ffmpeg  # Linux
```

### Getting Help

```bash
jiblia --help
```

## 🚧 Development

### Local Development Setup

```bash
git clone https://github.com/yourusername/jiblia.git
cd jiblia
./install.sh
```

### Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Commit your changes: `git commit -m 'Add amazing feature'`
4. Push to the branch: `git push origin feature/amazing-feature`
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **[yt-dlp](https://github.com/yt-dlp/yt-dlp)**: The powerful engine behind jiblia
- **[FFmpeg](https://ffmpeg.org/)**: For video/audio processing
- **Community**: For testing and feedback

## 📊 Statistics

- **1000+ platforms** supported
- **0 configuration** required
- **1 command** to download anything
- **∞ possibilities**

---

**Made with ❤️ for the community**

*Star ⭐ this repo if you find it useful!*
