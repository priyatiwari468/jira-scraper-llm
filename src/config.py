"""
Configuration module for Apache Jira scraper.
Manages API endpoints, rate limits, retry policies, and project settings.
"""

import os
from typing import List, Dict, Any
from dataclasses import dataclass, field


@dataclass
class JiraConfig:
    """Configuration for Jira API scraping."""
    
    # Apache Jira API base URL
    base_url: str = "https://issues.apache.org/jira"
    api_endpoint: str = "/rest/api/2"
    
    # Projects to scrape (3 Apache projects as required)
    # These are popular Apache projects with good activity
    projects: List[str] = field(default_factory=lambda: [
        "KAFKA",      # Apache Kafka - distributed streaming platform
        "SPARK",      # Apache Spark - unified analytics engine
        "HADOOP"      # Apache Hadoop - distributed storage and processing
    ])
    
    # Rate limiting configuration
    requests_per_second: float = 2.0  # Conservative rate to avoid 429
    max_retries: int = 5
    retry_backoff_factor: float = 2.0  # Exponential backoff: 1s, 2s, 4s, 8s, 16s
    initial_retry_delay: float = 1.0  # Initial delay in seconds
    
    # Request timeouts
    connect_timeout: int = 10  # Connection timeout in seconds
    read_timeout: int = 30     # Read timeout in seconds
    
    # Pagination settings
    max_results_per_page: int = 50  # Jira default is 50, max is 100
    max_issues_per_project: int = 1000  # Limit for testing/demo purposes
    
    # Data extraction settings
    include_comments: bool = True
    include_attachments_metadata: bool = True
    include_worklogs: bool = False  # Usually not needed for LLM training
    
    # Output paths
    raw_data_dir: str = "data/raw"
    processed_data_dir: str = "data/processed"
    state_dir: str = "data/state"
    log_dir: str = "logs"
    
    # Logging configuration
    log_level: str = "INFO"
    log_format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # HTTP headers
    headers: Dict[str, str] = field(default_factory=lambda: {
        "Accept": "application/json",
        "Content-Type": "application/json",
        "User-Agent": "Apache-Jira-LLM-Scraper/1.0"
    })
    
    # JQL (Jira Query Language) settings
    order_by: str = "created DESC"  # Get newest issues first
    
    # Fields to extract from issues
    issue_fields: List[str] = field(default_factory=lambda: [
        "summary",
        "description",
        "status",
        "priority",
        "issuetype",
        "project",
        "reporter",
        "assignee",
        "created",
        "updated",
        "resolutiondate",
        "resolution",
        "labels",
        "components",
        "versions",
        "fixVersions",
        "comment",
        "attachment"
    ])
    
    def __post_init__(self):
        """Create necessary directories if they don't exist."""
        for directory in [self.raw_data_dir, self.processed_data_dir, 
                         self.state_dir, self.log_dir]:
            os.makedirs(directory, exist_ok=True)
    
    def get_api_url(self, endpoint: str = "") -> str:
        """Construct full API URL."""
        return f"{self.base_url}{self.api_endpoint}{endpoint}"
    
    def get_search_url(self) -> str:
        """Get the search endpoint URL."""
        return self.get_api_url("/search")
    
    def get_issue_url(self, issue_key: str) -> str:
        """Get the URL for a specific issue."""
        return self.get_api_url(f"/issue/{issue_key}")
    
    def build_jql_query(self, project: str, start_at: int = 0) -> Dict[str, Any]:
        """
        Build JQL query parameters for fetching issues.
        
        Args:
            project: Project key (e.g., 'KAFKA')
            start_at: Pagination offset
            
        Returns:
            Dictionary with query parameters
        """
        return {
            "jql": f"project = {project} ORDER BY {self.order_by}",
            "startAt": start_at,
            "maxResults": self.max_results_per_page,
            "fields": self.issue_fields
        }
    
    def get_retry_delay(self, attempt: int) -> float:
        """
        Calculate retry delay using exponential backoff.
        
        Args:
            attempt: Retry attempt number (0-indexed)
            
        Returns:
            Delay in seconds
        """
        return self.initial_retry_delay * (self.retry_backoff_factor ** attempt)


# Global configuration instance
config = JiraConfig()


def get_config() -> JiraConfig:
    """Get the global configuration instance."""
    return config


def update_config(**kwargs) -> None:
    """
    Update configuration parameters.
    
    Example:
        update_config(projects=['KAFKA', 'FLINK'], max_retries=3)
    """
    global config
    for key, value in kwargs.items():
        if hasattr(config, key):
            setattr(config, key, value)
        else:
            raise ValueError(f"Invalid configuration parameter: {key}")
