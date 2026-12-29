# CONTRACT.md — Current Backend ↔ Frontend JSON Contracts

This document describes the payloads currently exchanged between the LangChain/backend layers and the Streamlit UI, exactly as implemented in `streamlit_app.py`, `app/schemas.py`, `app/extraction.py`, `app/agents/`, `app/assessment/`, `app/validation/`, `app/repo.py`, and `app/retrieval.py`.

## Transport / Runtime Note

- The frontend (`streamlit_app.py`) calls backend Python functions in-process. There is **no HTTP/REST API implemented** (`fastapi`/`uvicorn` are in `requirements.txt` only).
- Values handed to UI rendering are Pydantic model instances (`RiskAssessment`, `ContractExtraction`), not JSON strings.
- JSON representations below are what Pydantic produces/accepts via `model_dump(mode="json")` / `model_validate`. This is the shape persisted to Supabase `analysis_results.result` and displayed where `st.json(...)` is used.
- Dates in `ContractMetadata` are Python `date` objects serialized as ISO `YYYY-MM-DD` strings.
- `null` means JSON `null`; optional fields with a default are omitted only if code explicitly excludes them (the repo uses `model_dump(mode="json")` without `exclude_none`, so nullable fields serialize as `null`).

---

## 1. PDF Extraction Payload (`app/pdf_extractor.py`)

### Input
`extract_pages(pdf_path: str)` — path to a local PDF file.

### Output: `list[dict]`

```json
[
  {
    "page": 1,
    "text": "string",
    "character_count": 1234,
    "is_scanned": false
  }
]
```

| Field | Type | Notes |
|---|---|---|
| `page` | integer | 1-based page number |
| `text` | string | Extracted text, stripped |
| `character_count` | integer | `len(text)` |
| `is_scanned` | boolean | `true` when extracted text length `< 20` |

Encrypted PDFs raise `ValueError("Encrypted PDFs are not supported.")`; invalid/corrupt PDFs raise `ValueError`.

---

## 2. Chunk Payload (`app/chunking.py`, `app/schemas.py`)

### Chunk JSON (Pydantic `Chunk`)

```json
{
  "chunk_id": 0,
  "page": 1,
  "text": "string",
  "section": "Preamble"
}
```

| Field | Type | Required / Default | Notes |
|---|---|---|---|
| `chunk_id` | integer | required | Re-indexed to `0..n-1` in `build_chunks` |
| `page` | integer | required | 1-based PDF page |
| `text` | string | required | Chunk text |
| `section` | string \| null | default `null` | Detected heading or carried-over heading; starts as `"Preamble"` |

Chunking constants: `CHUNK_SIZE = 900`, `CHUNK_OVERLAP = 150`, `MIN_CHUNK_CHARS = 40`.

### Upload Flow Inputs to Backend
- `save_contract(filename: str, pages: list[dict], chunks: list[Chunk]) -> str` returns `contract_id`.

Supabase writes performed by `save_contract`:
- `contracts`: `{ "filename": str, "file_type": "pdf", "page_count": int, "status": "processed" }`
- `contract_pages`: `[ { "contract_id": str, "page_number": int, "content": str, "is_scanned": bool } ]`
- `contract_chunks`: `[ { "contract_id": str, "page_number": int, "chunk_index": int, "content": str, "section": str|null, "embedding": number[384] } ]`

---

## 3. Contract Extraction Agent (`app/extraction.py`)

### Function Interface
- `extract_contract_data(text: str, page_number: int) -> ContractExtraction`
  - Prompt input: `PAGE NUMBER: {page_number}`, `CONTRACT TEXT: {text}`.
  - Uses `get_llm().with_structured_output(ContractExtraction)`.
- `consolidate_extraction(page_results: list[ContractExtraction]) -> ContractExtraction`

### JSON Output Schema: `ContractExtraction`

```json
{
  "metadata": {
    "title": "string or null",
    "contract_type": "string or null",
    "effective_date": "YYYY-MM-DD or null",
    "expiry_date": "YYYY-MM-DD or null",
    "jurisdiction": "string or null",
    "parties": [
      {
        "name": "string or null",
        "role": "string or null",
        "address": "string or null"
      }
    ],
    "contract_value": "string or null",
    "payment_terms": "string or null"
  },
  "clauses": [
    {
      "clause_type": "string or null",
      "clause_title": "string or null",
      "clause_text": "string",
      "page_number": 1,
      "section": "string or null"
    }
  ]
}
```

### Field Definitions

`ContractMetadata`

| Field | JSON Type | Required / Default | Constraints / Prompt Rules |
|---|---|---|---|
| `title` | string \| null | default `null` | |
| `contract_type` | string \| null | default `null` | |
| `effective_date` | string(date) \| null | default `null` | Prompt requires ISO 8601 `YYYY-MM-DD`; ambiguous dates return `null` |
| `expiry_date` | string(date) \| null | default `null` | Same as above |
| `jurisdiction` | string \| null | default `null` | |
| `parties` | `ContractParty[]` \| null | default `[]` | Type annotation is `Optional[list[ContractParty]]`; prompt mandates an array and `[]` when none, never `null` |
| `contract_value` | string \| null | default `null` | |
| `payment_terms` | string \| null | default `null` | |

`ContractParty`

| Field | JSON Type | Required / Default |
|---|---|---|
| `name` | string \| null | default `null` |
| `role` | string \| null | default `null` |
| `address` | string \| null | default `null` |

`ExtractedClause`

| Field | JSON Type | Required / Default |
|---|---|---|
| `clause_type` | string \| null | default `null` |
| `clause_title` | string \| null | default `null` |
| `clause_text` | string | required |
| `page_number` | integer | required (prompt: supplied page number is authoritative) |
| `section` | string \| null | default `null` |

`ContractExtraction`

| Field | JSON Type | Required / Default |
|---|---|---|
| `metadata` | `ContractMetadata` | required |
| `clauses` | `ExtractedClause[]` | default `[]` |

### Consolidation Rules (`consolidate_extraction`)
- Metadata fields `title`, `contract_type`, `effective_date`, `expiry_date`, `jurisdiction`, `contract_value`, `payment_terms`: retain first non-null value across pages.
- Parties merged by key `name.strip().lower()`; if name missing, key uses `"{role}:{address}".lower()`. Existing non-null fields are kept.
- Clauses deduplicated by tuple `(clause_type, clause_title, clause_text, page_number)`.

### Persistence / UI Consumption
- Persisted via `save_analysis_result(contract_id, analysis_type="metadata_extraction", result=final_result)` returning `analysis_id`; stored JSON under `analysis_results.result` is `final_result.model_dump(mode="json")`.
- UI displays `final_result.metadata.model_dump(mode="json")` with `st.json(...)`.
- UI reads clauses from the model: `clause.clause_title`, `clause.clause_type`, `clause.section`, `clause.clause_text`, `clause.page_number`.

---

## 4. Retrieval Boundary (`app/retrieval.py`)

### Embedding Contract (`app/embeddings.py`)
- Model: `BAAI/bge-small-en-v1.5`
- `EMBEDDING_DIMENSION = 384`
- Query embedding prefix: `"Represent this sentence for searching relevant passages: " + query`
- Embeddings are float arrays of length 384, normalized.

### Supabase RPC Request
`supabase.rpc("match_contract_chunks", {...})`:

```json
{
  "query_embedding": [0.0],
  "target_contract_id": "contract-uuid",
  "match_threshold": 0.35,
  "match_count": 10
}
```

`retrieve_relevant_chunks` signature defaults: `match_threshold=0.50`, `match_count=5`.
Specialist agents call it with `match_threshold=0.35` and:
- liability: `match_count=10`
- financial, termination_ip, compliance: `match_count=15`

### Retrieved Row Fields Used by Backend
The RPC response rows (`response.data: list[dict]`) are consumed with these keys:

```json
{
  "page_number": 1,
  "section": "string or null",
  "content": "string"
}
```

The agent context text is built as:
```text
PAGE: {chunk['page_number']}
SECTION: {chunk['section'] or 'Not specified'}
CONTENT:
{chunk['content']}
```
Empty retrieval raises `ValueError` in each agent.

---

## 5. Specialist Risk Agents (`app/agents/`)

### Inputs (Python signature, not JSON request body)

| Agent | Function | Default `query` | `match_count` |
|---|---|---|---|
| Liability | `analyze_liability(contract_id, query, match_count)` | `"Identify liability risks, indemnification obligations, limitations of liability, and exclusions of damages."` | 10 |
| Financial | `analyze_financial_terms(contract_id, query, match_count)` | `"Identify financial obligations, payment terms, late payment penalties, fees, deposits, refunds, tax responsibilities, price adjustments and other financial risks."` | 15 |
| Termination & IP | `analyze_termination_ip(contract_id, query, match_count)` | `"Identify termination rights, termination conditions, notice periods, automatic renewal, early termination penalties, intellectual property ownership, licensing, IP transfer restrictions, confidentiality obligations and obligations that survive termination."` | 15 |
| Compliance | `analyze_compliance(contract_id, query, match_count)` | `"Identify data protection, privacy, confidentiality, information security, regulatory compliance, statutory obligations, audit rights, anti-bribery, sanctions, licensing and industry-specific compliance provisions."` | 15 |

All return a Pydantic model via `llm.with_structured_output(...)`.

> Note: in specialist schemas `risk_level` is a plain `str`. The prompts restrict it to `low | medium | high | critical`. Normalization happens later in `consolidator.normalize_risk_level` (`moderate -> medium`, `extreme|severe -> critical`; anything else raises `ValueError`).

### `LiabilityAnalysis` JSON

```json
{
  "overall_assessment": "string",
  "findings": [
    {
      "clause_type": "string",
      "risk_level": "low | medium | high | critical",
      "finding": "string",
      "evidence_quote": "exact quote from contract",
      "page_number": 1,
      "rationale": "string",
      "recommendation": "string",
      "confidence": 0.85
    }
  ]
}
```

### `FinancialAnalysis` JSON

```json
{
  "overall_assessment": "string",
  "findings": [
    {
      "financial_category": "string",
      "risk_level": "low | medium | high | critical",
      "finding": "string",
      "evidence_quote": "exact quote from contract",
      "page_number": 1,
      "financial_impact": "string",
      "rationale": "string",
      "recommendation": "string",
      "confidence": 0.85
    }
  ]
}
```

### `TerminationIPAnalysis` JSON

```json
{
  "overall_assessment": "string",
  "findings": [
    {
      "issue_category": "string",
      "risk_level": "low | medium | high | critical",
      "finding": "string",
      "evidence_quote": "exact quote from contract",
      "page_number": 1,
      "rationale": "string",
      "recommendation": "string",
      "confidence": 0.85
    }
  ]
}
```

### `ComplianceAnalysis` JSON

```json
{
  "overall_assessment": "string",
  "findings": [
    {
      "compliance_category": "string",
      "risk_level": "low | medium | high | critical",
      "finding": "string",
      "evidence_quote": "exact quote from contract",
      "page_number": 1,
      "applicable_requirement": "string",
      "rationale": "string",
      "recommendation": "string",
      "confidence": 0.85
    }
  ]
}
```

### Shared Specialist Finding Field Rules

| Field | Type | Constraints |
|---|---|---|
| `risk_level` | string | Prompt-enforced: `low`, `medium`, `high`, `critical` |
| `evidence_quote` | string | Prompt: exact quote from supplied contract passages |
| `page_number` | integer | Page attached to the evidence passage |
| `confidence` | number | `0.0 <= confidence <= 1.0` (Pydantic enforced) |
| `overall_assessment` | string | required |
| `findings` | array | default `[]` |

### Failure Placeholder Analysis
When an agent fails after retries, the pipeline substitutes:
```json
{
  "overall_assessment": "Agent failed.",
  "findings": []
}
```
(same schema as that agent's analysis model).

---

## 6. Evidence Validation Contract (`app/validation/evidence_validator.py`)

`validate_analysis_evidence(contract_id: str, analysis: BaseModel) -> tuple[BaseModel, list[dict]]`

- Loads all `contract_pages` rows for `contract_id` (`page_number`, `content`).
- Normalizes whitespace (`re.sub(r"\s+", " ", text).strip()`) on page content and each `evidence_quote`.
- A finding is kept only if `quote` is non-empty and `quote in page_content` for its `page_number`.
- Rejected finding records returned in metadata:

```json
{
  "finding": "string",
  "evidence_quote": "string",
  "page_number": 1,
  "reason": "Referenced page does not exist. | Evidence quotation is empty. | Evidence quotation could not be verified."
}
```

- Validated analysis is the same model type with `findings` replaced by the accepted list (`model_copy`).

---

## 7. Agent Execution Result & Metadata (`app/assessment/pipeline.py`, `graph.py`)

`run_agent_with_validation(agent_name, contract_id, run_id=None, max_retries=2)` returns:

```json
{
  "analysis": "LiabilityAnalysis | FinancialAnalysis | TerminationIPAnalysis | ComplianceAnalysis model instance",
  "status": "completed | failed",
  "error": "string or null",
  "metadata": {
    "run_id": "uuid-string or null",
    "agent_name": "liability | financial | termination_ip | compliance",
    "attempts": 1,
    "max_attempts": 3,
    "original_count": 2,
    "validated_count": 1,
    "rejected_count": 1,
    "rejected_findings": [
      {
        "finding": "string",
        "evidence_quote": "string",
        "page_number": 1,
        "reason": "string"
      }
    ],
    "attempt_errors": [
      { "attempt": 1, "error": "string" }
    ]
  }
}
```

Constants: `MAX_AGENT_RETRIES = 2`, `RETRY_DELAY_SECONDS = 1`, `max_attempts = max_retries + 1`.
When `analysis` is serialized via `model_dump`, it matches the agent's analysis schema in section 5.

---

## 8. Consolidated Finding Schema (`app/schemas.py`)

`ConsolidatedFinding` JSON:

```json
{
  "finding_id": "uuid-string",
  "source_agents": ["liability"],
  "category": "string",
  "risk_level": "low | medium | high | critical",
  "finding": "string",
  "evidence_quote": "string",
  "page_number": 1,
  "rationale": "string",
  "recommendation": "string",
  "confidence": 0.85,
  "financial_impact": "string or null",
  "applicable_requirement": "string or null",
  "requires_review": false,
  "review_reason": "string or null"
}
```

| Field | Type | Required / Default | Source Mapping in `consolidate_findings` |
|---|---|---|---|
| `finding_id` | string (UUID4) | required | Generated per new consolidated finding |
| `source_agents` | string[] | required | Agent names that contributed; duplicates append additional agent name |
| `category` | string | required | liability: `clause_type`; financial: `financial_category`; termination_ip: `issue_category`; compliance: `compliance_category` |
| `risk_level` | enum `low \| medium \| high \| critical` | required | Normalized from agent `risk_level` |
| `finding` | string | required | copied |
| `evidence_quote` | string | required | copied |
| `page_number` | integer | required | copied |
| `rationale` | string | required | copied |
| `recommendation` | string | required | copied |
| `confidence` | number `0..1` | required | copied |
| `financial_impact` | string \| null | default `null` | filled only for financial findings |
| `applicable_requirement` | string \| null | default `null` | filled only for compliance findings |
| `requires_review` | boolean | default `false` | never set to `true` by current consolidator |
| `review_reason` | string \| null | default `null` | never set by current consolidator |

### Deduplication Rule (`are_duplicates`)
Two findings are duplicates when:
- same `page_number`, and
- Jaccard similarity of normalized `evidence_quote` token sets `>= 0.80`, and
- Jaccard similarity of normalized `finding` token sets `>= 0.65`.

When duplicate, only `source_agents` is extended; severity disagreement is intentionally not resolved.

---

## 9. Final `RiskAssessment` JSON (Returned to and Rendered by UI)

### `CategoryRiskScore`

```json
{
  "category": "string",
  "score": 7,
  "finding_count": 1,
  "risk_level": "low | medium | high"
}
```

- `score >= 0`, `finding_count >= 0`; `risk_level` is one of `low`, `medium`, `high`.
- Deterministic scoring: severity weights `low=1`, `medium=3`, `high=7`, `critical=10`; thresholds `score <= 5 -> low`, `<= 15 -> medium`, else `high`. Category scores sorted descending by `score`.

### `AgentCoverage`

```json
{
  "agent_name": "liability",
  "status": "completed | failed | skipped",
  "finding_count": 2,
  "error": "string or null"
}
```

- `finding_count` in final `RiskAssessment.coverage` is recalculated by `build_risk_assessment` as the number of final consolidated findings that list this agent in `source_agents` (each deduplicated finding counts once per contributing agent).

### `PriorityRecommendation`

```json
{
  "finding_id": "uuid-string",
  "priority_rank": 1,
  "recommendation": "string"
}
```

- `priority_rank >= 1`; ranks must be unique and sequential starting from 1 after summary validation.

### `AssessmentSummary`

```json
{
  "executive_summary": "string",
  "priorities": [
    {
      "finding_id": "uuid-string",
      "priority_rank": 1,
      "recommendation": "string"
    }
  ]
}
```

- When there are no consolidated findings, summary is returned deterministically as:
  ```json
  {
    "executive_summary": "No evidence-validated material risks were identified by the completed specialist analyses. This does not necessarily establish that the contract is risk-free.",
    "priorities": []
  }
  ```

### `RiskAssessment` (Top-Level UI Contract)

```json
{
  "overall_risk_level": "low | medium | high",
  "overall_score": 7,
  "category_scores": [
    {
      "category": "string",
      "score": 7,
      "finding_count": 1,
      "risk_level": "low | medium | high"
    }
  ],
  "ranked_findings": [
    {
      "finding_id": "uuid-string",
      "source_agents": ["liability"],
      "category": "string",
      "risk_level": "low | medium | high | critical",
      "finding": "string",
      "evidence_quote": "string",
      "page_number": 1,
      "rationale": "string",
      "recommendation": "string",
      "confidence": 0.85,
      "financial_impact": "string or null",
      "applicable_requirement": "string or null",
      "requires_review": false,
      "review_reason": "string or null"
    }
  ],
  "summary": {
    "executive_summary": "string",
    "priorities": [
      {
        "finding_id": "uuid-string",
        "priority_rank": 1,
        "recommendation": "string"
      }
    ]
  },
  "review_items": [
    "string"
  ],
  "coverage": [
    {
      "agent_name": "liability",
      "status": "completed | failed | skipped",
      "finding_count": 2,
      "error": "string or null"
    }
  ]
}
```

Field requirements:
- `overall_risk_level`: required enum `low | medium | high` (derived from `overall_score` with same thresholds `<=5`, `<=15`, `>15`).
- `overall_score`: integer `>= 0` (sum of severity weights for all ranked findings).
- `category_scores`: default `[]`.
- `ranked_findings`: default `[]`, sorted by severity weight descending then confidence descending.
- `summary`: required `AssessmentSummary`.
- `review_items`: default `[]`; built from findings with `requires_review == true` as `"{finding_id} — {finding}: {reason}"`; plus a partial-assessment warning appended by graph/pipeline when any agent failed:
  `"Partial assessment: failed agents after retry: <agents>. Review agent coverage before relying on this assessment."` (or `"Partial assessment: failed agents after retries: ..."` in sequential pipeline).
- `coverage`: default `[]`.

### Summary Chain LLM Input JSON (`app/assessment/summary_chain.py`)

`generate_assessment_summary(findings)` sends `json.dumps(payload, ensure_ascii=False, indent=2)` where each payload item is:

```json
{
  "finding_id": "uuid-string",
  "source_agents": ["liability"],
  "category": "string",
  "risk_level": "low | medium | high | critical",
  "finding": "string",
  "evidence_quote": "string",
  "page_number": 1,
  "rationale": "string",
  "recommendation": "string",
  "confidence": 0.85,
  "financial_impact": "string or null",
  "applicable_requirement": "string or null",
  "requires_review": false,
  "review_reason": "string or null"
}
```

The LLM output must validate as `AssessmentSummary` and pass `validate_summary_references`: every `finding_id` must exist in input, no duplicate finding IDs, no duplicate ranks, ranks must be exactly `1..N`. Raw contract text is never included.

---

## 10. Graph Call Result Passed to UI (`app/assessment/graph.py`)

`run_graph_assessment(contract_id: str)` returns a Python dict (not a model):

```json
{
  "assessment": "<RiskAssessment model instance>",
  "result_id": "analysis_results row id",
  "execution_metadata": {
    "run_id": "uuid-string",
    "gate_decision": "continue | retry | partial | null",
    "retry_round": 0,
    "agent_statuses": {
      "liability": "completed",
      "financial": "completed",
      "termination_ip": "completed",
      "compliance": "completed"
    },
    "completed_agents": ["liability", "financial", "termination_ip", "compliance"],
    "failed_agents": [],
    "agent_metadata": {
      "liability": {
        "run_id": "uuid-string",
        "agent_name": "liability",
        "attempts": 1,
        "max_attempts": 1,
        "original_count": 2,
        "validated_count": 1,
        "rejected_count": 1,
        "rejected_findings": [
          {
            "finding": "string",
            "evidence_quote": "string",
            "page_number": 1,
            "reason": "string"
          }
        ],
        "attempt_errors": [
          { "attempt": 1, "error": "string" }
        ]
      },
      "financial": {},
      "termination_ip": {},
      "compliance": {}
    },
    "total_attempts": 4
  }
}
```

Notes on `execution_metadata` produced by `finalize_assessment_node`:
- Top-level keys exactly: `run_id`, `gate_decision`, `retry_round`, `agent_statuses`, `completed_agents`, `failed_agents`, `agent_metadata`, `total_attempts`.
- `agent_metadata` maps `liability | financial | termination_ip | compliance` to the metadata dict described in section 7 (or `{}` if absent).
- First-pass agent nodes call `run_agent_with_validation(..., max_retries=0)`, so `max_attempts = 1` on the first attempt.
- `retry_failed_agents_node` runs only failed agents with `max_retries = MAX_AGENT_RETRIES - 1 = 1`, then sets `retry_metadata["attempts"] += previous_attempts`, `max_attempts = MAX_AGENT_RETRIES + 1 = 3`, and concatenates `attempt_errors`.
- `quality_gate_node` decisions: all statuses `completed` -> `"continue"`; otherwise if `retry_round < 1` -> `"retry"`; otherwise -> `"partial"`.
- If all agents fail, `finalize_assessment_node` raises `RuntimeError("Assessment aborted: all specialist agents failed.")`.
- On any exception, `run_graph_assessment` records a failed run log with `execution_metadata = { "run_id": "...", "failure": "string" }` and `error = str(exc)`, then re-raises.

### Sequential Variant (`app/assessment/pipeline.py`)
`run_unified_assessment(contract_id)` returns the same top-level `{assessment, result_id, execution_metadata}` shape, but its `execution_metadata` has a different key set:
- `run_id`
- `agent_statuses`
- `completed_agents`
- `failed_agents`
- `agent_metadata`
- `total_attempts`
- `total_original_findings`
- `total_validated_findings`
- `total_rejected_findings`
- `result_id`

It is not called by `streamlit_app.py` (the UI uses `run_graph_assessment`).

---

## 11. Persistence Record JSON (`app/repo.py`)

`save_analysis_result(contract_id, analysis_type, result, run_id=None) -> str` stores:

```json
{
  "contract_id": "contract-uuid",
  "analysis_type": "metadata_extraction | risk_assessment | liability_analysis | termination_ip_analysis | compliance_analysis",
  "result": { "...model_dump(mode='json') of the Pydantic model..." },
  "run_id": "uuid-string (only when supplied)"
}
```

- When `run_id` is supplied: upsert on conflict `"run_id,analysis_type"`.
- Without `run_id`: insert (backward-compatibility path used by metadata extraction and single-agent scripts).
- Returns `response.data[0]["id"]`.

`assessment_runs` lifecycle:
- `start_assessment_run(contract_id, run_id)` inserts:
  ```json
  {
    "run_id": "uuid-string",
    "contract_id": "contract-uuid",
    "status": "running"
  }
  ```
- `finish_assessment_run(run_id, status, execution_metadata, gate_decision=None, error=None)` updates:
  ```json
  {
    "status": "completed | partial | failed",
    "gate_decision": "string or null",
    "execution_metadata": { "...as above..." },
    "error": "string or null",
    "completed_at": "ISO-8601 UTC timestamp"
  }
  ```

---

## 12. Streamlit UI Consumption (`streamlit_app.py`, `app/assessment/ui.py`)

### Session State Keys
- `st.session_state.contract_id: str | None`
- `st.session_state.risk_assessment_result: dict | None` (the `run_graph_assessment` return dict)
- `st.session_state.risk_assessment_error: str | None`

### What the UI Reads From `assessment` (`RiskAssessment` model)
- `overall_risk_level`, `overall_score`, `len(ranked_findings)`
- `summary.executive_summary`, `summary.priorities[].priority_rank`, `.recommendation`
- `category_scores[].category`, `.score`, `.risk_level`, `.finding_count`
- `coverage[].agent_name`, `.status`, `.finding_count`, `.error`
- `ranked_findings[].risk_level`, `.category`, `.finding`, `.evidence_quote`, `.page_number`, `.rationale`, `.recommendation`, `.confidence`, `.source_agents`, `.financial_impact`, `.applicable_requirement`, `.requires_review`, `.review_reason`
- `review_items[]`

### What the UI Reads From `execution_metadata`
- `execution_metadata.get("run_id", "N/A")`
- `execution_metadata.get("gate_decision", "N/A")`
- `execution_metadata.get("total_attempts", "N/A")`
- `st.json(execution_metadata)` (full dict must remain JSON-serializable)

### UI Error Strings
- Processing failure: `"Processing failed: {e}"` plus `st.exception(e)`
- Risk assessment failure: `"Risk assessment failed: {risk_assessment_error}"`

### Extraction UI Payloads
- `st.json(final_result.metadata.model_dump(mode="json"))`
- Clause expander fields: `clause.clause_title or clause.clause_type`, `clause.page_number`, `clause.clause_type`, `clause.section`, `clause.clause_text`
- Page expanders from `extract_pages` dicts: `page["page"]`, `page["is_scanned"]`, `page["text"]`
