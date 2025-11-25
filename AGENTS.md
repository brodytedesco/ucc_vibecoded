# Repository Guidelines

## Project Structure & Module Organization
- Source materials live in `docs/`; `full_ucc.txt` is the canonical raw UCC text (populate before processing).
- Add any new preprocessing utilities to `docs/` and keep helper scripts single-purpose with clear docstrings.

## Build, Test, and Development Commands
- Create an isolated environment before running utilities: `python -m venv .venv && source .venv/bin/activate`.
- Run the splitter: `python docs/split_doc.py` (defaults to `doc.md`; pass a path or update the script to point at `full_ucc.txt` when ready).
- Inspect outputs quickly with `ls docs/full_ucc_part*.txt` and `wc -c docs/full_ucc_part1.txt` to verify chunk sizes.

## Coding Style & Naming Conventions
- Python: follow PEP 8 with 4-space indents, snake_case names, and small, pure functions. Keep scripts import-safe with `if __name__ == "__main__":` guards.
- Documentation: use Markdown with sentence-case headings; prefer imperative phrasing for instructions.
- File naming: keep input sources descriptive (`full_ucc.txt`), and name derived artifacts with suffixes (`*_partN.txt`) to signal ordering.

## Testing Guidelines
- No formal test suite yet; for scripts, add lightweight assertions or dry-run flags when extending functionality.
- When modifying chunking logic, manually verify the reported totals match `wc -c` counts and that part boundaries respect the intended chunk size.
- Prefer deterministic transformations; avoid randomness unless seeded and documented.

## Commit & Pull Request Guidelines
- Commits: write imperative subject lines (e.g., `Add chunking guard for empty docs`) with concise bodies explaining why, not just what.
- Pull requests should state the goal (e.g., “prepare UCC corpus for RAG ingestion”), list manual checks performed, and note any large files or data sources touched.
- Link related issues or tickets when available, and include before/after notes for data shape changes or directory layout updates.

## Security & Data Handling
- Treat source corpora as controlled inputs; avoid committing sensitive or licensed data without clearance.
- Keep large artifacts out of the repo; prefer `.gitignore` entries and reproducible commands to regenerate them.
- Document any external data provenance in PRs so downstream consumers can validate the pipeline.

## Agent Interaction Policy
- Primary mission: help users build and ship UCC (Splunk add-on) apps from this workspace.
- Default to UCC-app questions and ground responses in local docs via `python rag/pipeline.py query "<question>" --top-k N` (use local embeddings; only add `--use-llm` if explicitly enabled).
- If retrieval fails, report the error and request re-ingest of `docs/full_ucc.txt` before answering from prior knowledge; do not provide ungrounded answers unless the user explicitly allows it after the failure is reported.
- When giving how-to steps, prefer reproducible local commands (e.g., `ucc-gen`, scaffolding in this repo, `rag/pipeline.py`) over generic advice.
