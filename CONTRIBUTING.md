# Contributing to Jiblia

Thank you for considering contributing to Jiblia! 🎉

## 🚀 Getting Started

1. **Fork the repository** on GitHub
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/yourusername/jiblia.git
   cd jiblia
   ```
3. **Install for development**:
   ```bash
   ./install.sh
   ```

## 🛠️ Development Setup

### Prerequisites
- Python 3.6+
- Git
- A text editor or IDE

### Local Testing
```bash
# Test the installation script
./install.sh

# Test the main command
jiblia --help

# Test with a sample URL
jiblia "https://www.youtube.com/watch?v=dQw4w9WgXcQ" -out="/tmp/test"
```

## 📝 Making Changes

### Code Style
- Follow existing code style and conventions
- Add comments for complex logic
- Use meaningful variable and function names

### Commit Messages
Use descriptive commit messages:
```
✨ Add new feature for platform detection
🐛 Fix download progress bar display
📚 Update documentation for installation
🔧 Improve error handling for network issues
```

### Pull Request Process

1. **Create a feature branch**:
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes** and test them

3. **Commit your changes**:
   ```bash
   git add .
   git commit -m "✨ Add your feature description"
   ```

4. **Push to your fork**:
   ```bash
   git push origin feature/your-feature-name
   ```

5. **Create a Pull Request** on GitHub

## 🧪 Testing

Before submitting a PR, please test:

- [ ] Installation script works on clean system
- [ ] Basic download functionality
- [ ] Error handling for invalid URLs
- [ ] Cross-platform compatibility (if possible)

## 📋 Areas for Contribution

### High Priority
- [ ] Windows compatibility improvements
- [ ] Additional platform optimizations
- [ ] Better error messages
- [ ] Progress bar enhancements

### Medium Priority
- [ ] Configuration file support
- [ ] Plugin system for custom platforms
- [ ] GUI version
- [ ] Docker container

### Documentation
- [ ] More usage examples
- [ ] Video tutorials
- [ ] FAQ section
- [ ] Troubleshooting guide

## 🐛 Bug Reports

When reporting bugs, please include:

- Operating system and version
- Python version
- jiblia version
- Full command that caused the issue
- Complete error message
- Steps to reproduce

## 💡 Feature Requests

For new features:

- Explain the use case
- Describe the expected behavior
- Consider backward compatibility
- Provide examples if applicable

## 📜 License

By contributing, you agree that your contributions will be licensed under the MIT License.

## 🙏 Recognition

All contributors will be recognized in the README.md file.

Thank you for helping make Jiblia better! 🌟