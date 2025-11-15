# Examples Directory

This directory contains example scripts demonstrating how to use the Jira scraper.

## Available Examples

### 1. Basic Usage (`basic_usage.py`)

Demonstrates the simplest way to scrape and transform data programmatically.

```bash
python examples/basic_usage.py
```

**Features:**
- Scrapes 100 issues from KAFKA project
- Transforms to LLM training format
- Shows statistics

### 2. Data Analysis (`analyze_data.py`)

Analyzes the generated training data and shows statistics.

```bash
python examples/analyze_data.py
```

**Output:**
- Task type distribution
- Issue type and priority statistics
- Sample tasks from each category
- Average description lengths and comment counts

### 3. Custom Filters (`custom_filters.py`)

Shows how to apply custom filters during scraping.

```bash
python examples/custom_filters.py
```

**Filters:**
- Recent issues (last 365 days)
- High priority only (Critical, Blocker, Major)
- Resolved issues only

## Running Examples

All examples can be run from the project root:

```bash
# Make sure dependencies are installed
pip install -r requirements.txt

# Run any example
python examples/<example_name>.py
```

## Creating Custom Examples

You can create your own examples by:

1. Importing the necessary modules:
```python
from src.config import JiraConfig
from src.scraper import JiraScraper
from src.transformer import JiraTransformer
from src.state_manager import StateManager
```

2. Configuring and running the scraper
3. Processing the results as needed

See the existing examples for reference!
