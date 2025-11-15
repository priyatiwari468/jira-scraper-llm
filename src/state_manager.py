"""
State management module for tracking scraping progress.
Enables resumability and fault tolerance by persisting scraper state.
"""

import json
import os
from datetime import datetime
from typing import Dict, Any, Optional, Set
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


class StateManager:
    """
    Manages scraping state for resumability.
    
    Tracks:
    - Which projects have been scraped
    - Last issue processed for each project
    - Total issues scraped
    - Failed issue keys for retry
    - Timestamps and metadata
    """
    
    def __init__(self, state_dir: str = "data/state"):
        """
        Initialize state manager.
        
        Args:
            state_dir: Directory to store state files
        """
        self.state_dir = Path(state_dir)
        self.state_dir.mkdir(parents=True, exist_ok=True)
        self.state_file = self.state_dir / "scraper_state.json"
        self.state = self._load_state()
    
    def _load_state(self) -> Dict[str, Any]:
        """Load state from disk or create new state."""
        if self.state_file.exists():
            try:
                with open(self.state_file, 'r', encoding='utf-8') as f:
                    state = json.load(f)
                    logger.info(f"Loaded existing state from {self.state_file}")
                    return state
            except (json.JSONDecodeError, IOError) as e:
                logger.error(f"Error loading state file: {e}")
                logger.info("Creating new state")
                return self._create_new_state()
        else:
            logger.info("No existing state found, creating new state")
            return self._create_new_state()
    
    def _create_new_state(self) -> Dict[str, Any]:
        """Create a new empty state structure."""
        return {
            "version": "1.0",
            "created_at": datetime.now().isoformat(),
            "last_updated": datetime.now().isoformat(),
            "projects": {},
            "global_stats": {
                "total_issues_scraped": 0,
                "total_comments_scraped": 0,
                "total_failures": 0
            }
        }
    
    def save_state(self) -> None:
        """Persist current state to disk."""
        try:
            self.state["last_updated"] = datetime.now().isoformat()
            # Create a temporary file first for atomic write
            temp_file = self.state_file.with_suffix('.tmp')
            with open(temp_file, 'w', encoding='utf-8') as f:
                json.dump(self.state, f, indent=2, ensure_ascii=False)
            # Atomic rename
            temp_file.replace(self.state_file)
            logger.debug(f"State saved to {self.state_file}")
        except IOError as e:
            logger.error(f"Error saving state: {e}")
    
    def init_project(self, project_key: str) -> None:
        """
        Initialize tracking for a new project.
        
        Args:
            project_key: Project identifier (e.g., 'KAFKA')
        """
        if project_key not in self.state["projects"]:
            self.state["projects"][project_key] = {
                "status": "not_started",
                "started_at": None,
                "completed_at": None,
                "last_issue_key": None,
                "start_at": 0,
                "issues_scraped": 0,
                "comments_scraped": 0,
                "failed_issues": [],
                "total_available": None
            }
            logger.info(f"Initialized project: {project_key}")
            self.save_state()
    
    def update_project_status(self, project_key: str, status: str) -> None:
        """
        Update the status of a project.
        
        Args:
            project_key: Project identifier
            status: New status ('in_progress', 'completed', 'failed')
        """
        if project_key not in self.state["projects"]:
            self.init_project(project_key)
        
        self.state["projects"][project_key]["status"] = status
        
        if status == "in_progress" and not self.state["projects"][project_key]["started_at"]:
            self.state["projects"][project_key]["started_at"] = datetime.now().isoformat()
        elif status == "completed":
            self.state["projects"][project_key]["completed_at"] = datetime.now().isoformat()
        
        self.save_state()
        logger.info(f"Project {project_key} status updated to: {status}")
    
    def update_project_progress(self, project_key: str, start_at: int, 
                               last_issue_key: str, total_available: int = None) -> None:
        """
        Update project scraping progress.
        
        Args:
            project_key: Project identifier
            start_at: Pagination offset for next fetch
            last_issue_key: Key of the last processed issue
            total_available: Total issues available in the project
        """
        if project_key not in self.state["projects"]:
            self.init_project(project_key)
        
        project_state = self.state["projects"][project_key]
        project_state["start_at"] = start_at
        project_state["last_issue_key"] = last_issue_key
        
        if total_available is not None:
            project_state["total_available"] = total_available
        
        self.save_state()
    
    def increment_issue_count(self, project_key: str, comment_count: int = 0) -> None:
        """
        Increment the count of scraped issues and comments.
        
        Args:
            project_key: Project identifier
            comment_count: Number of comments in the issue
        """
        if project_key not in self.state["projects"]:
            self.init_project(project_key)
        
        self.state["projects"][project_key]["issues_scraped"] += 1
        self.state["projects"][project_key]["comments_scraped"] += comment_count
        
        self.state["global_stats"]["total_issues_scraped"] += 1
        self.state["global_stats"]["total_comments_scraped"] += comment_count
    
    def add_failed_issue(self, project_key: str, issue_key: str, error: str) -> None:
        """
        Record a failed issue for potential retry.
        
        Args:
            project_key: Project identifier
            issue_key: Issue that failed to scrape
            error: Error message
        """
        if project_key not in self.state["projects"]:
            self.init_project(project_key)
        
        failure_record = {
            "issue_key": issue_key,
            "error": str(error),
            "timestamp": datetime.now().isoformat()
        }
        
        self.state["projects"][project_key]["failed_issues"].append(failure_record)
        self.state["global_stats"]["total_failures"] += 1
        self.save_state()
        logger.warning(f"Recorded failure for {issue_key}: {error}")
    
    def get_project_state(self, project_key: str) -> Optional[Dict[str, Any]]:
        """
        Get state for a specific project.
        
        Args:
            project_key: Project identifier
            
        Returns:
            Project state dictionary or None
        """
        return self.state["projects"].get(project_key)
    
    def get_resume_point(self, project_key: str) -> int:
        """
        Get the pagination offset to resume from.
        
        Args:
            project_key: Project identifier
            
        Returns:
            Start index for pagination
        """
        project_state = self.get_project_state(project_key)
        if project_state and project_state["status"] == "in_progress":
            return project_state["start_at"]
        return 0
    
    def is_project_completed(self, project_key: str) -> bool:
        """
        Check if a project has been completely scraped.
        
        Args:
            project_key: Project identifier
            
        Returns:
            True if completed, False otherwise
        """
        project_state = self.get_project_state(project_key)
        return project_state and project_state["status"] == "completed"
    
    def get_failed_issues(self, project_key: str) -> list:
        """
        Get list of failed issues for a project.
        
        Args:
            project_key: Project identifier
            
        Returns:
            List of failed issue records
        """
        project_state = self.get_project_state(project_key)
        return project_state["failed_issues"] if project_state else []
    
    def get_summary(self) -> Dict[str, Any]:
        """
        Get a summary of scraping progress.
        
        Returns:
            Dictionary with summary statistics
        """
        summary = {
            "total_projects": len(self.state["projects"]),
            "completed_projects": sum(1 for p in self.state["projects"].values() 
                                     if p["status"] == "completed"),
            "in_progress_projects": sum(1 for p in self.state["projects"].values() 
                                       if p["status"] == "in_progress"),
            "total_issues": self.state["global_stats"]["total_issues_scraped"],
            "total_comments": self.state["global_stats"]["total_comments_scraped"],
            "total_failures": self.state["global_stats"]["total_failures"],
            "last_updated": self.state["last_updated"]
        }
        return summary
    
    def reset_project(self, project_key: str) -> None:
        """
        Reset state for a specific project.
        
        Args:
            project_key: Project identifier
        """
        if project_key in self.state["projects"]:
            del self.state["projects"][project_key]
            self.save_state()
            logger.info(f"Reset state for project: {project_key}")
    
    def reset_all(self) -> None:
        """Reset all state (use with caution)."""
        self.state = self._create_new_state()
        self.save_state()
        logger.warning("All state has been reset")
