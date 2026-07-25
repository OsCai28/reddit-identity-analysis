"""
Filtering utilities for the Pushshift processing pipeline.

This module provides a flexible and extensible filtering framework for
Pushshift records. Filters are implemented as independent classes that
can be composed together to build complex filtering pipelines.

Features
--------
- Object-oriented filter design
- Easily extensible
- Type-safe
- Composable filters
- Minimal overhead
- Suitable for streaming pipelines

Author:
    Oscar Caiza

Python:
    >=3.11
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


Record = dict[str, Any]


class BaseFilter(ABC):
    """
    Abstract base class for all filters.
    """

    @abstractmethod
    def match(self, record: Record) -> bool:
        """
        Return True if the record should be kept.
        """
        raise NotImplementedError


class SubredditFilter(BaseFilter):
    """
    Filter records by subreddit name.
    """

    def __init__(self, subreddits: set[str]) -> None:
        self.subreddits = {s.lower() for s in subreddits}

    def match(self, record: Record) -> bool:
        subreddit = record.get("subreddit", "")

        if not isinstance(subreddit, str):
            return False

        return subreddit.lower() in self.subreddits


class AuthorFilter(BaseFilter):
    """
    Filter records by author.
    """

    def __init__(self, authors: set[str]) -> None:
        self.authors = {a.lower() for a in authors}

    def match(self, record: Record) -> bool:
        author = record.get("author", "")

        if not isinstance(author, str):
            return False

        return author.lower() in self.authors


class ScoreFilter(BaseFilter):
    """
    Keep records whose score is above a threshold.
    """

    def __init__(self, minimum_score: int) -> None:
        self.minimum_score = minimum_score

    def match(self, record: Record) -> bool:

        score = record.get("score")

        if not isinstance(score, (int, float)):
            return False

        return score >= self.minimum_score


class KeywordFilter(BaseFilter):
    """
    Search keywords in title and selftext.
    """

    def __init__(
        self,
        keywords: set[str],
        case_sensitive: bool = False,
    ) -> None:

        self.case_sensitive = case_sensitive

        if case_sensitive:
            self.keywords = keywords
        else:
            self.keywords = {k.lower() for k in keywords}

    def match(self, record: Record) -> bool:

        title = record.get("title", "")
        body = record.get("selftext", "")

        if not isinstance(title, str):
            title = ""

        if not isinstance(body, str):
            body = ""

        text = f"{title} {body}"

        if not self.case_sensitive:
            text = text.lower()

        return any(keyword in text for keyword in self.keywords)


class CompositeFilter(BaseFilter):
    """
    Combine multiple filters using logical AND.
    """

    def __init__(self, *filters: BaseFilter) -> None:
        self.filters = filters

    def match(self, record: Record) -> bool:
        return all(f.match(record) for f in self.filters)


class FilterPipeline:
    """
    High-level filtering interface.

    Example
    -------
    pipeline = FilterPipeline(
        KeywordFilter({"phishing", "malware"}),
        ScoreFilter(10),
    )

    if pipeline.keep(record):
        ...
    """

    def __init__(self, *filters: BaseFilter) -> None:
        self.filter = CompositeFilter(*filters)

    def keep(self, record: Record) -> bool:
        return self.filter.match(record)