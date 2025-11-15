"""
Example: Custom scraping with filters
Demonstrates advanced scraping with custom filters and post-processing.
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, Any

from src.config import JiraConfig
from src.scraper import JiraScraper
from src.state_manager import StateManager


def filter_recent_issues(issue: Dict[str, Any], days: int = 365) -> bool:
    """
    Filter issues created within the last N days.
    
    Args:
        issue: Issue data
        days: Number of days to look back
        
    Returns:
        True if issue is recent, False otherwise
    """
    created_str = issue.get('fields', {}).get('created', '')
    
    if not created_str:
        return False
    
    try:
        created_date = datetime.fromisoformat(created_str.replace('Z', '+00:00'))
        cutoff_date = datetime.now(created_date.tzinfo) - timedelta(days=days)
        return created_date >= cutoff_date
    except:
        return False


def filter_high_priority(issue: Dict[str, Any]) -> bool:
    """
    Filter for high-priority issues only.
    
    Args:
        issue: Issue data
        
    Returns:
        True if high priority, False otherwise
    """
    priority = issue.get('fields', {}).get('priority', {})
    if priority:
        priority_name = priority.get('name', '').lower()
        return priority_name in ['critical', 'blocker', 'major']
    return False


def filter_resolved_issues(issue: Dict[str, Any]) -> bool:
    """
    Filter for resolved issues only.
    
    Args:
        issue: Issue data
        
    Returns:
        True if resolved, False otherwise
    """
    status = issue.get('fields', {}).get('status', {})
    if status:
        status_name = status.get('name', '').lower()
        return status_name in ['resolved', 'closed', 'done']
    return False


def custom_scrape():
    """Run custom scraping with filters."""
    
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    print("=" * 80)
    print("Custom Scraping Example")
    print("=" * 80)
    
    # Initialize
    config = JiraConfig()
    state_manager = StateManager()
    scraper = JiraScraper(config, state_manager)
    
    # Scrape with custom filters
    project = 'KAFKA'
    
    print(f"\nScraping {project} with custom filters:")
    print("  - Recent issues (last 365 days)")
    print("  - High priority only (Critical, Blocker, Major)")
    print("  - Resolved issues only")
    
    filtered_issues = []
    total_fetched = 0
    
    for issue in scraper.scrape_project(project, max_issues=500):
        total_fetched += 1
        
        # Apply filters
        if (filter_recent_issues(issue, days=365) and 
            filter_high_priority(issue) and 
            filter_resolved_issues(issue)):
            
            filtered_issues.append(issue)
            
            # Show progress
            if len(filtered_issues) % 10 == 0:
                print(f"  Found {len(filtered_issues)} matching issues (scanned {total_fetched})...")
    
    print(f"\nResults:")
    print(f"  Total issues fetched: {total_fetched}")
    print(f"  Issues matching filters: {len(filtered_issues)}")
    print(f"  Filter rate: {(len(filtered_issues)/total_fetched)*100:.1f}%")
    
    # Save filtered issues
    if filtered_issues:
        import json
        from pathlib import Path
        
        output_file = Path(config.raw_data_dir) / f"{project}_filtered.jsonl"
        with open(output_file, 'w', encoding='utf-8') as f:
            for issue in filtered_issues:
                json_line = json.dumps(issue, ensure_ascii=False)
                f.write(json_line + '\n')
        
        print(f"\nFiltered issues saved to: {output_file}")
        
        # Show sample
        print(f"\nSample filtered issue:")
        sample = filtered_issues[0]
        fields = sample.get('fields', {})
        print(f"  Key: {sample.get('key')}")
        print(f"  Summary: {fields.get('summary', 'N/A')}")
        print(f"  Priority: {fields.get('priority', {}).get('name', 'N/A')}")
        print(f"  Status: {fields.get('status', {}).get('name', 'N/A')}")
        print(f"  Created: {fields.get('created', 'N/A')}")
    
    print("\n" + "=" * 80)


if __name__ == '__main__':
    custom_scrape()
