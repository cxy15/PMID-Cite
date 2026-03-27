"""命令行：python -m pmid_latex input.docx -o out.docx"""

from __future__ import annotations

import argparse
import sys

from pmid_latex.docx_replace import process_docx


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        description="将 DOCX 中的 7～8 位 PubMed PMID 替换为 LaTeX \\cite{ref-<PMID>}，并在文末生成 \\bibitem。"
    )
    p.add_argument("input", help="输入 .docx 路径")
    p.add_argument(
        "-o",
        "--output",
        help="输出 .docx（默认：原文件名 _cited.docx）",
    )
    p.add_argument(
        "--no-bib",
        action="store_true",
        help="仅替换 \\cite，不追加文末 \\bibitem",
    )
    args = p.parse_args(argv)

    inp = args.input
    if args.output:
        out = args.output
    else:
        if inp.lower().endswith(".docx"):
            out = inp[:-5] + "_cited.docx"
        else:
            out = inp + "_cited.docx"

    ok, missing = process_docx(inp, out, append_bib=not args.no_bib)
    print(f"已保存: {out}")
    print(f"已替换 PMID 数: {len(ok)}")
    if missing:
        print("警告：以下 PMID 在 PubMed 未返回记录，已保留原文数字：", ", ".join(missing), file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
