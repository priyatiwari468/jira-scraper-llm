# 🚀 Quick Start - Apache Jira Scraper

**Need to get started quickly? Follow these steps!**

## ⚡ 5-Minute Setup

### Step 1: Navigate to Project
```bash
cd /tmp/jira-scraper-llm
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Run Demo
```bash
# Quick demo - scrape 50 issues and transform
python -m src.main pipeline --max-issues 50
```

### Step 4: Check Results
```bash
# View status
python -m src.main status --verbose

# Analyze data
python examples/analyze_data.py
```

## 📚 What to Read

1. **Start here**: `README.md` - Complete documentation
2. **Upload to GitHub**: `GITHUB_UPLOAD_GUIDE.md` - Step-by-step upload instructions
3. **Project highlights**: `PROJECT_SUMMARY.md` - Key features and decisions
4. **Development**: `DEVELOPMENT.md` - For extending the project

## 🎯 Assignment Requirements ✅

All requirements completed:
- ✅ Scrapes 3 Apache projects (KAFKA, SPARK, HADOOP)
- ✅ Handles pagination, rate limits, retries
- ✅ Fault-tolerant with state management
- ✅ Transforms to JSONL for LLM training
- ✅ Comprehensive documentation
- ✅ Edge case handling
- ✅ Optimization strategies

## 📁 Project Structure

```
jira-scraper-llm/
├── README.md              ← Complete documentation
├── PROJECT_SUMMARY.md     ← Highlights & features
├── GITHUB_UPLOAD_GUIDE.md ← How to upload to GitHub
├── QUICK_START.md         ← This file
├── src/                   ← Main source code
│   ├── config.py         ← Configuration
│   ├── scraper.py        ← Jira API client
│   ├── state_manager.py  ← Progress tracking
│   ├── transformer.py    ← Data transformation
│   └── main.py          ← CLI entry point
├── examples/              ← Usage examples
├── data/                  ← Data output (created on run)
└── requirements.txt       ← Dependencies
```

## 🎓 Common Commands

```bash
# Scrape specific projects
python -m src.main scrape --projects KAFKA SPARK

# Scrape with custom limits
python -m src.main scrape --max-issues 100 --rate-limit 1.5

# Transform existing data
python -m src.main transform

# Check status
python -m src.main status

# Run examples
python examples/basic_usage.py
python examples/analyze_data.py
python examples/custom_filters.py

# Enable debug logging
python -m src.main pipeline --log-level DEBUG --log-file scraper.log
```

## 📤 Upload to GitHub

Follow `GITHUB_UPLOAD_GUIDE.md` for detailed instructions:

```bash
# Quick version:
git init
git add .
git commit -m "Initial commit: Apache Jira scraper for LLM training"
git remote add origin https://github.com/YOUR_USERNAME/jira-scraper-llm.git
git branch -M main
git push -u origin main
```

Then share with reviewers:
- Add `Naman-Bhalla` and `raun` as collaborators
- Or share the repository URL

## 🆘 Need Help?

- Check `README.md` for detailed documentation
- See `examples/` for usage examples
- Review `DEVELOPMENT.md` for technical details
- All code has inline comments and docstrings

## ✨ Features Highlight

- **Fault-tolerant**: Handles network failures, retries automatically
- **Resumable**: Interrupted scrapes can continue where they left off
- **Rate-limited**: Respects server limits, won't get blocked
- **Multi-task**: Creates 5 different LLM training task types
- **Production-ready**: Clean code, logging, error handling
- **Well-documented**: Comprehensive guides and examples

## 🎉 You're Ready!

Your project is complete and ready for submission. Good luck! 🚀
