# GitHub Upload Guide

This guide walks you through uploading this project to GitHub and sharing it with the reviewers.

## Prerequisites

- GitHub account
- Git installed on your system
- Project files ready (you have them!)

## Step 1: Create GitHub Repository

1. **Go to GitHub** and log in
   - Visit: https://github.com

2. **Create new repository**
   - Click the "+" icon in the top right
   - Select "New repository"

3. **Configure repository**
   - Repository name: `jira-scraper-llm` (or your choice)
   - Description: "Apache Jira scraper for LLM training data - fault-tolerant and resumable pipeline"
   - Visibility: **Public** (so reviewers can access)
   - **DO NOT** initialize with README (we already have one)
   - Click "Create repository"

## Step 2: Initialize Local Git Repository

Open terminal in the project directory (`/tmp/jira-scraper-llm`) and run:

```bash
# Initialize git repository
git init

# Add all files
git add .

# Create initial commit
git commit -m "Initial commit: Apache Jira scraper for LLM training data"
```

## Step 3: Connect to GitHub

Replace `YOUR_USERNAME` with your GitHub username:

```bash
# Add remote repository
git remote add origin https://github.com/YOUR_USERNAME/jira-scraper-llm.git

# Verify remote
git remote -v
```

## Step 4: Push to GitHub

```bash
# Push to GitHub (main branch)
git branch -M main
git push -u origin main
```

If prompted for credentials:
- Username: Your GitHub username
- Password: Use a Personal Access Token (not your account password)

### Creating a Personal Access Token

If you need to create a token:

1. Go to GitHub Settings → Developer settings → Personal access tokens → Tokens (classic)
2. Click "Generate new token (classic)"
3. Give it a name: "Jira Scraper Upload"
4. Select scopes: `repo` (all repo permissions)
5. Click "Generate token"
6. **Copy the token** (you won't see it again!)
7. Use this token as your password when pushing

## Step 5: Share with Reviewers

Once uploaded, share the repository with the reviewers:

### Method 1: Add as Collaborators (Recommended)

1. Go to your repository on GitHub
2. Click "Settings" tab
3. Click "Collaborators" in left sidebar
4. Click "Add people"
5. Add the reviewers:
   - `Naman-Bhalla`
   - `raun`

### Method 2: Share Repository Link

Simply send them the repository URL:
```
https://github.com/YOUR_USERNAME/jira-scraper-llm
```

Since it's public, they can view it immediately.

## Step 6: Verify Upload

Check that everything is uploaded:

1. Visit your repository URL
2. Verify you see:
   - ✅ README.md displaying properly
   - ✅ All source files in `src/`
   - ✅ Example files in `examples/`
   - ✅ Project structure intact
   - ✅ requirements.txt present

## Step 7: Add Final Touches (Optional)

### Add Topics/Tags

1. Go to your repository
2. Click the gear icon next to "About"
3. Add topics: `web-scraping`, `jira`, `llm`, `data-pipeline`, `python`

### Add Description

Add this to the repository description:
```
Production-ready scraper for Apache Jira issues with fault tolerance, 
rate limiting, and LLM training data transformation
```

## Quick Reference Commands

```bash
# Clone to a new location (if needed)
cd /path/to/project
git clone https://github.com/YOUR_USERNAME/jira-scraper-llm.git

# Check status
git status

# Add new changes
git add .
git commit -m "Description of changes"
git push

# View commit history
git log --oneline

# Create a new branch
git checkout -b feature-name

# Switch branches
git checkout main
```

## Email Template for Reviewers

```
Subject: Apache Jira Scraper - Assignment Submission

Hi,

I've completed the Apache Jira Scraper assignment and uploaded it to GitHub.

Repository: https://github.com/YOUR_USERNAME/jira-scraper-llm

Key Features:
- Fault-tolerant scraping with exponential backoff retry
- Rate limiting and state management for resumability
- Multi-task LLM training data generation (summarization, classification, Q&A, conversation)
- Comprehensive error handling (429, 5xx, timeouts, connection failures)
- Clean architecture with extensive documentation

Quick Start:
1. Clone the repository
2. Run: pip install -r requirements.txt
3. Run: python -m src.main pipeline --max-issues 100

Please let me know if you have any questions or need clarification on any aspect of the implementation.

Best regards,
[Your Name]
```

## Troubleshooting

### Issue: "Permission denied"
- Solution: Check your SSH keys or use HTTPS with Personal Access Token

### Issue: "Repository not found"
- Solution: Verify the repository URL and that it's public

### Issue: "Large files"
- Solution: This project shouldn't have large files, but if so:
  - Check `.gitignore` is working
  - Don't commit `data/` contents (only structure)

### Issue: "Merge conflicts"
- Solution: If you initialized with README:
  ```bash
  git pull origin main --allow-unrelated-histories
  git push origin main
  ```

## Verification Checklist

Before sharing, verify:

- [ ] Repository is public
- [ ] README displays correctly with all formatting
- [ ] All source files are present
- [ ] .gitignore is working (no `__pycache__` or logs committed)
- [ ] requirements.txt is included
- [ ] Examples are included
- [ ] Documentation is complete
- [ ] Reviewers added as collaborators (or link shared)

## Done! 🎉

Your project is now on GitHub and ready for review!

## Additional Resources

- [GitHub Docs](https://docs.github.com)
- [Git Basics](https://git-scm.com/book/en/v2/Getting-Started-Git-Basics)
- [Markdown Guide](https://www.markdownguide.org)
