"""Page 3: System Observability & Architecture Grid (Minimalist Light UI)."""
import html
import os
import re
import sys
from pathlib import Path

_ROOT = str(Path(__file__).resolve().parent.parent.parent)
if _ROOT not in sys.path:
    sys.path.append(_ROOT)

import altair as alt  # noqa: E402
import pandas as pd  # noqa: E402
import requests  # noqa: E402
import streamlit as st  # noqa: E402
from theme import (  # noqa: E402
    inject_executive_theme,
    render_animated_metric,
    render_mermaid_diagram,
)

# ----------------- Configuration & Initialization -----------------
API = os.getenv("API_URL", "http://localhost:8000")

st.set_page_config(
    page_title="RAGOps — Observability",
    page_icon="📡",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_executive_theme()

st.markdown(
    """
    <div style="margin-bottom: 1rem;">
        <h1 class="gradient-heading" style="font-size: 1.75rem;">
            System Observability
        </h1>
        <p style="margin: 0.2rem 0 0 0; color: #475569; font-size: 0.92rem;">
            Architecture topology, live Prometheus metrics, retrieval simulator, and governance cards.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

tab_arch, tab_metrics, tab_sim, tab_cards = st.tabs([
    "Architecture",
    "Live Metrics",
    "Retrieval Sandbox",
    "Governance Cards",
])


# ----------------- Tab 1: Architecture Diagram -----------------
MLOPS_ARCHITECTURE_MERMAID = """
graph LR
    classDef storage fill:#F8FAFC,stroke:#0F172A,stroke-width:1.5px,color:#0F172A;
    classDef process fill:#EFF6FF,stroke:#2563EB,stroke-width:1.5px,color:#1E3A8A;
    classDef gate fill:#ECFDF5,stroke:#059669,stroke-width:1.5px,color:#064E3B;
    classDef monitor fill:#FEF2F2,stroke:#DC2626,stroke-width:1.5px,color:#7F1D1D;

    subgraph S1 ["1. Data & Ingestion"]
        D1["Raw Docs<br/>(.md, .pdf, .txt)"]:::storage --> D2["DVC & Registry"]:::storage
        D2 --> P1["Validate & Clean"]:::process
        P1 --> P2["Chunking"]:::process
    end

    subgraph S2 ["2. Experimentation & Gate"]
        P2 --> M1["TF-IDF / BGE / Hybrid"]:::process
        M1 --> E1["Offline Eval Suite"]:::process
        E1 --> QG{"Quality Gate<br/>Hit >= 75%"}:::gate
        QG -- Pass --> R1["MLflow Registry<br/>(production)"]:::gate
        QG -- Fail --> R2["Keep Existing Index"]:::monitor
    end

    subgraph S3 ["3. Serving"]
        R1 --> API["FastAPI :8000"]:::process
        API --> SRCH["Top-k Search"]:::process
        SRCH --> GRND["Gemini / Extractive"]:::gate
        GRND --> UI["Streamlit UI :8501"]:::storage
    end

    subgraph S4 ["4. Closed-Loop Monitoring"]
        API --> PROM["Prometheus /metrics"]:::monitor
        API --> LOGS["Query Logs (queries.jsonl)"]:::storage
        LOGS --> DRIFT{"Drift Detector /drift"}:::monitor
        DRIFT -- Drift --> RETRAIN["Airflow Retrain DAG"]:::monitor
    end

    RETRAIN -. Retrain Trigger .-> D1
"""

with tab_arch:
    st.markdown(
        """
        <div class="bento-card" style="display: flex; justify-content: space-between; align-items: center;
                                      flex-wrap: wrap; gap: 0.5rem; margin-bottom: 0.75rem;">
            <div>
                <h3 style="margin: 0 0 0.15rem 0; font-size: 1.05rem;">Closed-Loop MLOps Pipeline</h3>
                <p style="color: #64748B; font-size: 0.85rem; margin: 0;">
                    Ingestion → Evaluation &amp; Quality Gate → Serving → Drift Detection &amp; Retraining
                </p>
            </div>
            <div style="display: flex; gap: 12px; font-family: 'JetBrains Mono', monospace; font-size: 0.74rem; color: #475569;">
                <span><strong style="color: #4F46E5;">●</strong> Process</span>
                <span><strong style="color: #059669;">●</strong> Gate</span>
                <span><strong style="color: #DC2626;">●</strong> Monitoring</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    render_mermaid_diagram(MLOPS_ARCHITECTURE_MERMAID, height=520)


# ----------------- Tab 2: Live Prometheus Telemetry -----------------
with tab_metrics:
    try:
        r_metrics = requests.get(f"{API}/metrics/", timeout=5)
        if r_metrics.ok:
            raw_text = r_metrics.text

            req_matches = re.findall(
                r'ragops_requests_total\{endpoint="([^"]+)",status="([^"]+)"\}\s+([0-9.]+)', raw_text
            )
            fb_matches = re.findall(r'ragops_feedback_total\{label="([^"]+)"\}\s+([0-9.]+)', raw_text)
            ans_matches = re.findall(r'ragops_answers_total\{outcome="([^"]+)"\}\s+([0-9.]+)', raw_text)

            c_m1, c_m2 = st.columns(2)

            with c_m1:
                st.markdown("<h4 style='font-size: 0.98rem;'>Request Volume by Endpoint</h4>", unsafe_allow_html=True)
                if req_matches:
                    df_req = pd.DataFrame(req_matches, columns=["endpoint", "status", "count"])
                    df_req["count"] = df_req["count"].astype(float)

                    chart_req = (
                        alt.Chart(df_req)
                        .mark_bar(cornerRadius=4)
                        .encode(
                            x=alt.X("count:Q", title="Requests"),
                            y=alt.Y("endpoint:N", sort="-x", title="Endpoint"),
                            color=alt.Color(
                                "status:N",
                                scale=alt.Scale(domain=["ok", "error"], range=["#4F46E5", "#DC2626"]),
                            ),
                            tooltip=["endpoint", "status", "count"],
                        )
                        .properties(height=230)
                        .configure(background="transparent")
                        .configure_view(strokeWidth=0)
                        .configure_axis(labelColor="#475569", titleColor="#64748B", gridColor="#E2E8F0")
                        .configure_legend(labelColor="#475569", titleColor="#0F172A")
                    )
                    st.altair_chart(chart_req, use_container_width=True)
                else:
                    st.info("No request telemetry captured yet.")

            with c_m2:
                st.markdown("<h4 style='font-size: 0.98rem;'>Answers &amp; User Feedback</h4>", unsafe_allow_html=True)
                if ans_matches or fb_matches:
                    ans_data = [{"Metric": f"Answer: {m[0]}", "Count": float(m[1])} for m in ans_matches]
                    fb_data = [{"Metric": f"Feedback: {m[0]}", "Count": float(m[1])} for m in fb_matches]
                    df_dist = pd.DataFrame(ans_data + fb_data)

                    chart_dist = (
                        alt.Chart(df_dist)
                        .mark_bar(cornerRadius=4, color="#059669")
                        .encode(
                            x=alt.X("Count:Q", title="Observations"),
                            y=alt.Y("Metric:N", sort="-x", title="Metric"),
                            tooltip=["Metric", "Count"],
                        )
                        .properties(height=230)
                        .configure(background="transparent")
                        .configure_view(strokeWidth=0)
                        .configure_axis(labelColor="#475569", titleColor="#64748B", gridColor="#E2E8F0")
                    )
                    st.altair_chart(chart_dist, use_container_width=True)
                else:
                    st.info("No answer or feedback records yet.")

            with st.expander("Raw Prometheus Stream (/metrics/)", expanded=False):
                st.code(raw_text[:2500] + ("\n... [truncated]" if len(raw_text) > 2500 else ""), language="text")
        else:
            st.error(f"Metrics endpoint returned HTTP {r_metrics.status_code}")
    except Exception as e:
        st.error(f"Could not reach Prometheus metrics: {e}")


# ----------------- Tab 3: Retrieval Sandbox -----------------
with tab_sim:
    st.markdown(
        """
        <div class="bento-card">
            <h3 style="margin: 0 0 0.25rem 0; font-size: 1.05rem;">Retrieval Gate Simulator</h3>
            <p style="color: #64748B; font-size: 0.88rem; margin: 0;">
                Inspect top-k retrieved chunks, similarity scores, groundedness, and threshold gate decisions.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    sim_q = st.text_input("Query String", "How long is the probationary period and how long can it be extended?")

    if st.button("Run Retrieval Simulation", use_container_width=True):
        try:
            with st.spinner("Querying live index..."):
                r_sim = requests.post(f"{API}/ask", json={"question": sim_q}, timeout=30)
                if r_sim.ok:
                    res_sim = r_sim.json()
                    c1, c2, c3 = st.columns(3)
                    with c1:
                        render_animated_metric(
                            "Top Similarity", f"{res_sim.get('top_score', 0):.3f}", accent_color="#4F46E5"
                        )
                    with c2:
                        render_animated_metric(
                            "Groundedness", f"{res_sim.get('groundedness', 0):.0%}", accent_color="#0284C7", suffix="%"
                        )
                    with c3:
                        verdict = "ANSWERED" if res_sim.get("answered") else "REFUSED"
                        accent = "#059669" if res_sim.get("answered") else "#DC2626"
                        render_animated_metric("Gate Verdict", verdict, accent_color=accent)

                    sources = res_sim.get("sources", [])
                    if sources:
                        st.markdown("#### Retrieved Chunks")
                        cards_html = []
                        for s in sources:
                            score = s.get("score", 0.0)
                            score_pct = min(max(score * 100, 0), 100)
                            bar_col = "#059669" if score >= 0.65 else ("#D97706" if score >= 0.40 else "#DC2626")
                            cards_html.append(
                                f"""
                                <div class="chunk-card">
                                    <div>
                                        <div style="display: flex; justify-content: space-between; font-weight: 600;
                                                    color: #0F172A; font-size: 0.82rem; gap: 0.4rem;">
                                            <span style="word-break: break-word;">
                                                {html.escape(str(s.get('source')))} (v{s.get('doc_version', 1)})
                                            </span>
                                            <span style="color: {bar_col}; font-family: 'JetBrains Mono'; white-space: nowrap;">
                                                {score:.3f}
                                            </span>
                                        </div>
                                        <div style="background: #F1F5F9; height: 4px; border-radius: 2px;
                                                    margin: 0.45rem 0; overflow: hidden;">
                                            <div style="background: {bar_col}; width: {score_pct}%; height: 100%;"></div>
                                        </div>
                                    </div>
                                    <div style="color: #475569; font-size: 0.84rem; line-height: 1.5;">
                                        "{html.escape(str(s.get('snippet', '')))}"
                                    </div>
                                </div>
                                """
                            )
                        st.markdown(f'<div class="grid-3">{"".join(cards_html)}</div>', unsafe_allow_html=True)
                    else:
                        st.warning("No candidate chunks exceeded the minimum similarity threshold.")
                else:
                    st.error(r_sim.text)
        except Exception as e:
            st.error(f"Simulation failed: {e}")


# ----------------- Tab 4: Governance Cards -----------------
with tab_cards:
    col_m, col_d = st.columns(2)

    with col_m:
        with st.container(border=True):
            st.markdown("#### Model Card (`docs/model_card.md`)")
            model_card_path = Path(_ROOT) / "docs" / "model_card.md"
            if model_card_path.exists():
                st.markdown(model_card_path.read_text(encoding="utf-8", errors="ignore"))
            else:
                st.info("docs/model_card.md not found.")

    with col_d:
        with st.container(border=True):
            st.markdown("#### Data Card (`docs/data_card.md`)")
            data_card_path = Path(_ROOT) / "docs" / "data_card.md"
            if data_card_path.exists():
                st.markdown(data_card_path.read_text(encoding="utf-8", errors="ignore"))
            else:
                st.info("docs/data_card.md not found.")
