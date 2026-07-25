"""
Configuration module for the Pushshift processing pipeline.

This module centralizes all configurable parameters used throughout the
application. Keeping configuration isolated makes the project easier to
maintain, test, and extend.

Author:
    Oscar Caiza

Python:
    >=3.11
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class PipelineConfig:
    """
    Global configuration for the Pushshift processing pipeline.

    Attributes:
        input_dir:
            Directory containing compressed Pushshift (.zst) files.

        output_dir:
            Directory where processed datasets will be written.

        log_dir:
            Directory where log files will be stored.

        chunk_size:
            Number of processed records handled together before writing.
            This does NOT load the full dataset into memory.

        encoding:
            Text encoding used while decoding Pushshift JSON lines.

        max_line_length:
            Maximum accepted JSON line length in bytes.
            Extremely long lines are ignored to avoid malformed data.

        create_directories:
            Automatically create output/log directories if missing.
    """

    input_dir: Path = Path("data/raw")
    output_dir: Path = Path("data/processed")
    log_dir: Path = Path("logs")

    chunk_size: int = 10_000

    encoding: str = "utf-8"

    max_line_length: int = 10_000_000

    create_directories: bool = True


def initialize_directories(config: PipelineConfig) -> None:
    """
    Create required project directories.

    Args:
        config:
            Pipeline configuration.

    Returns:
        None
    """

    if not config.create_directories:
        return

    config.input_dir.mkdir(parents=True, exist_ok=True)
    config.output_dir.mkdir(parents=True, exist_ok=True)
    config.log_dir.mkdir(parents=True, exist_ok=True)


CONFIG = PipelineConfig()

initialize_directories(CONFIG)