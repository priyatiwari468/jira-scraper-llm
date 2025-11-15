"""
Example: Analyzing scraped data
Demonstrates how to analyze the generated training data.
"""

import json
from pathlib import Path
from collections import Counter, defaultdict


def analyze_training_data(file_path: str):
    """
    Analyze LLM training data file.
    
    Args:
        file_path: Path to JSONL training data file
    """
    
    print("=" * 80)
    print(f"Analyzing: {file_path}")
    print("=" * 80)
    
    # Statistics
    task_counts = Counter()
    issue_types = Counter()
    priorities = Counter()
    projects = Counter()
    avg_description_lengths = []
    avg_comment_counts = []
    
    total_tasks = 0
    
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            task = json.loads(line.strip())
            total_tasks += 1
            
            task_type = task.get('task_type')
            task_counts[task_type] += 1
            
            metadata = task.get('metadata', {})
            if 'type' in metadata:
                issue_types[metadata['type']] += 1
            if 'priority' in metadata:
                priorities[metadata['priority']] += 1
            if 'project' in metadata:
                projects[metadata['project']] += 1
            
            # Full context tasks have more details
            if task_type == 'full_context':
                description = task.get('description', '')
                avg_description_lengths.append(len(description))
                
                comment_count = task.get('comment_count', 0)
                avg_comment_counts.append(comment_count)
    
    # Print statistics
    print(f"\nTotal Tasks: {total_tasks}")
    
    print(f"\nTask Type Distribution:")
    for task_type, count in task_counts.most_common():
        percentage = (count / total_tasks) * 100
        print(f"  {task_type:20} {count:5} ({percentage:5.1f}%)")
    
    if issue_types:
        print(f"\nIssue Type Distribution:")
        for issue_type, count in issue_types.most_common(10):
            print(f"  {issue_type:20} {count:5}")
    
    if priorities:
        print(f"\nPriority Distribution:")
        for priority, count in priorities.most_common():
            print(f"  {priority:20} {count:5}")
    
    if projects:
        print(f"\nProject Distribution:")
        for project, count in projects.most_common():
            print(f"  {project:20} {count:5}")
    
    if avg_description_lengths:
        avg_desc = sum(avg_description_lengths) / len(avg_description_lengths)
        print(f"\nAverage Description Length: {avg_desc:.0f} characters")
    
    if avg_comment_counts:
        avg_comments = sum(avg_comment_counts) / len(avg_comment_counts)
        print(f"Average Comments per Issue: {avg_comments:.1f}")
    
    print("\n" + "=" * 80)


def show_sample_tasks(file_path: str, num_samples: int = 3):
    """
    Show sample tasks from each type.
    
    Args:
        file_path: Path to JSONL training data file
        num_samples: Number of samples per task type
    """
    
    print("\n" + "=" * 80)
    print(f"Sample Tasks from: {file_path}")
    print("=" * 80)
    
    samples = defaultdict(list)
    
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            task = json.loads(line.strip())
            task_type = task.get('task_type')
            
            if len(samples[task_type]) < num_samples:
                samples[task_type].append(task)
    
    for task_type, tasks in samples.items():
        print(f"\n{'-' * 80}")
        print(f"Task Type: {task_type.upper()}")
        print(f"{'-' * 80}")
        
        for i, task in enumerate(tasks, 1):
            print(f"\nSample {i}:")
            
            # Show relevant fields based on task type
            if task_type == 'summarization':
                print(f"Input (truncated): {task['input'][:200]}...")
                print(f"Output: {task['output']}")
            
            elif task_type == 'classification':
                print(f"Input (truncated): {task['input'][:200]}...")
                print(f"Output: {task['output']}")
            
            elif task_type == 'question_answering':
                print(f"Question: {task['question'][:200]}...")
                print(f"Answer (truncated): {task['answer'][:200]}...")
            
            elif task_type == 'conversation':
                print(f"Context: {task['context']}")
                print(f"Conversation length: {len(task['conversation'])} messages")
                if task['conversation']:
                    print(f"First message: {task['conversation'][0]['message'][:100]}...")
            
            elif task_type == 'full_context':
                print(f"Issue: {task['metadata']['issue_key']}")
                print(f"Title: {task['metadata']['title']}")
                print(f"Comments: {task['comment_count']}")
                print(f"Has resolution: {task['has_resolution']}")
            
            print()


def main():
    """Main function."""
    
    # Analyze all training data files
    processed_dir = Path("data/processed")
    
    if not processed_dir.exists():
        print("No processed data found. Run the scraper first.")
        return
    
    training_files = list(processed_dir.glob("*_llm_training.jsonl"))
    
    if not training_files:
        print("No training data files found.")
        return
    
    for file_path in training_files:
        analyze_training_data(file_path)
        show_sample_tasks(file_path, num_samples=2)
        print("\n")


if __name__ == '__main__':
    main()
