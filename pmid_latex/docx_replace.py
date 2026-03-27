"""扫描 DOCX 中的 PMID、替换为 \\cite、文末追加 \\bibitem。"""

from __future__ import annotations

import re
from docx import Document

from pmid_latex.apa_bibitem import cite_key, format_bibitem_block

PMID_RE = re.compile(r"(?<!\d)(\d{7,8})(?!\d)")


def iter_paragraphs_deep(parent) -> object:
    """遍历 body / 表格嵌套 / 页眉页脚中的段落。"""
    if hasattr(parent, "paragraphs"):
        for p in parent.paragraphs:
            yield p
    if hasattr(parent, "tables"):
        for table in parent.tables:
            for row in table.rows:
                for cell in row.cells:
                    yield from iter_paragraphs_deep(cell)


def iter_all_paragraphs(document: Document):
    yield from iter_paragraphs_deep(document)
    for section in document.sections:
        yield from iter_paragraphs_deep(section.header)
        yield from iter_paragraphs_deep(section.footer)


def collect_pmids(document: Document) -> list[str]:
    found: set[str] = set()
    for para in iter_all_paragraphs(document):
        text = "".join(r.text for r in para.runs)
        for m in PMID_RE.finditer(text):
            found.add(m.group(1))
    return sorted(found, key=int)


def replace_pmids_in_paragraph(para, valid_pmids: set[str]) -> None:
    text = "".join(r.text for r in para.runs)

    def repl(m: re.Match[str]) -> str:
        pmid = m.group(1)
        if pmid in valid_pmids:
            return f"\\cite{{{cite_key(pmid)}}}"
        return m.group(0)

    new_text = PMID_RE.sub(repl, text)
    if new_text == text:
        return
    for r in para.runs:
        r.text = ""
    if para.runs:
        para.runs[0].text = new_text
    else:
        para.add_run(new_text)


def replace_all_cites(document: Document, valid_pmids: set[str]) -> None:
    for para in iter_all_paragraphs(document):
        replace_pmids_in_paragraph(para, valid_pmids)


def append_bibitems(document: Document, pmid_to_article: dict[str, Article]) -> None:
    document.add_paragraph("")
    p0 = document.add_paragraph()
    p0.add_run("% --- 以下为自动生成的 \\bibitem（可粘贴到 LaTeX）---")
    for pmid in sorted(pmid_to_article.keys(), key=int):
        block = format_bibitem_block(pmid_to_article[pmid])
        document.add_paragraph(block)


def process_docx(
    input_path: str,
    output_path: str,
    *,
    append_bib: bool = True,
) -> tuple[list[str], list[str]]:
    """
    打开 input_path，从 PubMed 拉取文中 PMID，替换为 \\cite，可选文末追加 \\bibitem，保存到 output_path。
    返回 (成功替换的 PMID 列表, 文中出现但未拉取到的 PMID 列表)。
    """
    from pmid_latex.pubmed_fetch import fetch_articles_by_pmids

    doc = Document(input_path)
    pmids = collect_pmids(doc)
    articles = fetch_articles_by_pmids(pmids)
    valid = set(articles.keys())
    missing_list = sorted(set(pmids) - valid, key=int)

    replace_all_cites(doc, valid)
    if append_bib and articles:
        append_bibitems(doc, articles)

    doc.save(output_path)
    return sorted(valid, key=int), missing_list
