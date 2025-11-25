#!/usr/bin/env python3
"""Ingest UCC corpus into a LlamaIndex vector store and run ad-hoc queries."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any, Dict, List, Optional

from llama_index.core import (
    Settings,
    SimpleDirectoryReader,
    StorageContext,
    VectorStoreIndex,
    load_index_from_storage,
)
from llama_index.core.node_parser import SentenceSplitter


DEFAULT_SOURCE = Path("docs/full_ucc.txt")
DEFAULT_PERSIST_DIR = Path("rag/storage")
DEFAULT_EMBED_BACKEND = "local"  # only local HF embeddings are supported


def ensure_source(path: Path) -> None:
    if not path.exists():
        raise FileNotFoundError(f"Source file not found: {path}")
    if path.stat().st_size == 0:
        raise ValueError(f"Source file is empty: {path}")


def configure_embedding(backend: str) -> None:
    backend = backend.lower()
    if backend == "local":
        try:
            from llama_index.embeddings.huggingface import HuggingFaceEmbedding
        except ImportError as exc:
            raise SystemExit(
                "Install local embedding support: pip install llama-index-embeddings-huggingface torch"
            ) from exc

        Settings.embed_model = HuggingFaceEmbedding(model_name="BAAI/bge-small-en")
        return
    raise ValueError(f"Unsupported embedding backend: {backend}")


def ingest(source_file: Path, persist_dir: Path, embed_backend: str) -> None:
    ensure_source(source_file)
    persist_dir.mkdir(parents=True, exist_ok=True)

    configure_embedding(embed_backend)

    # Stable chunking for reproducible splits.
    Settings.node_parser = SentenceSplitter(chunk_size=1024, chunk_overlap=100)

    documents = SimpleDirectoryReader(input_files=[str(source_file)]).load_data()
    index = VectorStoreIndex.from_documents(documents)
    index.storage_context.persist(persist_dir=str(persist_dir))
    print(f"Ingested {len(documents)} document(s) from {source_file} into {persist_dir}")


def run_query(
    persist_dir: Path,
    question: str,
    top_k: int,
    embed_backend: str,
    use_llm: bool,
) -> Dict[str, Any]:
    """Run a retrieval (and optional LLM) query and return structured results."""
    if not persist_dir.exists():
        raise FileNotFoundError(f"Persisted index not found at {persist_dir}; run ingest first.")

    configure_embedding(embed_backend)

    if use_llm:
        prev_llm: Optional[Any] = Settings.llm
    else:
        prev_llm = getattr(Settings, "_llm", None)
        Settings.llm = None

    storage_context = StorageContext.from_defaults(persist_dir=str(persist_dir))
    index = load_index_from_storage(storage_context)

    try:
        if Settings.llm is None:
            retriever = index.as_retriever(similarity_top_k=top_k)
            nodes = retriever.retrieve(question)
            snippets: List[Dict[str, Any]] = []
            for node in nodes:
                snippets.append(
                    {
                        "score": float(node.score or 0.0),
                        "node_id": node.node_id,
                        "text": node.get_content(),
                    }
                )
            return {"answer": None, "snippets": snippets}

        query_engine = index.as_query_engine(similarity_top_k=top_k)
        response = query_engine.query(question)
        snippets: List[Dict[str, Any]] = []
        if hasattr(response, "source_nodes"):
            for node in response.source_nodes[:top_k]:
                snippets.append(
                    {
                        "score": float(node.score or 0.0),
                        "node_id": node.node_id,
                        "text": node.node.get_content() if hasattr(node, "node") else node.get_content(),
                    }
                )
        return {"answer": str(response), "snippets": snippets}
    finally:
        Settings.llm = prev_llm


def query(persist_dir: Path, question: str, top_k: int, embed_backend: str, use_llm: bool) -> None:
    result = run_query(persist_dir, question, top_k, embed_backend, use_llm)

    if result["answer"] is not None:
        print("\nResponse:\n")
        print(result["answer"])

    if result["snippets"]:
        print("\nTop source snippets:")
        for i, node in enumerate(result["snippets"], start=1):
            print(f"{i}. score={node['score']:.4f}\n{node['text']}\n")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="LlamaIndex ingest and query for UCC RAG.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    ingest_parser = subparsers.add_parser("ingest", help="Build and persist the index from source text.")
    ingest_parser.add_argument(
        "--source-file",
        type=Path,
        default=DEFAULT_SOURCE,
        help=f"Path to raw corpus (default: {DEFAULT_SOURCE})",
    )
    ingest_parser.add_argument(
        "--persist-dir",
        type=Path,
        default=DEFAULT_PERSIST_DIR,
        help=f"Directory to persist index artifacts (default: {DEFAULT_PERSIST_DIR})",
    )
    ingest_parser.add_argument(
        "--embed-backend",
        choices=["local"],
        default=DEFAULT_EMBED_BACKEND,
        help="Embedding backend to use (default: local HF BGE-small).",
    )

    query_parser = subparsers.add_parser("query", help="Query an existing persisted index.")
    query_parser.add_argument("question", help="Natural-language question to ask the index.")
    query_parser.add_argument(
        "--persist-dir",
        type=Path,
        default=DEFAULT_PERSIST_DIR,
        help=f"Directory where index artifacts are stored (default: {DEFAULT_PERSIST_DIR})",
    )
    query_parser.add_argument(
        "--top-k",
        type=int,
        default=5,
        help="Number of similar chunks to retrieve per query.",
    )
    query_parser.add_argument(
        "--embed-backend",
        choices=["local"],
        default=DEFAULT_EMBED_BACKEND,
        help="Embedding backend to use (must match ingest).",
    )
    query_parser.add_argument(
        "--use-llm",
        action="store_true",
        help="Enable LLM answering (off by default; retrieval-only otherwise).",
    )

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "ingest":
        ingest(args.source_file, args.persist_dir, args.embed_backend)
    elif args.command == "query":
        query(args.persist_dir, args.question, args.top_k, args.embed_backend, args.use_llm)


if __name__ == "__main__":
    main()
