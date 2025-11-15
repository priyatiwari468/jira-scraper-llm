# Apache Jira Scraper for LLM Training Data

A production-ready, fault-tolerant web scraping pipeline that extracts public issue data from Apache's Jira instance and transforms it into high-quality training data for Large Language Models.

## 🎯 Overview

This system scrapes issue data from Apache Jira projects (KAFKA, SPARK, HADOOP by default) and converts it into structured JSONL format suitable for various LLM training tasks including summarization, classification, question-answering, and conversational AI.

### Key Features

- ✅ **Fault-Tolerant**: Exponential backoff retry logic, handles network failures gracefully
- ✅ **Resumable**: Persistent state management allows resuming from interruptions
- ✅ **Rate-Limited**: Respects API limits to avoid 429 errors
- ✅ **Scalable**: Efficient pagination and memory management
- ✅ **Multi-Task**: Generates multiple LLM training task types from single issues
- ✅ **Production-Ready**: Comprehensive logging, error handling, and monitoring

## 🏗️ Architecture

### System Design

```
┌─────────────────────────────────────────────────────────────┐
│                   Jira Scraper Pipeline                      │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────────┐      ┌──────────────┐      ┌───────────┐ │
│  │   Config     │──────▶│   Scraper    │──────▶│   State   │ │
│  │  Management  │      │  (API Client) │      │  Manager  │ │
│  └──────────────┘      └──────────────┘      └───────────┘ │
│         │                      │                     │       │
│         │                      ▼                     │       │
│         │              ┌──────────────┐             │       │
│         │              │  Raw Data    │             │       │
│         │              │  (JSONL)     │             │       │
│         │              └──────────────┘             │       │
│         │                      │                     │       │
│         │                      ▼                     │       │
│         │              ┌──────────────┐             │       │
│         └─────────────▶│ Transformer  │◀────────────┘       │
│                        └──────────────┘                     │
│                               │                              │
│                               ▼                              │
│                       ┌──────────────┐                      │
│                       │ LLM Training │                      │
│                       │ Data (JSONL) │                      │
│                       └──────────────┘                      │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### Component Overview

1. **Config Management** (`src/config.py`)
   - Centralized configuration for API endpoints, rate limits, retry policies
   - Project selection and field extraction settings
   - Easy customization without code changes

2. **Scraper** (`src/scraper.py`)
   - REST API client with comprehensive error handling
   - Exponential backoff retry mechanism (1s → 2s → 4s → 8s → 16s)
   - Rate limiting (2 requests/second by default)
   - Automatic pagination with JQL queries
   - Handles HTTP 429, 5xx errors, timeouts, connection failures

3. **State Manager** (`src/state_manager.py`)
   - Persistent state tracking using JSON
   - Per-project progress tracking
   - Resume capability from last successful point
   - Failure recording for retry mechanisms
   - Atomic file writes to prevent corruption

4. **Transformer** (`src/transformer.py`)
   - Converts raw Jira data to LLM training format
   - Generates multiple task types per issue
   - Text cleaning (removes Jira markup, normalizes formatting)
   - Metadata extraction and enrichment

### Data Flow

```
Apache Jira API
      ↓
[HTTP Request with Rate Limiting]
      ↓
[Retry Logic on Failure]
      ↓
Raw JSON Response
      ↓
[Save to data/raw/*.jsonl]
      ↓
[State Checkpoint]
      ↓
Transformer
      ↓
[Task Generation: Summarization, Classification, Q&A, Conversation]
      ↓
[Save to data/processed/*_llm_training.jsonl]
      ↓
Ready for LLM Training
```

## 📋 Requirements

- Python 3.8+
- Internet connection
- ~100MB disk space per 1000 issues

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd jira-scraper-llm

# Install dependencies
pip install -r requirements.txt

# Verify installation
python -m src.main --help
```

### Basic Usage

```bash
# Run complete pipeline (scrape + transform)
python -m src.main pipeline

# Check progress
python -m src.main status --verbose

# View generated training data
head -n 5 data/processed/KAFKA_llm_training.jsonl | jq
```

### Advanced Usage

```bash
# Scrape specific projects
python -m src.main scrape --projects KAFKA SPARK FLINK

# Limit issues per project
python -m src.main scrape --max-issues 500

# Adjust rate limiting
python -m src.main scrape --rate-limit 1.5

# Transform only
python -m src.main transform

# Transform specific file
python -m src.main transform --input-file data/raw/KAFKA_raw.jsonl

# Enable debug logging
python -m src.main pipeline --log-level DEBUG --log-file scraper.log

# Reset and start fresh
python -m src.main scrape --reset
```

## 📊 Output Format

### Training Data Structure

Each line in the output JSONL contains a training task:

#### 1. Summarization Task
```json
{
  "task_type": "summarization",
  "input": "Detailed issue description...",
  "output": "Concise summary title",
  "metadata": {
    "issue_key": "KAFKA-12345",
    "project": "KAFKA",
    "type": "Bug"
  }
}
```

#### 2. Classification Task
```json
{
  "task_type": "classification",
  "input": "Title: ...\n\nDescription: ...",
  "output": {
    "type": "Bug",
    "priority": "Major"
  },
  "metadata": {
    "issue_key": "SPARK-6789",
    "project": "SPARK"
  }
}
```

#### 3. Question-Answering Task
```json
{
  "task_type": "question_answering",
  "question": "How was this issue resolved?\n\nIssue: ...",
  "answer": "Resolution details from comments...",
  "metadata": {
    "issue_key": "HADOOP-1234",
    "resolution": "Fixed",
    "status": "Resolved"
  }
}
```

#### 4. Conversation Task
```json
{
  "task_type": "conversation",
  "context": "Discussion about: Issue title",
  "conversation": [
    {
      "speaker": "John Doe",
      "timestamp": "2024-01-15T10:30:00Z",
      "message": "Comment text..."
    }
  ],
  "metadata": {
    "num_participants": 3
  }
}
```

#### 5. Full Context Task
```json
{
  "task_type": "full_context",
  "metadata": {
    "issue_key": "KAFKA-12345",
    "title": "Issue summary",
    "type": "Bug",
    "status": "Resolved",
    "priority": "Major",
    "created": "2024-01-01T00:00:00Z",
    "labels": ["performance", "critical"]
  },
  "description": "Full description...",
  "comments": [...],
  "comment_count": 5,
  "has_resolution": true
}
```

## 🛡️ Edge Cases Handled

### Network Issues

1. **Timeouts**
   - Connection timeout: 10 seconds
   - Read timeout: 30 seconds
   - Automatic retry with exponential backoff

2. **Rate Limiting (HTTP 429)**
   - Respects `Retry-After` header
   - Default wait: 60 seconds
   - Falls back to exponential backoff

3. **Server Errors (5xx)**
   - Automatic retry up to 5 attempts
   - Exponential backoff: 1s, 2s, 4s, 8s, 16s
   - Detailed error logging

4. **Connection Failures**
   - Network unreachable
   - DNS resolution failures
   - SSL/TLS errors
   - All trigger retry mechanism

### Data Issues

1. **Malformed JSON**
   - Graceful error handling
   - Logs problematic line number
   - Continues processing remaining data

2. **Missing Fields**
   - Safe navigation with default values
   - Empty string fallbacks for optional fields
   - Validation before task generation

3. **Empty/Null Data**
   - Skips issues with insufficient content
   - Minimum length requirements for descriptions (50 chars)
   - Filters out trivial comments (< 20 chars)

4. **Special Characters**
   - UTF-8 encoding throughout
   - Preserves Unicode characters
   - Safe JSON serialization with `ensure_ascii=False`

5. **Jira Markup**
   - Removes `{code}`, `{quote}`, `{noformat}` blocks
   - Converts links to readable format
   - Strips color/formatting markup

### Resumability

1. **Interruptions**
   - State saved after each issue
   - Atomic file writes prevent corruption
   - Resume from exact last position

2. **State Corruption**
   - Fallback to creating new state
   - Detailed error logging
   - Manual state reset option

## ⚡ Optimizations

### Performance

1. **Efficient Pagination**
   - Fetches 50 issues per request (Jira default)
   - Minimizes API calls
   - Tracks total available to avoid unnecessary requests

2. **Memory Management**
   - Streaming JSON processing (JSONL format)
   - Single issue in memory at a time
   - Generator-based iteration for large datasets

3. **Request Pooling**
   - Persistent HTTP session with connection pooling
   - Reuses TCP connections
   - Reduces handshake overhead

4. **State Persistence**
   - Incremental state updates
   - Temporary file with atomic rename
   - Prevents I/O bottlenecks

### Reliability

1. **Exponential Backoff**
   - Prevents server overload
   - Adapts to temporary issues
   - Configurable retry limits

2. **Rate Limiting**
   - Precise timing between requests
   - Prevents API throttling
   - Adjustable based on server capacity

3. **Comprehensive Logging**
   - Structured logging with timestamps
   - Different levels (DEBUG, INFO, WARNING, ERROR)
   - Optional file output for analysis

4. **Failure Tracking**
   - Records failed issues with error details
   - Enables targeted retry later
   - Doesn't block overall progress

## 🔧 Configuration

### Environment Variables

```bash
# Optional: Override default settings
export JIRA_BASE_URL="https://issues.apache.org/jira"
export JIRA_RATE_LIMIT="2.0"
export JIRA_MAX_RETRIES="5"
```

### Code Configuration

Edit `src/config.py`:

```python
# Change projects
projects = ["KAFKA", "FLINK", "CASSANDRA"]

# Adjust rate limiting
requests_per_second = 1.5

# Modify retry behavior
max_retries = 3
retry_backoff_factor = 1.5

# Set limits
max_issues_per_project = 2000
```

## 📁 Project Structure

```
jira-scraper-llm/
├── src/
│   ├── __init__.py
│   ├── config.py          # Configuration management
│   ├── scraper.py         # Jira API client
│   ├── state_manager.py   # Progress tracking
│   ├── transformer.py     # Data transformation
│   ├── main.py           # CLI entry point
│   └── utils/
│       └── __init__.py
├── data/
│   ├── raw/              # Raw JSONL from Jira
│   ├── processed/        # Transformed training data
│   ├── state/            # State checkpoints
│   └── logs/             # Log files
├── tests/                # Unit and integration tests
├── examples/             # Usage examples
├── requirements.txt      # Python dependencies
├── setup.py             # Package setup
├── .gitignore
└── README.md            # This file
```

## 🧪 Testing

```bash
# Run all tests
python -m pytest tests/ -v

# Run with coverage
python -m pytest tests/ --cov=src --cov-report=html

# Test specific component
python -m pytest tests/test_scraper.py -v
```

## 🐛 Troubleshooting

### Common Issues

1. **Rate Limit Errors**
   ```bash
   # Reduce request rate
   python -m src.main scrape --rate-limit 1.0
   ```

2. **Connection Timeouts**
   ```bash
   # Increase timeout in src/config.py
   read_timeout = 60
   ```

3. **State Corruption**
   ```bash
   # Reset state and restart
   python -m src.main scrape --reset
   ```

4. **Missing Data**
   ```bash
   # Check status for failures
   python -m src.main status --verbose
   
   # Review logs
   tail -f logs/scraper.log
   ```

## 📈 Performance Metrics

Typical performance on standard hardware:

- **Scraping Speed**: ~100-120 issues/minute (with default 2 req/s limit)
- **Transformation Speed**: ~1000 issues/second
- **Memory Usage**: < 100MB
- **Storage**: ~50KB per issue (raw), ~30KB per issue (processed)

## 🔮 Future Improvements

1. **Parallel Project Scraping**
   - Use asyncio or multiprocessing
   - Scrape multiple projects concurrently
   - Respect global rate limits

2. **Incremental Updates**
   - Track last update timestamp
   - Fetch only new/updated issues
   - Efficient delta synchronization

3. **Advanced Data Quality**
   - Deduplication logic
   - Language detection and filtering
   - Sentiment analysis for prioritization

4. **Export Formats**
   - Parquet for efficient storage
   - CSV for analysis
   - HuggingFace datasets format

5. **Monitoring Dashboard**
   - Real-time progress visualization
   - Error analytics
   - Performance metrics

6. **Cloud Deployment**
   - Containerization with Docker
   - Kubernetes deployment
   - Serverless functions for scheduled scraping

## 📜 License

MIT License - See LICENSE file for details

## 🤝 Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes with tests
4. Submit a pull request

## 📧 Contact

For questions or issues, please open a GitHub issue.

## 🙏 Acknowledgments

- Apache Software Foundation for providing public Jira data
- Jira REST API documentation
- Open source community

---

**Note**: This scraper is designed for educational and research purposes. Please respect Apache's terms of service and rate limits when using this tool.
