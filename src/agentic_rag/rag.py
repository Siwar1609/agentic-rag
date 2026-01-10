from __future__ import annotations

import os
from typing import Iterable

from langchain_community.document_loaders import TextLoader
from langchain_chroma import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter


def _iter_text_files(root_dir: str) -> Iterable[str]:
    for base, _, files in os.walk(root_dir):
        for name in files:
            low = name.lower()
            if low.endswith(".txt") or low.endswith(".md"):
                yield os.path.join(base, name)


def build_vectorstore(chroma_dir: str, embeddings) -> Chroma:
    return Chroma(
        collection_name="agenticrag",
        embedding_function=embeddings,
        persist_directory=chroma_dir,
    )


def ingest_docs(docs_dir: str, chroma_dir: str, embeddings) -> int:
    if not os.path.exists(docs_dir):
        return 0

    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
    docs = []
    for path in _iter_text_files(docs_dir):
        docs.extend(TextLoader(path, encoding="utf-8").load())

    if not docs:
        return 0

    chunks = splitter.split_documents(docs)
    vs = build_vectorstore(chroma_dir=chroma_dir, embeddings=embeddings)
    vs.add_documents(chunks)
    vs.persist()
    return len(chunks)
