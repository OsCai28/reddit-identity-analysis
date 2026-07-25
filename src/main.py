"""
Command-line entry point for the Pushshift processing pipeline.

This module parses command-line arguments, builds the filter pipeline,
and executes the processing workflow.

Usage examples
--------------
Process all .zst files in the default input directory:

    python main.py

Specify custom directories:

    python main.py \
        --input data/raw \
        --output data/processed

Filter by keywords:

    python main.py \
        --keywords malware phishing ransomware

Filter by subreddit:

    python main.py \
        --subreddits cybersecurity netsec

Combine filters:

    python main.py \
        --keywords malware phishing \
        --subreddits cybersecurity \
        --min-score 10

Python:
    >=3.11
"""

from __future__ import annotations

import argparse
from pathlib import Path

from filters import (
    AuthorFilter,
    FilterPipeline,
    KeywordFilter,
    ScoreFilter,
    SubredditFilter,
)
from logger import get_logger
from pipeline import PushshiftPipeline

logger = get_logger(__name__)


def build_parser() -> argparse.ArgumentParser:
    """
    Build the CLI argument parser.
    """

    parser = argparse.ArgumentParser(
        description="Pushshift Streaming Processing Pipeline"
    )

    parser.add_argument(
        "--input",
        type=Path,
        default=Path("data/raw"),
        help="Input directory containing .zst files.",
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/processed"),
        help="Output directory for JSONL files.",
    )

    parser.add_argument(
        "--keywords",
        nargs="*",
        default=[],
        help="Keywords to search in title/selftext.",
    )

    parser.add_argument(
        "--subreddits",
        nargs="*",
        default=[],
        help="Allowed subreddit names.",
    )

    parser.add_argument(
        "--authors",
        nargs="*",
        default=[],
        help="Allowed authors.",
    )

    parser.add_argument(
        "--min-score",
        type=int,
        default=None,
        help="Minimum score required.",
    )

    return parser


def build_filters(args: argparse.Namespace) -> FilterPipeline:
    """
    Create the filtering pipeline from CLI arguments.
    """

    filters = []

    if args.keywords:
        filters.append(
            KeywordFilter(set(args.keywords))
        )

    if args.subreddits:
        filters.append(
            SubredditFilter(set(args.subreddits))
        )

    if args.authors:
        filters.append(
            AuthorFilter(set(args.authors))
        )

    if args.min_score is not None:
        filters.append(
            ScoreFilter(args.min_score)
        )

    return FilterPipeline(*filters)


def main() -> None:
    """
    Application entry point.
    """

    parser = build_parser()

    args = parser.parse_args()

    logger.info("=" * 80)
    logger.info("Pushshift Processing Pipeline Started")

    filters = build_filters(args)

    pipeline = PushshiftPipeline(filters)

    results = pipeline.process_directory(
        input_directory=args.input,
        output_directory=args.output,
    )

    summary = pipeline.summarize(results)

    logger.info("=" * 80)
    logger.info("PROCESS COMPLETED")
    logger.info("Files processed : %d", summary["files"])
    logger.info("Records read    : %,d", summary["total"])
    logger.info("Records kept    : %,d", summary["kept"])
    logger.info("Records removed : %,d", summary["discarded"])
    logger.info("=" * 80)


if __name__ == "__main__":
    main()