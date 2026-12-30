
import html
import re

import streamlit as st

TAB_OPTIONS = ["1 Overview", "2 Risks", "3 Chat"]

_SEVERITY_CLASSES = {
    "critical": "ciq-badge-critical",
    "high": "ciq-badge-high",
    "medium": "ciq-badge-medium",
    "low": "ciq-badge-low",
}

_RISK_CARD_CLASSES = {
    "low": "ciq-risk-low",
    "medium": "ciq-risk-medium",
    "high": "ciq-risk-high",
}

_STAMP_TONES = {
    "low": "ciq-stamp-low",
    "medium": "ciq-stamp-medium",
    "high": "ciq-stamp-high",
}


def _select_finding(
    finding_id: str,
    page_number: int,
    valid_pages: list[int],
) -> None:
    """Update selected finding and preview page before widgets instantiate."""
    st.session_state["selected_finding_id"] = finding_id
    if page_number in valid_pages:
        st.session_state["ciq_preview_page"] = page_number


def score_stamp_html(score: int | float) -> str:
    """Render a decorative stamped circle with no text inside, scaled by score."""
    numeric = max(0.0, float(score or 0))
    if numeric <= 5:
        tone = _STAMP_TONES["low"]
    elif numeric <= 15:
        tone = _STAMP_TONES["medium"]
    else:
        tone = _STAMP_TONES["high"]

    pct = int(round(min(100.0, max(12.0, (numeric / 30.0) * 100.0))))
    return (
        f'<div class="ciq-stamp {tone}" style="--ciq-pct: {pct}%;" aria-hidden="true">'
        '<div class="ciq-stamp-ring">'
        '<div class="ciq-stamp-inner"></div>'
        '</div>'
        '</div>'
    )


def escape_text(text) -> str:
    """Escape untrusted contract or LLM text before any HTML rendering."""
    return html.escape("" if text is None else str(text), quote=True)


def _build_whitespace_pattern(escaped_quote: str) -> re.Pattern | None:
    tokens = escaped_quote.split()
    if not tokens:
        return None
    pattern = r"\s+".join(re.escape(token) for token in tokens)
    return re.compile(pattern)


def highlight_page_html(
    page_text: str,
    active_quote: str | None = None,
    other_quotes: list[str] | None = None,
) -> tuple[str, bool]:
    """Escape page text first, then wrap exact whitespace-normalized quotes."""
    escaped_page = escape_text(page_text)
    spans: list[tuple[int, int, bool]] = []
    active_found = False

    def _overlaps(start: int, end: int) -> bool:
        return any(not (end <= s or start >= e) for s, e, _ in spans)

    if active_quote and active_quote.strip():
        escaped_active = escape_text(active_quote)
        active_pattern = _build_whitespace_pattern(escaped_active)
        if active_pattern is not None:
            match = active_pattern.search(escaped_page)
            if match is not None:
                spans.append((match.start(), match.end(), True))
                active_found = True

    active_norm = " ".join(active_quote.split()) if active_quote else ""
    for quote in other_quotes or []:
        if not quote or not quote.strip():
            continue
        if active_norm and " ".join(quote.split()) == active_norm:
            continue
        pattern = _build_whitespace_pattern(escape_text(quote))
        if pattern is None:
            continue
        match = pattern.search(escaped_page)
        if match is not None and not _overlaps(match.start(), match.end()):
            spans.append((match.start(), match.end(), False))

    if not spans:
        return escaped_page, active_found

    spans.sort(key=lambda item: item[0])
    parts: list[str] = []
    cursor = 0
    for start, end, is_active in spans:
        parts.append(escaped_page[cursor:start])
        cls = "ciq-hl-active" if is_active else "ciq-hl"
        parts.append(f'<mark class="{cls}">{escaped_page[start:end]}</mark>')
        cursor = end
    parts.append(escaped_page[cursor:])

    return "".join(parts), active_found


def severity_badge_html(level: str) -> str:
    raw = (level or "").strip().lower()
    css_class = _SEVERITY_CLASSES.get(raw, "ciq-badge-muted")
    label = raw.title() if raw in _SEVERITY_CLASSES else (level or "Unknown")
    return f'<span class="ciq-badge {css_class}">{escape_text(label)}</span>'


def _render_overview_tab(assessment, pages: list[dict] | None) -> None:
    findings = assessment.ranked_findings
    total_findings = len(findings)
    high_critical = sum(1 for f in findings if f.risk_level in ("high", "critical"))
    low_confidence = sum(1 for f in findings if f.confidence < 0.7)
    has_partial = any(agent.status == "failed" for agent in assessment.coverage)

    overall_risk = (assessment.overall_risk_level or "").strip().lower()
    risk_card_cls = _RISK_CARD_CLASSES.get(overall_risk, "ciq-risk-medium")
    partial_html = (
        '<span class="ciq-partial-badge">Partial</span>' if has_partial else ""
    )

    pages_by_num = {
        int(page["page"]): page
        for page in (pages or [])
        if "page" in page
    }
    page_numbers = sorted(pages_by_num.keys())

    selected_id = st.session_state.get("selected_finding_id")
    selected_finding = next(
        (f for f in findings if f.finding_id == selected_id),
        None,
    )

    banner_html = (
        '<div class="ciq-banner">'
        '<div>'
        '<p class="ciq-banner-kicker">Document Review</p>'
        '<p class="ciq-banner-title">Risk Summary</p>'
        f'<p class="ciq-banner-sub">Score {escape_text(assessment.overall_score)} · '
        f'{total_findings} findings</p>'
        '</div>'
        f'{score_stamp_html(assessment.overall_score)}'
        '</div>'
    )
    st.markdown(banner_html, unsafe_allow_html=True)

    left_col, right_col = st.columns([1.05, 1.15], gap="large")

    with left_col:
        kpi_html = (
            '<div class="ciq-kpi-grid ciq-fade-in">'
            f'<div class="ciq-card {risk_card_cls}">'
            f'<div class="ciq-card-head"><span class="ciq-card-label">Risk Level</span>{partial_html}</div>'
            f'<div class="ciq-card-value">{escape_text(overall_risk.upper() or "N/A")}</div>'
            f'<div class="ciq-card-note">Score {escape_text(assessment.overall_score)}</div>'
            '</div>'
            '<div class="ciq-card ciq-card-total">'
            '<div class="ciq-card-label">Total Findings</div>'
            f'<div class="ciq-card-value">{total_findings}</div>'
            '<div class="ciq-card-note">Validated issues</div>'
            '</div>'
            '<div class="ciq-card ciq-card-highcrit">'
            '<div class="ciq-card-label">High + Critical</div>'
            f'<div class="ciq-card-value">{high_critical}</div>'
            '<div class="ciq-card-note">Priority risks</div>'
            '</div>'
            '<div class="ciq-card ciq-card-lowconf">'
            '<div class="ciq-card-label">Low Confidence</div>'
            f'<div class="ciq-card-value">{low_confidence}</div>'
            '<div class="ciq-card-note">Below 0.7</div>'
            '</div>'
            '</div>'
        )
        st.markdown(kpi_html, unsafe_allow_html=True)

        summary_html = (
            '<div class="ciq-panel">'
            '<p class="ciq-panel-title">Key Insights</p>'
            f'<p class="ciq-panel-text">{escape_text(assessment.summary.executive_summary)}</p>'
            '</div>'
        )
        st.markdown(summary_html, unsafe_allow_html=True)

        top_priorities = sorted(
            assessment.summary.priorities,
            key=lambda p: p.priority_rank,
        )[:3]
        if top_priorities:
            items_html = "".join(
                f"<li>{escape_text(priority.recommendation)}</li>"
                for priority in top_priorities
            )
            suggestions_body = f'<ol class="ciq-suggestion-list">{items_html}</ol>'
        else:
            suggestions_body = '<p class="ciq-panel-text">No suggestions.</p>'

        suggestions_html = (
            '<div class="ciq-panel">'
            '<p class="ciq-panel-title">Top Suggestions</p>'
            f'{suggestions_body}'
            '</div>'
        )
        st.markdown(suggestions_html, unsafe_allow_html=True)

    with right_col:
        st.markdown("#### Page Preview")

        if not page_numbers:
            st.info("No page text.")
        else:
            current_page_num = st.session_state.get("ciq_preview_page")
            if current_page_num not in page_numbers:
                if selected_finding and selected_finding.page_number in page_numbers:
                    current_page_num = selected_finding.page_number
                else:
                    current_page_num = page_numbers[0]
                st.session_state["ciq_preview_page"] = current_page_num

            current_page_num = st.selectbox(
                "Page",
                page_numbers,
                format_func=lambda num: f"Page {num}",
                key="ciq_preview_page",
            )

            page_data = pages_by_num[current_page_num]
            page_text = page_data.get("text", "")

            if page_data.get("is_scanned"):
                st.warning("Scanned page.")

            other_quotes = [
                f.evidence_quote
                for f in findings
                if f.page_number == current_page_num
                and (selected_finding is None or f.finding_id != selected_finding.finding_id)
            ]

            active_quote = None
            checking_selected_on_page = (
                selected_finding is not None
                and selected_finding.page_number == current_page_num
            )
            if checking_selected_on_page:
                active_quote = selected_finding.evidence_quote

            preview_html, active_found = highlight_page_html(
                page_text=page_text,
                active_quote=active_quote,
                other_quotes=other_quotes,
            )

            if selected_finding is not None and selected_finding.page_number not in pages_by_num:
                st.markdown(
                    '<span class="ciq-badge ciq-badge-muted">Not located</span> '
                    f'Page {escape_text(selected_finding.page_number)} unavailable.',
                    unsafe_allow_html=True,
                )
            elif checking_selected_on_page and not active_found:
                st.markdown(
                    '<span class="ciq-badge ciq-badge-muted">Not located</span> '
                    f'Quote unmatched on page {current_page_num}.',
                    unsafe_allow_html=True,
                )

            st.markdown(
                f'<div class="ciq-doc-preview">{preview_html}</div>',
                unsafe_allow_html=True,
            )

    st.divider()
    st.markdown("#### Findings")

    if not findings:
        st.success("No findings.")
        return

    head_cols = st.columns([1.15, 3.25, 1.2, 0.9])
    head_cols[0].markdown('<div class="ciq-table-head">Severity</div>', unsafe_allow_html=True)
    head_cols[1].markdown('<div class="ciq-table-head">Category</div>', unsafe_allow_html=True)
    head_cols[2].markdown('<div class="ciq-table-head">Confidence</div>', unsafe_allow_html=True)
    head_cols[3].markdown('<div class="ciq-table-head">Details</div>', unsafe_allow_html=True)

    for finding in findings:
        is_selected = (
            selected_finding is not None
            and selected_finding.finding_id == finding.finding_id
        )
        with st.container(border=True):
            cols = st.columns([1.15, 3.25, 1.2, 0.9])
            cols[0].markdown(
                severity_badge_html(finding.risk_level),
                unsafe_allow_html=True,
            )
            cols[1].markdown(
                f'<span class="ciq-row-text"><strong>{escape_text(finding.category)}</strong>'
                f' · Page {escape_text(finding.page_number)}</span>',
                unsafe_allow_html=True,
            )
            cols[2].markdown(
                f'<span class="ciq-row-text">{finding.confidence:.0%}</span>',
                unsafe_allow_html=True,
            )
            cols[3].button(
                "View",
                key=f"ciq_view_{finding.finding_id}",
                type="primary" if is_selected else "secondary",
                use_container_width=True,
                on_click=_select_finding,
                args=(finding.finding_id, finding.page_number, page_numbers),
            )

    if selected_finding is not None:
        cited_page = pages_by_num.get(selected_finding.page_number)
        quote_located = False
        if cited_page is not None:
            _, quote_located = highlight_page_html(
                page_text=cited_page.get("text", ""),
                active_quote=selected_finding.evidence_quote,
            )

        status_badge = (
            ""
            if quote_located
            else ' <span class="ciq-badge ciq-badge-muted">Not located</span>'
        )
        st.divider()
        st.markdown("#### Finding Details")
        with st.container(border=True):
            st.markdown(
                f'{severity_badge_html(selected_finding.risk_level)} '
                f'<strong>{escape_text(selected_finding.category)}</strong> '
                f'· Page {escape_text(selected_finding.page_number)}'
                f'{status_badge}',
                unsafe_allow_html=True,
            )
            st.write(selected_finding.finding)
            st.caption("Evidence")
            st.markdown(
                f'<div class="ciq-quote-box">{escape_text(selected_finding.evidence_quote)}</div>',
                unsafe_allow_html=True,
            )
            st.caption("Rationale")
            st.write(selected_finding.rationale)
            st.caption("Recommendation")
            st.write(selected_finding.recommendation)
            st.caption(
                f"Confidence: {selected_finding.confidence:.0%} | "
                f"Sources: {', '.join(selected_finding.source_agents)}"
            )
            if selected_finding.financial_impact:
                st.write(f"**Financial Impact:** {selected_finding.financial_impact}")
            if selected_finding.applicable_requirement:
                st.write(
                    f"**Applicable Requirement:** {selected_finding.applicable_requirement}"
                )
            if selected_finding.requires_review:
                st.warning(selected_finding.review_reason or "Review required.")


def _render_risks_tab(assessment, execution_metadata: dict) -> None:
    st.markdown("#### Category Scores")

    if assessment.category_scores:
        cols = st.columns(min(3, len(assessment.category_scores)))
        for index, category in enumerate(assessment.category_scores):
            with cols[index % len(cols)]:
                with st.container(border=True):
                    st.markdown(
                        severity_badge_html(category.risk_level),
                        unsafe_allow_html=True,
                    )
                    st.metric(category.category, category.score)
                    st.caption(f"Findings: {category.finding_count}")
    else:
        st.info("No category scores.")

    st.divider()
    st.markdown("#### Agent Coverage")

    for agent in assessment.coverage:
        badge_cls = "ciq-badge-low" if agent.status == "completed" else (
            "ciq-badge-high" if agent.status == "failed" else "ciq-badge-muted"
        )
        with st.container(border=True):
            col1, col2, col3 = st.columns(3)
            col1.write(f"**{agent.agent_name.replace('_', ' ').title()}**")
            col2.markdown(
                f'<span class="ciq-badge {badge_cls}">{escape_text(agent.status)}</span>',
                unsafe_allow_html=True,
            )
            col3.write(f"Findings: {agent.finding_count}")
            if agent.error:
                st.warning(agent.error)

    st.divider()
    st.markdown("#### Priorities")

    priorities = sorted(
        assessment.summary.priorities,
        key=lambda p: p.priority_rank,
    )
    if priorities:
        for priority in priorities:
            st.write(f"**#{priority.priority_rank}:** {priority.recommendation}")
    else:
        st.info("No priorities.")

    st.divider()
    st.markdown("#### Review Items")

    if assessment.review_items:
        for item in assessment.review_items:
            st.warning(item)
    else:
        st.success("No review items.")

    if execution_metadata:
        st.divider()
        with st.expander("Execution Details"):
            st.write(f"Run ID: `{execution_metadata.get('run_id', 'N/A')}`")
            st.write(f"Gate: {execution_metadata.get('gate_decision', 'N/A')}")
            st.write(f"Total Attempts: {execution_metadata.get('total_attempts', 'N/A')}")
            st.json(execution_metadata)


def _toggle_chat_window() -> None:
    st.session_state["ciq_chat_expanded"] = not st.session_state.get(
        "ciq_chat_expanded", False
    )


def _render_chat_window(chat_renderer) -> None:
    if "ciq_chat_expanded" not in st.session_state:
        st.session_state["ciq_chat_expanded"] = False

    expanded = bool(st.session_state.get("ciq_chat_expanded", False))
    has_history = bool(st.session_state.get("chat_history"))
    status_text = "contract conversation" if has_history else "waiting for a question"

    with st.container(border=True):
        st.markdown('<span class="ciq-chat-marker"></span>', unsafe_allow_html=True)
        head_left, head_right = st.columns([1.45, 0.55], gap="small")
        with head_left:
            st.markdown(
                f'<div class="ciq-chat-status"><span class="ciq-chat-dot"></span>'
                f'{escape_text(status_text)}</div>',
                unsafe_allow_html=True,
            )
        with head_right:
            st.button(
                "Minimize" if expanded else "Open chat",
                key="ciq_chat_toggle",
                on_click=_toggle_chat_window,
                use_container_width=True,
            )

        if expanded:
            st.markdown(
                '<div class="ciq-chat-open-body"></div>',
                unsafe_allow_html=True,
            )
            if chat_renderer is not None:
                chat_renderer()
            else:
                st.info("Chat unavailable.")
        else:
            st.markdown(
                '<div class="ciq-chat-collapsed">'
                '<p class="ciq-chat-collapsed-note">Open the chat window to ask questions '
                'about this contract. Answers are checked against the cited page before they appear.</p>'
                '<div class="ciq-chat-suggestions">'
                '<div class="ciq-chat-suggestion"><span>What are the termination rights?</span><span>example</span></div>'
                '<div class="ciq-chat-suggestion"><span>Does the contract limit liability?</span><span>example</span></div>'
                '<div class="ciq-chat-suggestion"><span>Which confidentiality obligations apply?</span><span>example</span></div>'
                '</div></div>',
                unsafe_allow_html=True,
            )


def render_assessment(
    assessment,
    execution_metadata=None,
    pages: list[dict] | None = None,
    chat_renderer=None,
):
    execution_metadata = execution_metadata or {}

    if "active_tab" not in st.session_state or st.session_state.active_tab not in TAB_OPTIONS:
        st.session_state.active_tab = TAB_OPTIONS[0]

    if (
        "ciq_tab_widget" not in st.session_state
        or st.session_state.ciq_tab_widget not in TAB_OPTIONS
    ):
        st.session_state.ciq_tab_widget = st.session_state.active_tab

    selected_tab = st.pills(
        "Dashboard",
        TAB_OPTIONS,
        selection_mode="single",
        label_visibility="collapsed",
        key="ciq_tab_widget",
    )
    if selected_tab is None:
        active_tab = st.session_state.active_tab
    else:
        active_tab = selected_tab
        st.session_state.active_tab = selected_tab

    if active_tab == "1 Overview":
        _render_overview_tab(assessment, pages)
    elif active_tab == "2 Risks":
        _render_risks_tab(assessment, execution_metadata)
    elif active_tab == "3 Chat":
        _render_chat_window(chat_renderer)
