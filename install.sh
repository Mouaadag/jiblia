#!/bin/bash

# Jiblia Installation Script
# Universal Video Downloader for 1000+ platforms

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Installation directory
INSTALL_DIR="$HOME/.jiblia"
BIN_DIR="$HOME/.local/bin"

echo -e "${BLUE}🌐 Jiblia - Universal Video Downloader Installer${NC}"
echo "================================================="
echo "📺 YouTube | 🎤 TikTok | 🐦 Twitter | 📷 Instagram"
echo "👥 Facebook | 🤖 Reddit | 🟣 Twitch | 🎬 Vimeo + 1000+ more!"
echo "================================================="
echo

# Function to print colored messages
print_status() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    print_error "Python 3 is required but not installed."
    print_info "Please install Python 3 and try again."
    exit 1
fi

print_status "Python 3 found: $(python3 --version)"

# Check if pip is available
if ! python3 -m pip --version &> /dev/null; then
    print_error "pip is required but not available."
    print_info "Please install pip and try again."
    exit 1
fi

print_status "pip found"

# Create installation directory
print_info "Creating installation directory at $INSTALL_DIR"
mkdir -p "$INSTALL_DIR"

# Create bin directory if it doesn't exist
mkdir -p "$BIN_DIR"

# Copy files to installation directory
print_info "Installing jiblia files..."
cp -r bin/* "$INSTALL_DIR/"

# Make the main script executable
chmod +x "$INSTALL_DIR/jiblia"

# Create symlink in user's bin directory
if [ -L "$BIN_DIR/jiblia" ]; then
    rm "$BIN_DIR/jiblia"
fi

ln -s "$INSTALL_DIR/jiblia" "$BIN_DIR/jiblia"
print_status "Created symlink: $BIN_DIR/jiblia -> $INSTALL_DIR/jiblia"

# Check if ~/.local/bin is in PATH
if [[ ":$PATH:" != *":$HOME/.local/bin:"* ]]; then
    print_warning "~/.local/bin is not in your PATH"
    print_info "Adding ~/.local/bin to PATH in your shell configuration..."
    
    # Detect shell and add to appropriate config file
    if [[ "$SHELL" == *"zsh"* ]]; then
        SHELL_CONFIG="$HOME/.zshrc"
    elif [[ "$SHELL" == *"bash"* ]]; then
        SHELL_CONFIG="$HOME/.bashrc"
    else
        SHELL_CONFIG="$HOME/.profile"
    fi
    
    # Add PATH export if not already present
    if ! grep -q 'export PATH="$HOME/.local/bin:$PATH"' "$SHELL_CONFIG" 2>/dev/null; then
        echo 'export PATH="$HOME/.local/bin:$PATH"' >> "$SHELL_CONFIG"
        print_status "Added ~/.local/bin to PATH in $SHELL_CONFIG"
    fi
fi

# Install yt-dlp if not present
print_info "Checking for yt-dlp..."
if ! command -v yt-dlp &> /dev/null; then
    print_info "Installing yt-dlp..."
    if command -v pipx &> /dev/null; then
        print_info "Using pipx to install yt-dlp..."
        pipx install yt-dlp || pipx upgrade yt-dlp
    elif command -v brew &> /dev/null; then
        print_info "Using Homebrew to install yt-dlp..."
        brew install yt-dlp
    else
        print_warning "pipx and Homebrew were not found; using a Jiblia-managed virtual environment."
        python3 -m venv "$INSTALL_DIR/yt-dlp-venv"
        "$INSTALL_DIR/yt-dlp-venv/bin/python" -m pip install --upgrade yt-dlp
    fi
    print_status "yt-dlp installed successfully"
else
    print_status "yt-dlp already installed: $(yt-dlp --version)"
fi

echo
print_status "Installation completed successfully! 🎉"
echo
print_info "Usage:"
echo "  jiblia                           # Interactive mode"
echo "  jiblia \"https://youtube.com/...\"  # Download video"
echo "  jiblia \"URL\" -out=\"/path\"        # Download to specific folder"
echo
print_info "Default download location: ~/Downloads/"
echo
print_warning "If 'jiblia' command is not found, restart your terminal or run:"
echo "  source $SHELL_CONFIG"
echo
print_info "For help and more information:"
echo "  jiblia --help"
echo "  https://github.com/yourusername/jiblia"
