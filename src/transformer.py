"""
Data transformer module for converting Jira issues to LLM training format.
Transforms raw Jira data into structured JSONL suitable for various LLM tasks.
"""

import json
import logging
from typing import Dict, Any, List, Optional
from pathlib import Path
from datetime import datetime
import re

logger = logging.getLogger(__name__)


class JiraTransformer:
    """
    Transforms Jira issues into LLM training data.
    
    Creates multiple task types:
    1. Summarization: Issue description -> summary
    2. Classification: Issue description -> type/priority
    3. Question-Answering: Issue context -> resolution
    4. Conversation: Issue comments as dialogue
    """
    
    def __init__(self, output_dir: str = "data/processed"):
        """
        Initialize transformer.
        
        Args:
            output_dir: Directory for processed output
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.stats = {
            "issues_processed": 0,
            "issues_skipped": 0,
            "tasks_generated": 0
        }
    
    @staticmethod
    def clean_text(text: Optional[str]) -> str:
        """
        Clean and normalize text content.
        
        Args:
            text: Raw text
            
        Returns:
            Cleaned text
        """
        if not text:
            return ""
        
        # Remove Jira markup
        text = re.sub(r'\{code(?::[a-z]+)?\}.*?\{code\}', '[CODE_BLOCK]', text, flags=re.DOTALL)
        text = re.sub(r'\{quote\}.*?\{quote\}', '[QUOTE]', text, flags=re.DOTALL)
        text = re.sub(r'\{noformat\}.*?\{noformat\}', '[PREFORMATTED]', text, flags=re.DOTALL)
        
        # Remove color and formatting
        text = re.sub(r'\{color:[^}]+\}(.*?)\{color\}', r'\1', text)
        
        # Convert Jira links
        text = re.sub(r'\[([^\]|]+)\|([^\]]+)\]', r'\1 (\2)', text)
        text = re.sub(r'\[([^\]]+)\]', r'\1', text)
        
        # Clean up whitespace
        text = re.sub(r'\n{3,}', '\n\n', text)
        text = text.strip()
        
        return text
    
    @staticmethod
    def extract_metadata(issue: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract structured metadata from issue.
        
        Args:
            issue: Raw issue data
            
        Returns:
            Metadata dictionary
        """
        fields = issue.get("fields", {})
        
        def safe_get(obj, key, default=""):
            """Safely get nested values."""
            val = obj.get(key) if obj else default
            if isinstance(val, dict):
                return val.get("name", default)
            return val or default
        
        metadata = {
            "issue_key": issue.get("key", ""),
            "project": safe_get(fields.get("project"), "key"),
            "title": safe_get(fields, "summary"),
            "type": safe_get(fields.get("issuetype"), "name"),
            "status": safe_get(fields.get("status"), "name"),
            "priority": safe_get(fields.get("priority"), "name"),
            "resolution": safe_get(fields.get("resolution"), "name"),
            "reporter": safe_get(fields.get("reporter"), "displayName"),
            "assignee": safe_get(fields.get("assignee"), "displayName"),
            "created": safe_get(fields, "created"),
            "updated": safe_get(fields, "updated"),
            "resolved": safe_get(fields, "resolutiondate"),
            "labels": fields.get("labels", []),
            "components": [c.get("name", "") for c in fields.get("components", [])],
        }
        
        return metadata
    
    @staticmethod
    def extract_description(issue: Dict[str, Any]) -> str:
        """Extract and clean issue description."""
        fields = issue.get("fields", {})
        description = fields.get("description", "")
        return JiraTransformer.clean_text(description)
    
    @staticmethod
    def extract_comments(issue: Dict[str, Any]) -> List[Dict[str, str]]:
        """
        Extract and clean comments.
        
        Args:
            issue: Raw issue data
            
        Returns:
            List of comment dictionaries
        """
        fields = issue.get("fields", {})
        comment_data = fields.get("comment", {})
        comments = comment_data.get("comments", [])
        
        extracted = []
        for comment in comments:
            extracted.append({
                "author": comment.get("author", {}).get("displayName", "Unknown"),
                "created": comment.get("created", ""),
                "body": JiraTransformer.clean_text(comment.get("body", ""))
            })
        
        return extracted
    
    def create_summarization_task(self, issue: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Create summarization task: description -> summary.
        
        Args:
            issue: Raw issue data
            
        Returns:
            Task dictionary or None
        """
        metadata = self.extract_metadata(issue)
        description = self.extract_description(issue)
        summary = metadata["title"]
        
        # Skip if description is too short or missing
        if len(description) < 50:
            return None
        
        task = {
            "task_type": "summarization",
            "input": description,
            "output": summary,
            "metadata": {
                "issue_key": metadata["issue_key"],
                "project": metadata["project"],
                "type": metadata["type"]
            }
        }
        
        return task
    
    def create_classification_task(self, issue: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Create classification task: description -> type/priority.
        
        Args:
            issue: Raw issue data
            
        Returns:
            Task dictionary or None
        """
        metadata = self.extract_metadata(issue)
        description = self.extract_description(issue)
        
        if len(description) < 30:
            return None
        
        task = {
            "task_type": "classification",
            "input": f"Title: {metadata['title']}\n\nDescription: {description}",
            "output": {
                "type": metadata["type"],
                "priority": metadata["priority"]
            },
            "metadata": {
                "issue_key": metadata["issue_key"],
                "project": metadata["project"]
            }
        }
        
        return task
    
    def create_qna_task(self, issue: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Create Q&A task: problem description -> resolution.
        
        Args:
            issue: Raw issue data
            
        Returns:
            Task dictionary or None
        """
        metadata = self.extract_metadata(issue)
        description = self.extract_description(issue)
        comments = self.extract_comments(issue)
        
        # Only create if issue is resolved and has substantial content
        if not metadata["resolution"] or metadata["resolution"] == "Unresolved":
            return None
        
        if len(description) < 50:
            return None
        
        # Construct resolution from comments
        resolution_text = ""
        if comments:
            # Get last few comments which often contain resolution
            resolution_comments = comments[-3:]
            resolution_text = "\n\n".join([c["body"] for c in resolution_comments if c["body"]])
        
        if not resolution_text:
            return None
        
        task = {
            "task_type": "question_answering",
            "question": f"How was this issue resolved?\n\nIssue: {metadata['title']}\n\nDescription: {description}",
            "answer": resolution_text,
            "metadata": {
                "issue_key": metadata["issue_key"],
                "project": metadata["project"],
                "resolution": metadata["resolution"],
                "status": metadata["status"]
            }
        }
        
        return task
    
    def create_conversation_task(self, issue: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Create conversation task from issue comments.
        
        Args:
            issue: Raw issue data
            
        Returns:
            Task dictionary or None
        """
        metadata = self.extract_metadata(issue)
        comments = self.extract_comments(issue)
        
        # Need at least 2 comments for a conversation
        if len(comments) < 2:
            return None
        
        # Filter out very short comments
        comments = [c for c in comments if len(c["body"]) > 20]
        
        if len(comments) < 2:
            return None
        
        conversation = []
        for comment in comments:
            conversation.append({
                "speaker": comment["author"],
                "timestamp": comment["created"],
                "message": comment["body"]
            })
        
        task = {
            "task_type": "conversation",
            "context": f"Discussion about: {metadata['title']}",
            "conversation": conversation,
            "metadata": {
                "issue_key": metadata["issue_key"],
                "project": metadata["project"],
                "num_participants": len(set(c["author"] for c in comments))
            }
        }
        
        return task
    
    def create_full_context_task(self, issue: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a comprehensive task with all issue information.
        
        Args:
            issue: Raw issue data
            
        Returns:
            Task dictionary
        """
        metadata = self.extract_metadata(issue)
        description = self.extract_description(issue)
        comments = self.extract_comments(issue)
        
        task = {
            "task_type": "full_context",
            "metadata": metadata,
            "description": description,
            "comments": comments,
            "comment_count": len(comments),
            "has_resolution": bool(metadata["resolution"] and metadata["resolution"] != "Unresolved")
        }
        
        return task
    
    def transform_issue(self, issue: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Transform a single issue into multiple training tasks.
        
        Args:
            issue: Raw issue data
            
        Returns:
            List of task dictionaries
        """
        tasks = []
        
        try:
            # Create different task types
            summarization = self.create_summarization_task(issue)
            if summarization:
                tasks.append(summarization)
            
            classification = self.create_classification_task(issue)
            if classification:
                tasks.append(classification)
            
            qna = self.create_qna_task(issue)
            if qna:
                tasks.append(qna)
            
            conversation = self.create_conversation_task(issue)
            if conversation:
                tasks.append(conversation)
            
            # Always create full context
            full_context = self.create_full_context_task(issue)
            tasks.append(full_context)
            
            self.stats["issues_processed"] += 1
            self.stats["tasks_generated"] += len(tasks)
            
        except Exception as e:
            logger.error(f"Error transforming issue: {e}")
            self.stats["issues_skipped"] += 1
        
        return tasks
    
    def transform_project(self, input_file: Path, output_file: Optional[Path] = None) -> Path:
        """
        Transform a project's raw data file to LLM training format.
        
        Args:
            input_file: Path to raw JSONL file
            output_file: Path to output file (auto-generated if None)
            
        Returns:
            Path to output file
        """
        if not input_file.exists():
            raise FileNotFoundError(f"Input file not found: {input_file}")
        
        if output_file is None:
            project_name = input_file.stem.replace("_raw", "")
            output_file = self.output_dir / f"{project_name}_llm_training.jsonl"
        
        logger.info(f"Transforming {input_file} -> {output_file}")
        
        with open(input_file, 'r', encoding='utf-8') as infile, \
             open(output_file, 'w', encoding='utf-8') as outfile:
            
            for line_num, line in enumerate(infile, 1):
                try:
                    issue = json.loads(line.strip())
                    tasks = self.transform_issue(issue)
                    
                    for task in tasks:
                        json_line = json.dumps(task, ensure_ascii=False)
                        outfile.write(json_line + '\n')
                    
                    if line_num % 100 == 0:
                        logger.info(f"Processed {line_num} issues...")
                        
                except json.JSONDecodeError as e:
                    logger.error(f"Invalid JSON at line {line_num}: {e}")
                except Exception as e:
                    logger.error(f"Error processing line {line_num}: {e}")
        
        logger.info(f"Transformation complete. Output: {output_file}")
        logger.info(f"Stats: {json.dumps(self.stats, indent=2)}")
        
        return output_file
    
    def transform_all_projects(self, raw_data_dir: Optional[Path] = None) -> List[Path]:
        """
        Transform all project raw data files.
        
        Args:
            raw_data_dir: Directory containing raw JSONL files
            
        Returns:
            List of output file paths
        """
        if raw_data_dir is None:
            raw_data_dir = Path("data/raw")
        
        raw_files = list(raw_data_dir.glob("*_raw.jsonl"))
        
        if not raw_files:
            logger.warning(f"No raw data files found in {raw_data_dir}")
            return []
        
        logger.info(f"Found {len(raw_files)} raw data files to transform")
        
        output_files = []
        for raw_file in raw_files:
            try:
                output_file = self.transform_project(raw_file)
                output_files.append(output_file)
            except Exception as e:
                logger.error(f"Error transforming {raw_file}: {e}")
        
        logger.info(f"Transformed {len(output_files)} projects")
        return output_files
    
    def get_stats(self) -> Dict[str, Any]:
        """Get transformation statistics."""
        return self.stats.copy()
