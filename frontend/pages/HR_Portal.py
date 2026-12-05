"""Page 2: HR Policy Operations & Document Grid Console (Minimalist Light UI)."""
import html
import sys
import time
from pathlib import Path

_FRONTEND_DIR = str(Path(__file__).resolve().parent.parent)
_ROOT = str(Path(__file__).resolve().parent.parent.parent)
for _p in (_FRONTEND_DIR, _ROOT):
    if _p not in sys.path:
        sys.path.append(_p)

import streamlit as st  # noqa: E402
from api_client import API_URL as API  # noqa: E402
from api_client import delete as api_delete  # noqa: E402
from api_client import document_url  # noqa: E402
from api_client import get as api_get  # noqa: E402
from api_client import post as api_post  # noqa: E402
from theme import (  # noqa: E402
    inject_executive_theme,
    render_animated_metric,
    render_confetti,
)

# ----------------- Configuration & Initialization -----------------
st.set_page_config(
    page_title="RAGOps — HR Operations",
    page_icon="🗂️",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_executive_theme()

st.markdown(
    """
    <style>
    .auth-ok {
        margin-top: 0.5rem; padding: 0.5rem 0.75rem;
        background: #ECFDF5; border: 1.5px solid #059669;
        border-radius: 8px; text-align: center;
    }
    .auth-fail {
        margin-top: 0.5rem; padding: 0.5rem 0.75rem;
        background: #FEF2F2; border: 1.5px solid #DC2626;
        border-radius: 8px; text-align: center;
    }
    .stage-chip {
        display: inline-block;
        background: #EFF6FF;
        border: 1.5px solid #2563EB;
        color: #1E40AF;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.74rem;
        padding: 4px 9px;
        border-radius: 6px;
    }
    .doc-card {
        background: #FFFFFF;
        border: 1.5px solid #1E293B;
        border-radius: 10px;
        padding: 0.9rem 1rem;
        margin-bottom: 0.5rem;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.06);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ----------------- Header -----------------
st.markdown(
    """
    <div style="margin-bottom: 1rem;">
        <h1 class="gradient-heading" style="font-size: 1.75rem;">Policy Operations</h1>
        <p style="margin: 0.2rem 0 0 0; color: #475569; font-size: 0.92rem;">
            Upload documents, manage versions, and trigger automated pipeline evaluation &amp; promotion.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ----------------- Administrator Authentication -----------------
st.sidebar.markdown(
    """
    <div style="padding-bottom: 0.65rem; border-bottom: 1.5px solid #1E293B; margin-bottom: 0.65rem;">
        <div style="font-size: 0.7rem; font-weight: 600; color: #2563EB; text-transform: uppercase;
                    letter-spacing: 0.06em;">
            Admin Access
        </div>
        <div style="font-size: 1rem; font-weight: 700; color: #0F172A; margin-top: 2px;">
            HR Security Token
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

token = st.sidebar.text_input("HR Token", type="password", key="hr_token")
has_token = isinstance(token, str) and bool(token.strip())
headers = {"X-HR-Token": token} if has_token else {}

docs = None
auth_error = None
if has_token:
    try:
        r_docs = api_get(f"{API}/admin/documents", headers=headers, timeout=10)
        docs = r_docs.json()
        st.sidebar.markdown(
            '<div class="auth-ok"><span style="font-family:JetBrains Mono,monospace;font-size:0.76rem;'
            'color:#065F46;font-weight:600;">✓ Admin Verified</span></div>',
            unsafe_allow_html=True,
        )
    except Exception as ex:
        resp = getattr(ex, "response", None)
        status_code = getattr(resp, "status_code", None)
        if status_code == 503:
            auth_error = "HR access is not configured on the API server."
            st.sidebar.error(auth_error)
        elif status_code == 401:
            auth_error = "Invalid HR token."
            st.sidebar.error(auth_error)
        else:
            auth_error = f"Could not verify token: {ex}"
            st.sidebar.error(auth_error)
else:
    st.sidebar.caption("Enter the server HR_TOKEN to manage documents.")

is_authorized = docs is not None

# ----------------- 4-Column System Health Grid -----------------
try:
    health_info = api_get(f"{API}/health", timeout=3).json()
except Exception:
    health_info = {}

try:
    drift_info = api_get(f"{API}/drift", timeout=3).json()
except Exception:
    drift_info = {}

is_drifted = drift_info.get("drift_detected", False)
sys_state_val = "ONLINE" if health_info.get("status") == "ok" else "OFFLINE"
retriever_val = (health_info.get("retriever") or "N/A").upper()
index_ver_val = (health_info.get("index_version") or "N/A")[:8]
drift_val = "DRIFT ALERT" if is_drifted else "NOMINAL"

col1, col2, col3, col4 = st.columns(4)
with col1:
    render_animated_metric("System State", sys_state_val, accent="emerald")
with col2:
    render_animated_metric("Retriever", retriever_val, accent="violet")
with col3:
    render_animated_metric("Index Version", index_ver_val, accent="cyan")
with col4:
    render_animated_metric("Corpus Drift", drift_val, accent="coral" if is_drifted else "emerald")

st.markdown("<hr style='border-color: #1E293B; margin: 1.2rem 0;'>", unsafe_allow_html=True)


# ----------------- 2-Column Ingestion & Pipeline Grid -----------------
g_left, g_right = st.columns([1.25, 1])

with g_left:
    st.markdown("<h3 style='font-size: 1.08rem; margin-bottom: 0.5rem;'>Upload &amp; Re-index</h3>", unsafe_allow_html=True)
    files = st.file_uploader(
        "Select policy files (.pdf, .md, .txt)",
        type=["pdf", "md", "txt"],
        accept_multiple_files=True,
    )
    run_upload = st.button(
        "Ingest Documents & Run Pipeline",
        disabled=not files or not is_authorized,
        use_container_width=True,
    )

with g_right:
    st.markdown("<h3 style='font-size: 1.08rem; margin-bottom: 0.5rem;'>Automated Pipeline Stages</h3>", unsafe_allow_html=True)
    st.markdown(
        """
        <div class="bento-card" style="margin-bottom: 0;">
            <p style="color: #475569; margin: 0 0 0.7rem 0; font-size: 0.86rem; line-height: 1.5;">
                Every upload validates text quality, rebuilds candidate retrievers, checks the quality gate,
                and updates the live index only if metrics pass.
            </p>
            <div style="display: flex; flex-wrap: wrap; gap: 0.35rem; align-items: center;">
                <span class="stage-chip">1. Ingest &amp; Hash</span>
                <span class="stage-chip">2. Validate</span>
                <span class="stage-chip">3. Chunk</span>
                <span class="stage-chip">4. Train &amp; Eval</span>
                <span class="stage-chip">5. Quality Gate</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

if run_upload:
    progress_bar = st.progress(0, text="Uploading files and running pipeline...")
    for pct, msg in [
        (25, "1/4 Validating and hashing documents..."),
        (55, "2/4 Generating chunks and training candidate retrievers..."),
        (85, "3/4 Evaluating candidates against quality gate..."),
    ]:
        progress_bar.progress(pct, text=msg)
        time.sleep(0.15)

    try:
        r = api_post(
            f"{API}/admin/upload",
            headers=headers,
            timeout=600,
            files=[("files", (f.name, f.getvalue())) for f in files],
        )
        progress_bar.progress(100, text="Pipeline finished.")
        out = r.json()
        promoted = out.get("promoted", False)
        metrics = out.get("metrics", {})
        hit_rate = metrics.get("hit_rate", 0)
        saved_files = out.get("saved", [])

        if promoted:
            render_confetti()
            st.success(
                f"Quality gate passed — promoted new index ({', '.join(saved_files)}, Hit-Rate: {hit_rate:.0%})."
            )
        else:
            st.warning(
                "Files saved, but candidate failed the quality gate. Previous production index remains active."
            )
    except Exception as e:
        st.error(f"Ingestion failed: {e}")

st.markdown("<hr style='border-color: #1E293B; margin: 1.5rem 0;'>", unsafe_allow_html=True)


# ----------------- 3-Column Document Inventory Grid -----------------
st.markdown("<h3 style='font-size: 1.15rem; margin-bottom: 0.6rem;'>Document Inventory</h3>", unsafe_allow_html=True)

_EXT_ICON = {".md": "📝", ".pdf": "📕", ".txt": "📄"}


def _file_icon(filename: str) -> str:
    return _EXT_ICON.get(Path(filename).suffix.lower(), "📄")


if not has_token:
    st.info("Enter a valid HR admin token in the sidebar to manage registered documents.")
elif auth_error:
    st.error(auth_error)
elif not docs:
    st.warning("No documents currently registered.")
else:
    search_query = st.text_input("Filter documents by name or SHA-256 hash", "")

    filtered_items = [
        (k, v)
        for k, v in docs.items()
        if search_query.lower() in k.lower() or search_query.lower() in v.get("sha256", "").lower()
    ]

    for row_start in range(0, len(filtered_items), 3):
        cols = st.columns(3)
        for offset, (name, info) in enumerate(filtered_items[row_start:row_start + 3]):
            ver = info.get("version", 1)
            updated = info.get("updated_at", "")[:19].replace("T", " ")
            sha = info.get("sha256", "")[:10]
            icon = _file_icon(name)

            with cols[offset]:
                st.markdown(
                    f"""
                    <div class="doc-card">
                        <div style="display: flex; justify-content: space-between; align-items: flex-start; gap: 0.4rem;">
                            <div style="font-weight: 600; color: #0F172A; font-size: 0.88rem; word-break: break-word;">
                                {icon} {html.escape(name)}
                            </div>
                            <span style="background: #EFF6FF; border: 1.5px solid #2563EB; color: #1E40AF;
                                         padding: 1px 6px; border-radius: 5px; font-family: 'JetBrains Mono', monospace;
                                         font-size: 0.72rem; white-space: nowrap;">
                                v{ver}
                            </span>
                        </div>
                        <div style="margin-top: 0.45rem; font-family: 'JetBrains Mono', monospace;
                                    font-size: 0.72rem; color: #475569;">
                            sha256: {html.escape(sha)}<br/>
                            updated: {html.escape(updated)}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                c_view, c_del = st.columns([1.4, 1])
                with c_view:
                    raw_path = Path(_ROOT) / "data" / "raw" / name
                    if raw_path.exists():
                        with st.expander("Preview"):
                            try:
                                if raw_path.suffix.lower() == ".pdf":
                                    from ragops.documents import read_file as _read_doc
                                    content = _read_doc(raw_path)[:2500]
                                else:
                                    content = raw_path.read_text(encoding="utf-8", errors="ignore")[:2500]
                                st.text(content)
                            except Exception as ex:
                                st.caption(f"Preview unavailable: {ex}")
                with c_del:
                    if st.session_state.get("pending_delete") == name:
                        if st.button("Confirm", key=f"confirm_del_{name}", use_container_width=True):
                            try:
                                with st.spinner(f"Removing {name}..."):
                                    api_delete(document_url(name), headers=headers, timeout=600)
                                    st.session_state.pending_delete = None
                                    st.success(f"Deleted {name}.")
                                    time.sleep(0.4)
                                    st.rerun()
                            except Exception as e:
                                st.error(f"Delete failed: {e}")
                    elif st.button("Delete", key=f"del_{name}", use_container_width=True):
                        st.session_state.pending_delete = name
