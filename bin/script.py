#!/usr/bin/env python3
"""
Universal Video Downloader Script

A comprehensive video downloader supporting 1000+ platforms through yt-dlp
with interactive interface, progress tracking, and flexible output path configuration.
Uses yt-dlp for reliable video downloading with support for various formats and quality options.

Supported Platforms:
    - YouTube, TikTok, Twitter/X, Instagram
    - Facebook, Reddit, Twitch, Vimeo
    - And 1000+ other platforms supported by yt-dlp
    - Automatically detects and handles any supported URL

Features:
    - Interactive URL input with platform detection and validation
    - Real-time progress bar with download statistics
    - Flexible output path configuration (current directory or custom path)
    - Automatic URL cleaning (fixes shell escaping issues)
    - Platform-specific optimization and format selection
    - Error handling and recovery options
    - Multiple download sessions support

Usage:
    python script.py                                    # Interactive mode, saves to current directory
    python script.py "https://youtube.com/watch?v=..."  # Download to current directory  
    python script.py "https://tiktok.com/@user/video/..." # Download TikTok video
    python script.py "url" -out="/path/to/folder"       # Download to specific folder
    python script.py -out="/path/to/folder"             # Interactive mode with custom output

Requirements:
    - Python 3.6+
    - yt-dlp (automatically installed if missing)
    - ffmpeg (recommended for best quality merging)

Author: Multi-Platform Video Downloader Script
Version: 3.0
Last Modified: August 2025
"""

import argparse
import getpass
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.parse
from typing import Any, Dict, Optional

# Platform support for multi-platform video downloading
SUPPORTED_PLATFORMS = {
    'youtube': {
        'domains': ['youtube.com', 'youtu.be', 'm.youtube.com'],
        'emoji': '📺',
        'name': 'YouTube'
    },
    'tiktok': {
        'domains': ['tiktok.com', 'vm.tiktok.com'],
        'emoji': '🎤',
        'name': 'TikTok'
    },
    'twitter': {
        'domains': ['twitter.com', 'x.com', 't.co'],
        'emoji': '🐦',
        'name': 'Twitter/X'
    },
    'instagram': {
        'domains': ['instagram.com', 'instagr.am'],
        'emoji': '📷',
        'name': 'Instagram'
    }
}

# Get current username
# username = getpass.getuser()

# Default save path - dynamically set to user's Downloads folder
DEFAULT_SAVE_PATH = os.path.expanduser("~/Downloads/")
LOCAL_YT_DLP_VENV = os.path.expanduser("~/.jiblia/yt-dlp-venv")

# Platform-specific installation instructions
PLATFORM_REQUIREMENTS = {
    'youtube': "No additional requirements beyond yt-dlp",
    'tiktok': "Ensure yt-dlp is updated to latest version for TikTok support",
    'twitter': "May require session cookies for private content",
    'instagram': "May require login for private content or stories"
}


def parse_arguments() -> argparse.Namespace:
    """
    Parse and validate command line arguments.

    Creates an argument parser for the multi-platform video downloader script with support
    for URL input and custom output directory specification.

    Returns:
        argparse.Namespace: Parsed command line arguments containing:
            - url (Optional[str]): Video URL to download (YouTube, TikTok, Twitter, Instagram)
            - output (Optional[str]): Custom output directory path
            - playlist (bool): Whether to download entire playlist

    Examples:
        >>> args = parse_arguments()  # From sys.argv
        >>> print(args.url)  # Video URL if provided
        >>> print(args.output)  # Output path if specified
        >>> print(args.playlist)  # True if playlist download requested
    """
    parser = argparse.ArgumentParser(
        description="Universal Video Downloader (1000+ platforms via yt-dlp)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python script.py                                    # Interactive mode, saves to current directory
  python script.py "https://youtube.com/watch?v=..."  # Download YouTube video
  python script.py "https://tiktok.com/@user/video/..." # Download TikTok video
  python script.py "https://reddit.com/r/videos/..."  # Download Reddit video
  python script.py "https://vimeo.com/123456789"      # Download Vimeo video
  python script.py "url" -out="/path/to/folder"       # Download to specific folder
  python script.py -out="/path/to/folder"             # Interactive mode with custom output
  python script.py "playlist_url" --playlist          # Download entire playlist
  python script.py "playlist_url" --playlist -out="/path/to/folder" # Playlist to specific folder

Supported platforms: YouTube, TikTok, Twitter, Instagram, Facebook, Reddit, Twitch, Vimeo, and 1000+ more!
        """,
    )

    parser.add_argument("url", nargs="?", help="Video URL to download from any supported platform (1000+ sites)")
    parser.add_argument(
        "-out", "--output", help="Output directory (default: current directory)"
    )
    parser.add_argument(
        "--playlist", action="store_true", help="Download entire playlist (creates folder with playlist name)"
    )

    return parser.parse_args()


def is_playlist_url(url: str) -> bool:
    """
    Detect if a URL is likely a playlist URL.
    
    Args:
        url (str): Video URL to check
    
    Returns:
        bool: True if the URL appears to be a playlist, False otherwise
    
    Examples:
        >>> is_playlist_url("https://www.youtube.com/playlist?list=PLrAXtmRdnEQy6nuLMlWkJYGYTq9RqGoIF")
        True
        >>> is_playlist_url("https://www.youtube.com/watch?v=dQw4w9WgXcQ&list=PLrAXtmRdnEQy6nuLMlWkJYGYTq9RqGoIF")
        True
        >>> is_playlist_url("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
        False
    """
    url_lower = url.lower()
    
    # YouTube playlist patterns
    if ('list=' in url_lower and 'youtube.com' in url_lower) or '/playlist' in url_lower:
        return True
    
    # Other common playlist indicators
    playlist_keywords = ['playlist', 'album', 'collection', 'series']
    return any(keyword in url_lower for keyword in playlist_keywords)


def get_playlist_name(url: str) -> Optional[str]:
    """
    Extract playlist name from yt-dlp info for creating folder.
    
    Args:
        url (str): Playlist URL
        
    Returns:
        Optional[str]: Playlist name if extractable, None otherwise
    """
    try:
        # Use yt-dlp to get playlist info
        yt_dlp = find_yt_dlp() or "yt-dlp"
        command = [yt_dlp, "--dump-json", "--playlist-items", "1", url]
        result = subprocess.run(command, capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            for line in result.stdout.strip().split('\n'):
                if line.strip():
                    try:
                        data = json.loads(line)
                        # Try different fields for playlist name
                        playlist_name = (
                            data.get('playlist_title') or 
                            data.get('playlist') or 
                            data.get('uploader') or 
                            'Playlist'
                        )
                        if playlist_name and playlist_name.strip():
                            # Clean the name for use as folder name
                            import re
                            clean_name = re.sub(r'[<>:"/\\|?*]', '_', playlist_name)
                            return clean_name[:100]  # Limit length
                    except json.JSONDecodeError:
                        continue
        
    except (subprocess.TimeoutExpired, subprocess.CalledProcessError, FileNotFoundError):
        pass
    
    return None


def detect_platform(url: str) -> str:
    """
    Detect the platform from a given URL for common platforms.
    
    Note: This only detects major platforms for UI purposes.
    yt-dlp will handle ALL supported platforms automatically.

    Args:
        url (str): Video URL to analyze

    Returns:
        str: Platform name or 'other' for any other yt-dlp supported platform

    Examples:
        >>> detect_platform("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
        'youtube'
        >>> detect_platform("https://reddit.com/r/videos/comments/123")
        'other'
    """
    url_lower = url.lower()
    
    # Major platforms for specific handling
    if any(domain in url_lower for domain in ['youtube.com', 'youtu.be', 'm.youtube.com']):
        return 'youtube'
    elif any(domain in url_lower for domain in ['tiktok.com', 'vm.tiktok.com']):
        return 'tiktok'
    elif any(domain in url_lower for domain in ['twitter.com', 'x.com', 't.co']):
        return 'twitter'
    elif any(domain in url_lower for domain in ['instagram.com', 'instagr.am']):
        return 'instagram'
    elif any(domain in url_lower for domain in ['facebook.com', 'fb.com']):
        return 'facebook'
    elif any(domain in url_lower for domain in ['reddit.com']):
        return 'reddit'
    elif any(domain in url_lower for domain in ['twitch.tv']):
        return 'twitch'
    elif any(domain in url_lower for domain in ['vimeo.com']):
        return 'vimeo'
    else:
        return 'other'  # Any other yt-dlp supported platform


def clean_video_url(url: Optional[str]) -> Optional[str]:
    """
    Clean and normalize video URLs by fixing common formatting issues.

    Removes shell escaping characters, normalizes URL structure, and handles
    common URL encoding problems that can occur when URLs are passed through
    command line interfaces or copied from browsers.

    Args:
        url (Optional[str]): Raw video URL that may contain escaping or formatting issues

    Returns:
        Optional[str]: Cleaned and normalized video URL, or None if input was None

    Examples:
        >>> clean_video_url("https://www.youtube.com/watch\\?v\\=dQw4w9WgXcQ")
        'https://www.youtube.com/watch?v=dQw4w9WgXcQ'

        >>> clean_video_url("https://youtu.be/dQw4w9WgXcQ#t=30")
        'https://youtu.be/dQw4w9WgXcQ'

    Note:
        This function handles common issues like:
        - Shell escaping (\\?, \\=, \\&)
        - URL fragments (#t=30)
        - URL normalization through parsing
    """
    if not url:
        return url

    # Remove shell escaping (backslashes before special characters)
    cleaned_url = url.replace("\\?", "?").replace("\\=", "=").replace("\\&", "&")

    # Remove any trailing parameters that might cause issues
    # Split by # to remove fragments, then rejoin
    if "#" in cleaned_url:
        cleaned_url = cleaned_url.split("#")[0]

    # Fix common URL encoding issues
    try:
        # Parse and reconstruct the URL to normalize it
        parsed = urllib.parse.urlparse(cleaned_url)
        if parsed.scheme and parsed.netloc:
            cleaned_url = urllib.parse.urlunparse(parsed)
    except:
        # If parsing fails, continue with basic cleaning
        pass

    return cleaned_url


def get_video_url() -> tuple[str, str, bool]:
    """
    Interactively prompt user for a video URL with platform and playlist detection.

    Accepts URLs from ANY platform supported by yt-dlp (1000+ platforms).
    Automatically cleans URLs, detects major platforms for optimization, 
    and asks user about playlist download preference.

    Returns:
        tuple[str, str, bool]: A tuple containing (cleaned_url, platform, is_playlist_download)

    Raises:
        KeyboardInterrupt: If user interrupts the input process (Ctrl+C)

    Examples:
        >>> url, platform, is_playlist = get_video_url()
        Enter video URL: https://www.youtube.com/playlist?list=PLrAXtmRdnEQy6nuLMlWkJYGYTq9RqGoIF
        🎵 Playlist detected! 
        📁 Download entire playlist? (y/n): y
        ✅ YouTube playlist selected for download
        >>> print(url, platform, is_playlist)
        'https://www.youtube.com/playlist?list=PLrAXtmRdnEQy6nuLMlWkJYGYTq9RqGoIF' 'youtube' True

    Note:
        Supports ALL yt-dlp compatible platforms including:
        YouTube, TikTok, Twitter, Instagram, Facebook, Reddit, Twitch, Vimeo, and 1000+ more
    """
    while True:
        url = input("\nEnter video URL from any supported platform: ").strip()

        if not url:
            print("❌ Please enter a valid URL.")
            continue

        # Clean the URL first
        cleaned_url = clean_video_url(url)
        
        # Basic URL validation - just check if it looks like a URL
        if not (cleaned_url.startswith('http://') or cleaned_url.startswith('https://')):
            print("❌ Please enter a valid URL starting with http:// or https://")
            print("   Popular platforms:")
            print("   📺 YouTube: https://www.youtube.com/watch?v=VIDEO_ID")
            print("   🎤 TikTok:  https://www.tiktok.com/@user/video/VIDEO_ID")
            print("   🐦 Twitter: https://twitter.com/user/status/TWEET_ID")
            print("   📷 Instagram: https://www.instagram.com/p/POST_ID/")
            print("   📱 + 1000+ other platforms supported by yt-dlp")
            continue
        
        # Detect platform for optimization
        platform = detect_platform(cleaned_url)
        
        # Check if it's a playlist URL
        is_playlist_url_detected = is_playlist_url(cleaned_url)
        download_playlist = False

        if cleaned_url != url:
            print(f"🔧 Cleaned URL: {cleaned_url}")
        
        if platform == 'other':
            print(f"✅ URL accepted - yt-dlp will attempt to download from this platform")
        else:
            print(f"✅ {platform.title()} URL detected")
            
        # Ask about playlist download if playlist detected
        if is_playlist_url_detected:
            print("🎵 Playlist detected!")
            while True:
                playlist_choice = input("📁 Download entire playlist? (y/n): ").strip().lower()
                if playlist_choice in ["y", "yes"]:
                    download_playlist = True
                    print(f"✅ {platform.title()} playlist selected for download")
                    break
                elif playlist_choice in ["n", "no"]:
                    download_playlist = False
                    print(f"✅ Single video from {platform.title()} playlist selected")
                    break
                else:
                    print("❌ Please enter 'y' for yes or 'n' for no.")
        
        return cleaned_url, platform, download_playlist


def get_output_path(custom_path: Optional[str] = None) -> str:
    """
    Determine the output directory for downloaded videos.

    Resolves the output path based on priority:
    1. Custom path provided via argument
    2. User's Downloads folder as default

    Args:
        custom_path (Optional[str]): Custom output directory path.
                                   Supports tilde expansion (~) and relative paths.

    Returns:
        str: Absolute path to the output directory

    Examples:
        >>> get_output_path("/home/user/Videos")
        '📁 Using custom output path: /home/user/Videos'
        '/home/user/Videos'

        >>> get_output_path("~/Downloads")
        '📁 Using custom output path: /home/user/Downloads'
        '/home/user/Downloads'

        >>> get_output_path()  # Default fallback
        '📁 Using default Downloads folder: /home/user/Downloads'
        '/home/user/Downloads'

    Note:
        The function automatically expands user home directory (~) and converts
        relative paths to absolute paths for consistency.
    """
    if custom_path:
        # Use custom path provided
        output_path = os.path.abspath(os.path.expanduser(custom_path))
        print(f"📁 Using custom output path: {output_path}")
    else:
        # Use user's Downloads folder as default
        output_path = DEFAULT_SAVE_PATH
        print(f"📁 Using default Downloads folder: {output_path}")

    return output_path


def get_local_yt_dlp_path() -> str:
    """Return the yt-dlp executable path inside Jiblia's local virtualenv."""
    bin_dir = "Scripts" if os.name == "nt" else "bin"
    executable = "yt-dlp.exe" if os.name == "nt" else "yt-dlp"
    return os.path.join(LOCAL_YT_DLP_VENV, bin_dir, executable)


def find_yt_dlp() -> Optional[str]:
    """Find an available yt-dlp executable without modifying the system."""
    configured_path = os.environ.get("JIBLIA_YTDLP_PATH")
    if configured_path and os.path.isfile(configured_path) and os.access(configured_path, os.X_OK):
        return configured_path

    system_path = shutil.which("yt-dlp")
    if system_path:
        return system_path

    for candidate in (
        os.path.expanduser("~/.local/bin/yt-dlp"),
        "/opt/homebrew/bin/yt-dlp",
        "/usr/local/bin/yt-dlp",
    ):
        if os.path.isfile(candidate) and os.access(candidate, os.X_OK):
            return candidate

    local_path = get_local_yt_dlp_path()
    if os.path.isfile(local_path) and os.access(local_path, os.X_OK):
        return local_path

    return None


def install_yt_dlp() -> Optional[str]:
    """
    Automatically install yt-dlp package if it's not available.

    Attempts to install yt-dlp as an executable using pipx, Homebrew, or a
    Jiblia-owned virtual environment. This avoids writing into externally
    managed Python environments such as Homebrew Python.
    This function is called automatically when yt-dlp command is not found.

    Returns:
        Optional[str]: Path to yt-dlp if installation was successful, otherwise None

    Raises:
        subprocess.CalledProcessError: If an installation command fails

    Examples:
        >>> yt_dlp_path = install_yt_dlp()
        >>> if yt_dlp_path:
        ...     print(f"yt-dlp is now available at {yt_dlp_path}")
        Installing yt-dlp...
        yt-dlp installed successfully!

    Note:
        Requires internet connection for downloading.
        Falls back to manual installation instructions if automatic install fails.
    """
    existing_path = find_yt_dlp()
    if existing_path:
        return existing_path

    print("Installing yt-dlp...")

    install_methods = []
    pipx_path = shutil.which("pipx")
    if pipx_path:
        install_methods.append(("pipx", [pipx_path, "install", "yt-dlp"]))

    brew_path = shutil.which("brew")
    if brew_path:
        install_methods.append(("Homebrew", [brew_path, "install", "yt-dlp"]))

    for label, command in install_methods:
        try:
            print(f"Trying {label}: {' '.join(command)}")
            subprocess.check_call(command)
            installed_path = find_yt_dlp()
            if installed_path:
                print(f"yt-dlp installed successfully at {installed_path}!")
                return installed_path
        except subprocess.CalledProcessError:
            print(f"{label} install failed, trying next method...")

    local_path = get_local_yt_dlp_path()
    venv_python = os.path.join(
        LOCAL_YT_DLP_VENV,
        "Scripts" if os.name == "nt" else "bin",
        "python.exe" if os.name == "nt" else "python",
    )

    try:
        if not os.path.exists(venv_python):
            print(f"Creating local yt-dlp environment at {LOCAL_YT_DLP_VENV}...")
            subprocess.check_call([sys.executable, "-m", "venv", LOCAL_YT_DLP_VENV])

        print("Installing yt-dlp into Jiblia's local environment...")
        subprocess.check_call([venv_python, "-m", "pip", "install", "--upgrade", "yt-dlp"])

        if os.path.isfile(local_path):
            print(f"yt-dlp installed successfully at {local_path}!")
            return local_path
    except subprocess.CalledProcessError:
        pass

    print("Failed to install yt-dlp automatically.")
    print("Please install it manually with one of:")
    print("  brew install yt-dlp")
    print("  pipx install yt-dlp")
    print(f"  {sys.executable} -m venv {LOCAL_YT_DLP_VENV} && {venv_python} -m pip install yt-dlp")
    return None


def progress_hook(d: Dict[str, Any]) -> None:
    """
    Progress callback function for yt-dlp to display real-time download progress.

    Called by yt-dlp during download process to provide status updates.
    Displays a visual progress bar with download statistics including
    percentage, file sizes, and download speed.

    Args:
        d (Dict[str, Any]): Progress dictionary from yt-dlp containing:
            - status (str): Current status ('downloading', 'finished', etc.)
            - total_bytes (int): Total file size in bytes
            - downloaded_bytes (int): Downloaded bytes so far
            - speed (float): Current download speed in bytes/second
            - filename (str): Name of the file being downloaded

    Examples:
        >>> # Called automatically by yt-dlp
        >>> progress_hook({'status': 'downloading', 'total_bytes': 1000000,
        ...                'downloaded_bytes': 500000, 'speed': 50000})
        🎥 [████████████████░░░░░] 50.0% (488.3 KB/976.6 KB) @ 48.8 KB/s

    Note:
        This function uses carriage return (\\r) to update the same line,
        creating an animated progress bar effect.
    """
    if d["status"] == "downloading":
        # Get download info
        total_bytes = d.get("total_bytes") or d.get("total_bytes_estimate", 0)
        downloaded_bytes = d.get("downloaded_bytes", 0)
        speed = d.get("speed", 0)

        if total_bytes > 0:
            # Calculate percentage
            percentage = (downloaded_bytes / total_bytes) * 100

            # Create progress bar
            bar_length = 50
            filled_length = int(bar_length * downloaded_bytes // total_bytes)
            bar = "█" * filled_length + "░" * (bar_length - filled_length)

            # Format file size
            def format_bytes(bytes_val: float) -> str:
                """Convert bytes to human-readable format."""
                for unit in ["B", "KB", "MB", "GB"]:
                    if bytes_val < 1024.0:
                        return f"{bytes_val:.1f} {unit}"
                    bytes_val /= 1024.0
                return f"{bytes_val:.1f} TB"

            # Format speed
            speed_str = format_bytes(speed) + "/s" if speed else "0 B/s"

            # Print progress bar
            print(
                f"\r🎥 [{bar}] {percentage:.1f}% ({format_bytes(downloaded_bytes)}/{format_bytes(total_bytes)}) @ {speed_str}",
                end="",
                flush=True,
            )

    elif d["status"] == "finished":
        print(f"\n✅ Download completed: {d['filename']}")


def get_platform_specific_options(platform: str) -> dict:
    """
    Get platform-specific download options for yt-dlp.

    Args:
        platform (str): Platform name

    Returns:
        dict: Platform-specific options for yt-dlp
    """
    # Default options that work well for most platforms
    default_options = {
        'format': None,  # Let yt-dlp choose the best format automatically
        'writeinfojson': True,
        'writethumbnail': True,
        'ignoreerrors': True,
    }

    # Platform-specific optimizations
    platform_options = {
        'youtube': {
            'format': None,  # Let yt-dlp choose automatically to avoid format issues
            'writesubtitles': True,
            'writeautomaticsub': True,
            'subtitleslangs': ['en'],
            'ignoreerrors': True,
        },
        'twitch': {
            'format': 'best[ext=mp4]/best',
            'writeinfojson': True,
            'writethumbnail': True,
            'ignoreerrors': True,
        }
    }

    return platform_options.get(platform, default_options)


def download_with_yt_dlp(url: str, output_path: str, platform: str = 'youtube', is_playlist: bool = False) -> bool:
    """
    Download video or playlist using yt-dlp with real-time progress display and platform-specific optimization.

    Downloads a video or entire playlist from supported platforms to the specified output directory with progress tracking,
    error handling, and automatic fallback options. Handles directory creation,
    permission checks, and provides detailed progress feedback.

    Args:
        url (str): Valid video or playlist URL to download
        output_path (str): Absolute path to output directory
        platform (str): Platform name for optimization ('youtube', 'tiktok', 'twitter', 'instagram')
        is_playlist (bool): Whether to download entire playlist (creates subfolder with playlist name)

    Returns:
        bool: True if download completed successfully, False otherwise

    Raises:
        subprocess.CalledProcessError: If yt-dlp command fails
        FileNotFoundError: If yt-dlp is not installed and auto-install fails
        PermissionError: If output directory is not writable

    Examples:
        >>> success = download_with_yt_dlp("https://youtube.com/watch?v=dQw4w9WgXcQ",
        ...                               "/home/user/Downloads", "youtube")
        🎯 Downloading YouTube video from: https://youtube.com/watch?v=dQw4w9WgXcQ
        📁 Output directory: /home/user/Downloads
        ⏳ Starting download...
        🎥 [██████████████████████████] 100.0% (3.5 MB/3.5 MB) @ 1.2 MB/s
        🎉 Download completed successfully!
        True
        
        >>> success = download_with_yt_dlp("https://youtube.com/playlist?list=PLrAXtmRdnEQy...",
        ...                               "/home/user/Downloads", "youtube", True)
        🎯 Downloading YouTube playlist 🎵 from: https://youtube.com/playlist?list=PLrAXtmRdnEQy...
        📁 Getting playlist info...
        📁 Playlist folder: /home/user/Downloads/My_Awesome_Playlist
        True

    Note:
        - Automatically creates output directory if it doesn't exist
        - For playlists, creates subfolder with playlist name
        - Falls back to ~/Downloads if permission denied
        - Uses platform-specific format preferences
        - Shows real-time progress with file size and speed
        - Installs yt-dlp automatically if missing
    """
    # Handle playlist downloads - create subfolder with playlist name
    final_output_path = output_path
    if is_playlist:
        print("📁 Getting playlist info...")
        playlist_name = get_playlist_name(url)
        
        if playlist_name:
            final_output_path = os.path.join(output_path, playlist_name)
            print(f"📁 Playlist folder: {final_output_path}")
        else:
            # Fallback to generic playlist folder
            final_output_path = os.path.join(output_path, "Playlist")
            print(f"📁 Using generic playlist folder: {final_output_path}")
    
    # Make sure the output directory exists
    try:
        os.makedirs(final_output_path, exist_ok=True)
        # Test write permissions by creating a small test file
        test_file = os.path.join(final_output_path, ".test_write_permission")
        with open(test_file, "w") as f:
            f.write("test")
        os.remove(test_file)
    except PermissionError:
        print(f"❌ Permission denied: Cannot write to {final_output_path}")
        print(f"📁 Trying alternative location: ~/Downloads")
        final_output_path = os.path.expanduser("~/Downloads")
        if is_playlist and playlist_name:
            final_output_path = os.path.join(final_output_path, playlist_name)
        os.makedirs(final_output_path, exist_ok=True)
    except Exception as e:
        print(f"❌ Error creating directory: {e}")
        print("📁 Trying alternative location: ~/Downloads")
        final_output_path = os.path.expanduser("~/Downloads")
        if is_playlist and playlist_name:
            final_output_path = os.path.join(final_output_path, playlist_name)
        os.makedirs(final_output_path, exist_ok=True)

    # Get platform-specific options
    platform_options = get_platform_specific_options(platform)
    
    platform_emoji = {
        'youtube': '📺',
        'tiktok': '🎤',
        'twitter': '🐦',
        'instagram': '📷',
        'facebook': '👥',
        'reddit': '🤖',
        'twitch': '🟣',
        'vimeo': '🎬',
        'other': '🌐'
    }
    
    emoji = platform_emoji.get(platform, '🎥')
    content_type = "playlist 🎵" if is_playlist else "video"
    print(f"\n🎯 Downloading {platform.title()} {content_type} {emoji} from: {url}")
    print(f"📁 Output directory: {final_output_path}")
    print("⏳ Starting download...\n")

    # Set the output template (filename) with platform prefix
    if is_playlist:
        # For playlists, use numbered format with playlist index
        if platform == 'youtube':
            output_template = os.path.join(final_output_path, "%(playlist_index)02d - %(title)s.%(ext)s")
        else:
            output_template = os.path.join(final_output_path, f"[{platform.upper()}] %(playlist_index)02d - %(title)s.%(ext)s")
    else:
        # Single video templates
        if platform == 'youtube':
            output_template = os.path.join(final_output_path, "%(title)s.%(ext)s")
        else:
            output_template = os.path.join(final_output_path, f"[{platform.upper()}] %(title)s.%(ext)s")

    yt_dlp = find_yt_dlp()
    if not yt_dlp:
        print("❌ yt-dlp command not found. Attempting to install...")
        yt_dlp = install_yt_dlp()
        if not yt_dlp:
            return False

    # Build the yt-dlp command with platform-specific options
    command = [
        yt_dlp,
        url,
        "-o",
        output_template,
        "--newline",  # Force newlines for better progress parsing
    ]

    # Only add format option if specified (for YouTube, let yt-dlp choose automatically)
    if platform_options.get('format'):
        command.extend(["--format", platform_options['format']])
    
    # Add playlist or no-playlist option based on user choice
    if is_playlist:
        # Don't add --no-playlist, let it download the entire playlist
        command.extend(["--yes-playlist"])
    else:
        command.extend(["--no-playlist"])
    
    # Add platform-specific options
    if platform_options.get('writesubtitles'):
        command.extend(["--write-subs", "--write-auto-subs", "--sub-langs", "en"])
    if platform_options.get('writeinfojson'):
        command.append("--write-info-json")
    if platform_options.get('writethumbnail'):
        command.append("--write-thumbnail")
    if platform_options.get('ignoreerrors'):
        command.append("--ignore-errors")

    try:
        # Run the command with real-time output
        process = subprocess.Popen(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            universal_newlines=True,
        )

        # Process output line by line
        for line in process.stdout:
            line = line.strip()
            if line:
                # Parse download progress
                if "[download]" in line and "%" in line:
                    # Extract percentage and other info from yt-dlp output
                    try:
                        if "of" in line and "at" in line:
                            parts = line.split()
                            for i, part in enumerate(parts):
                                if "%" in part:
                                    percentage = part.replace("%", "")
                                    # Find file size info
                                    size_info = ""
                                    speed_info = ""
                                    for j in range(i + 1, len(parts)):
                                        if "of" in parts[j] and j + 1 < len(parts):
                                            size_info = f" ({parts[j]} {parts[j+1]})"
                                        if "at" in parts[j] and j + 1 < len(parts):
                                            speed_info = f" @ {parts[j+1]}"
                                            break

                                    # Create progress bar
                                    try:
                                        perc = float(percentage)
                                        bar_length = 50
                                        filled_length = int(bar_length * perc / 100)
                                        bar = "█" * filled_length + "░" * (
                                            bar_length - filled_length
                                        )
                                        print(
                                            f"\r🎥 [{bar}] {percentage}%{size_info}{speed_info}",
                                            end="",
                                            flush=True,
                                        )
                                    except ValueError:
                                        print(f"\r⏳ {line}", end="", flush=True)
                                    break
                    except:
                        print(f"\r⏳ {line}", end="", flush=True)
                elif "has already been downloaded" in line:
                    print(f"\n✅ {line}")
                elif "ERROR" in line or "error" in line.lower():
                    print(f"\n❌ {line}")

        # Wait for process to complete
        return_code = process.wait()

        if return_code == 0:
            content_type = "playlist" if is_playlist else "download"
            print(f"\n\n🎉 {platform.title()} {content_type} completed successfully!")
            print(f"📁 Files saved to: {final_output_path}")
            if is_playlist:
                print(f"🎵 All videos from the playlist have been downloaded")
            if platform in ['tiktok', 'twitter', 'instagram']:
                print(f"📝 Additional files (metadata, thumbnails) may have been saved")
            return True
        else:
            content_type = "playlist" if is_playlist else "download"
            print(f"\n❌ {platform.title()} {content_type} failed with exit code: {return_code}")
            return False

    except subprocess.CalledProcessError as e:
        print(f"\n❌ Error during download: {e}")

        # Check if ffmpeg is missing for merging
        if "ffmpeg is not installed" in str(e):
            print(
                "\n⚠️  NOTE: ffmpeg is required for merging video and audio. You can:"
            )
            print(
                "1. Install ffmpeg: brew install ffmpeg (macOS) or sudo apt install ffmpeg (Linux)"
            )
            print("2. Or download without merging using: --no-merge-files option")

        return False
    except FileNotFoundError:
        print("❌ yt-dlp command disappeared. Attempting to install...")
        if install_yt_dlp():
            print("🔄 Retrying download...")
            return download_with_yt_dlp(url, output_path, platform, is_playlist)
        return False


if __name__ == "__main__":
    print("🌐 Universal Video Downloader")
    print("=" * 50)
    print("📺 YouTube | 🎤 TikTok | 🐦 Twitter | 📷 Instagram")
    print("👥 Facebook | 🤖 Reddit | 🟣 Twitch | 🎬 Vimeo + 1000+ more!")
    print("=" * 50)

    # Parse command line arguments
    args = parse_arguments()

    # Get output path
    output_path = get_output_path(args.output)

    # Get video URL from arguments or ask user
    if args.url:
        # Clean the URL from command line arguments
        cleaned_url = clean_video_url(args.url)
        platform = detect_platform(cleaned_url)
        
        if not (cleaned_url.startswith('http://') or cleaned_url.startswith('https://')):
            print(f"❌ Invalid URL format: {args.url}")
            print("Please use a valid URL starting with http:// or https://")
            video_url, platform, is_playlist_download = get_video_url()
        else:
            if cleaned_url != args.url:
                print(f"🔧 Cleaned URL: {cleaned_url}")
            video_url = cleaned_url
            
            # Check if playlist flag was used or if URL looks like a playlist
            if args.playlist:
                is_playlist_download = True
                print(f"📋 Using {platform.title()} playlist URL from command line: {video_url}")
                print("🎵 Playlist download enabled via --playlist flag")
            elif is_playlist_url(cleaned_url):
                # URL looks like playlist but no flag - ask user
                print(f"📋 Using {platform.title()} URL from command line: {video_url}")
                print("🎵 Playlist detected in URL!")
                while True:
                    playlist_choice = input("📁 Download entire playlist? (y/n): ").strip().lower()
                    if playlist_choice in ["y", "yes"]:
                        is_playlist_download = True
                        print(f"✅ {platform.title()} playlist selected for download")
                        break
                    elif playlist_choice in ["n", "no"]:
                        is_playlist_download = False
                        print(f"✅ Single video from {platform.title()} playlist selected")
                        break
                    else:
                        print("❌ Please enter 'y' for yes or 'n' for no.")
            else:
                is_playlist_download = False
                print(f"📋 Using {platform.title()} URL from command line: {video_url}")
    else:
        video_url, platform, is_playlist_download = get_video_url()

    # Ask user if they want to continue
    content_type = "playlist" if is_playlist_download else "download"
    while True:
        choice = input(f"\n🔄 Continue with {platform.title()} {content_type}? (y/n): ").strip().lower()
        if choice in ["y", "yes"]:
            break
        elif choice in ["n", "no"]:
            print("👋 Download cancelled.")
            sys.exit(0)
        else:
            print("❌ Please enter 'y' for yes or 'n' for no.")

    # Try to download the video or playlist
    success = download_with_yt_dlp(video_url, output_path, platform, is_playlist_download)

    if success:
        content_type = "playlist" if is_playlist_download else "video"
        print(f"\n🎉 Success! {content_type.title()} saved!")

        # Ask if user wants to download another video
        while True:
            another = input("\n🔄 Download another video? (y/n): ").strip().lower()
            if another in ["y", "yes"]:
                video_url, platform, is_playlist_download = get_video_url()
                success = download_with_yt_dlp(video_url, output_path, platform, is_playlist_download)
                if success:
                    content_type = "playlist" if is_playlist_download else "video"
                    print(f"\n🎉 Success! {content_type.title()} saved!")
                else:
                    print("❌ Download failed.")
            elif another in ["n", "no"]:
                print("👋 Thanks for using Universal Video Downloader!")
                break
            else:
                print("❌ Please enter 'y' for yes or 'n' for no.")
    else:
        print("\n❌ Download failed.")

        # Offer alternative method if download fails
        platform_options = get_platform_specific_options(platform)
        print("\n💡 Alternative method: Try downloading directly with yt-dlp command:")

        if is_playlist_download:
            if platform_options.get('format'):
                print(f"yt-dlp -f '{platform_options['format']}' -o '{output_path}/%(playlist_index)02d - %(title)s.%(ext)s' --yes-playlist '{video_url}'")
            else:
                print(f"yt-dlp -o '{output_path}/%(playlist_index)02d - %(title)s.%(ext)s' --yes-playlist '{video_url}'")
        else:
            if platform_options.get('format'):
                print(f"yt-dlp -f '{platform_options['format']}' -o '{output_path}/%(title)s.%(ext)s' --no-playlist '{video_url}'")
            else:
                print(f"yt-dlp -o '{output_path}/%(title)s.%(ext)s' --no-playlist '{video_url}'")

        if platform == 'youtube':
            print("\n💡 Or if you want to force a specific format:")
            playlist_flag = "--yes-playlist" if is_playlist_download else "--no-playlist"
            template = "%(playlist_index)02d - %(title)s.%(ext)s" if is_playlist_download else "%(title)s.%(ext)s"
            print(f"yt-dlp -f 'best[ext=mp4]/best' -o '{output_path}/{template}' {playlist_flag} '{video_url}'")
