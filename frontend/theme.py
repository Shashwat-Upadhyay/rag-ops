"""Minimalist Light Grid Design System & UI Components for RAGOps (Render-inspired)."""
import html
import json

import streamlit as st
import streamlit.components.v1 as components


def inject_executive_theme():
    """Injects the minimalist light grid design system (Inter, JetBrains Mono, crisp cards)."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap');

        :root {
            color-scheme: light !important;
            --bg-canvas: #F8FAFC;
            --bg-surface: #FFFFFF;
            --bg-subtle: #F1F5F9;
            --border-hairline: #1E293B;
            --border-strong: #0F172A;
            --border-blue: #2563EB;
            --accent-primary: #2563EB;
            --accent-emerald: #059669;
            --accent-amber: #D97706;
            --accent-rose: #DC2626;
            --text-primary: #0F172A;
            --text-secondary: #334155;
            --text-muted: #475569;
            --background-color: #F8FAFC;
            --secondary-background-color: #FFFFFF;
            --text-color: #0F172A;
            --primary-color: #2563EB;
        }

        /* ── Canvas & Subtle Architectural Grid ─────────────────────────── */
        html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
            background-color: var(--bg-canvas) !important;
            color: var(--text-primary) !important;
            color-scheme: light !important;
        }
        .stApp {
            background-image:
                linear-gradient(to right, rgba(15, 23, 42, 0.045) 1px, transparent 1px),
                linear-gradient(to bottom, rgba(15, 23, 42, 0.045) 1px, transparent 1px) !important;
            background-size: 28px 28px !important;
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
            -webkit-font-smoothing: antialiased;
        }

        header[data-testid="stHeader"] {
            background: rgba(248, 250, 252, 0.92) !important;
            color: #0F172A !important;
            backdrop-filter: blur(8px);
            border-bottom: 1.5px solid #0F172A;
        }
        header[data-testid="stHeader"] * {
            color: #0F172A !important;
        }

        h1, h2, h3, h4 {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
            font-weight: 700 !important;
            letter-spacing: -0.025em !important;
            color: var(--text-primary) !important;
        }

        p, span, label, div {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            color: inherit;
        }

        [data-testid="stMarkdownContainer"],
        [data-testid="stMarkdownContainer"] p,
        [data-testid="stMarkdownContainer"] li,
        [data-testid="stWidgetLabel"] label,
        [data-testid="stWidgetLabel"] p,
        [data-testid="stCaptionContainer"],
        [data-testid="stText"] {
            color: #0F172A !important;
        }

        code, pre, .stCode {
            font-family: 'JetBrains Mono', monospace !important;
            font-size: 0.84rem !important;
        }

        /* ── Minimalist Title ───────────────────────────────────────────── */
        .gradient-heading {
            color: var(--text-primary) !important;
            font-family: 'Inter', sans-serif !important;
            font-weight: 700 !important;
            letter-spacing: -0.03em !important;
            margin: 0;
            display: inline-block;
        }

        /* ── Responsive Grid Primitives ─────────────────────────────────── */
        .grid-2 {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
            gap: 0.85rem;
            margin-bottom: 1rem;
        }
        .grid-3 {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(230px, 1fr));
            gap: 0.85rem;
            margin-bottom: 1rem;
        }
        .grid-5 {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
            gap: 0.75rem;
            margin-bottom: 1.25rem;
        }

        /* ── Surface Cards (Crisp Dark / Blue Borders) ──────────────────── */
        .aurora-card, .pro-card, .bento-card {
            background: var(--bg-surface);
            border: 1.5px solid var(--border-hairline);
            border-radius: 10px;
            padding: 1.15rem 1.35rem;
            margin-bottom: 1rem;
            box-shadow: 0 2px 4px rgba(15, 23, 42, 0.06);
            transition: border-color 0.15s ease, box-shadow 0.15s ease;
        }
        .aurora-card:hover, .pro-card:hover, .bento-card:hover {
            border-color: var(--border-blue);
            box-shadow: 0 4px 12px rgba(37, 99, 235, 0.10);
        }

        /* ── Top Telemetry Grid Strip ───────────────────────────────────── */
        .telemetry-strip {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(175px, 1fr));
            gap: 0.65rem;
            margin-bottom: 1.35rem;
        }

        .metric-chip {
            display: flex;
            flex-direction: column;
            gap: 0.25rem;
            background: var(--bg-surface);
            border: 1.5px solid var(--border-hairline);
            border-top: 3px solid var(--border-blue);
            border-radius: 8px;
            padding: 0.7rem 0.9rem;
            font-size: 0.75rem;
            color: var(--text-muted);
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.06);
        }
        .metric-chip .chip-label {
            display: flex;
            align-items: center;
            gap: 0.45rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            font-weight: 600;
            font-size: 0.68rem;
            color: var(--text-muted);
        }
        .metric-chip strong {
            color: var(--text-primary);
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.9rem;
            font-weight: 600;
        }

        .status-dot {
            width: 7px;
            height: 7px;
            border-radius: 50%;
            display: inline-block;
        }
        .status-dot.online { background: #10B981; }
        .status-dot.alert { background: #EF4444; }

        /* ── Buttons ────────────────────────────────────────────────────── */
        .stButton>button, .stDownloadButton>button {
            background: var(--bg-surface) !important;
            color: var(--text-primary) !important;
            border: 1.5px solid #1E293B !important;
            border-radius: 8px !important;
            font-family: 'Inter', sans-serif !important;
            font-weight: 500 !important;
            font-size: 0.85rem !important;
            padding: 0.48rem 0.95rem !important;
            box-shadow: 0 1px 2px rgba(15, 23, 42, 0.06) !important;
            transition: all 0.15s ease !important;
        }
        .stButton>button:hover, .stDownloadButton>button:hover {
            background: #EFF6FF !important;
            border-color: #2563EB !important;
            color: #1D4ED8 !important;
        }
        .stButton>button:disabled {
            opacity: 0.45 !important;
            cursor: not-allowed !important;
        }

        /* ── Query & Answer Cards ───────────────────────────────────────── */
        .msg-query {
            background: #F1F5F9;
            border: 1.5px solid #0F172A;
            border-left: 4px solid #2563EB;
            border-radius: 10px;
            padding: 0.9rem 1.15rem;
            margin: 0.75rem 0 0.5rem 0;
        }

        .msg-answer {
            background: var(--bg-surface);
            border: 1.5px solid #0F172A;
            border-radius: 10px;
            padding: 1.15rem 1.35rem;
            margin: 0 0 0.75rem 0;
            box-shadow: 0 2px 4px rgba(15, 23, 42, 0.06);
        }

        /* ── Native Streamlit Borders & Light-Lock Overrides ────────────── */
        [data-testid="stVerticalBlockBorderWrapper"] {
            border: 1.5px solid #1E293B !important;
            border-radius: 10px !important;
            background: #FFFFFF !important;
            color: #0F172A !important;
        }
        [data-testid="stExpander"] details,
        [data-testid="stExpander"] summary {
            background: #FFFFFF !important;
            background-color: #FFFFFF !important;
            color: #0F172A !important;
        }
        [data-testid="stExpander"] details {
            border: 1.5px solid #1E293B !important;
            border-radius: 8px !important;
        }
        [data-testid="stExpander"] summary *,
        [data-testid="stExpander"] summary p,
        [data-testid="stExpander"] summary span {
            color: #0F172A !important;
            font-weight: 600 !important;
        }
        [data-testid="stExpander"] summary svg {
            fill: #0F172A !important;
            color: #0F172A !important;
        }
        [data-testid="stFileUploaderDropzone"] {
            border: 1.5px dashed #2563EB !important;
            border-radius: 10px !important;
            background: #FFFFFF !important;
            color: #0F172A !important;
        }
        [data-testid="stFileUploaderDropzone"] * {
            color: #0F172A !important;
        }
        [data-baseweb="input"],
        [data-baseweb="base-input"],
        [data-baseweb="input"] > div,
        [data-baseweb="base-input"] > div {
            background: #FFFFFF !important;
            background-color: #FFFFFF !important;
            color: #0F172A !important;
            border-radius: 8px !important;
        }
        [data-baseweb="input"], [data-baseweb="base-input"] {
            border: 1.5px solid #1E293B !important;
        }
        [data-baseweb="input"] input,
        [data-baseweb="base-input"] input,
        [data-baseweb="textarea"] textarea {
            background: #FFFFFF !important;
            color: #0F172A !important;
            -webkit-text-fill-color: #0F172A !important;
        }

        /* ── Groundedness & Mode Pills ──────────────────────────────────── */
        .badge-verified, .badge-warning, .badge-refusal, .badge-mode {
            display: inline-flex;
            align-items: center;
            gap: 5px;
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.74rem;
            font-weight: 600;
            padding: 3px 9px;
            border-radius: 6px;
        }
        .badge-verified {
            background: #ECFDF5;
            border: 1.5px solid #059669;
            color: #065F46;
        }
        .badge-warning {
            background: #FFFBEB;
            border: 1.5px solid #D97706;
            color: #92400E;
        }
        .badge-refusal {
            background: #FEF2F2;
            border: 1.5px solid #DC2626;
            color: #991B1B;
        }
        .badge-mode {
            background: #EFF6FF;
            border: 1.5px solid #2563EB;
            color: #1E40AF;
        }

        /* ── Evidence Grid Cards ────────────────────────────────────────── */
        .chunk-card {
            background: var(--bg-surface);
            border: 1.5px solid #1E293B;
            border-radius: 8px;
            padding: 0.9rem 1rem;
            font-size: 0.88rem;
            line-height: 1.5;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            height: 100%;
            box-sizing: border-box;
        }
        .chunk-card:hover {
            border-color: #2563EB;
        }

        /* ── Chat Input Dock & Tabs (Light-Locked) ─────────────────────── */
        [data-testid="stBottom"],
        [data-testid="stBottom"] > div,
        [data-testid="stBottomBlockContainer"] {
            background: rgba(248, 250, 252, 0.96) !important;
            background-color: #F8FAFC !important;
        }
        [data-testid="stChatInput"],
        [data-testid="stChatInput"] > div,
        [data-testid="stChatInput"] [data-baseweb="textarea"],
        [data-testid="stChatInput"] [data-baseweb="base-input"] {
            background: #FFFFFF !important;
            background-color: #FFFFFF !important;
            color: #0F172A !important;
        }
        [data-testid="stChatInput"] {
            border: 1.5px solid #0F172A !important;
            border-radius: 10px !important;
            box-shadow: 0 2px 6px rgba(15, 23, 42, 0.06) !important;
        }
        [data-testid="stChatInput"] textarea {
            background: #FFFFFF !important;
            background-color: #FFFFFF !important;
            color: #0F172A !important;
            -webkit-text-fill-color: #0F172A !important;
            caret-color: #2563EB !important;
        }
        [data-testid="stChatInput"] textarea::placeholder {
            color: #64748B !important;
            -webkit-text-fill-color: #64748B !important;
            opacity: 1 !important;
        }
        [data-testid="stChatInputSubmitButton"] {
            background: #2563EB !important;
            color: #FFFFFF !important;
            border-radius: 8px !important;
        }
        [data-testid="stChatInputSubmitButton"] svg {
            fill: #FFFFFF !important;
            color: #FFFFFF !important;
        }
        [data-testid="stChatInput"]:focus-within {
            border-color: #2563EB !important;
            box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.16) !important;
        }

        .stTabs [data-baseweb="tab-list"] {
            gap: 4px;
            border-bottom: 1.5px solid #1E293B;
            background-color: transparent;
        }
        .stTabs [data-baseweb="tab"] {
            font-family: 'Inter', sans-serif !important;
            font-weight: 500 !important;
            font-size: 0.86rem !important;
            color: #334155 !important;
            padding: 8px 14px !important;
        }
        .stTabs [data-baseweb="tab"] p,
        .stTabs [data-baseweb="tab"] span {
            color: inherit !important;
        }
        .stTabs [aria-selected="true"] {
            color: #2563EB !important;
            font-weight: 600 !important;
            border-bottom: 2.5px solid #2563EB !important;
        }

        /* ── Sidebar (Light-Locked Text & Nav Links) ───────────────────── */
        section[data-testid="stSidebar"],
        section[data-testid="stSidebar"] > div {
            background: #FFFFFF !important;
            background-color: #FFFFFF !important;
            color: #0F172A !important;
        }
        section[data-testid="stSidebar"] {
            border-right: 1.5px solid #0F172A !important;
        }
        section[data-testid="stSidebar"] p,
        section[data-testid="stSidebar"] span,
        section[data-testid="stSidebar"] label,
        section[data-testid="stSidebar"] a,
        [data-testid="stSidebarNav"] a,
        [data-testid="stSidebarNav"] a span,
        [data-testid="stSidebarNav"] li div {
            color: #0F172A !important;
        }
        [data-testid="stSidebarNav"] a[aria-current="page"] {
            background: #EFF6FF !important;
            border: 1px solid #2563EB !important;
            border-radius: 8px !important;
        }
        [data-testid="stSidebarNav"] a[aria-current="page"] span {
            color: #1D4ED8 !important;
            font-weight: 600 !important;
        }
        [data-testid="stSidebarNav"] a:hover {
            background: #F1F5F9 !important;
            border-radius: 8px !important;
        }

        /* ── Scrollbars ─────────────────────────────────────────────────── */
        ::-webkit-scrollbar { width: 6px; height: 6px; }
        ::-webkit-scrollbar-track { background: #F1F5F9; }
        ::-webkit-scrollbar-thumb { background: #CBD5E1; border-radius: 3px; }
        ::-webkit-scrollbar-thumb:hover { background: #94A3B8; }
        </style>
        """,
        unsafe_allow_html=True,
    )


def script_literal(value) -> str:
    """Safely serialize a value for inline <script> blocks without HTML breakout."""
    return (
        json.dumps(str(value))
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("&", "\\u0026")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )


def render_audio_briefing(text: str, element_id: str):
    """Renders a minimalist voice briefing player."""
    js_text = script_literal(text)
    components.html(
        f"""
        <style>
            @keyframes pulse-wave {{
                0%   {{ height: 4px; }}
                50%  {{ height: 14px; }}
                100% {{ height: 4px; }}
            }}
            .wave-bar {{
                display: inline-block;
                width: 3px;
                height: 4px;
                background: #4F46E5;
                border-radius: 2px;
                margin: 0 1px;
            }}
            .active-wave .w1 {{ animation: pulse-wave 0.6s infinite ease-in-out; }}
            .active-wave .w2 {{ animation: pulse-wave 0.8s infinite ease-in-out 0.2s; }}
            .active-wave .w3 {{ animation: pulse-wave 0.5s infinite ease-in-out 0.4s; }}
            .active-wave .w4 {{ animation: pulse-wave 0.7s infinite ease-in-out 0.1s; }}
        </style>
        <div style="display: flex; align-items: center; gap: 10px; margin-top: 2px;">
            <button id="btn-{element_id}" onclick="toggleVoice('{element_id}')" style="
                display: inline-flex;
                align-items: center;
                gap: 7px;
                background: #FFFFFF;
                border: 1.5px solid #1E293B;
                color: #0F172A;
                padding: 5px 12px;
                border-radius: 7px;
                font-family: 'Inter', sans-serif;
                font-size: 12px;
                font-weight: 500;
                cursor: pointer;
                box-shadow: 0 1px 2px rgba(15, 23, 42, 0.06);
            ">
                <span id="icon-{element_id}" style="color: #4F46E5;">▶</span>
                <span id="label-{element_id}">Listen to answer</span>
            </button>
            <div id="wave-{element_id}" style="display: none; height: 14px; align-items: center;">
                <span class="wave-bar w1"></span>
                <span class="wave-bar w2"></span>
                <span class="wave-bar w3"></span>
                <span class="wave-bar w4"></span>
            </div>
        </div>
        <script>
            function toggleVoice(id) {{
                if (!('speechSynthesis' in window)) return;
                const icon = document.getElementById('icon-' + id);
                const label = document.getElementById('label-' + id);
                const wave = document.getElementById('wave-' + id);

                if (window.speechSynthesis.speaking) {{
                    window.speechSynthesis.cancel();
                    icon.innerText = '▶';
                    icon.style.color = '#4F46E5';
                    label.innerText = 'Listen to answer';
                    wave.style.display = 'none';
                    wave.classList.remove('active-wave');
                    return;
                }}

                const u = new SpeechSynthesisUtterance({js_text});
                u.rate = 1.0;
                u.pitch = 1.0;
                u.onstart = () => {{
                    icon.innerText = '⏸';
                    icon.style.color = '#DC2626';
                    label.innerText = 'Playing... (click to stop)';
                    wave.style.display = 'flex';
                    wave.classList.add('active-wave');
                }};
                u.onend = u.onerror = () => {{
                    icon.innerText = '▶';
                    icon.style.color = '#4F46E5';
                    label.innerText = 'Listen to answer';
                    wave.style.display = 'none';
                    wave.classList.remove('active-wave');
                }};
                window.speechSynthesis.speak(u);
            }}
        </script>
        """,
        height=40,
    )


def render_token_influence_heatmap(terms: list[dict]):
    """Renders minimalist token importance pills in a clean light container."""
    if not terms:
        return

    chips_html = []
    for t in terms:
        word = html.escape(str(t.get("term", "")))
        weight = float(t.get("weight", 0.0))
        is_pos = weight >= 0
        bg = "#ECFDF5" if is_pos else "#FEF2F2"
        border = "#A7F3D0" if is_pos else "#FECACA"
        color = "#065F46" if is_pos else "#991B1B"
        sign = "+" if is_pos else ""

        chips_html.append(
            f"""
            <span style="
                display: inline-flex;
                align-items: center;
                gap: 5px;
                background: {bg};
                border: 1px solid {border};
                color: {color};
                padding: 3px 9px;
                border-radius: 6px;
                font-family: 'JetBrains Mono', monospace;
                font-size: 0.8rem;
            ">
                <strong>{word}</strong> <span style="opacity: 0.78; font-size: 0.72rem;">{sign}{weight:.3f}</span>
            </span>
            """
        )

    st.markdown(
        f"""
        <div style="background: #FFFFFF; border: 1.5px solid #1E293B;
                    border-radius: 8px; padding: 0.85rem 1rem; margin-top: 0.5rem;">
            <div style="font-size: 0.74rem; font-weight: 600; text-transform: uppercase;
                        color: #475569; margin-bottom: 0.45rem; letter-spacing: 0.05em;">
                Query Token Influence (LIME Surrogate Weights)
            </div>
            <div style="display: flex; flex-wrap: wrap; gap: 6px;">
                {''.join(chips_html)}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_confetti():
    """Subtle celebration particle feedback."""
    components.html(
        """
        <script src="https://cdn.jsdelivr.net/npm/canvas-confetti@1.6.0/dist/confetti.browser.min.js"></script>
        <script>
            if (window.confetti) {
                confetti({
                    particleCount: 40,
                    spread: 60,
                    origin: { y: 0.65 },
                    colors: ['#4F46E5', '#059669', '#0EA5E9', '#F59E0B']
                });
            }
        </script>
        """,
        height=0,
    )


def render_animated_metric(
    label: str,
    value,
    accent_color: str | None = None,
    suffix: str = "",
    accent: str | None = None,
):
    """Renders a minimalist light grid KPI card."""
    color_palette = {
        "emerald": "#059669",
        "violet": "#4F46E5",
        "cyan": "#0284C7",
        "coral": "#DC2626",
        "amber": "#D97706",
        "rose": "#DC2626",
        "indigo": "#4F46E5",
    }
    raw_color = accent or accent_color or "#4F46E5"
    chosen_accent = color_palette.get(str(raw_color).lower(), raw_color)

    num_str = str(value).replace("ms", "").replace("%", "").strip()
    try:
        is_float = "." in num_str
        target_num = float(num_str)
    except ValueError:
        target_num = None

    if target_num is not None:
        precision = 1 if is_float else 0
        js_counter = f"""
        const target = {target_num};
        const duration = 600;
        const startTime = performance.now();
        function update(currentTime) {{
            const elapsed = currentTime - startTime;
            const progress = Math.min(elapsed / duration, 1);
            const ease = 1 - Math.pow(1 - progress, 3);
            const current = (target * ease).toFixed({precision});
            document.getElementById('metric-val').innerText = current + '{suffix}';
            if (progress < 1) requestAnimationFrame(update);
        }}
        requestAnimationFrame(update);
        """
    else:
        js_counter = f"document.getElementById('metric-val').innerText = {script_literal(value)};"

    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
      <meta charset="utf-8">
      <link rel="stylesheet"
            href="https://fonts.googleapis.com/css2?family=Inter:wght@500;600;700&family=JetBrains+Mono:wght@600&display=swap">
      <style>
        body {{
          margin: 0;
          padding: 0;
          background: transparent;
          font-family: 'Inter', sans-serif;
          user-select: none;
        }}
        .card {{
          background: #FFFFFF;
          border: 1.5px solid #1E293B;
          border-left: 4px solid {chosen_accent};
          border-radius: 8px;
          padding: 10px 14px;
          box-sizing: border-box;
          box-shadow: 0 1px 3px rgba(15, 23, 42, 0.06);
        }}
        .label {{
          font-size: 11px;
          text-transform: uppercase;
          letter-spacing: 0.05em;
          color: #64748B;
          font-weight: 600;
          margin-bottom: 3px;
        }}
        .value {{
          font-family: 'JetBrains Mono', monospace;
          font-size: 20px;
          font-weight: 600;
          color: #0F172A;
          letter-spacing: -0.02em;
        }}
      </style>
    </head>
    <body>
      <div class="card">
        <div class="label">{html.escape(label)}</div>
        <div class="value" id="metric-val">{html.escape(str(value))}</div>
      </div>
      <script>
        {js_counter}
      </script>
    </body>
    </html>
    """
    components.html(html_content, height=70)


def render_status_ring(is_online: bool):
    """Renders a clean minimalist light status badge."""
    color = "#059669" if is_online else "#DC2626"
    bg = "#ECFDF5" if is_online else "#FEF2F2"
    border = "#A7F3D0" if is_online else "#FECACA"
    text = "SYSTEM ONLINE" if is_online else "SYSTEM OFFLINE"
    components.html(
        f"""
        <!DOCTYPE html>
        <html>
        <head>
          <meta charset="utf-8">
          <link rel="stylesheet"
                href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@600&display=swap">
          <style>
            body {{
              margin: 0;
              padding: 0;
              background: transparent;
              display: flex;
              align-items: center;
              justify-content: flex-end;
              height: 40px;
              font-family: 'JetBrains Mono', monospace;
            }}
            .beacon-wrap {{
              display: inline-flex;
              align-items: center;
              gap: 8px;
              background: {bg};
              border: 1px solid {border};
              padding: 4px 12px;
              border-radius: 999px;
            }}
            .radar-dot {{
              width: 8px;
              height: 8px;
              background: {color};
              border-radius: 50%;
            }}
            .radar-text {{
              font-size: 11px;
              font-weight: 600;
              color: {color};
              letter-spacing: 0.05em;
            }}
          </style>
        </head>
        <body>
          <div class="beacon-wrap">
            <div class="radar-dot"></div>
            <span class="radar-text">{text}</span>
          </div>
        </body>
        </html>
        """,
        height=40,
    )


def render_mermaid_diagram(code: str, height: int = 540):
    """Renders a light-themed Mermaid.js diagram with pan & zoom controls."""
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
      <meta charset="utf-8">
      <link rel="stylesheet"
            href="https://fonts.googleapis.com/css2?family=Inter:wght@500;600&family=JetBrains+Mono:wght@500&display=swap">
      <style>
        body {{
          margin: 0;
          padding: 0;
          background: #FFFFFF;
          color: #0F172A;
          font-family: 'Inter', sans-serif;
          box-sizing: border-box;
          border: 1.5px solid #0F172A;
          border-radius: 10px;
          overflow: hidden;
          position: relative;
          height: {height}px;
          user-select: none;
        }}
        .toolbar {{
          position: absolute;
          top: 12px;
          right: 12px;
          display: flex;
          align-items: center;
          gap: 6px;
          z-index: 100;
          background: rgba(255, 255, 255, 0.96);
          border: 1.5px solid #0F172A;
          border-radius: 8px;
          padding: 4px 8px;
          box-shadow: 0 2px 8px rgba(15, 23, 42, 0.08);
        }}
        .toolbar button {{
          background: #F8FAFC;
          color: #0F172A;
          border: 1.5px solid #1E293B;
          border-radius: 6px;
          padding: 4px 10px;
          font-size: 12px;
          font-weight: 500;
          cursor: pointer;
          font-family: 'Inter', sans-serif;
        }}
        .toolbar button:hover {{
          background: #EFF6FF;
          color: #1D4ED8;
          border-color: #2563EB;
        }}
        #viewport {{
          width: 100%;
          height: 100%;
          cursor: grab;
          display: flex;
          justify-content: center;
          align-items: center;
          overflow: hidden;
        }}
        #viewport:active {{ cursor: grabbing; }}
        #container {{
          transform-origin: center center;
          transition: transform 0.05s ease-out;
          width: 100%;
          display: flex;
          justify-content: center;
        }}
        .mermaid {{
          width: 95%;
          display: flex;
          justify-content: center;
        }}
        .mermaid svg {{
          max-width: 100% !important;
          height: auto !important;
        }}
      </style>
      <script src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"></script>
      <script>
        mermaid.initialize({{
          startOnLoad: true,
          theme: 'base',
          themeVariables: {{
            background: '#FFFFFF',
            primaryColor: '#F8FAFC',
            primaryTextColor: '#0F172A',
            primaryBorderColor: '#1E293B',
            clusterBkg: '#F8FAFC',
            clusterBorder: '#1E293B',
            lineColor: '#2563EB',
            fontFamily: 'Inter, sans-serif',
            fontSize: '12px'
          }}
        }});

        let scale = 1.0, pointX = 0, pointY = 0, start = {{ x: 0, y: 0 }}, isPanning = false;
        function updateTransform() {{
          document.getElementById('container').style.transform =
            `translate(${{pointX}}px, ${{pointY}}px) scale(${{scale}})`;
        }}
        function zoom(delta) {{ scale = Math.min(Math.max(0.4, scale + delta), 2.5); updateTransform(); }}
        function resetView() {{ scale = 1.0; pointX = 0; pointY = 0; updateTransform(); }}

        window.addEventListener('DOMContentLoaded', () => {{
          const viewport = document.getElementById('viewport');
          viewport.addEventListener('mousedown', (e) => {{
            if (e.target.closest('.toolbar')) return;
            isPanning = true;
            start = {{ x: e.clientX - pointX, y: e.clientY - pointY }};
          }});
          window.addEventListener('mousemove', (e) => {{
            if (!isPanning) return;
            pointX = e.clientX - start.x;
            pointY = e.clientY - start.y;
            updateTransform();
          }});
          window.addEventListener('mouseup', () => {{ isPanning = false; }});
          viewport.addEventListener('wheel', (e) => {{
            e.preventDefault();
            zoom(e.deltaY < 0 ? 0.08 : -0.08);
          }}, {{ passive: false }});
        }});
      </script>
    </head>
    <body>
      <div class="toolbar">
        <button onclick="zoom(0.15)">+ Zoom In</button>
        <button onclick="zoom(-0.15)">- Zoom Out</button>
        <button onclick="resetView()">Reset</button>
        <span style="font-size: 11px; color: #64748B; padding: 2px 6px; font-family: 'JetBrains Mono';">
          Drag & Scroll
        </span>
      </div>
      <div id="viewport">
        <div id="container">
          <div class="mermaid">{code}</div>
        </div>
      </div>
    </body>
    </html>
    """
    components.html(html_content, height=height + 16)
