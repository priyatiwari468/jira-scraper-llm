# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2024-11-15

### Added
- Initial release
- Jira scraper with fault tolerance and rate limiting
- State management for resumability
- Data transformer for LLM training formats
- Support for multiple task types:
  - Summarization
  - Classification
  - Question-Answering
  - Conversation
  - Full Context
- Comprehensive error handling:
  - HTTP 429 rate limiting
  - Server errors (5xx)
  - Timeouts
  - Connection failures
- CLI interface with multiple commands:
  - `scrape`: Scrape Jira issues
  - `transform`: Transform raw data
  - `pipeline`: Run complete workflow
  - `status`: Check progress
- Configuration management system
- Logging with multiple levels
- Example scripts for common use cases
- Comprehensive documentation

### Features
- Exponential backoff retry logic
- Persistent state tracking
- Automatic pagination
- Text cleaning and normalization
- Metadata extraction
- JSONL output format
- Progress tracking and statistics

## [Unreleased]

### Planned
- Parallel project scraping
- Incremental update support
- Advanced filtering options
- Export to additional formats (Parquet, CSV)
- Monitoring dashboard
- Docker containerization
- Unit and integration tests
