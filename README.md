# DOCX PMID → LaTeX reference

此程序为解决本人课题组喜欢在文中插PMID，而不是直接引用文献，导致每次我都要再插一遍文献的问题

此程序将识别Docx文档中所有 **7～8 位数字** 作为PubMed PMID，运行本工具后：

1. 将每个 PMID 替换为 `\cite{ref-<PMID>}`（例如 `\cite{ref-22455463}`）。
2. 在文档末尾追加从 PubMed 拉取的 **`\bibitem`** 条目（APA 风格 LaTeX 片段，含 DOI `\url{...}`）。

## 用法

```bash
.venv/bin/python -m pmid_latex 输入.docx -o 输出.docx
```
默认输出名为 `原文件名_cited.docx`。


仅替换引用、不追加参考文献：

```bash
.venv/bin/python -m pmid_latex 输入.docx --no-bib
```

## 配置
```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
```

将 `pmid_latex/ncbi_config.example.py` 复制为 `pmid_latex/ncbi_config.py`，填写 NCBI 联系邮箱与 API Key（后者可选，但可提升请求速率上限）。`ncbi_config.py` 已列入 `.gitignore`，不会进入版本库。

## 说明
- 请确保文档中不包含非 PMID 的 7-8 位连续数字，否则可能会被程序误识别，特别需要检查表格、页脚页眉等地方
- 无法在 PubMed 查到的 PMID 会保留为原文数字，并在 stderr 提示
