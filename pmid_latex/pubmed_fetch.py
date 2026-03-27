"""按 PMID 批量 efetch Medline（与 PubMed-literature-search 中 batch efetch 一致）。"""

from __future__ import annotations

import time
from typing import TYPE_CHECKING

from Bio import Entrez, Medline

from pmid_latex.medline_parse import medline_record_to_article
from pmid_latex.ncbi_config import NCBI_API_KEY, NCBI_EMAIL

if TYPE_CHECKING:
    from pmid_latex.models import Article

EFETCH_BATCH = 200


def configure_entrez() -> None:
    Entrez.email = NCBI_EMAIL
    Entrez.tool = "pmid_latex"
    Entrez.api_key = NCBI_API_KEY.strip() if NCBI_API_KEY else None


def fetch_articles_by_pmids(pmids: list[str]) -> dict[str, Article]:
    """
    按 PMID 列表拉取文献。返回 pmid -> Article；拉取失败或缺失的 PMID 不会出现在 dict 中。
    """
    configure_entrez()
    ids = sorted({p.strip() for p in pmids if p.strip()})
    out: dict[str, Article] = {}
    if not ids:
        return out

    for i in range(0, len(ids), EFETCH_BATCH):
        batch = ids[i : i + EFETCH_BATCH]
        fhandle = Entrez.efetch(
            db="pubmed",
            id=",".join(batch),
            rettype="medline",
            retmode="text",
        )
        try:
            for rec in Medline.parse(fhandle):
                art = medline_record_to_article(rec)
                if art.pmid:
                    out[art.pmid] = art
        finally:
            fhandle.close()
        time.sleep(0.05)

    return out
