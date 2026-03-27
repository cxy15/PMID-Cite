from __future__ import annotations

from dataclasses import dataclass
from datetime import date


@dataclass
class Article:
    """从 PubMed Medline 解析的单条文献。"""

    pmid: str
    title: str
    authors: list[str]
    journal: str
    pub_date: str
    pub_date_parsed: date | None
    volume: str
    issue: str
    pages: str
    doi: str | None
