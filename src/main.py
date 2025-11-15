"""
Main pipeline orchestrator for Jira scraping and transformation.
Entry point for the complete data pipeline.
"""

import argparse
import logging
import sys
from pathlib import Path
from typing import Optional

from .config import JiraConfig, get_config, update_config
from .scraper import JiraScraper
from .transformer import JiraTransformer
from .state_manager import StateManager


def setup_logging(log_level: str = "INFO", log_file: Optional[str] = None) -> None:
    """
    Configure logging for the application.
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR)
        log_file: Optional log file path
    """
    config = get_config()
    
    handlers = [logging.StreamHandler(sys.stdout)]
    
    if log_file:
        Path(config.log_dir).mkdir(parents=True, exist_ok=True)
        handlers.append(logging.FileHandler(log_file))
    
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format=config.log_format,
        handlers=handlers
    )
    
    # Reduce noise from requests library
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("requests").setLevel(logging.WARNING)


def run_scraper(args: argparse.Namespace) -> None:
    """
    Run the scraping pipeline.
    
    Args:
        args: Command line arguments
    """
    logger = logging.getLogger(__name__)
    logger.info("=" * 80)
    logger.info("Starting Jira Scraping Pipeline")
    logger.info("=" * 80)
    
    # Update config from args
    config_updates = {}
    if args.projects:
        config_updates['projects'] = args.projects
    if args.max_issues:
        config_updates['max_issues_per_project'] = args.max_issues
    if args.rate_limit:
        config_updates['requests_per_second'] = args.rate_limit
    
    if config_updates:
        update_config(**config_updates)
        logger.info(f"Updated configuration: {config_updates}")
    
    config = get_config()
    logger.info(f"Scraping projects: {config.projects}")
    logger.info(f"Max issues per project: {config.max_issues_per_project}")
    logger.info(f"Rate limit: {config.requests_per_second} requests/second")
    
    # Initialize components
    state_manager = StateManager(config.state_dir)
    scraper = JiraScraper(config, state_manager)
    
    # Resume or fresh start
    if args.reset:
        logger.warning("Resetting all state...")
        state_manager.reset_all()
    
    # Run scraper
    try:
        scraper.scrape_all_projects(save_raw=True)
        
        # Print summary
        logger.info("=" * 80)
        logger.info("Scraping Complete!")
        logger.info("=" * 80)
        
        stats = scraper.get_stats()
        logger.info(f"Scraper statistics:")
        logger.info(f"  - Requests made: {stats['requests_made']}")
        logger.info(f"  - Requests failed: {stats['requests_failed']}")
        logger.info(f"  - Retries performed: {stats['retries_performed']}")
        logger.info(f"  - Rate limit hits: {stats['rate_limit_hits']}")
        
        summary = stats['state_summary']
        logger.info(f"\nData summary:")
        logger.info(f"  - Projects completed: {summary['completed_projects']}/{summary['total_projects']}")
        logger.info(f"  - Total issues scraped: {summary['total_issues']}")
        logger.info(f"  - Total comments scraped: {summary['total_comments']}")
        logger.info(f"  - Total failures: {summary['total_failures']}")
        
    except KeyboardInterrupt:
        logger.warning("\nScraping interrupted by user. Progress has been saved.")
        logger.info("Run again to resume from last checkpoint.")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Scraping failed with error: {e}", exc_info=True)
        sys.exit(1)


def run_transformer(args: argparse.Namespace) -> None:
    """
    Run the transformation pipeline.
    
    Args:
        args: Command line arguments
    """
    logger = logging.getLogger(__name__)
    logger.info("=" * 80)
    logger.info("Starting Data Transformation Pipeline")
    logger.info("=" * 80)
    
    config = get_config()
    transformer = JiraTransformer(config.processed_data_dir)
    
    try:
        if args.input_file:
            # Transform specific file
            input_path = Path(args.input_file)
            output_path = Path(args.output_file) if args.output_file else None
            
            logger.info(f"Transforming: {input_path}")
            transformer.transform_project(input_path, output_path)
        else:
            # Transform all projects
            logger.info(f"Transforming all projects from: {config.raw_data_dir}")
            output_files = transformer.transform_all_projects()
            
            logger.info(f"\nGenerated {len(output_files)} training data files:")
            for path in output_files:
                logger.info(f"  - {path}")
        
        # Print stats
        logger.info("=" * 80)
        logger.info("Transformation Complete!")
        logger.info("=" * 80)
        
        stats = transformer.get_stats()
        logger.info(f"Transformation statistics:")
        logger.info(f"  - Issues processed: {stats['issues_processed']}")
        logger.info(f"  - Issues skipped: {stats['issues_skipped']}")
        logger.info(f"  - Tasks generated: {stats['tasks_generated']}")
        
        if stats['issues_processed'] > 0:
            avg_tasks = stats['tasks_generated'] / stats['issues_processed']
            logger.info(f"  - Average tasks per issue: {avg_tasks:.2f}")
        
    except Exception as e:
        logger.error(f"Transformation failed with error: {e}", exc_info=True)
        sys.exit(1)


def run_pipeline(args: argparse.Namespace) -> None:
    """
    Run complete pipeline: scrape + transform.
    
    Args:
        args: Command line arguments
    """
    logger = logging.getLogger(__name__)
    logger.info("=" * 80)
    logger.info("Running Complete Pipeline (Scrape + Transform)")
    logger.info("=" * 80)
    
    # Run scraper
    run_scraper(args)
    
    # Run transformer
    run_transformer(args)
    
    logger.info("=" * 80)
    logger.info("Pipeline Complete!")
    logger.info("=" * 80)


def show_status(args: argparse.Namespace) -> None:
    """
    Show current scraping status.
    
    Args:
        args: Command line arguments
    """
    config = get_config()
    state_manager = StateManager(config.state_dir)
    
    summary = state_manager.get_summary()
    
    print("\n" + "=" * 80)
    print("SCRAPING STATUS")
    print("=" * 80)
    print(f"\nProjects: {summary['total_projects']}")
    print(f"  - Completed: {summary['completed_projects']}")
    print(f"  - In Progress: {summary['in_progress_projects']}")
    print(f"\nIssues scraped: {summary['total_issues']}")
    print(f"Comments scraped: {summary['total_comments']}")
    print(f"Failures: {summary['total_failures']}")
    print(f"\nLast updated: {summary['last_updated']}")
    
    # Show per-project details
    if args.verbose:
        print("\n" + "-" * 80)
        print("PROJECT DETAILS")
        print("-" * 80)
        
        for project_key in config.projects:
            project_state = state_manager.get_project_state(project_key)
            if project_state:
                print(f"\n{project_key}:")
                print(f"  Status: {project_state['status']}")
                print(f"  Issues: {project_state['issues_scraped']}")
                print(f"  Comments: {project_state['comments_scraped']}")
                print(f"  Failures: {len(project_state['failed_issues'])}")
                if project_state['total_available']:
                    print(f"  Total available: {project_state['total_available']}")
                if project_state['last_issue_key']:
                    print(f"  Last issue: {project_state['last_issue_key']}")
    
    print("\n" + "=" * 80 + "\n")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Apache Jira Scraper for LLM Training Data",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run complete pipeline (scrape + transform)
  python -m src.main pipeline
  
  # Scrape only
  python -m src.main scrape --projects KAFKA SPARK HADOOP
  
  # Transform existing data
  python -m src.main transform
  
  # Check status
  python -m src.main status --verbose
  
  # Reset and start fresh
  python -m src.main scrape --reset
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Command to run')
    
    # Scrape command
    scrape_parser = subparsers.add_parser('scrape', help='Scrape Jira issues')
    scrape_parser.add_argument('--projects', nargs='+', help='Project keys to scrape')
    scrape_parser.add_argument('--max-issues', type=int, help='Max issues per project')
    scrape_parser.add_argument('--rate-limit', type=float, help='Requests per second')
    scrape_parser.add_argument('--reset', action='store_true', help='Reset state and start fresh')
    scrape_parser.add_argument('--log-level', default='INFO', 
                              choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'])
    scrape_parser.add_argument('--log-file', help='Log file path')
    
    # Transform command
    transform_parser = subparsers.add_parser('transform', help='Transform scraped data')
    transform_parser.add_argument('--input-file', help='Specific input file to transform')
    transform_parser.add_argument('--output-file', help='Output file path')
    transform_parser.add_argument('--log-level', default='INFO',
                                 choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'])
    transform_parser.add_argument('--log-file', help='Log file path')
    
    # Pipeline command
    pipeline_parser = subparsers.add_parser('pipeline', help='Run complete pipeline')
    pipeline_parser.add_argument('--projects', nargs='+', help='Project keys to scrape')
    pipeline_parser.add_argument('--max-issues', type=int, help='Max issues per project')
    pipeline_parser.add_argument('--rate-limit', type=float, help='Requests per second')
    pipeline_parser.add_argument('--reset', action='store_true', help='Reset state and start fresh')
    pipeline_parser.add_argument('--log-level', default='INFO',
                                choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'])
    pipeline_parser.add_argument('--log-file', help='Log file path')
    
    # Status command
    status_parser = subparsers.add_parser('status', help='Show scraping status')
    status_parser.add_argument('--verbose', '-v', action='store_true', 
                              help='Show detailed per-project status')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    # Setup logging for commands that need it
    if args.command in ['scrape', 'transform', 'pipeline']:
        log_file = getattr(args, 'log_file', None)
        if log_file:
            log_file = str(Path(get_config().log_dir) / log_file)
        setup_logging(getattr(args, 'log_level', 'INFO'), log_file)
    
    # Execute command
    if args.command == 'scrape':
        run_scraper(args)
    elif args.command == 'transform':
        run_transformer(args)
    elif args.command == 'pipeline':
        run_pipeline(args)
    elif args.command == 'status':
        show_status(args)


if __name__ == '__main__':
    main()
