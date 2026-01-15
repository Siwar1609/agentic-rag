from __future__ import annotations

import os
import re
from html.parser import HTMLParser
from typing import Iterable

import chromadb
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from .path_utils import safe_abs_native, safe_abs_standard


_TEXT_EXTS: set[str] = {
    ".txt",
    ".md",
    ".markdown",
    ".rst",
    ".log",
    ".rtf",
    ".tex",
    ".sql",
    ".ts",
    ".tsx",
    ".js",
    ".jsx",
    ".py",
    ".java",
    ".c",
    ".cpp",
    ".h",
    ".hpp",
    ".csv",
    ".tsv",
    ".json",
    ".yaml",
    ".yml",
    ".xml",
    ".html",
    ".htm",
    ".ini",
    ".cfg",
}

_BINARY_DOC_EXTS: set[str] = {
    ".pdf",
    ".docx",
    ".xlsx",
    ".xls",
    ".pptx",
    ".ppt",
}

_SUPPORTED_INGEST_EXTS: set[str] = _TEXT_EXTS | _BINARY_DOC_EXTS


def _ext(path: str) -> str:
    return os.path.splitext(path)[1].lower()


def _is_supported_ingest_file(path: str) -> bool:
    return _ext(path) in _SUPPORTED_INGEST_EXTS


class _HtmlTextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self._parts: list[str] = []

    def handle_data(self, data: str) -> None:  # noqa: D401
        if data and data.strip():
            self._parts.append(data)

    def text(self) -> str:
        return "\n".join(self._parts)


def _read_text(path: str) -> str:
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        return f.read()


def _doc_source(path: str) -> str:
    # Store a consistent, forward-slash absolute path in metadata.
    # This is used for sources reporting and should be stable across OSes.
    return safe_abs_standard(path)


def _load_csv(path: str, delimiter: str) -> list[Document]:
    import csv

    rows: list[str] = []
    with open(path, "r", encoding="utf-8", errors="replace", newline="") as f:
        reader = csv.reader(f, delimiter=delimiter)
        for row in reader:
            rows.append("\t".join([c.strip() for c in row]))
    text = "\n".join(rows)
    return [Document(page_content=text, metadata={"source": _doc_source(path)})]


def _load_excel(path: str) -> list[Document]:
    # .xlsx only (openpyxl). Legacy .xls is handled separately via xlrd.
    try:
        import openpyxl
    except Exception as e:  # noqa: BLE001
        raise RuntimeError(
            "Excel ingestion requires `openpyxl`. Install it and retry."
        ) from e

    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    docs: list[Document] = []
    for sheet in wb.worksheets:
        lines: list[str] = []
        for row in sheet.iter_rows(values_only=True):
            values = [("" if v is None else str(v)) for v in row]
            # Skip fully empty rows to reduce noise.
            if not any(v.strip() for v in values):
                continue
            lines.append("\t".join(values))
        if not lines:
            continue
        text = f"SHEET: {sheet.title}\n" + "\n".join(lines)
        docs.append(
            Document(
                page_content=text,
                metadata={"source": _doc_source(path), "sheet": sheet.title},
            )
        )
    return docs


def _load_xls(path: str) -> list[Document]:
    try:
        import xlrd
    except Exception as e:  # noqa: BLE001
        raise RuntimeError(
            "Legacy Excel .xls ingestion requires `xlrd`. Install it and retry."
        ) from e

    book = xlrd.open_workbook(path)
    docs: list[Document] = []
    for sheet in book.sheets():
        lines: list[str] = []
        for r in range(sheet.nrows):
            values = ["" if v is None else str(v) for v in sheet.row_values(r)]
            if not any(v.strip() for v in values):
                continue
            lines.append("\t".join(values))
        if not lines:
            continue
        text = f"SHEET: {sheet.name}\n" + "\n".join(lines)
        docs.append(
            Document(
                page_content=text,
                metadata={"source": _doc_source(path), "sheet": sheet.name},
            )
        )
    return docs


def _load_powerpoint(path: str) -> list[Document]:
    ext = _ext(path)
    if ext == ".ppt":
        # `python-pptx` does not support legacy .ppt.
        raise RuntimeError(
            "PowerPoint .ppt ingestion is not supported. Convert to .pptx and retry."
        )

    try:
        from pptx import Presentation
    except Exception as e:  # noqa: BLE001
        raise RuntimeError(
            "PowerPoint ingestion requires `python-pptx`. Install it and retry."
        ) from e

    prs = Presentation(path)
    docs: list[Document] = []
    for i, slide in enumerate(prs.slides, start=1):
        parts: list[str] = []
        for shape in slide.shapes:
            text = getattr(shape, "text", "")
            if text and str(text).strip():
                parts.append(str(text).strip())
        if not parts:
            continue
        docs.append(
            Document(
                page_content="\n".join(parts),
                metadata={"source": _doc_source(path), "slide": i},
            )
        )
    return docs


def _load_pdf(path: str) -> list[Document]:
    try:
        from pypdf import PdfReader
    except Exception as e:  # noqa: BLE001
        raise RuntimeError(
            "PDF ingestion requires `pypdf`. Install it and retry."
        ) from e

    reader = PdfReader(path)
    docs: list[Document] = []
    for i, page in enumerate(reader.pages, start=1):
        text = ""
        try:
            text = page.extract_text() or ""
        except Exception:  # noqa: BLE001
            text = ""
        if not text.strip():
            continue
        docs.append(
            Document(
                page_content=text, metadata={"source": _doc_source(path), "page": i}
            )
        )
    return docs


def _load_docx(path: str) -> list[Document]:
    try:
        from docx import Document as DocxDocument
    except Exception as e:  # noqa: BLE001
        raise RuntimeError(
            "DOCX ingestion requires `python-docx`. Install it and retry."
        ) from e

    doc = DocxDocument(path)
    parts: list[str] = []
    for p in doc.paragraphs:
        if p.text and p.text.strip():
            parts.append(p.text.strip())

    for table in doc.tables:
        for row in table.rows:
            cells = [c.text.strip() for c in row.cells]
            if any(cells):
                parts.append("\t".join(cells))

    return [
        Document(page_content="\n".join(parts), metadata={"source": _doc_source(path)})
    ]


def _load_documents(path: str) -> list[Document]:
    ext = _ext(path)

    if ext == ".csv":
        return _load_csv(path, delimiter=",")
    if ext == ".tsv":
        return _load_csv(path, delimiter="\t")
    if ext == ".xlsx":
        return _load_excel(path)
    if ext == ".xls":
        return _load_xls(path)
    if ext in {".pptx", ".ppt"}:
        return _load_powerpoint(path)
    if ext == ".pdf":
        return _load_pdf(path)
    if ext == ".docx":
        return _load_docx(path)
    if ext in {".html", ".htm"}:
        parser = _HtmlTextExtractor()
        parser.feed(_read_text(path))
        return [
            Document(page_content=parser.text(), metadata={"source": _doc_source(path)})
        ]
    if ext in {".yaml", ".yml"}:
        # YAML is optional; fall back to raw text if parsing fails.
        try:
            import yaml

            obj = yaml.safe_load(_read_text(path))
            text = yaml.safe_dump(obj, sort_keys=False, allow_unicode=True)
            return [Document(page_content=text, metadata={"source": _doc_source(path)})]
        except Exception:  # noqa: BLE001
            return [
                Document(
                    page_content=_read_text(path),
                    metadata={"source": _doc_source(path)},
                )
            ]

    # Default: treat as plain UTF-8 text.
    return [
        Document(page_content=_read_text(path), metadata={"source": _doc_source(path)})
    ]


def _iter_ingest_files(path: str) -> Iterable[str]:
    """Yield supported ingest files from a file path or a directory.

    If `path` is a file, yields it (when supported).
    If `path` is a directory, yields supported files recursively.
    """

    path = safe_abs_native(path)

    if os.path.isfile(path):
        if _is_supported_ingest_file(path):
            yield path
        return

    if not os.path.isdir(path):
        return

    for base, _, files in os.walk(path):
        for name in files:
            full = os.path.join(base, name)
            if _is_supported_ingest_file(full):
                yield full


def build_vectorstore(chroma_dir: str, embeddings) -> Chroma:
    return Chroma(
        collection_name="agenticrag",
        embedding_function=embeddings,
        persist_directory=chroma_dir,
    )


_WORD_RE = re.compile(r"[a-zA-Z0-9_]+")


def _tokenize(text: str) -> set[str]:
    return {t.lower() for t in _WORD_RE.findall(text or "") if len(t) >= 2}


def lexical_retrieve_from_chroma(
    *, chroma_dir: str, query: str, k: int = 5, max_scan: int = 5000
) -> list[Document]:
    """Retrieve documents from the persisted Chroma collection without embeddings.

    This is a fallback path when vector search is unavailable (e.g., embeddings endpoint
    down or blocked to avoid LM Studio model swapping). It reads stored documents and
    ranks them by simple keyword overlap.
    """

    q_tokens = _tokenize(query)
    if not q_tokens:
        return []

    client = chromadb.PersistentClient(path=chroma_dir)
    try:
        collection = client.get_collection("agenticrag")
    except Exception:  # noqa: BLE001
        return []

    total = 0
    try:
        total = int(collection.count())
    except Exception:
        total = 0

    limit = min(max_scan, total) if total else max_scan
    try:
        data = collection.get(
            include=["documents", "metadatas"],
            limit=limit,
        )
    except TypeError:
        # Older chromadb versions may not accept `limit`.
        data = collection.get(include=["documents", "metadatas"])

    docs: list[str] = list(data.get("documents") or [])
    metas: list[dict] = list(data.get("metadatas") or [])
    if not docs:
        return []

    scored: list[tuple[int, int]] = []
    for i, text in enumerate(docs):
        tokens = _tokenize(text)
        score = len(tokens & q_tokens)
        if score > 0:
            scored.append((score, i))

    scored.sort(key=lambda x: x[0], reverse=True)
    top = scored[: max(1, k)]

    out: list[Document] = []
    for _, idx in top:
        meta = metas[idx] if idx < len(metas) and isinstance(metas[idx], dict) else {}
        out.append(Document(page_content=str(docs[idx] or ""), metadata=dict(meta)))
    return out


def ingest_paths(paths: list[str], chroma_dir: str, embeddings) -> int:
    """Ingest docs from provided file/folder paths into the Chroma vector store."""

    if not paths:
        return 0

    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
    docs = []

    attempted = 0
    failures: list[str] = []

    seen: set[str] = set()
    for p in paths:
        if not p:
            continue
        for file_path in _iter_ingest_files(p):
            if file_path in seen:
                continue
            seen.add(file_path)
            try:
                attempted += 1
                docs.extend(_load_documents(file_path))
            except Exception as e:  # noqa: BLE001
                # Best-effort ingestion: skip files we can't parse, but remember why.
                failures.append(f"{file_path}: {e}")
                continue

    if not docs:
        if attempted and failures:
            details = "\n".join([f"- {m}" for m in failures[:25]])
            raise RuntimeError(
                "No documents could be loaded from the provided path(s).\n"
                f"Failures (up to 25):\n{details}"
            )
        return 0

    chunks = splitter.split_documents(docs)
    vs = build_vectorstore(chroma_dir=chroma_dir, embeddings=embeddings)
    vs.add_documents(chunks)
    # `langchain_chroma` versions differ:
    # - Older versions exposed `persist()`.
    # - Newer versions persist automatically when `persist_directory` is set.
    if hasattr(vs, "persist"):
        vs.persist()  # type: ignore[attr-defined]
    return len(chunks)


def ingest_docs(docs_dir: str, chroma_dir: str, embeddings) -> int:
    """Back-compat wrapper: `docs_dir` may be a directory or a single file."""
    if not os.path.exists(docs_dir):
        return 0

    return ingest_paths(paths=[docs_dir], chroma_dir=chroma_dir, embeddings=embeddings)
