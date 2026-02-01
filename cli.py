"""
Trend Engine CLI - Command Line Interface.
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from typing import Any

import pandas as pd

from .config import TrendConfig
from .engine import TrendEngine

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def setup_parser() -> argparse.ArgumentParser:
    """Set up command line argument parser."""
    parser = argparse.ArgumentParser(
        prog='trend-engine',
        description='Trend Engine - Aggregate trending data from multiple sources'
    )

    parser.add_argument(
        '--demo', '-d',
        action='store_true',
        help='Run in demo mode with sample data'
    )

    parser.add_argument(
        '--output', '-o',
        choices=['table', 'json', 'csv'],
        default='table',
        help='Output format (default: table)'
    )

    parser.add_argument(
        '--limit', '-l',
        type=int,
        default=10,
        help='Limit number of results (default: 10)'
    )

    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose logging'
    )

    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # Market commands
    market_parser = subparsers.add_parser('market', help='Market trends')
    market_parser.add_argument(
        'type',
        choices=['indices', 'stocks', 'crypto', 'all'],
        default='all',
        nargs='?',
        help='Type of market data'
    )

    # News commands
    news_parser = subparsers.add_parser('news', help='News trends')
    news_parser.add_argument(
        'category',
        choices=['top', 'business', 'technology', 'science', 'hackernews', 'all'],
        default='all',
        nargs='?',
        help='News category'
    )

    # Social commands
    social_parser = subparsers.add_parser('social', help='Social media trends')
    social_parser.add_argument(
        'platform',
        choices=['reddit', 'youtube', 'tiktok', 'all'],
        default='all',
        nargs='?',
        help='Social platform'
    )
    social_parser.add_argument(
        '--subreddit', '-s',
        default='all',
        help='Subreddit for Reddit data'
    )
    social_parser.add_argument(
        '--region', '-r',
        default='US',
        help='Region for YouTube data'
    )

    # Tech commands
    tech_parser = subparsers.add_parser('tech', help='Tech/developer trends')
    tech_parser.add_argument(
        'platform',
        choices=['github', 'producthunt', 'all'],
        default='all',
        nargs='?',
        help='Tech platform'
    )
    tech_parser.add_argument(
        '--language', '-L',
        default='',
        help='Programming language for GitHub'
    )
    tech_parser.add_argument(
        '--since',
        choices=['daily', 'weekly', 'monthly'],
        default='daily',
        help='Time range for GitHub trends'
    )

    # Search command
    search_parser = subparsers.add_parser('search', help='Search trends')
    search_parser.add_argument('query', help='Search query')

    # Summary command
    subparsers.add_parser('summary', help='Quick summary of all trends')

    # Report command
    subparsers.add_parser('report', help='Full trend report')

    # Status command
    subparsers.add_parser('status', help='Check provider status')

    return parser


def format_output(data: Any, format_type: str, title: str = '') -> str:
    """Format data for output."""
    if title:
        print(f"\n{'='*60}")
        print(f" {title}")
        print(f"{'='*60}\n")

    if isinstance(data, pd.DataFrame):
        if data.empty:
            return "No data available."

        if format_type == 'json':
            return data.to_json(orient='records', indent=2)
        elif format_type == 'csv':
            return data.to_csv(index=False)
        else:
            return data.to_string(index=False)

    elif isinstance(data, dict):
        if format_type == 'json':
            return json.dumps(data, indent=2, default=str)
        else:
            return format_dict_as_table(data)

    elif isinstance(data, list):
        if format_type == 'json':
            return json.dumps(data, indent=2, default=str)
        else:
            return '\n'.join(str(item) for item in data)

    return str(data)


def format_dict_as_table(data: dict, indent: int = 0) -> str:
    """Format a dictionary as a readable table."""
    lines = []
    prefix = '  ' * indent

    for key, value in data.items():
        if isinstance(value, pd.DataFrame):
            lines.append(f"{prefix}{key}:")
            if not value.empty:
                for line in value.head(10).to_string(index=False).split('\n'):
                    lines.append(f"{prefix}  {line}")
            else:
                lines.append(f"{prefix}  (empty)")
        elif isinstance(value, dict):
            lines.append(f"{prefix}{key}:")
            lines.append(format_dict_as_table(value, indent + 1))
        elif isinstance(value, list):
            lines.append(f"{prefix}{key}: [{len(value)} items]")
        else:
            lines.append(f"{prefix}{key}: {value}")

    return '\n'.join(lines)


def run_market_command(engine: TrendEngine, args: argparse.Namespace) -> None:
    """Handle market commands."""
    market_type = args.type

    if market_type == 'indices' or market_type == 'all':
        df = engine.get_stock_indices()
        print(format_output(df, args.output, 'Market Indices'))

    if market_type == 'crypto' or market_type == 'all':
        df = engine.get_crypto_trends()
        print(format_output(df.head(args.limit), args.output, 'Cryptocurrency Trends'))

    if market_type == 'stocks' or market_type == 'all':
        data = engine.market.get_top_gainers_losers(args.limit)
        print(format_output(data.get('gainers', pd.DataFrame()), args.output, 'Top Gainers'))
        print(format_output(data.get('losers', pd.DataFrame()), args.output, 'Top Losers'))


def run_news_command(engine: TrendEngine, args: argparse.Namespace) -> None:
    """Handle news commands."""
    category = args.category

    if category == 'hackernews':
        df = engine.get_tech_news()
        print(format_output(df.head(args.limit), args.output, 'Hacker News'))
    elif category == 'all':
        for cat in ['top', 'business', 'technology']:
            df = engine.get_top_news(cat, args.limit)
            print(format_output(df, args.output, f'News - {cat.title()}'))
        df = engine.get_tech_news()
        print(format_output(df.head(args.limit), args.output, 'Hacker News'))
    else:
        df = engine.get_top_news(category, args.limit)
        print(format_output(df, args.output, f'News - {category.title()}'))


def run_social_command(engine: TrendEngine, args: argparse.Namespace) -> None:
    """Handle social media commands."""
    platform = args.platform

    if platform == 'reddit' or platform == 'all':
        df = engine.get_reddit_trends(args.subreddit, args.limit)
        print(format_output(df, args.output, f'Reddit - r/{args.subreddit}'))

    if platform == 'youtube' or platform == 'all':
        df = engine.get_youtube_trends(args.region)
        print(format_output(df.head(args.limit), args.output, f'YouTube Trending ({args.region})'))

    if platform == 'tiktok' or platform == 'all':
        data = engine.get_tiktok_trends()
        print(format_output(data.get('hashtags', pd.DataFrame()).head(args.limit),
                           args.output, 'TikTok Hashtags'))


def run_tech_command(engine: TrendEngine, args: argparse.Namespace) -> None:
    """Handle tech commands."""
    platform = args.platform

    if platform == 'github' or platform == 'all':
        df = engine.get_github_trends(args.language, args.since)
        title = f'GitHub Trending'
        if args.language:
            title += f' ({args.language})'
        print(format_output(df.head(args.limit), args.output, title))

    if platform == 'producthunt' or platform == 'all':
        df = engine.get_producthunt_trends()
        print(format_output(df.head(args.limit), args.output, 'Product Hunt'))


def run_search_command(engine: TrendEngine, args: argparse.Namespace) -> None:
    """Handle search command."""
    results = engine.search_trends(args.query)
    print(format_output(results, args.output, f'Search Results: {args.query}'))


def run_summary_command(engine: TrendEngine, args: argparse.Namespace) -> None:
    """Handle summary command."""
    summary = engine.get_quick_summary()
    print(format_output(summary, args.output, 'Trend Summary'))


def run_report_command(engine: TrendEngine, args: argparse.Namespace) -> None:
    """Handle report command."""
    report = engine.get_full_report()

    print(f"\n{'='*60}")
    print(f" Full Trend Report - {report.timestamp}")
    print(f"{'='*60}\n")

    if args.output == 'json':
        output = {
            'timestamp': report.timestamp,
            'metadata': report.metadata,
        }
        print(json.dumps(output, indent=2, default=str))
    else:
        print(f"Timestamp: {report.timestamp}")
        print(f"Demo Mode: {report.metadata.get('demo_mode', False)}")
        print(f"Providers: {', '.join(report.metadata.get('providers', []))}")
        print("\nUse specific commands (market, news, social, tech) for detailed data.")


def run_status_command(engine: TrendEngine, args: argparse.Namespace) -> None:
    """Handle status command."""
    status = engine.get_provider_status()

    print(f"\n{'='*60}")
    print(" Provider Status")
    print(f"{'='*60}\n")

    for provider, available in status.items():
        status_str = "Available" if available else "Requires API Key"
        print(f"  {provider:15} : {status_str}")


def main() -> int:
    """Main entry point for CLI."""
    parser = setup_parser()
    args = parser.parse_args()

    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    # Initialize engine
    config = TrendConfig(demo_mode=args.demo)
    engine = TrendEngine(config)

    # Route to appropriate command handler
    if args.command == 'market':
        run_market_command(engine, args)
    elif args.command == 'news':
        run_news_command(engine, args)
    elif args.command == 'social':
        run_social_command(engine, args)
    elif args.command == 'tech':
        run_tech_command(engine, args)
    elif args.command == 'search':
        run_search_command(engine, args)
    elif args.command == 'summary':
        run_summary_command(engine, args)
    elif args.command == 'report':
        run_report_command(engine, args)
    elif args.command == 'status':
        run_status_command(engine, args)
    else:
        parser.print_help()
        return 1

    return 0


if __name__ == '__main__':
    sys.exit(main())
