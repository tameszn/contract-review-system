# PLAN.md — Implementation Status & Next Milestones
## Current tasks (one at a time)
## Current tasks (one at a time)
| ID | Task | Allowed files | Status |
|----|------|---------------|--------|
| T1 | Run existing tests and report results. Change no app code. | PLAN.md | todo |
| T2 | Q&A backend: question -> retrieve chunks -> answer with quote and page | app/chat.py, tests/ | todo |
| T3 | Chat box in the UI for the uploaded contract | streamlit_app.py | todo |
| T4 | UI polish: tabs for Overview, Risks, Chat | streamlit_app.py, app/theme.py, app/assessment/ui.py | todo |
| T5 | Test chat and UI with a sample contract, list bugs | tests/, PLAN.md | todo |

## Completed

### PDF ingestion & preprocessing
- [x] Streamlit PDF uploader accepting a single `.pdf` file (`streamlit_app.py`).
- [x] Page-by-page text extraction with PyMuPDF (`app/pdf_extractor.py`):
  - rejects encrypted PDFs,
  - rejects non-PDF/invalid/corrupt files,
  - returns 1-based `page`, `text`, `character_count`, `is_scanned` (`len(text) < 20`).
- [x] Page cleaning (`app/chunking.py`):
  - removes repeated headers/footers appearing on more than half the pages,
  - removes page-number-only lines,
  - rejoins hyphenated line breaks, collapses extra spaces, keeps paragraph breaks.
- [x] Chunking with `RecursiveCharacterTextSplitter` (900 chars, 150 overlap, separators `["\n\n", "\n", ". ", " ", ""]`), chunks under 40 chars filtered.
- [x] Section heading detection for numbered headings and `ARTICLE`/`SECTION` headings; section labels carried across chunks starting from `"Preamble"`.

### Embeddings, storage & retrieval
- [x] Local embeddings via `sentence-transformers` model `BAAI/bge-small-en-v1.5` (384-dim, normalized, batch size 32, cached model) (`app/embeddings.py`).
- [x] Query embedding with BGE retrieval instruction prefix.
- [x] Supabase persistence (`app/repo.py`):
  - `contracts`, `contract_pages`, `contract_chunks` insert flow in `save_contract`,
  - embeddings generated and stored per chunk,
  - rollback deletes partially saved contract row on failure,
  - `save_analysis_result` persists `model_dump(mode="json")` results; idempotent upsert on `(run_id, analysis_type)` when `run_id` is supplied,
  - `start_assessment_run` / `finish_assessment_run` log run lifecycle (`running` -> `completed | partial | failed`, `gate_decision`, `execution_metadata`, `error`, `completed_at`).
- [x] Semantic retrieval via Supabase RPC `match_contract_chunks` with threshold and match count (`app/retrieval.py`).
- [x] Helper `embed_contract_chunks(contract_id)` to backfill embeddings for existing chunks (`app/vector_store.py`).

### Contract metadata & clause extraction
- [x] Per-page structured extraction with Groq + LangChain `with_structured_output(ContractExtraction)` (`app/extraction.py`).
- [x] Extraction schemas for metadata, parties, dates (ISO `YYYY-MM-DD`), and clauses (`app/schemas.py`).
- [x] Consolidation across pages (`consolidate_extraction`): first non-null metadata wins, parties merged by name/role+address, clauses deduplicated by tuple.
- [x] Extraction result saved to `analysis_results` with `analysis_type="metadata_extraction"`.
- [x] UI shows processing metrics, extracted metadata JSON, clause expanders, and extracted page text (with scanned-page warning).

### Specialist risk agents
- [x] Four specialist agents retrieve contract passages and return Pydantic structured output:
  - liability (`analyze_liability`, `match_count=10`),
  - financial (`analyze_financial_terms`, `match_count=15`),
  - termination & IP (`analyze_termination_ip`, `match_count=15`),
  - compliance (`analyze_compliance`, `match_count=15`).
- [x] Retrieval threshold `0.35` for all agents; clear `ValueError` when no passages or empty contract ID.
- [x] Prompts enforce exact evidence quotes, page attribution, allowed risk labels (`low/medium/high/critical`), confidence range, empty findings when no risk found, and practical non-legal-advice recommendations.

### Evidence validation & reliability controls
- [x] Evidence validator checks each finding's `evidence_quote` (whitespace-normalized substring) against the stored page content for the cited `page_number` (`app/validation/evidence_validator.py`).
- [x] Rejected findings recorded with reason: page missing, empty quote, or quote not verified.
- [x] Per-agent retry logic: `MAX_AGENT_RETRIES = 2` (up to 3 attempts), 1-second delay between retries (`app/assessment/pipeline.py`).
- [x] Failure isolation: failed agents produce placeholder analysis (`overall_assessment="Agent failed."`, `findings=[]`), pipeline continues if at least one agent completed, and partial assessments add a warning to `review_items`.
- [x] Recorded attempt errors, original/validated/rejected counts per agent.

### LangGraph risk assessment workflow
- [x] `StateGraph` workflow (`app/assessment/graph.py`) with:
  - parallel fan-out from `START` to `liability`, `financial`, `termination_ip`, `compliance`,
  - `quality_gate` node (all completed -> continue; else retry once; after one retry round -> partial),
  - `retry_failed_agents` node that retries only failed agents,
  - `finalize` node that consolidates, scores, builds assessment, saves result, and logs run.
- [x] Assessment runs logged with UUID `run_id`, status `completed | partial | failed`, gate decision, retry round, per-agent statuses/metadata, total attempts.
- [x] Sequential pipeline alternative exists (`run_unified_assessment` in `app/assessment/pipeline.py`) with the same result shape; UI uses the LangGraph path.
- [x] Single-agent pipeline helpers exist (`app/analysis_pipeline.py`) for liability, termination/IP, and compliance.

### Consolidation, scoring & summary
- [x] `consolidate_findings` maps specialist fields into unified `ConsolidatedFinding` (category, optional `financial_impact`, optional `applicable_requirement`, source agent list).
- [x] Severity normalization (`moderate -> medium`, `extreme/severe -> critical`; unsupported labels raise).
- [x] Duplicate detection by same page + quote Jaccard `>= 0.80` + finding Jaccard `>= 0.65`; duplicates merged by appending source agents.
- [x] Deterministic risk scoring (`app/assessment/scoring.py`): weights low=1, medium=3, high=7, critical=10; thresholds low `<=5`, medium `<=15`, high `>15`; category scores sorted descending; findings ranked by severity then confidence.
- [x] `build_risk_assessment` validates unique coverage agents and valid source agents, recomputes agent contribution counts, builds review items, and assembles `RiskAssessment`.
- [x] Executive summary chain (`app/assessment/summary_chain.py`): LangChain `ChatPromptTemplate | structured_llm` producing `AssessmentSummary`, restricted payload (no raw contract text), and validation that priorities reference real unique finding IDs with unique sequential ranks `1..N`.
- [x] Deterministic empty-findings summary fallback.

### Frontend / UI
- [x] Custom Streamlit theme (`app/theme.py`, `.streamlit/config.toml`): light paper palette, JetBrains Mono headings, grain overlay, hero section with embedded `assets/hero.png`.
- [x] Session state for `contract_id`, `risk_assessment_result`, `risk_assessment_error`.
- [x] "Run Risk Assessment" button invokes `run_graph_assessment` and renders results via `app/assessment/ui.py`:
  - overall risk level, risk score, total findings,
  - executive summary,
  - category risk score cards,
  - agent coverage cards with status/finding count/error,
  - execution details expander (`run_id`, `gate_decision`, `total_attempts`, full JSON),
  - ranked findings expanders with evidence quote, page, rationale, recommendation, confidence, source agents, optional financial impact / applicable requirement, review warning,
  - priority recommendations,
  - review items.
- [x] Error display for processing and assessment failures.

### Tests & repo operations
- [x] Pytest suite under `tests/`:
  - `test_chunking.py`: heading detection, repeated footer removal, page/section preservation, chunk ID re-indexing.
  - `test_reliability.py`: agent success, retry after failure, failure after retry limit, unknown agent/negative retry rejection, quality-gate routing for continue/retry/partial.
  - `test_reliability_integration.py`: sequential pipeline completed/partial/total-failure run logging, graph retry of only failed agents, graph run logging for completed/partial/failed executions.
- [x] Extensive manual/live scripts in `scripts/` covering PDF extraction, chunking, embeddings, vector store, retrieval, extraction, each agent, evidence validation, consolidator, scoring, builder, summary chain, unified assessment, graph, run persistence, save extraction.
- [x] GitHub Actions workflow `.github/workflows/keep-streamlit-awake.yml` wakes the deployed Streamlit app every 8 hours using Playwright.

---

## Next Milestones

### 1. Smarter contract context & retrieval
- [ ] Replace fixed top-k retrieval per reviewer with clause-aware retrieval tuned to each risk category (README Future Scope: "Retrieve only relevant clauses for each reviewer").
- [ ] Include related/cross-referenced clauses and definitions when a finding depends on multiple sections.
- [ ] Improve handling of cross-references, defined terms, and clauses whose meaning depends on surrounding context.
- [ ] Evaluate and wire currently unused retrieval dependencies (`faiss-cpu`, `rank-bm25`) or remove them if Supabase RPC remains the sole retriever.

### 2. Better risk prioritization & cross-agent reasoning
- [ ] Improve risk ranking using impact, likelihood, and contractual exposure rather than only fixed severity weights.
- [ ] Distinguish critical risks from routine observations in scoring/UI.
- [ ] Resolve or surface severity disagreements when duplicate findings are merged (currently `consolidator` deliberately does not resolve them).
- [ ] Detect overlapping findings across reviewers beyond the current exact page+quote similarity heuristic.
- [ ] Detect conflicts/inconsistencies between clauses instead of assessing clauses in isolation.

### 3. Review transparency & human-review workflow
- [ ] Make `requires_review` / `review_reason` actually get populated (currently always `False`/`None` from the consolidator, so `review_items` only contains partial-assessment warnings).
- [ ] Mark low-confidence, ambiguous, or disputed findings for human review.
- [ ] Trace every finding to its exact source clause/page with clearer explanations.
- [ ] Clearly separate direct contractual evidence from model interpretation and suggested actions in the UI.
- [ ] Show clause/section metadata and highlighted source text for each finding.

### 4. Reliability, failure handling & performance
- [ ] Add rate-limit-aware retry/backoff and model fallback handling (README: "Improve handling of rate limits and model failures").
- [ ] Reduce repeated model calls and unnecessary context sent to agents and the summary chain.
- [ ] Add retry/validation handling for per-page extraction failures (currently extraction is a single sequential pass per page with no retry loop).
- [ ] Support OCR or alternate handling for scanned pages (currently only flagged with `is_scanned` / warning; no OCR implemented).
- [ ] Expand automated test coverage beyond the current 3 test modules (mocking Supabase/LLM layers for retrieval, extraction, consolidator, scoring, builder, summary chain, UI rendering).

### 5. UI & product capabilities
- [ ] Persist/load past assessments by contract ID in the UI (currently results live only in Streamlit session state; DB storage exists).
- [ ] Display `analysis_pipeline` single-agent results and historical `assessment_runs` in the UI if needed.
- [ ] Add export/report generation (e.g., Excel via `openpyxl`, which is installed in `requirements.txt` but not implemented).
- [ ] Add an HTTP API layer if remote frontend/integrations are needed (`fastapi`/`uvicorn` are declared but no API endpoints exist).
- [ ] Clean up unused/duplicate dependencies and correct README tech-stack drift (README lists ChromaDB; implementation uses Supabase vector RPC).

### 6. Codebase hygiene
- [ ] Add missing `app/validation/__init__.py` for package consistency (works now via namespace packages).
- [ ] Remove or relocate scratch `hello.py` from the working tree (git-ignored, not part of app).
- [ ] Update `README.md` Future Scope/Tech Stack to match implemented behavior.
- [ ] Deduplicate `langgraph` entry in `requirements.txt` and decide fate of unused dependencies.
