"""
Example: Basic scraping workflow
Demonstrates how to use the scraper programmatically.
"""

import logging
from pathlib import Path

from src.config import JiraConfig, update_config
from src.scraper import JiraScraper
from src.state_manager import StateManager
from src.transformer import JiraTransformer


def main():
    """Run a basic scraping example."""
    
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Configure scraper
    update_config(
        projects=['KAFKA'],  # Scrape only Kafka
        max_issues_per_project=100,  # Limit to 100 issues for demo
        requests_per_second=2.0  # Conservative rate limiting
    )
    
    config = JiraConfig()
    state_manager = StateManager()
    scraper = JiraScraper(config, state_manager)
    
    print("=" * 80)
    print("Starting Basic Scraping Example")
    print("=" * 80)
    
    # Scrape KAFKA project
    raw_file = Path(config.raw_data_dir) / "KAFKA_raw.jsonl"
    
    print(f"\nScraping KAFKA project (max 100 issues)...")
    with open(raw_file, 'w', encoding='utf-8') as f:
        import json
        for issue in scraper.scrape_project('KAFKA', max_issues=100):
            json_line = json.dumps(issue, ensure_ascii=False)
            f.write(json_line + '\n')
    
    print(f"✓ Raw data saved to: {raw_file}")
    
    # Show statistics
    stats = scraper.get_stats()
    print(f"\nScraper Statistics:")
    print(f"  - Requests made: {stats['requests_made']}")
    print(f"  - Total issues: {stats['state_summary']['total_issues']}")
    print(f"  - Total comments: {stats['state_summary']['total_comments']}")
    
    # Transform data
    print(f"\nTransforming data to LLM training format...")
    transformer = JiraTransformer()
    output_file = transformer.transform_project(raw_file)
    
    print(f"✓ Training data saved to: {output_file}")
    
    # Show transformation statistics
    transform_stats = transformer.get_stats()
    print(f"\nTransformation Statistics:")
    print(f"  - Issues processed: {transform_stats['issues_processed']}")
    print(f"  - Tasks generated: {transform_stats['tasks_generated']}")
    
    print("\n" + "=" * 80)
    print("Example Complete!")
    print("=" * 80)


if __name__ == '__main__':
    main()
