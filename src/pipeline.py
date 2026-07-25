"""
Main processing pipeline for Pushshift datasets.

This module orchestrates the complete workflow:

    .zst files
        ↓
    Streaming Reader
        ↓
    Filters
        ↓
    Buffered Writer
        ↓
    JSONL output

The pipeline is intentionally independent from the CLI (main.py) so it
can later be reused from notebooks, unit tests, APIs or distributed
processing frameworks.

Author:
    Oscar Caiza

Python:
    >=3.11
"""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

from config import CONFIG
from filters import FilterPipeline
from logger import get_logger
from reader import PushshiftReader, iter_zst_directory
from writer import JsonlWriter

logger = get_logger(__name__)


class PushshiftPipeline:
    """
    Complete Pushshift processing pipeline.

    Parameters
    ----------
    filters:
        Filter pipeline to apply to every record.
    """

    def __init__(self, filters: FilterPipeline) -> None:
        self.filters = filters

    def process_file(
        self,
        input_file: Path,
        output_file: Path,
    ) -> dict[str, int]:
        """
        Process one Pushshift archive.

        Parameters
        ----------
        input_file:
            Input .zst file.

        output_file:
            Output JSONL file.

        Returns
        -------
        dict
            Processing statistics.
        """

        logger.info("=" * 80)
        logger.info("Processing file: %s", input_file.name)

        reader = PushshiftReader(input_file)

        total = 0
        kept = 0

        with JsonlWriter(output_file) as writer:

            for record in reader.records():

                total += 1

                if self.filters.keep(record):

                    writer.write(record)
                    kept += 1

        logger.info(
            "Completed %s | total=%d kept=%d discarded=%d",
            input_file.name,
            total,
            kept,
            total - kept,
        )

        return {
            "total": total,
            "kept": kept,
            "discarded": total - kept,
        }

    def process_directory(
        self,
        input_directory: Path | None = None,
        output_directory: Path | None = None,
    ) -> list[dict[str, int]]:
        """
        Process every .zst file inside a directory.

        Parameters
        ----------
        input_directory:
            Directory containing Pushshift archives.

        output_directory:
            Destination directory.

        Returns
        -------
        list
            One statistics dictionary per processed file.
        """

        input_directory = input_directory or CONFIG.input_dir
        output_directory = output_directory or CONFIG.output_dir

        results: list[dict[str, int]] = []

        logger.info("Starting batch processing...")

        for input_file in iter_zst_directory(input_directory):

            output_file = (
                output_directory /
                f"{input_file.stem}.jsonl"
            )

            stats = self.process_file(
                input_file,
                output_file,
            )

            results.append(stats)

        logger.info("Batch processing finished.")

        return results

    @staticmethod
    def summarize(
        results: Iterable[dict[str, int]],
    ) -> dict[str, int]:
        """
        Aggregate statistics from multiple files.

        Parameters
        ----------
        results:
            Iterable of processing statistics.

        Returns
        -------
        dict
            Global statistics.
        """

        summary = {
            "files": 0,
            "total": 0,
            "kept": 0,
            "discarded": 0,
        }

        for result in results:

            summary["files"] += 1
            summary["total"] += result["total"]
            summary["kept"] += result["kept"]
            summary["discarded"] += result["discarded"]

        return summary