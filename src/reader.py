"""
Streaming reader for Pushshift .zst files.

This module reads compressed Pushshift archives without loading the
entire file into memory. Each JSON object is yielded one at a time,
making it suitable for processing files that are hundreds of gigabytes.

Features
--------
- Streaming decompression
- Constant memory usage
- UTF-8 decoding
- Malformed JSON handling
- Detailed logging
- Iterator-based API

Author:
    Oscar Caiza

Python:
    >=3.11
"""

from __future__ import annotations

import io
import json
from pathlib import Path
from typing import Any, Generator

import zstandard as zstd

from config import CONFIG
from logger import get_logger

logger = get_logger(__name__)


class PushshiftReader:
    """
    Streaming reader for Pushshift .zst archives.

    Example:
        reader = PushshiftReader(Path("RS_2024-01.zst"))

        for record in reader.records():
            print(record["author"])
    """

    def __init__(self, file_path: Path) -> None:
        """
        Initialize the reader.

        Args:
            file_path:
                Path to a Pushshift .zst file.
        """

        self.file_path = file_path

    def records(self) -> Generator[dict[str, Any], None, None]:
        """
        Yield one JSON object at a time.

        Returns
        -------
        Generator[dict, None, None]
            Parsed JSON records.
        """

        if not self.file_path.exists():
            raise FileNotFoundError(self.file_path)

        logger.info("Opening file: %s", self.file_path)

        processed = 0
        skipped = 0

        with self.file_path.open("rb") as compressed_file:

            decompressor = zstd.ZstdDecompressor()

            with decompressor.stream_reader(compressed_file) as reader:

                text_stream = io.TextIOWrapper(
                    reader,
                    encoding=CONFIG.encoding,
                    errors="replace",
                )

                for line_number, line in enumerate(text_stream, start=1):

                    if not line.strip():
                        continue

                    if len(line) > CONFIG.max_line_length:
                        skipped += 1
                        logger.warning(
                            "Line %d skipped (too large).",
                            line_number,
                        )
                        continue

                    try:
                        record = json.loads(line)

                    except json.JSONDecodeError:

                        skipped += 1

                        logger.warning(
                            "Malformed JSON at line %d",
                            line_number,
                        )

                        continue

                    processed += 1

                    if processed % 100_000 == 0:

                        logger.info(
                            "Processed %,d records",
                            processed,
                        )

                    yield record

        logger.info(
            "Finished reading %s | processed=%d skipped=%d",
            self.file_path.name,
            processed,
            skipped,
        )


def iter_zst_directory(
    directory: Path | None = None,
) -> Generator[Path, None, None]:
    """
    Yield all .zst files in alphabetical order.

    Args:
        directory:
            Input directory.

    Returns
    -------
    Generator[Path]
    """

    directory = directory or CONFIG.input_dir

    if not directory.exists():
        raise FileNotFoundError(directory)

    files = sorted(directory.glob("*.zst"))

    logger.info("Found %d .zst files.", len(files))

    for file in files:
        yield file