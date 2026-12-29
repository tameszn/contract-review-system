# AGENTS.md — Contract iQ Working Agreement

This document reflects the repository as it currently exists. Read it before making changes.

## Strict Edit Rule (Mandatory)
### Per-task rules
- Your allowed files are the ones listed in your PLAN.md task.
- The tester may edit only tests/ and PLAN.md.
- Read only the CONTRACT.md sections your task needs.
- Tests must mock Groq and Supabase. Run `pytest tests`, not scripts/.
- Do not commit. The human commits.

**Every agent must only edit files inside the one folder it is assigned to for that task.**

- Assign an explicit folder before work starts (for example `app/agents/`, `app/assessment/`, `tests/`, etc.).
- An agent may read any file in the repository for context, but it may create, edit, rename, or delete files **only inside its assigned folder**.
- Editing a file outside the assigned folder is forbidden, including:
  - other agents' folders,
  - root files such as `streamlit_app.py`, `requirements.txt`, `README.md`, `AGENTS.md`, `CONTRACT.md`, `PLAN.md`,
  - shared configuration (`.streamlit/`, `.github/`),
  - generated directories (`venv/`, `__pycache__/`, `.pytest_cache/`).
- If a required change falls outside the assigned folder, do not make it. Report the needed change to the owner of that folder (or the human) instead.
- Do not modify another folder as a workaround. Cross-folder contract changes must be agreed and applied by that folder's owner.
- Never commit secrets (`.env`) or edit environment/credential files.

### Current Folder Ownership Map

Use this map when assigning folders. A folder owner is the only agent allowed to write inside it.

| Folder / File Scope | Contents |
|---|---|
| `app/agents/` | Specialist risk agents: `liability_agent.py`, `financial_agent.py`, `termination_ip_agent.py`, `compliance_agent.py` |
| `app/assessment/` | Orchestration and output assembly: `graph.py`, `graph_state.py`, `pipeline.py`, `consolidator.py`, `builder.py`, `scoring.py`, `summary_chain.py`, `ui.py` |
| `app/validation/` | Evidence validation: `evidence_validator.py` |
| `app/` (root modules only) | Shared backend modules: `schemas.py`, `llm.py`, `database.py`, `repo.py`, `pdf_extractor.py`, `chunking.py`, `embeddings.py`, `retrieval.py`, `vector_store.py`, `extraction.py`, `analysis_pipeline.py`, `theme.py` |
| `streamlit_app.py` (root file) | Streamlit entrypoint and UI flow |
| `tests/` | Pytest tests and `tests/samples/` fixtures |
| `scripts/` | Manual/live verification scripts (not imported by the app) |
| `assets/`, `.streamlit/`, `.github/` | Static assets, theme config, GitHub workflow |

`app/schemas.py` is the shared contract. Only its assigned owner may change it; downstream agents consume it read-only.

## Tech Stack (Actually Implemented)

| Layer | Technology | Evidence in Repo |
|---|---|---|
| Language | Python 3.12.6 (local `venv`) | `venv/pyvenv.cfg` |
| UI | Streamlit (`>=1.28.1`) | `streamlit_app.py`, `app/theme.py`, `app/assessment/ui.py` |
| PDF parsing | PyMuPDF (`pymupdf`) | `app/pdf_extractor.py` |
| Chunking | `langchain-text-splitters` (`RecursiveCharacterTextSplitter`) | `app/chunking.py` |
| Embeddings | `sentence-transformers`, model `BAAI/bge-small-en-v1.5`, 384 dimensions, normalized | `app/embeddings.py` |
| Retrieval | Supabase RPC `match_contract_chunks` (semantic vector search) | `app/retrieval.py`, `app/vector_store.py` |
| Persistence | Supabase (`supabase` Python client) tables: `contracts`, `contract_pages`, `contract_chunks`, `analysis_results`, `assessment_runs` | `app/database.py`, `app/repo.py` |
| LLM inference | Groq via `langchain-groq` `ChatGroq`, `temperature=0`, model from `GROQ_MODEL` (default `openai/gpt-oss-120b`) | `app/llm.py` |
| LLM app framework | `langchain` structured outputs (`with_structured_output`), `langchain-core` `ChatPromptTemplate` LCEL chain | `app/extraction.py`, `app/agents/*.py`, `app/assessment/summary_chain.py` |
| Workflow orchestration | `langgraph` `StateGraph` (`START`, `END`, conditional edges) | `app/assessment/graph.py` |
| Schemas / validation | Pydantic v2 (`BaseModel`, `model_dump(mode="json")`, `model_copy`, `model_validate`) | `app/schemas.py` |
| Env loading | `python-dotenv` | `app/llm.py`, `app/database.py` |
| Testing | `pytest` | `tests/` |
| CI / ops | GitHub Actions workflow to wake the deployed Streamlit app | `.github/workflows/keep-streamlit-awake.yml` |

### Environment Variables

| Variable | Used By | Notes |
|---|---|---|
| `GROQ_API_KEY` | `app/llm.py` | Required; raises `ValueError` if missing |
| `GROQ_MODEL` | `app/llm.py` | Optional; defaults to `openai/gpt-oss-120b` |
| `SUPABASE_URL` | `app/database.py` | Required; raises `ValueError` if missing |
| `SUPABASE_KEY` | `app/database.py` | Required; raises `ValueError` if missing |

Loaded from `.env` via `load_dotenv()`.

### Declared Dependencies vs. Actual Usage (`requirements.txt`)

Directly used by application code:
- `langgraph` (listed twice in `requirements.txt`)
- `langchain>=0.2.0` (with `langchain-core` / `langchain-text-splitters` transitive/direct)
- `langchain-text-splitters`
- `langchain-groq`
- `sentence-transformers`
- `PyMuPDF`
- `supabase`
- `streamlit>=1.28.1`
- `python-dotenv`
- `numpy` (via embedding array conversion; `convert_to_numpy=True`)

Present in `requirements.txt` / imports but **not used by the implemented app flow**:
- `fastapi`, `uvicorn[standard]` — no FastAPI app or HTTP server exists in the repo.
- `langchain-community` — not imported.
- `google-genai`, `langchain-google-genai` — `ChatGoogleGenerativeAI` is imported in `app/llm.py` but never instantiated; Groq is the only LLM path.
- `faiss-cpu`, `rank-bm25` — not imported anywhere in `app/`.
- `openpyxl` — no Excel/export code exists.
- `pandas` — not imported anywhere in `app/`.

Notes:
- `README.md` mentions ChromaDB, but the implemented vector store is Supabase (`contract_chunks.embedding` + `match_contract_chunks` RPC). There is no ChromaDB dependency or code.
- `hello.py` in the repo root is a scratch script (uses `langchain_openrouter` and `openai`, which are not in `requirements.txt`; listed in `.gitignore`). It is not part of the application.
- `venv/` contains the local virtual environment. Do not edit it.

## Folder Structure

```text
contractiq/
├── AGENTS.md                         # This document
├── CONTRACT.md                       # Current JSON contracts between backend and UI
├── PLAN.md                           # Completed work and next milestones
├── README.md
├── requirements.txt
├── streamlit_app.py                  # Streamlit entrypoint (upload -> extract -> assess -> render)
├── hello.py                          # Scratch file, ignored by git, not used by app
├── .env                              # Local secrets (not committed)
├── .gitignore
├── .streamlit/
│   └── config.toml                   # Streamlit light theme colors/font
├── .github/
│   └── workflows/
│       └── keep-streamlit-awake.yml  # Scheduled Playwright wake-up for deployed app
├── assets/
│   └── hero.png                      # Hero image embedded by app/theme.py
├── app/
│   ├── __init__.py
│   ├── schemas.py                    # All Pydantic schemas (shared contract)
│   ├── llm.py                        # get_llm() -> ChatGroq
│   ├── database.py                   # get_supabase_client()
│   ├── repo.py                       # save_contract, save_analysis_result, assessment run logs
│   ├── pdf_extractor.py              # extract_pages(pdf_path)
│   ├── chunking.py                   # clean_pages, split_pages, assign_sections, build_chunks
│   ├── embeddings.py                 # BAAI/bge-small-en-v1.5 embeddings
│   ├── retrieval.py                  # retrieve_relevant_chunks via RPC
│   ├── vector_store.py               # embed_contract_chunks helper
│   ├── extraction.py                 # extract_contract_data, consolidate_extraction
│   ├── analysis_pipeline.py          # Single-agent liability/IP/compliance runners
│   ├── theme.py                      # CSS + hero rendering
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── liability_agent.py        # analyze_liability
│   │   ├── financial_agent.py        # analyze_financial_terms
│   │   ├── termination_ip_agent.py   # analyze_termination_ip
│   │   └── compliance_agent.py       # analyze_compliance
│   ├── assessment/
│   │   ├── __init__.py
│   │   ├── graph_state.py            # AssessmentGraphState TypedDict
│   │   ├── graph.py                  # LangGraph workflow + run_graph_assessment
│   │   ├── pipeline.py               # run_agent_with_validation, run_unified_assessment
│   │   ├── consolidator.py           # consolidate_findings, dedupe, risk normalization
│   │   ├── builder.py                # build_risk_assessment
│   │   ├── scoring.py                # deterministic scores and ranking
│   │   ├── summary_chain.py          # LCEL prompt | structured LLM summary
│   │   └── ui.py                     # Streamlit renderer for RiskAssessment
│   └── validation/
│       └── evidence_validator.py     # validate_analysis_evidence
├── scripts/                          # Manual/live test scripts (require .env + Supabase/Groq)
│   ├── __init__.py
│   ├── use.py
│   └── test_*.py                     # extraction, agents, retrieval, scoring, graph, etc.
└── tests/
    ├── test_chunking.py
    ├── test_reliability.py
    ├── test_reliability_integration.py
    └── samples/
        ├── sample.pdf
        ├── sample_2.pdf
        └── non-pdf.docx
```

## Current Application Flow

1. `streamlit_app.py` accepts one PDF upload.
2. `app.pdf_extractor.extract_pages` extracts per-page text and flags low-text pages as scanned.
3. `app.chunking.build_chunks` cleans repeated headers/footers, splits into 900-char chunks (150 overlap), assigns section headings, drops chunks under 40 chars.
4. `app.repo.save_contract` stores contract, pages, chunks, and BGE embeddings in Supabase.
5. Per page, `app.extraction.extract_contract_data` runs Groq structured output into `ContractExtraction`; `consolidate_extraction` merges page results; result is saved as `analysis_type="metadata_extraction"`.
6. "Run Risk Assessment" calls `app.assessment.graph.run_graph_assessment(contract_id)`:
   - LangGraph fans out to 4 specialist agents (liability, financial, termination_ip, compliance), each retrieving top chunks from Supabase via `match_contract_chunks`.
   - Each analysis passes `validate_analysis_evidence` (quote must appear verbatim on the stated page after whitespace normalization) and retries up to 2 times.
   - A quality gate retries failed agents once; otherwise finalizes (possibly partial if only some agents failed).
   - `consolidate_findings` merges duplicates and normalizes severity; `build_risk_assessment` computes deterministic scores/ranking and generates an `AssessmentSummary` via LCEL summary chain.
   - Result is saved to `analysis_results` (`analysis_type="risk_assessment"`) and run status/metadata to `assessment_runs`.
7. `app.assessment.ui.render_assessment` renders overall risk, category scores, coverage, execution metadata, ranked findings, priorities, and review items.

## Common Commands

```bash
# Install dependencies (use the project venv)
pip install -r requirements.txt

# Run the Streamlit app
streamlit run streamlit_app.py

# Run automated pytest tests
pytest tests

# Run manual/live scripts (need .env with Supabase + Groq credentials)
python -m scripts.test_live_assessment
python -m scripts.test_unified_assessment <contract_uuid>
```

No linter/formatter configuration is present in the repository.
