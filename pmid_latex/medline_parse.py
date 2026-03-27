"""Medline 记录解析（从 PubMed-literature-search 的 entrez_client 逻辑复制并扩展 VI/IP/PG）。"""

from __future__ import annotations

import re
from datetime import date
from typing import Any

from pmid_latex.models import Article


def _parse_medline_date(dp: str | None) -> tuple[str, date | None]:
    if not dp:
        return "", None
    s = dp.strip()
    m = re.match(r"^(\d{4})\s+([A-Za-z]{3})(?:\s+(\d{1,2}))?", s)
    if m:
        y, mon_s, d = m.group(1), m.group(2), m.group(3)
        months = {
            "Jan": 1,
            "Feb": 2,
            "Mar": 3,
            "Apr": 4,
            "May": 5,
            "Jun": 6,
            "Jul": 7,
            "Aug": 8,
            "Sep": 9,
            "Oct": 10,
            "Nov": 11,
            "Dec": 12,
        }
        mo = months.get(mon_s[:3].title(), 1)
        day = int(d) if d else 1
        try:
            return s, date(int(y), mo, day)
        except ValueError:
            return s, None
    m2 = re.match(r"^(\d{4})$", s)
    if m2:
        y = int(m2.group(1))
        return s, date(y, 1, 1)
    return s, None


def _first(rec: dict[str, Any], key: str) -> str:
    v = rec.get(key)
    if v is None:
        return ""
    if isinstance(v, list):
        return v[0] if v else ""
    return str(v)


def _list_field(rec: dict[str, Any], key: str) -> list[str]:
    v = rec.get(key)
    if v is None:
        return []
    if isinstance(v, list):
        return [str(x).strip() for x in v if str(x).strip()]
    return [str(v).strip()] if str(v).strip() else []


def medline_record_to_article(rec: dict[str, Any]) -> Article:
    pmid = _first(rec, "PMID") or ""
    title = _first(rec, "TI") or _first(rec, "BTI") or ""
    authors = _list_field(rec, "AU")
    journal = _first(rec, "JT") or _first(rec, "TA") or ""
    dp_raw = _first(rec, "DP")
    dp_str, parsed = _parse_medline_date(dp_raw or None)
    doi = None
    for aid in _list_field(rec, "AID"):
        if "[doi]" in aid.lower():
            doi = aid.split("[", 1)[0].strip()
            break

    volume = _first(rec, "VI")
    issue = _first(rec, "IP")
    pages = _first(rec, "PG")

    return Article(
        pmid=pmid,
        title=title.replace("\n", " ").strip(),
        authors=authors,
        journal=journal.replace("\n", " ").strip(),
        pub_date=dp_str,
        pub_date_parsed=parsed,
        volume=volume.strip(),
        issue=issue.strip(),
        pages=pages.strip(),
        doi=doi or None,
    )
