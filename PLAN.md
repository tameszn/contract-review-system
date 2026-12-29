# PLAN.md — Implementation Status & Next Milestones
## Current tasks (one at a time)
## Current tasks (one at a time)
| ID | Task | Allowed files | Status |
|----|------|---------------|--------|
| T1 | Run existing tests and report results. Change no app code. | PLAN.md | done |
| T2 | Q&A backend: question -> retrieve chunks -> answer with quote and page | app/chat.py, tests/ | done |
| T3 | Chat box in the UI for the uploaded contract | streamlit_app.py | done |
| T4 | Document-review dashboard UI (Overview, Risks, Chat) | streamlit_app.py, app/theme.py, app/assessment/ui.py | done |
| T5 | Test chat and UI with a sample contract, list bugs | tests/, PLAN.md | skipped |

### Current UI & Chatbot Snapshot (T1–T4 Implemented)
- **Landing & flow (`streamlit_app.py`):** Hero + single PDF uploader only before upload; one primary `Analyze` button runs `Reading...` (extract, chunk, save, per-page metadata extraction) then `Assessing...` (LangGraph risk assessment). `Retry` reuses saved contract/extraction instead of reprocessing; contract/UI/chat state resets on new or removed upload.
- **Dashboard gating (`streamlit_app.py`, `app/assessment/ui.py`):** Dashboard renders only after risk assessment completes. Pill tabs: `1 Overview`, `2 Risks`, `3 Chat`.
- **Overview tab (`app/assessment/ui.py`):** Score stamp banner; 2×2 pastel KPI cards (`Risk Level` with `Partial` badge when an agent failed, `Total Findings`, `High + Critical`, `Low Confidence` `<0.7`); `Key Insights` executive summary; top 3 `Top Suggestions`; page selector + scrollable page preview highlighting active and other evidence quotes (escaped HTML, whitespace-tolerant match, `Not located` badge if unmatched); findings table with severity badges, category/page, confidence, and `View` button; selected-finding detail panel (evidence quote, rationale, recommendation, confidence, sources, optional financial impact/applicable requirement/review warning).
- **Risks tab (`app/assessment/ui.py`):** Category score cards, agent coverage, full priority list, review items, execution details expander.
- **Chatbot backend (`app/chat.py`):** `answer_question(contract_id, question)` retrieves up to 6 chunks at threshold `0.35`, asks Groq for structured `ClaimSet` claims (quote + page), filters claims against retrieved chunks, then verifies quotes against stored contract pages via `validate_analysis_evidence`; returns `ChatAnswer` with status `answered` / `not_found` / `unverified`. Prompt treats contract text as untrusted data and escapes closing `</contract_data` markers.
- **Chat UI (`streamlit_app.py`):** Rendered only inside the `3 Chat` tab after assessment; keeps session `chat_history`; user messages plus assistant claims with quote/page caption, plus `not_found` info, `unverified` warning, and `error` fallback states; history clears on new contract.
- **Theme (`app/theme.py`):** CSS-only polish (no JS): paper palette + grain, pill tab styling, fade/slide/stamp animations, pastel KPI cards and hover lift, severity badges, scrollable document preview with highlight classes, rounded primary/secondary buttons.
- **T5 status:** Skipped — manual sample-contract UI/chat validation and bug list were not performed.

### T4 Spec & Plan — Document-Review Dashboard UI

**Allowed files:** `streamlit_app.py`, `app/theme.py`, `app/assessment/ui.py` (no new dependencies, no backend changes, no edits to other files).

#### Spec Checklist
- **Flow**
  - Before upload: landing screen (hero + uploader) only; no dashboard placeholders.
  - One **"Analyze"** button runs processing, then risk assessment with states `"Reading..."` and `"Assessing..."`.
  - Render the dashboard only after assessment completes (so **Chat** is only clickable after assessment).
  - On failure, show the error and a **"Retry"** button without reprocessing the upload when the contract is already saved/extracted.
  - Keep results in `st.session_state`; clear them when a new contract is uploaded/processed.
- **Layout**
  - Pill-style tabs: `1 Overview`, `2 Risks`, `3 Chat`.
  - **Overview, left:** 2×2 pastel cards (`Risk Level`, `Total Findings`, `High + Critical`, `Low Confidence` `<0.7`), `Key Insights` (executive summary), `Top Suggestions` (top 3 priorities). No new LLM calls.
  - **Overview, right:** scrollable page text preview with evidence quotes highlighted.
  - **Overview, bottom:** findings table (severity badge, category, confidence, `"View"` button). `"View"` displays that finding's details and highlights its quote in the preview.
  - **Risks:** remaining report sections (category scores, coverage, full priorities, review items, execution details expander).
  - Severity badges: `Critical`, `High`, `Medium`, `Low`.
  - If any agent failed (`status == "failed"`), show a `"Partial"` warning next to `Risk Level`.
- **Safety & Limits**
  - Contract and LLM text is untrusted: `html.escape(..., quote=True)` **before** any `unsafe_allow_html`. Escape first, then insert trusted highlight `<mark>` tags.
  - Match quotes ignoring whitespace differences. If a quote cannot be located on the cited page, display `"Not located"` and never highlight a guess.
  - CSS only: fade-in/slide-up on load, hover lift on cards and rows. No JavaScript or scroll triggers.
  - Labels: 1–3 words. No new dependencies or backend changes.

#### File-by-File Plan

1. **`app/theme.py`**
   - Keep existing paper palette, fonts, grain overlay, and `render_hero()`.
   - Add CSS classes only (no JS, no scroll triggers):
     - Load animations (`@keyframes ciqFadeUp`, `.ciq-fade-in`) for dashboard sections and cards.
     - Hover lift transition on pastel metric cards (`.ciq-card:hover`) and finding rows (`.ciq-row:hover`).
     - 2×2 pastel card grid (`.ciq-kpi-grid`, `.ciq-card`) with subtle pastel backgrounds per card (`Risk Level`, `Total Findings`, `High + Critical`, `Low Confidence`) and `.ciq-partial-badge` for `"Partial"` warning.
     - Pill-style tab bar styling targeting Streamlit's `st.pills` / `st.segmented_control` wrapper (active pill, inactive hover state, compact 1–3 word labels).
     - Severity badge classes (`.ciq-badge-critical`, `.ciq-badge-high`, `.ciq-badge-medium`, `.ciq-badge-low`).
     - Scrollable document preview container (`.ciq-doc-preview`: fixed max-height, `overflow-y: auto`, subtle border, monospace/readable pre-wrap text) and highlight styles (`.ciq-hl` for other quotes, `.ciq-hl-active` for the selected finding's quote).
     - Compact findings table row styling (`.ciq-table-head`, `.ciq-row`).

2. **`app/assessment/ui.py`**
   - Add pure escaping/highlighting helpers (stdlib `html` and `re` only):
     - `escape_text(text: str) -> str`: wraps `html.escape(text, quote=True)`.
     - `highlight_page_html(page_text: str, active_quote: str | None = None, other_quotes: list[str] | None = None) -> tuple[str, bool]`:
       1. Escapes `page_text` and each candidate quote **first** with `html.escape(..., quote=True)`.
       2. Builds whitespace-insensitive regex from escaped tokens (`r"\s+".join(re.escape(tok) for tok in escaped_quote.split())`).
       3. Collects non-overlapping `(start, end, is_active)` spans (active quote takes priority over other quotes).
       4. Inserts `<mark class="ciq-hl-active">...</mark>` / `<mark class="ciq-hl">...</mark>` strictly around already-escaped slices.
       5. Returns `(safe_html, active_found)`; if `active_quote` is empty or unmatched, `active_found` is `False` and no guess is highlighted.
     - `severity_badge_html(level: str) -> str`: maps normalized `critical/high/medium/low` (escaped fallback) to `.ciq-badge-*` HTML span.
   - Add focused rendering helpers (all labels 1–3 words, zero new LLM calls, all untrusted text escaped before `unsafe_allow_html`):
     - `_render_overview_tab(assessment, pages, selected_finding_id)`:
       - Left column:
         - 2×2 pastel KPI cards: `Risk Level` (with `"Partial"` badge if any `coverage.status == "failed"`), `Total Findings`, `High + Critical`, `Low Confidence` (`confidence < 0.7`).
         - `Key Insights`: `assessment.summary.executive_summary` (via `st.write` or escaped HTML).
         - `Top Suggestions`: first 3 items of `assessment.summary.priorities` (empty fallback if none).
       - Right column:
         - Page selector defaulting to the selected finding's `page_number` (or page 1).
         - Calls `highlight_page_html(...)` on the selected page's text.
         - If a finding is selected on this page and `active_found` is `False`, shows a clear `"Not located"` warning badge; never highlights a guess.
         - Renders scrollable `.ciq-doc-preview` with escaped + highlighted HTML.
       - Bottom (full width):
         - Findings table (`Severity`, `Category`, `Confidence`, `Action`) with severity badge and per-row `"View"` button. Clicking `"View"` sets `st.session_state.selected_finding_id = finding.finding_id` and reruns/updates selection.
         - Detail panel for the currently selected finding showing finding statement, rationale, recommendation, verbatim quote (with `"Not located"` notice when unmatched on its cited page), page number, confidence, source agents, optional `financial_impact` / `applicable_requirement`, and `review_reason` if `requires_review`.
     - `_render_risks_tab(assessment, execution_metadata)`:
       - Remaining existing report: `Category Scores`, `Agent Coverage`, `All Priorities`, `Review Items`, and `Execution Details` expander.
   - Keep `render_assessment(assessment, execution_metadata=None, pages=None, chat_renderer=None)` clean as the dashboard entry point:
     - Renders pill-style tab selector (`1 Overview`, `2 Risks`, `3 Chat`) using `st.segmented_control` (or `st.pills`, `selection_mode="single"`, falling back to active tab if user clicks active pill to deselect).
     - Using single-view pill selection instead of `st.tabs` ensures only the active tab renders and `st.chat_input` only appears inside `3 Chat`.
     - Calls `_render_overview_tab(...)`, `_render_risks_tab(...)`, or `chat_renderer()`.

3. **`streamlit_app.py`**
   - **Session state:** Track `uploaded_file_key`, `contract_id`, `extracted_pages` (`pages` list for Overview preview), `extraction_result`, `processing_error`, `risk_assessment_result`, `risk_assessment_error`, `active_tab`, `selected_finding_id`, and `chat_history`.
   - **New-contract reset:** Helper `_reset_contract_state()` clears all contract/assessment/UI/chat state when `uploaded_file` changes (by `(name, size)`) or is removed, and before saving a new contract.
   - **Landing-only before upload:** Keep hero + file uploader only when `uploaded_file is None` (no dashboard, chat, or placeholder boxes).
   - **Single `"Analyze"` flow (before dashboard is complete):**
     - Show selected filename and one primary `"Analyze"` button.
     - On click:
       1. Status `"Reading..."`: save temp PDF, call `extract_pages`, `build_chunks`, `save_contract`, per-page `extract_contract_data`, `consolidate_extraction`, `save_analysis_result(..., "metadata_extraction")`. Save `contract_id`, `extracted_pages`, and `extraction_result` in `st.session_state` (and delete temp PDF in `finally`).
       2. Status `"Assessing..."`: call `run_graph_assessment(contract_id)` and save `risk_assessment_result` in `st.session_state`.
   - **Failure & `"Retry"` without reprocessing:**
     - If `processing_error` occurred before `contract_id` / extraction completed: show error message and `"Retry"` button.
     - If `risk_assessment_error` occurred after processing succeeded (`st.session_state.contract_id` and `st.session_state.extracted_pages` exist): show the error and a `"Retry"` button that calls **only** `run_graph_assessment(st.session_state.contract_id)` under `"Assessing..."` (no PDF extraction, chunking, `save_contract`, or metadata extraction).
   - **Dashboard gate:** Call `render_assessment(assessment, execution_metadata, pages=st.session_state.extracted_pages, chat_renderer=_render_chat_tab)` **only** when `st.session_state.risk_assessment_result` is set.
   - **Chat tab (`_render_chat_tab`):** Reuse existing `_render_chat_message` and `answer_question` logic inside the `3 Chat` tab so Chat is only rendered and clickable after assessment completes; clear `chat_history` on new contract.
   - Keep `st.session_state` and error displays clean with 1–3 word labels where applicable.

#### Verification Plan (after approval & implementation)
- `python -m py_compile streamlit_app.py app/theme.py app/assessment/ui.py`
- `python -m pytest tests` (confirm all existing tests still pass)
- Confirm with `git status --short` that only `streamlit_app.py`, `app/theme.py`, and `app/assessment/ui.py` were modified (plus `PLAN.md` from this step).
- Manual/visual checklist for user review: landing screen before upload, single Analyze states (`Reading...`, `Assessing...`), Retry skipping reprocessing on assessment failure, all 3 pill tabs, `"Partial"` badge on failed agent, quote highlighting + `"Not located"`, XSS escaping check on `<script>`-like contract text, hover lift & fade-in CSS, Chat hidden until assessment completes, reset on new upload.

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
