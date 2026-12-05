"""Page 1: Employee Knowledge Assistant (Minimalist Light Grid UI)."""
import html
import json
import sys
import time
from datetime import datetime
from pathlib import Path

_FRONTEND_DIR = str(Path(__file__).resolve().parent)
if _FRONTEND_DIR not in sys.path:
    sys.path.append(_FRONTEND_DIR)

import altair as alt  # noqa: E402
import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402
from api_client import API_URL as API  # noqa: E402
from api_client import RequestException  # noqa: E402
from api_client import get as api_get  # noqa: E402
from api_client import post as api_post  # noqa: E402
from theme import (  # noqa: E402
    inject_executive_theme,
    render_animated_metric,
    render_audio_briefing,
    render_confetti,
    render_status_ring,
    render_token_influence_heatmap,
)

# ----------------- Configuration & Initialization -----------------
st.set_page_config(
    page_title="RAGOps — Knowledge Assistant",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_executive_theme()

st.session_state.setdefault("history", [])
st.session_state.setdefault("total_queries", 0)
st.session_state.setdefault("positive_feedback", 0)
st.session_state.setdefault("negative_feedback", 0)
st.session_state.setdefault("latencies", [])
st.session_state.setdefault("lime_cache", {})
st.session_state.setdefault("pending_prompt", None)


# ----------------- API Telemetry Fetcher -----------------
@st.cache_data(ttl=5)
def get_system_telemetry():
    """Fetches real-time system health and drift status from the backend."""
    health_data = {"status": "offline", "index_version": "N/A", "retriever": "N/A", "documents": {}}
    drift_data = {"drift_detected": None, "decision": "unavailable"}
    try:
        r = api_get(f"{API}/health", timeout=3)
        health_data = r.json()
    except Exception:
        pass

    try:
        rd = api_get(f"{API}/drift", timeout=3)
        drift_data = rd.json()
    except Exception:
        pass

    return health_data, drift_data


telemetry, drift = get_system_telemetry()
backend_status = telemetry.get("status", "offline")
is_online = backend_status == "ok"
doc_count = len(telemetry.get("documents", {}))
retriever_name = telemetry.get("retriever") or "N/A"
index_ver = telemetry.get("index_version") or "N/A"
drift_flag = drift.get("drift_detected")


# ----------------- Minimalist Header -----------------
c_head_left, c_head_right = st.columns([3, 1])
with c_head_left:
    st.markdown(
        """
        <div style="margin-bottom: 0.4rem;">
            <h1 class="gradient-heading" style="font-size: 1.75rem;">
                Knowledge Assistant
            </h1>
            <p style="margin: 0.2rem 0 0 0; color: #475569; font-size: 0.92rem;">
                Company policy Q&amp;A with source citations, groundedness checks, and LIME explanations.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with c_head_right:
    render_status_ring(is_online)


# ----------------- 5-Column Telemetry Grid -----------------
dot_class = "online" if is_online else "alert"
if is_online:
    backend_label = "Online"
elif backend_status == "no_index":
    backend_label = "Index not ready"
else:
    backend_label = "Offline"

if drift_flag is True:
    drift_color = "#DC2626"
    drift_label = "Drift Alert"
elif drift_flag is False:
    drift_color = "#059669"
    drift_label = "Nominal"
else:
    drift_color = "#D97706"
    drift_label = "Unavailable"

st.markdown(
    f"""
    <div class="telemetry-strip">
        <div class="metric-chip">
            <span class="chip-label"><span class="status-dot {dot_class}"></span>Backend</span>
            <strong>{backend_label}</strong>
        </div>
        <div class="metric-chip">
            <span class="chip-label">Retriever</span>
            <strong>{html.escape(str(retriever_name).upper())}</strong>
        </div>
        <div class="metric-chip">
            <span class="chip-label">Index Version</span>
            <strong>{html.escape(str(index_ver)[:8])}</strong>
        </div>
        <div class="metric-chip">
            <span class="chip-label">Corpus</span>
            <strong>{doc_count} Documents</strong>
        </div>
        <div class="metric-chip">
            <span class="chip-label">Drift Status</span>
            <strong style="color: {drift_color};">{drift_label}</strong>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

if backend_status == "no_index":
    st.info("No index is loaded yet. An administrator needs to build or upload documents in the HR Portal.")


# ----------------- Prompt Grid (Aligned to Current Policies) -----------------
with st.expander("Quick Policy Prompts", expanded=not bool(st.session_state.history)):
    tab_rec, tab_it, tab_perf, tab_disc, tab_safe = st.tabs([
        "Recruitment & Induction",
        "Conduct & IT",
        "Appraisal & Absence",
        "Disciplinary & Grievance",
        "Safety & Refusal Tests",
    ])

    with tab_rec:
        c1, c2, c3 = st.columns(3)
        if c1.button("Probationary period duration & extension", use_container_width=True):
            st.session_state.pending_prompt = "How long is the probationary period and how long can it be extended?"
        if c2.button("New staff induction checklist timeline", use_container_width=True):
            st.session_state.pending_prompt = "Within how many weeks should the new staff induction checklist be completed?"
        if c3.button("Equality policy review cadence", use_container_width=True):
            st.session_state.pending_prompt = "How often is the Equality Policy reviewed and under whose supervision?"

    with tab_it:
        c1, c2, c3 = st.columns(3)
        if c1.button("Supplier gift limit (£10 rule)", use_container_width=True):
            st.session_state.pending_prompt = (
                "What is the maximum nominal value of trivial gifts from suppliers that employees may accept?"
            )
        if c2.button("Out-of-office email rule", use_container_width=True):
            st.session_state.pending_prompt = (
                "When should employees activate the out of office email facility?"
            )
        if c3.button("Whistleblowing against Chief Executive", use_container_width=True):
            st.session_state.pending_prompt = (
                "Who should whistleblowing complaints against the Chief Executive be passed to?"
            )

    with tab_perf:
        c1, c2, c3 = st.columns(3)
        if c1.button("Annual appraisal period & notice", use_container_width=True):
            st.session_state.pending_prompt = (
                "Over what period are annual performance appraisal discussions held and how much notice is given?"
            )
        if c2.button("Absence review appeal deadline", use_container_width=True):
            st.session_state.pending_prompt = (
                "Within how many days must an employee lodge an appeal against formal absence review stages?"
            )
        if c3.button("Occupational health referral limit", use_container_width=True):
            st.session_state.pending_prompt = (
                "How many referrals to the Occupational Health Service are permitted under the Drug and Alcohol Abuse Policy?"
            )

    with tab_disc:
        c1, c2, c3 = st.columns(3)
        if c1.button("Disciplinary warning expiry periods", use_container_width=True):
            st.session_state.pending_prompt = (
                "After how many months do verbal, first written, and final written disciplinary warnings expire?"
            )
        if c2.button("Capability hearing notice & appeals", use_container_width=True):
            st.session_state.pending_prompt = (
                "How many days notice is given for a formal capability hearing and within how many days can a "
                "termination decision be appealed?"
            )
        if c3.button("Stage 1 grievance response SLA", use_container_width=True):
            st.session_state.pending_prompt = (
                "Within how many working days must a manager respond to a Stage 1 formal written grievance?"
            )

    with tab_safe:
        c1, c2, c3 = st.columns(3)
        if c1.button("Maximum weekly working hours", use_container_width=True):
            st.session_state.pending_prompt = (
                "What is the maximum weekly working hours limit under the Health and Safety Policy?"
            )
        if c2.button("Refusal test: Cricket World Cup", use_container_width=True):
            st.session_state.pending_prompt = "Who won the cricket world cup?"
        if c3.button("Refusal test: Capital of Australia", use_container_width=True):
            st.session_state.pending_prompt = "What is the capital of Australia?"


# ----------------- Query Bar -----------------
chat_input = st.chat_input("Ask a question about company policies...")

active_query = None
if chat_input:
    active_query = chat_input
elif st.session_state.pending_prompt:
    active_query = st.session_state.pending_prompt
    st.session_state.pending_prompt = None

if active_query:
    with st.spinner("Searching documents and generating response..."):
        t0 = time.perf_counter()
        try:
            r = api_post(f"{API}/ask", json={"question": active_query}, timeout=45)
            res = r.json()
            latency = (time.perf_counter() - t0) * 1000

            st.session_state.history.append({
                "q": active_query,
                "res": res,
                "timestamp": datetime.now().strftime("%H:%M:%S"),
                "client_latency_ms": round(latency, 1),
            })
            st.session_state.total_queries += 1
            st.session_state.latencies.append(res.get("latency_ms", latency))
            st.rerun()
        except RequestException as e:
            st.error(f"Could not reach Knowledge Assistant service: {e}")


# ----------------- Empty State Grid -----------------
if not st.session_state.history:
    st.markdown(
        """
        <div class="bento-card" style="text-align: center; padding: 2.25rem 1.5rem; margin-top: 0.75rem;">
            <h3 style="font-size: 1.15rem; margin: 0 0 0.35rem 0; color: #0F172A;">
                Ready for Policy Questions
            </h3>
            <p style="color: #64748B; max-width: 560px; margin: 0 auto; font-size: 0.9rem; line-height: 1.55;">
                Select a prompt tile above or type in the bar below. Every answer includes source citations,
                groundedness scoring, and optional LIME token attribution.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ----------------- Conversation Grid Cards -----------------
for idx, item in enumerate(st.session_state.history):
    q = item["q"]
    res = item["res"]
    ts = item.get("timestamp", "")
    latency_ms = res.get("latency_ms", item.get("client_latency_ms", 0))
    groundedness = res.get("groundedness", 0.0)
    answered = res.get("answered", False)
    mode = res.get("mode", "extractive")
    sources = res.get("sources", [])
    prompt_ver = res.get("prompt_version", "v2")
    top_score = res.get("top_score", 0.0)

    # 1. Query Card
    st.markdown(
        f"""
        <div class="msg-query">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.3rem;">
                <span style="font-size: 0.72rem; font-weight: 600; text-transform: uppercase;
                             color: #2563EB; letter-spacing: 0.05em;">
                    Question
                </span>
                <span style="font-family: 'JetBrains Mono', monospace; font-size: 0.72rem; color: #64748B;">
                    {html.escape(ts)}
                </span>
            </div>
            <div style="font-size: 1rem; font-weight: 600; color: #0F172A;">
                {html.escape(q)}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # 2. Answer Metadata Header + Safe Escaped Body
    primary_source = sources[0].get("source", "company policy") if sources else "company policy"
    if answered and groundedness >= 0.80:
        shield_html = (
            f'<span class="badge-verified">✓ Grounded ({groundedness:.0%}) · {html.escape(str(primary_source))}</span>'
        )
    elif answered:
        shield_html = f'<span class="badge-warning">⚠ Partial Grounding ({groundedness:.0%})</span>'
    else:
        shield_html = '<span class="badge-refusal">Refused · Outside Company Policy</span>'

    mode_badge = f'<span class="badge-mode">{html.escape(str(mode).upper())}</span>'
    answer_text = res.get("answer", "")
    safe_answer = html.escape(answer_text)

    st.markdown(
        f"""
        <div class="msg-answer">
            <div style="display: flex; justify-content: space-between; align-items: center;
                        margin-bottom: 0.65rem; flex-wrap: wrap; gap: 0.5rem;">
                <div style="display: flex; gap: 0.45rem; flex-wrap: wrap; align-items: center;">
                    {shield_html}
                    {mode_badge}
                </div>
                <div style="font-family: 'JetBrains Mono', monospace; font-size: 0.75rem;
                            color: #64748B; display: flex; gap: 0.8rem;">
                    <span>{latency_ms:.1f} ms</span>
                    <span>Score: {top_score:.3f}</span>
                    <span>{html.escape(str(prompt_ver))}</span>
                </div>
            </div>
            <div style="font-size: 0.98rem; line-height: 1.6; color: #0F172A; white-space: pre-wrap;">
                {safe_answer}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    render_audio_briefing(answer_text, f"voice_{idx}")

    # 3. Cited Evidence Passages as a Multi-Column Grid
    if answered and sources:
        with st.expander(f"Cited Evidence ({len(sources)} chunks)", expanded=False):
            cards_html = []
            for s in sources:
                score = s.get("score", 0.0)
                score_pct = min(max(score * 100, 0), 100)
                src_name = html.escape(str(s.get("source", "")))
                doc_ver = s.get("doc_version", 1)
                snippet = html.escape(str(s.get("snippet", "")))
                bar_color = "#059669" if score >= 0.65 else ("#D97706" if score >= 0.40 else "#DC2626")

                cards_html.append(
                    f"""
                    <div class="chunk-card">
                        <div>
                            <div style="display: flex; justify-content: space-between; align-items: center;
                                        gap: 0.4rem; margin-bottom: 0.35rem;">
                                <span style="font-weight: 600; color: #0F172A; font-size: 0.82rem;
                                             word-break: break-word;">
                                    {src_name}
                                    <span style="color: #64748B; font-weight: 500;">v{doc_ver}</span>
                                </span>
                                <span style="font-family: 'JetBrains Mono', monospace; font-size: 0.74rem;
                                             color: {bar_color}; white-space: nowrap;">
                                    {score:.3f}
                                </span>
                            </div>
                            <div style="background: #F1F5F9; height: 4px; border-radius: 2px;
                                        margin-bottom: 0.55rem; overflow: hidden;">
                                <div style="background: {bar_color}; width: {score_pct}%; height: 100%;"></div>
                            </div>
                        </div>
                        <div style="color: #475569; font-size: 0.84rem; line-height: 1.5;">
                            "{snippet}"
                        </div>
                    </div>
                    """
                )
            st.markdown(f'<div class="grid-3">{"".join(cards_html)}</div>', unsafe_allow_html=True)

    # 4. Action Grid Bar (Feedback & LIME)
    voted = "feedback" in item
    c_fb1, c_fb2, c_lime, _ = st.columns([0.85, 0.85, 1.8, 4.0])
    with c_fb1:
        if st.button("👍 Helpful", key=f"up_{idx}", disabled=voted, use_container_width=True) and not voted:
            try:
                api_post(f"{API}/feedback", json={"helpful": True}, timeout=5)
                item["feedback"] = True
                st.session_state.positive_feedback += 1
                render_confetti()
                st.toast("Feedback recorded: Helpful", icon="✅")
            except Exception:
                st.toast("Failed to log feedback")
    with c_fb2:
        if st.button("👎 Poor", key=f"down_{idx}", disabled=voted, use_container_width=True) and not voted:
            try:
                api_post(f"{API}/feedback", json={"helpful": False}, timeout=5)
                item["feedback"] = False
                st.session_state.negative_feedback += 1
                st.toast("Feedback recorded: Flagged", icon="⚠️")
            except Exception:
                st.toast("Failed to log feedback")
    with c_lime:
        show_lime = st.button("🔍 Explain Match (LIME)", key=f"lime_btn_{idx}", use_container_width=True)

    cache_key = f"lime_{q}"
    if show_lime or cache_key in st.session_state.lime_cache:
        with st.spinner("Computing LIME token weights..."):
            if cache_key not in st.session_state.lime_cache:
                try:
                    rexp = api_post(f"{API}/explain", json={"question": q}, timeout=60)
                    st.session_state.lime_cache[cache_key] = rexp.json().get("terms", [])
                except Exception as ex:
                    st.warning(f"Could not compute explanation: {ex}")
                    st.session_state.lime_cache[cache_key] = []

            terms = st.session_state.lime_cache.get(cache_key, [])
            if terms:
                render_token_influence_heatmap(terms)

                df_lime = pd.DataFrame(terms)
                df_lime["direction"] = df_lime["weight"].apply(
                    lambda w: "Positive match" if w >= 0 else "Negative impact"
                )

                chart = (
                    alt.Chart(df_lime)
                    .mark_bar(cornerRadiusTopRight=3, cornerRadiusBottomRight=3)
                    .encode(
                        x=alt.X("weight:Q", title="Feature Weight"),
                        y=alt.Y("term:N", sort="-x", title="Token"),
                        color=alt.Color(
                            "direction:N",
                            scale=alt.Scale(domain=["Positive match", "Negative impact"], range=["#059669", "#DC2626"]),
                            legend=alt.Legend(title="Direction"),
                        ),
                        tooltip=["term", "weight", "direction"],
                    )
                    .properties(height=max(130, len(terms) * 24), width="container")
                    .configure(background="transparent")
                    .configure_view(strokeWidth=0)
                    .configure_axis(
                        labelColor="#475569",
                        titleColor="#64748B",
                        gridColor="#E2E8F0",
                        labelFont="JetBrains Mono",
                    )
                    .configure_legend(labelColor="#475569", titleColor="#0F172A")
                )
                st.altair_chart(chart, use_container_width=True)

    st.markdown("<hr style='border-color: #1E293B; margin: 1rem 0;'>", unsafe_allow_html=True)


# ----------------- Minimalist Sidebar Telemetry Grid -----------------
with st.sidebar:
    st.markdown(
        """
        <div style="padding: 0.25rem 0 0.75rem 0; border-bottom: 1.5px solid #1E293B;">
            <div style="font-size: 0.7rem; font-weight: 600; color: #2563EB; text-transform: uppercase;
                        letter-spacing: 0.06em;">
                Session Telemetry
            </div>
            <div style="font-size: 1.05rem; font-weight: 700; color: #0F172A; margin-top: 2px;">
                Live Metrics
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    avg_lat = sum(st.session_state.latencies) / len(st.session_state.latencies) if st.session_state.latencies else 0.0

    st.markdown("<div style='height: 6px;'></div>", unsafe_allow_html=True)
    m1, m2 = st.columns(2)
    with m1:
        render_animated_metric("Queries", st.session_state.total_queries, accent_color="#2563EB")
    with m2:
        render_animated_metric("Latency", f"{avg_lat:.1f}ms", accent_color="#0284C7", suffix="ms")

    c_f1, c_f2 = st.columns(2)
    with c_f1:
        render_animated_metric("Helpful", st.session_state.positive_feedback, accent_color="#059669")
    with c_f2:
        render_animated_metric("Flagged", st.session_state.negative_feedback, accent_color="#DC2626")

    st.markdown("<hr style='border-color: #1E293B; margin: 1rem 0;'>", unsafe_allow_html=True)
    st.markdown(
        """
        <div style="font-size: 0.72rem; font-weight: 600; text-transform: uppercase; color: #475569;
                    letter-spacing: 0.05em; margin-bottom: 0.5rem;">
            Audit &amp; Export
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.session_state.history:
        json_data = json.dumps(st.session_state.history, indent=2)
        st.download_button(
            label="📥 Export JSON Audit",
            data=json_data,
            file_name=f"ragops_audit_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json",
            use_container_width=True,
        )

        md_lines = ["# RAGOps Policy Audit Log\n\n"]
        for item in st.session_state.history:
            md_lines.append(f"### Question: {item['q']}\n")
            md_lines.append(f"**Answer**: {item['res'].get('answer')}\n\n")
            md_lines.append(f"- **Groundedness**: {item['res'].get('groundedness', 0):.0%}\n")
            md_lines.append(f"- **Latency**: {item['res'].get('latency_ms', 0):.1f} ms\n")
            md_lines.append(f"- **Timestamp**: {item.get('timestamp', '')}\n\n---\n\n")

        st.download_button(
            label="📄 Export Markdown Report",
            data="".join(md_lines),
            file_name=f"ragops_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
            mime="text/markdown",
            use_container_width=True,
        )

    if st.button("🧹 Clear History", use_container_width=True):
        st.session_state.history = []
        st.session_state.total_queries = 0
        st.session_state.latencies = []
        st.session_state.lime_cache = {}
        st.rerun()

    st.markdown("<hr style='border-color: #1E293B; margin: 1rem 0;'>", unsafe_allow_html=True)
    st.markdown(
        """
        <div style="font-size: 0.72rem; color: #475569; text-align: center; font-family: 'JetBrains Mono', monospace;">
            RAGOps Enterprise · Minimalist UI
        </div>
        """,
        unsafe_allow_html=True,
    )
