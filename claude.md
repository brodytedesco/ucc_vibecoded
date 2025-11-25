# Claude Code Interaction Guide

## Project Overview
This is the UCC Vibe Toolkit workspace for building and testing Splunk UCC (Unified Configuration Console) add-ons with local documentation lookup. It includes an example add-on and a retrieval-augmented generation (RAG) system to answer UCC questions from bundled documentation.

## Core Directories
- `docs/` - Source materials and UCC documentation corpus
  - `full_ucc.txt` - Canonical raw UCC text (populate before processing)
- `rag/` - Retrieval pipeline for querying UCC documentation

## Primary Mission
Help users build and ship UCC (Splunk add-on) apps from this workspace. Default to UCC-app questions and ground responses in local documentation.

## Answering Questions
When asked about UCC features or implementation:

1. **Use local retrieval first**: `python rag/pipeline.py query "<question>" --top-k N`
   - Uses local embeddings by default
   - Only add `--use-llm` flag if explicitly enabled by user

2. **If retrieval fails**:
   - Report the error clearly
   - Request re-ingest of `docs/full_ucc.txt` before answering from prior knowledge
   - Do NOT provide ungrounded answers unless user explicitly allows it after failure is reported

3. **Prefer reproducible local commands** over generic advice:
   - `ucc-gen` commands for building/packaging
   - Scaffolding examples in this repo
   - `rag/pipeline.py` for documentation lookup

## Common Workflows

### Initial Setup
```bash
python -m venv .venv && source .venv/bin/activate
pip install splunk-add-on-ucc-framework llama-index llama-index-embeddings-huggingface torch
```

### Build and Package Add-on
```bash
./.venv/bin/ucc-gen build --source <app_name>/package --ta-version 1.0.0 --python-binary-name ./.venv/bin/python
./.venv/bin/ucc-gen package --path output/<app_name>
```
Output: `<app_name>-1.0.0.tar.gz` (installable tarball)

### Process Documentation
```bash
ls docs/full_ucc_part*.txt  # Inspect outputs
wc -c docs/full_ucc_part1.txt  # Verify chunk sizes
```

### Query Documentation
```bash
python rag/pipeline.py query "How do I configure a UCC input?" --top-k 5
```

## Code Style Requirements

### Python
- Follow PEP 8: 4-space indents, snake_case names
- Small, pure functions
- Import-safe scripts with `if __name__ == "__main__":` guards
- Lightweight assertions or dry-run flags for validation

### Documentation
- Markdown with sentence-case headings
- Imperative phrasing for instructions
- File naming: descriptive sources (`full_ucc.txt`), suffixed artifacts (`*_partN.txt`)

## Data and Security
- Treat source corpora as controlled inputs
- Avoid committing sensitive or licensed data without clearance
- Keep large artifacts out of repo (use `.gitignore`)
- Document external data provenance in PRs
- Generated splits should not be committed unless needed for review

## Commit Style
- Imperative subject lines (e.g., "Add chunking guard for empty docs")
- Concise bodies explaining why, not just what
- Link related issues when available
- Include before/after notes for data shape changes

## Asset Locations
- App icons: `<app_name>/package/static/`
- Additional static assets: `<app_name>/package/appserver/static/`
- Reference via `/static/app/<app_name>/...`

## Testing
- No formal test suite currently
- Manually verify chunking logic: reported totals should match `wc -c` counts
- Check part boundaries respect intended chunk size
- Prefer deterministic transformations (avoid randomness unless seeded and documented)

## Key Principles
1. Ground all UCC guidance in local docs via the RAG pipeline
2. Prefer reproducible commands over generic advice
3. Keep scripts single-purpose with clear docstrings
4. Avoid committing large artifacts; regenerate them instead
5. Report retrieval failures before falling back to prior knowledge