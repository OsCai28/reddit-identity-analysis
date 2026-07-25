"""
Output writer for the Pushshift processing pipeline.

This module provides efficient buffered writing for streaming datasets.
Records are accumulated in memory until a configurable chunk size is
reached, then flushed to disk as JSON Lines (.jsonl).

Features
--------
- Buffered writing
- JSONL output
- UTF-8 encoding
- Automatic flushing
- Context manager support
- Memory efficient

Author:
    Oscar Caiza

Python:
    >=3.11
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from config import CONFIG
from logger import get_logger

logger = get_logger(__name__)

Record = dict[str, Any]


class JsonlWriter:
    """
    Buffered JSONL writer.

    Records are stored temporarily in memory and written in batches
    defined by CONFIG.chunk_size.
    """

    def __init__(
        self,
        output_file: Path,
        chunk_size: int | None = None,
    ) -> None:

        self.output_file = output_file
        self.chunk_size = chunk_size or CONFIG.chunk_size

        self._buffer: list[Record] = []
        self._written = 0
        self._file = None

    def __enter__(self) -> "JsonlWriter":
        """
        Open output file.
        """

        self.output_file.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        self._file = self.output_file.open(
            "w",
            encoding="utf-8",
        )

        logger.info(
            "Writing output to %s",
            self.output_file,
        )

        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        """
        Flush remaining records and close file.
        """

        self.flush()

        if self._file is not None:
            self._file.close()

        logger.info(
            "Finished writing %,d records",
            self._written,
        )

    def write(self, record: Record) -> None:
        """
        Add one record to the buffer.

        Parameters
        ----------
        record:
            Pushshift JSON object.
        """

        self._buffer.append(record)

        if len(self._buffer) >= self.chunk_size:
            self.flush()

    def flush(self) -> None:
        """
        Write buffered records to disk.
        """

        if not self._buffer:
            return

        assert self._file is not None

        for record in self._buffer:

            json.dump(
                record,
                self._file,
                ensure_ascii=False,
                separators=(",", ":"),
            )

            self._file.write("\n")

        self._written += len(self._buffer)

        logger.info(
            "Flushed %,d records",
            len(self._buffer),
        )

        self._buffer.clear()

    @property
    def written(self) -> int:
        """
        Total records written.
        """

        return self._written