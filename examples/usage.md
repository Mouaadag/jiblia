# 📚 Jiblia Usage Examples

## Basic Usage

### Download a YouTube video
```bash
jiblia "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
```

### Download a TikTok video
```bash
jiblia "https://www.tiktok.com/@username/video/1234567890"
```

### Download a Twitter video
```bash
jiblia "https://twitter.com/username/status/1234567890"
```

## Advanced Usage

### Download to specific directory
```bash
jiblia "https://youtube.com/watch?v=..." -out="~/Movies"
```

### Interactive mode with custom output
```bash
jiblia -out="~/Downloads/Videos"
```

### Download with specific quality
```bash
jiblia "URL" --format "best[height<=720]"
```

### Download playlist
```bash
jiblia "https://youtube.com/playlist?list=..." -out="~/Music/Playlist"
```

## Platform-Specific Examples

### Instagram
```bash
# Download Instagram post
jiblia "https://www.instagram.com/p/ABC123/"

# Download Instagram story (if public)
jiblia "https://www.instagram.com/stories/username/123456789"
```

### Reddit
```bash
jiblia "https://www.reddit.com/r/videos/comments/abc123/video_title/"
```

### Twitch
```bash
# Download Twitch clip
jiblia "https://clips.twitch.tv/ClipName"

# Download Twitch VOD
jiblia "https://www.twitch.tv/videos/123456789"
```

### Vimeo
```bash
jiblia "https://vimeo.com/123456789"
```

## Tips & Tricks

### Download multiple videos
Create a script to download multiple URLs:
```bash
#!/bin/bash
jiblia "https://youtube.com/watch?v=video1"
jiblia "https://youtube.com/watch?v=video2"
jiblia "https://youtube.com/watch?v=video3"
```

### Use with find command
```bash
# Download all URLs from a text file
while read url; do
    jiblia "$url"
done < urls.txt
```