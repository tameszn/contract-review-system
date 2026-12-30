
import inspect
import tempfile
from pathlib import Path

import streamlit as st

from app.theme import (
    inject_theme,
    render_hero,
    render_landing_features,
    render_upload_section_intro,
    render_bottom_cta,
    render_workspace_header,
)
from app.pdf_extractor import extract_pages
from app.chunking import build_chunks
from app.repo import save_contract, save_analysis_result
from app.extraction import (
    extract_contract_data,
    consolidate_extraction,
)
from app.assessment.graph import run_graph_assessment
from app.assessment.ui import render_assessment
from app.chat import answer_question


# --------------------------------------
# Page configuration
# --------------------------------------

st.set_page_config(
    page_title="Contract iQ",
    page_icon="📄",
    layout="wide",
)

is_workspace = st.session_state.get("contract_pdf") is not None
inject_theme(workspace=is_workspace)


# --------------------------------------
# Session state helpers
# --------------------------------------

_DEFAULT_STATE = {
    "uploaded_file_key": None,
    "contract_id": None,
    "extracted_pages": None,
    "extraction_result": None,
    "processing_error": None,
    "risk_assessment_result": None,
    "risk_assessment_error": None,
    "active_tab": "1 Overview",
    "selected_finding_id": None,
    "chat_history": [],
    "ciq_chat_expanded": False,
}

for _key, _default in _DEFAULT_STATE.items():
    if _key not in st.session_state:
        st.session_state[_key] = list(_default) if isinstance(_default, list) else _default


def _reset_contract_state() -> None:
    st.session_state.contract_id = None
    st.session_state.extracted_pages = None
    st.session_state.extraction_result = None
    st.session_state.processing_error = None
    st.session_state.risk_assessment_result = None
    st.session_state.risk_assessment_error = None
    st.session_state.active_tab = "1 Overview"
    st.session_state.selected_finding_id = None
    st.session_state.chat_history = []
    st.session_state.ciq_chat_expanded = False
    for _widget_key in ("ciq_preview_page", "ciq_tab_widget"):
        if _widget_key in st.session_state:
            del st.session_state[_widget_key]


def _render_chat_message(message: dict) -> None:
    if message["role"] == "user":
        st.write(message["content"])
        return

    status = message.get("status")
    if status == "answered":
        claims = message.get("claims", [])
        for index, claim in enumerate(claims, start=1):
            if index > 1:
                st.divider()
            st.write(claim["finding"])
            st.caption(f"Quote — Page {claim['page_number']}")
            st.text(claim["evidence_quote"])
    elif status == "not_found":
        st.info(message["content"])
    elif status == "unverified":
        st.warning(message["content"])
    elif status == "error":
        st.error(message["content"])


def _render_chat_tab() -> None:
    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            _render_chat_message(message)

    raw_question = st.chat_input("Ask a question...")

    if raw_question is None:
        return

    question = raw_question.strip()
    if not question:
        return

    user_message = {"role": "user", "content": question}
    st.session_state.chat_history.append(user_message)

    with st.chat_message("user"):
        _render_chat_message(user_message)

    with st.chat_message("assistant"):
        try:
            with st.spinner("Searching..."):
                answer = answer_question(
                    st.session_state.contract_id,
                    question,
                )

            if answer.status == "answered":
                assistant_message = {
                    "role": "assistant",
                    "status": "answered",
                    "claims": [claim.model_dump() for claim in answer.claims],
                }
            elif answer.status == "not_found":
                assistant_message = {
                    "role": "assistant",
                    "status": "not_found",
                    "content": "No answer found in this contract.",
                }
            else:
                assistant_message = {
                    "role": "assistant",
                    "status": "unverified",
                    "content": "Quotes could not be verified. Answer withheld.",
                }

        except Exception as exc:
            assistant_message = {
                "role": "assistant",
                "status": "error",
                "content": f"Chat error: {exc}",
            }

        _render_chat_message(assistant_message)
        st.session_state.chat_history.append(assistant_message)


def _run_reading_phase(uploaded_file) -> bool:
    """Read, save, and extract metadata; resume from saved contract on retry."""
    temp_pdf_path = None
    try:
        with st.spinner("Reading..."):
            if st.session_state.contract_id is None or st.session_state.extracted_pages is None:
                with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_pdf:
                    temp_pdf.write(uploaded_file.getbuffer())
                    temp_pdf_path = temp_pdf.name

                pages = extract_pages(temp_pdf_path)
                if not pages:
                    raise ValueError("No pages could be extracted.")

                chunks = build_chunks(pages)
                contract_id = save_contract(
                    filename=uploaded_file.name,
                    pages=pages,
                    chunks=chunks,
                )

                st.session_state.contract_id = contract_id
                st.session_state.extracted_pages = pages
                st.session_state.extraction_result = None
                st.session_state.risk_assessment_result = None
                st.session_state.risk_assessment_error = None
                st.session_state.chat_history = []

            if st.session_state.extraction_result is None:
                page_results = []
                for page in st.session_state.extracted_pages:
                    text = page["text"].strip()
                    if not text:
                        continue
                    result = extract_contract_data(
                        text=text,
                        page_number=page["page"],
                    )
                    page_results.append(result)

                if not page_results:
                    raise ValueError("No extraction results generated.")

                final_result = consolidate_extraction(page_results)
                save_analysis_result(
                    contract_id=st.session_state.contract_id,
                    analysis_type="metadata_extraction",
                    result=final_result,
                )
                st.session_state.extraction_result = final_result

        st.session_state.processing_error = None
        return True

    except Exception as exc:
        st.session_state.processing_error = str(exc)
        return False

    finally:
        if temp_pdf_path:
            Path(temp_pdf_path).unlink(missing_ok=True)


def _run_assessing_phase() -> bool:
    """Run risk assessment for the saved contract."""
    try:
        with st.spinner("Assessing..."):
            result = run_graph_assessment(st.session_state.contract_id)

        st.session_state.risk_assessment_result = result
        st.session_state.risk_assessment_error = None
        st.session_state.active_tab = "1 Overview"
        st.session_state.selected_finding_id = None
        return True

    except Exception as exc:
        st.session_state.risk_assessment_result = None
        st.session_state.risk_assessment_error = str(exc)
        return False


# --------------------------------------
# Landing page / workspace routing
# --------------------------------------

if is_workspace:
    current_file = st.session_state.get("contract_pdf")
    render_workspace_header()
    expander_label = (
        f"Contract file — {current_file.name}" if current_file is not None else "Contract file"
    )
    with st.expander(expander_label, expanded=False):
        uploaded_file = st.file_uploader(
            "Upload PDF",
            type=["pdf"],
            accept_multiple_files=False,
            key="contract_pdf",
        )
else:
    render_hero()
    render_landing_features()
    render_upload_section_intro()
    uploaded_file = st.file_uploader(
        "Upload PDF",
        type=["pdf"],
        accept_multiple_files=False,
        key="contract_pdf",
    )
    render_bottom_cta()
    if uploaded_file is not None:
        st.rerun()

if is_workspace and uploaded_file is None:
    _reset_contract_state()
    st.session_state.uploaded_file_key = None
    st.rerun()

if uploaded_file is not None:
    file_key = (uploaded_file.name, uploaded_file.size)
    if file_key != st.session_state.uploaded_file_key:
        _reset_contract_state()
        st.session_state.uploaded_file_key = file_key

    if st.session_state.risk_assessment_result is None:
        error_message = (
            st.session_state.processing_error
            or st.session_state.risk_assessment_error
        )
        if error_message:
            st.error(error_message)
            trigger = st.button("Retry", type="primary", key="analyze_contract")
        else:
            trigger = st.button("Analyze", type="primary", key="analyze_contract")

        if trigger:
            st.session_state.processing_error = None
            st.session_state.risk_assessment_error = None

            reading_ok = True
            if st.session_state.extraction_result is None:
                reading_ok = _run_reading_phase(uploaded_file)

            if reading_ok:
                _run_assessing_phase()

            st.rerun()
    else:
        result = st.session_state.risk_assessment_result
        accepted_params = inspect.signature(render_assessment).parameters
        render_kwargs = {
            "assessment": result["assessment"],
            "execution_metadata": result.get("execution_metadata"),
        }
        if "pages" in accepted_params:
            render_kwargs["pages"] = st.session_state.extracted_pages
        if "chat_renderer" in accepted_params:
            render_kwargs["chat_renderer"] = _render_chat_tab
        render_assessment(**render_kwargs)
