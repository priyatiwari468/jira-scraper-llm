"""
Jira scraper module with fault tolerance and rate limiting.
Handles data extraction from Apache Jira REST API.
"""

import time
import logging
import requests
from typing import Dict, Any, List, Optional, Generator
from datetime import datetime
import json
from pathlib import Path

from .config import JiraConfig, get_config
from .state_manager import StateManager

logger = logging.getLogger(__name__)


class JiraScraper:
    """
    Fault-tolerant scraper for Apache Jira issues.
    
    Features:
    - Exponential backoff retry logic
    - Rate limiting
    - Automatic pagination
    - State persistence for resumability
    - Comprehensive error handling
    """
    
    def __init__(self, config: Optional[JiraConfig] = None, 
                 state_manager: Optional[StateManager] = None):
        """
        Initialize Jira scraper.
        
        Args:
            config: Configuration object (uses default if None)
            state_manager: State manager for tracking progress
        """
        self.config = config or get_config()
        self.state_manager = state_manager or StateManager(self.config.state_dir)
        self.session = self._create_session()
        self.last_request_time = 0
        
        # Statistics
        self.stats = {
            "requests_made": 0,
            "requests_failed": 0,
            "retries_performed": 0,
            "rate_limit_hits": 0
        }
    
    def _create_session(self) -> requests.Session:
        """Create and configure requests session."""
        session = requests.Session()
        session.headers.update(self.config.headers)
        return session
    
    def _rate_limit(self) -> None:
        """Enforce rate limiting between requests."""
        elapsed = time.time() - self.last_request_time
        min_interval = 1.0 / self.config.requests_per_second
        
        if elapsed < min_interval:
            sleep_time = min_interval - elapsed
            logger.debug(f"Rate limiting: sleeping for {sleep_time:.2f}s")
            time.sleep(sleep_time)
        
        self.last_request_time = time.time()
    
    def _make_request(self, url: str, params: Optional[Dict] = None, 
                     retry_count: int = 0) -> Optional[Dict[str, Any]]:
        """
        Make HTTP request with retry logic and error handling.
        
        Args:
            url: Request URL
            params: Query parameters
            retry_count: Current retry attempt
            
        Returns:
            Response JSON or None on failure
        """
        self._rate_limit()
        
        try:
            logger.debug(f"Making request to {url} with params: {params}")
            response = self.session.get(
                url,
                params=params,
                timeout=(self.config.connect_timeout, self.config.read_timeout)
            )
            
            self.stats["requests_made"] += 1
            
            # Handle rate limiting (429)
            if response.status_code == 429:
                self.stats["rate_limit_hits"] += 1
                retry_after = int(response.headers.get('Retry-After', 60))
                logger.warning(f"Rate limit hit (429). Waiting {retry_after}s")
                
                if retry_count < self.config.max_retries:
                    time.sleep(retry_after)
                    return self._make_request(url, params, retry_count + 1)
                else:
                    logger.error("Max retries exceeded for rate limiting")
                    return None
            
            # Handle server errors (5xx)
            if 500 <= response.status_code < 600:
                logger.warning(f"Server error {response.status_code}")
                
                if retry_count < self.config.max_retries:
                    delay = self.config.get_retry_delay(retry_count)
                    logger.info(f"Retrying after {delay}s (attempt {retry_count + 1}/{self.config.max_retries})")
                    self.stats["retries_performed"] += 1
                    time.sleep(delay)
                    return self._make_request(url, params, retry_count + 1)
                else:
                    logger.error(f"Max retries exceeded for server error")
                    return None
            
            # Handle client errors (4xx) - don't retry these
            if 400 <= response.status_code < 500 and response.status_code != 429:
                logger.error(f"Client error {response.status_code}: {response.text[:200]}")
                self.stats["requests_failed"] += 1
                return None
            
            # Success
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.Timeout as e:
            logger.warning(f"Request timeout: {e}")
            
            if retry_count < self.config.max_retries:
                delay = self.config.get_retry_delay(retry_count)
                logger.info(f"Retrying after {delay}s (attempt {retry_count + 1}/{self.config.max_retries})")
                self.stats["retries_performed"] += 1
                time.sleep(delay)
                return self._make_request(url, params, retry_count + 1)
            else:
                logger.error("Max retries exceeded for timeout")
                self.stats["requests_failed"] += 1
                return None
                
        except requests.exceptions.ConnectionError as e:
            logger.warning(f"Connection error: {e}")
            
            if retry_count < self.config.max_retries:
                delay = self.config.get_retry_delay(retry_count)
                logger.info(f"Retrying after {delay}s (attempt {retry_count + 1}/{self.config.max_retries})")
                self.stats["retries_performed"] += 1
                time.sleep(delay)
                return self._make_request(url, params, retry_count + 1)
            else:
                logger.error("Max retries exceeded for connection error")
                self.stats["requests_failed"] += 1
                return None
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Request failed: {e}")
            self.stats["requests_failed"] += 1
            return None
        
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON response: {e}")
            self.stats["requests_failed"] += 1
            return None
    
    def fetch_issues(self, project_key: str, start_at: int = 0) -> Optional[Dict[str, Any]]:
        """
        Fetch a page of issues for a project.
        
        Args:
            project_key: Project identifier (e.g., 'KAFKA')
            start_at: Pagination offset
            
        Returns:
            API response with issues or None on failure
        """
        url = self.config.get_search_url()
        params = self.config.build_jql_query(project_key, start_at)
        
        logger.info(f"Fetching issues for {project_key} (offset: {start_at})")
        response = self._make_request(url, params)
        
        if response and "issues" in response:
            logger.info(f"Retrieved {len(response['issues'])} issues (total: {response.get('total', 'unknown')})")
        
        return response
    
    def fetch_issue_details(self, issue_key: str) -> Optional[Dict[str, Any]]:
        """
        Fetch detailed information for a specific issue.
        
        Args:
            issue_key: Issue identifier (e.g., 'KAFKA-12345')
            
        Returns:
            Issue data or None on failure
        """
        url = self.config.get_issue_url(issue_key)
        params = {"fields": ",".join(self.config.issue_fields)}
        
        logger.debug(f"Fetching details for {issue_key}")
        return self._make_request(url, params)
    
    def scrape_project(self, project_key: str, 
                      max_issues: Optional[int] = None) -> Generator[Dict[str, Any], None, None]:
        """
        Scrape all issues from a project with pagination.
        
        Args:
            project_key: Project identifier
            max_issues: Maximum number of issues to scrape (None for all)
            
        Yields:
            Individual issue data dictionaries
        """
        # Initialize or resume project state
        if not self.state_manager.get_project_state(project_key):
            self.state_manager.init_project(project_key)
        
        if self.state_manager.is_project_completed(project_key):
            logger.info(f"Project {project_key} already completed")
            return
        
        self.state_manager.update_project_status(project_key, "in_progress")
        
        # Get resume point
        start_at = self.state_manager.get_resume_point(project_key)
        max_issues = max_issues or self.config.max_issues_per_project
        issues_scraped = 0
        
        logger.info(f"Starting scrape for {project_key} from offset {start_at}")
        
        while True:
            # Check if we've hit the limit
            if issues_scraped >= max_issues:
                logger.info(f"Reached max issues limit ({max_issues}) for {project_key}")
                break
            
            # Fetch page of issues
            response = self.fetch_issues(project_key, start_at)
            
            if not response:
                logger.error(f"Failed to fetch issues for {project_key} at offset {start_at}")
                break
            
            issues = response.get("issues", [])
            total = response.get("total", 0)
            
            # Update state with total available
            if start_at == 0:
                self.state_manager.update_project_progress(
                    project_key, start_at, None, total
                )
            
            # No more issues
            if not issues:
                logger.info(f"No more issues found for {project_key}")
                break
            
            # Process each issue
            for issue in issues:
                try:
                    issue_key = issue.get("key")
                    
                    # Extract comment count
                    comment_count = 0
                    if "fields" in issue and "comment" in issue["fields"]:
                        comments = issue["fields"]["comment"]
                        if comments and "comments" in comments:
                            comment_count = len(comments["comments"])
                    
                    # Update state
                    self.state_manager.increment_issue_count(project_key, comment_count)
                    self.state_manager.update_project_progress(
                        project_key, start_at, issue_key, total
                    )
                    
                    # Yield the issue
                    yield issue
                    
                    issues_scraped += 1
                    
                    # Check limit again
                    if issues_scraped >= max_issues:
                        break
                        
                except Exception as e:
                    issue_key = issue.get("key", "unknown")
                    logger.error(f"Error processing issue {issue_key}: {e}")
                    self.state_manager.add_failed_issue(project_key, issue_key, str(e))
            
            # Move to next page
            start_at += len(issues)
            
            # Check if we've fetched all available issues
            if start_at >= total:
                logger.info(f"Fetched all {total} issues for {project_key}")
                break
        
        # Mark project as completed
        self.state_manager.update_project_status(project_key, "completed")
        logger.info(f"Completed scraping {project_key}. Total issues: {issues_scraped}")
    
    def scrape_all_projects(self, save_raw: bool = True) -> None:
        """
        Scrape all configured projects.
        
        Args:
            save_raw: Whether to save raw JSON data
        """
        logger.info(f"Starting scrape of {len(self.config.projects)} projects")
        
        for project_key in self.config.projects:
            logger.info(f"Processing project: {project_key}")
            
            if save_raw:
                output_file = Path(self.config.raw_data_dir) / f"{project_key}_raw.jsonl"
                self._scrape_and_save(project_key, output_file)
            else:
                # Just scrape without saving
                for issue in self.scrape_project(project_key):
                    pass  # Issues are tracked in state
        
        # Print summary
        summary = self.state_manager.get_summary()
        logger.info(f"Scraping complete. Summary: {json.dumps(summary, indent=2)}")
        logger.info(f"Request stats: {json.dumps(self.stats, indent=2)}")
    
    def _scrape_and_save(self, project_key: str, output_file: Path) -> None:
        """
        Scrape a project and save to JSONL file.
        
        Args:
            project_key: Project identifier
            output_file: Path to output file
        """
        mode = 'a' if output_file.exists() else 'w'
        
        with open(output_file, mode, encoding='utf-8') as f:
            for issue in self.scrape_project(project_key):
                json_line = json.dumps(issue, ensure_ascii=False)
                f.write(json_line + '\n')
        
        logger.info(f"Saved raw data to {output_file}")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get scraper statistics."""
        return {
            **self.stats,
            "state_summary": self.state_manager.get_summary()
        }
