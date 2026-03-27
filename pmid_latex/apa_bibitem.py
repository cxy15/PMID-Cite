"""将 Article 格式化为 LaTeX thebibliography 风格的 \\bibitem 单行/块。"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pmid_latex.models import Article


def latex_escape(s: str) -> str:
    """最小必要转义（正文模式）。"""
    out = []
    for ch in s:
        if ch in "\\&%$#_{}":
            out.append(
                {
                    "\\": r"\textbackslash{}",
                    "&": r"\&",
                    "%": r"\%",
                    "$": r"\$",
                    "#": r"\#",
                    "_": r"\_",
                    "{": r"\{",
                    "}": r"\}",
                }[ch]
            )
        elif ch == "~":
            out.append(r"\textasciitilde{}")
        elif ch == "^":
            out.append(r"\textasciicircum{}")
        else:
            out.append(ch)
    return "".join(out)


def cite_key(pmid: str) -> str:
    return f"ref-{pmid}"


def _format_one_author(au: str) -> str:
    parts = au.strip().split()
    if not parts:
        return ""
    last = parts[0]
    initials: list[str] = []
    for token in parts[1:]:
        if "-" in token and len(token) > 1:
            initials.append(".".join(x + "." for x in token.split("-")))
        else:
            for ch in token:
                if ch.isalpha():
                    initials.append(ch + ".")
    if initials:
        return f"{last}, {' '.join(initials)}"
    return last


def _format_authors(authors: list[str]) -> str:
    if not authors:
        return "Unknown."
    max_auth = 20
    shown = authors[:max_auth]
    parts = [_format_one_author(a) for a in shown if a.strip()]
    body = "; ".join(parts)
    if len(authors) > max_auth:
        body += " et al."
    if not body.endswith("."):
        body += "."
    return body


def _year_from_article(art: Article) -> str:
    if art.pub_date_parsed:
        return str(art.pub_date_parsed.year)
    m = re.search(r"\b(19|20)\d{2}\b", art.pub_date)
    return m.group(0) if m else "n.d."


def _pages_latex(pages: str) -> str:
    if not pages.strip():
        return ""
    return pages.replace("-", "--")


def format_bibitem_block(art: Article) -> str:
    """
    生成完整 \\bibitem 文本（含换行），风格接近 APA + 用户示例（期刊斜体、年粗体、卷斜体、DOI URL）。
    """
    key = cite_key(art.pmid)
    authors = _format_authors(art.authors)
    title = latex_escape(art.title.rstrip(". ")) + "."
    journal = latex_escape(art.journal) if art.journal else ""
    year = _year_from_article(art)
    vol = latex_escape(art.volume) if art.volume else ""
    iss = latex_escape(art.issue) if art.issue else ""
    pages = _pages_latex(art.pages)

    # 期刊块：\textit{Journal} \textbf{Year}, \textit{Vol}(issue), pages.
    j_parts: list[str] = []
    if journal:
        j_parts.append(f"\\textit{{{journal}}}")
    j_parts.append(f"\\textbf{{{year}}}")
    if vol:
        if iss:
            j_parts.append(f"\\textit{{{vol}}}({iss})")
        else:
            j_parts.append(f"\\textit{{{vol}}}")
    if pages:
        j_parts.append(pages)

    middle = " ".join(j_parts) + "." if j_parts else f"\\textbf{{{year}}}."

    tail_parts: list[str] = []
    if art.doi:
        doi_url = f"https://doi.org/{art.doi}"
        tail_parts.append(f"\\url{{{latex_escape(doi_url)}}}")
    else:
        tail_parts.append(f"(PubMed PMID: {art.pmid})")

    body_line = f"{authors} {title} {middle} {' '.join(tail_parts)}"
    return f"\\bibitem{{{key}}}\n{body_line}"
