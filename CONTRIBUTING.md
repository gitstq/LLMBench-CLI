# 🤝 Contributing to LLMBench-CLI

Thank you for your interest in contributing to LLMBench-CLI! 🎉

## 📋 How to Contribute

### Reporting Bugs 🐛
1. Check if the issue already exists in [Issues](https://github.com/gitstq/LLMBench-CLI/issues)
2. If not, create a new issue with:
   - Clear description of the bug
   - Steps to reproduce
   - Expected vs actual behavior
   - Your environment (OS, Python version, hardware)

### Submitting Pull Requests 🔧
1. Fork the repository
2. Create a feature branch: `git checkout -b feat/your-feature`
3. Make your changes
4. Add tests for new functionality
5. Run tests: `python -m pytest tests/`
6. Commit with conventional commit format:
   - `feat: add new feature`
   - `fix: fix bug`
   - `docs: update documentation`
   - `refactor: code refactoring`
   - `test: add tests`
7. Push and create a Pull Request

### Development Setup 🛠️
```bash
git clone https://github.com/gitstq/LLMBench-CLI.git
cd LLMBench-CLI
python llmbench.py --version
python -m pytest tests/
```

### Code Style 📝
- Follow PEP 8 conventions
- Add docstrings to all public functions
- Keep functions focused and small
- Zero external dependencies policy

## 📄 License

By contributing, you agree that your contributions will be licensed under the MIT License.
