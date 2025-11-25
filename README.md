# UCC Vibe Toolkit

A small workspace for building and testing Splunk UCC (Unified Configuration Console) add-ons with local documentation lookup. It ships with an example add-on for reference plus a retrieval helper to answer UCC questions from the bundled docs.

## Quick start
- Create a venv: `python -m venv .venv && source .venv/bin/activate`
- Install core tools: `pip install splunk-add-on-ucc-framework llama-index llama-index-embeddings-huggingface torch`
- Ask the docs: `python rag/pipeline.py query "How do I configure a UCC input?" --top-k 5`
- Or start your favourite CLI LLM and get them to do this for you ;)

## How the docs helper works
- The raw UCC corpus lives in `docs/full_ucc.txt`.
- Use `rag/pipeline.py query "<question>" --top-k N` to retrieve grounded answers from that file.
- If retrieval fails, re-ingest by ensuring `docs/full_ucc.txt` is present and rerun queries.

## Using this with your favourite CLI LLM
- This is setup for claude code/codex
- The AGENTS.md/claude.md will inform your CLI LLM how to interact with the RAG wrapper (pipeline.py) in order to be able to peform retrieval
- This retrieval is done locally, and will attempt to pass relevant parts of the UCC docs to your CLI LLM when its needed, which it can then use to inform you how to use UCC (Or it will use it itself :) )

## Contribiting
- Play around with claude.md/AGENTS.md, if you can get the system prompts in a better shape feel free to share it!
- additions for other CLI LLM system prompt files are welcome
- All other contributions are welcome
