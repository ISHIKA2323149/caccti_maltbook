import streamlit as st
from agent_a import run_agent_a_demo

st.set_page_config(
    page_title="CACCTI Multi-Agent Demo",
    page_icon="🛰️",
    layout="wide",
)

# =========================================================
# STYLE
# =========================================================
st.markdown("""
<style>
:root {
    --bg: #0b1020;
    --bg2: #0f172a;
    --panel: #131c2e;
    --panel2: #172235;
    --border: rgba(255,255,255,0.07);
    --text: #f8fafc;
    --muted: #9aa7bd;
    --blue: #60a5fa;
    --cyan: #22d3ee;
    --green: #22c55e;
    --red: #ef4444;
    --yellow: #f59e0b;
    --orange: #f97316;
    --purple: #8b5cf6;
}

html, body, [data-testid="stAppViewContainer"] {
    background:
        radial-gradient(circle at top left, rgba(34,211,238,0.05), transparent 28%),
        radial-gradient(circle at top right, rgba(139,92,246,0.06), transparent 30%),
        linear-gradient(180deg, #070c17 0%, #0b1020 100%);
    color: var(--text);
}

[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    max-width: 1280px;
    padding-top: 1.2rem;
    padding-bottom: 2rem;
}

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #121827 0%, #101521 100%);
    border-right: 1px solid rgba(255,255,255,0.05);
}

.hero {
    background: linear-gradient(135deg, rgba(255,255,255,0.04), rgba(255,255,255,0.018));
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 22px;
    padding: 24px 28px;
    box-shadow: 0 12px 30px rgba(0,0,0,0.22);
    margin-bottom: 16px;
}

.hero-title {
    font-size: 2.65rem;
    font-weight: 850;
    line-height: 1.05;
    color: white;
    margin-bottom: 0.5rem;
}

.hero-subtitle {
    font-size: 1rem;
    color: #b7c2d2;
    line-height: 1.6;
}

.section-card {
    background: linear-gradient(180deg, rgba(255,255,255,0.028), rgba(255,255,255,0.018));
    border: 1px solid rgba(255,255,255,0.065);
    border-radius: 18px;
    padding: 18px 18px 16px 18px;
    box-shadow: 0 8px 22px rgba(0,0,0,0.16);
    margin-bottom: 14px;
}

.section-title {
    font-size: 1.45rem;
    font-weight: 800;
    color: white;
    margin-bottom: 0.25rem;
}

.section-subtitle {
    font-size: 0.94rem;
    color: var(--muted);
    margin-bottom: 0.8rem;
}

.metric-card {
    background: linear-gradient(180deg, rgba(255,255,255,0.03), rgba(255,255,255,0.018));
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 16px;
    padding: 16px 18px;
    min-height: 92px;
}

.metric-label {
    color: #93a4bb;
    font-size: 0.83rem;
    margin-bottom: 0.25rem;
}

.metric-value {
    color: white;
    font-size: 2rem;
    font-weight: 850;
}

.flow-wrap {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    align-items: center;
}

.flow-node {
    background: #182235;
    border: 1px solid rgba(255,255,255,0.07);
    color: white;
    padding: 10px 16px;
    border-radius: 14px;
    font-weight: 700;
    font-size: 0.93rem;
    min-width: 118px;
    text-align: center;
}

.flow-arrow {
    color: #70819d;
    font-size: 1.25rem;
    font-weight: 800;
}

.vote-card {
    background: linear-gradient(180deg, rgba(255,255,255,0.028), rgba(255,255,255,0.018));
    border: 1px solid rgba(255,255,255,0.065);
    border-radius: 16px;
    padding: 16px;
    margin-bottom: 12px;
    height: auto;
}

.vote-title {
    font-size: 1.08rem;
    font-weight: 800;
    color: white;
    margin-bottom: 0.12rem;
}

.vote-cap {
    color: #98a7bc;
    font-size: 0.88rem;
    margin-bottom: 0.7rem;
}

.vote-meta {
    color: #d3d8e2;
    font-size: 0.94rem;
    line-height: 1.65;
}

.status-pill {
    display: inline-block;
    padding: 6px 10px;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 800;
    margin-bottom: 0.7rem;
    border: 1px solid rgba(255,255,255,0.06);
}

.status-agree {
    background: rgba(34,197,94,0.14);
    color: #bbf7d0;
}

.status-disagree {
    background: rgba(239,68,68,0.14);
    color: #fecaca;
}

.status-missed_deadline {
    background: rgba(245,158,11,0.14);
    color: #fde68a;
}

.status-no_reply {
    background: rgba(245,158,11,0.14);
    color: #fde68a;
}

.status-waiting {
    background: rgba(96,165,250,0.14);
    color: #bfdbfe;
}

.final-box {
    background: linear-gradient(135deg, rgba(96,165,250,0.10), rgba(34,211,238,0.05));
    border: 1px solid rgba(96,165,250,0.22);
    border-radius: 16px;
    padding: 18px 18px;
    margin-bottom: 12px;
}

.final-title {
    color: #dbeafe;
    font-size: 1.12rem;
    font-weight: 800;
    margin-bottom: 0.45rem;
}

.final-text {
    color: #d4d9e2;
    line-height: 1.65;
    font-size: 0.97rem;
}

.signal-chip {
    display: inline-block;
    padding: 6px 11px;
    border-radius: 999px;
    background: rgba(96,165,250,0.14);
    color: #dbeafe;
    margin-right: 8px;
    margin-bottom: 8px;
    font-size: 0.82rem;
    border: 1px solid rgba(96,165,250,0.18);
}

.small-muted {
    color: var(--muted);
    font-size: 0.92rem;
}

.divider-space {
    height: 1px;
    background: linear-gradient(90deg, rgba(255,255,255,0.00), rgba(255,255,255,0.08), rgba(255,255,255,0.00));
    margin: 10px 0 14px 0;
}

.stTextArea textarea {
    border-radius: 16px !important;
    background: #2a2f39 !important;
    color: white !important;
    border: 1px solid rgba(255,255,255,0.07) !important;
    min-height: 105px !important;
}

.stButton button {
    border-radius: 14px !important;
    padding: 0.65rem 1.15rem !important;
    font-weight: 780 !important;
    background: linear-gradient(135deg, #f97316, #ea580c) !important;
    color: white !important;
    border: none !important;
    box-shadow: 0 6px 18px rgba(249,115,22,0.22);
}

.stRadio label, .stSlider label {
    color: white !important;
}

div[data-testid="stExpander"] > details {
    border-radius: 14px;
    border: 1px solid rgba(255,255,255,0.07);
    background: rgba(255,255,255,0.02);
}

pre {
    white-space: pre-wrap !important;
    word-break: break-word !important;
}
</style>
""", unsafe_allow_html=True)


# =========================================================
# HELPERS
# =========================================================
def render_flow(nodes):
    html = '<div class="flow-wrap">'
    for i, node in enumerate(nodes):
        html += f'<div class="flow-node">{node}</div>'
        if i < len(nodes) - 1:
            html += '<div class="flow-arrow">→</div>'
    html += '</div>'
    st.markdown(html, unsafe_allow_html=True)


def render_status(status: str):
    safe = status.lower().replace(" ", "_")
    st.markdown(
        f'<div class="status-pill status-{safe}">{status}</div>',
        unsafe_allow_html=True
    )


def render_signals(signals):
    if not signals:
        st.markdown('<span class="signal-chip">none</span>', unsafe_allow_html=True)
        return
    html = "".join([f'<span class="signal-chip">{sig}</span>' for sig in signals])
    st.markdown(html, unsafe_allow_html=True)


# =========================================================
# SIDEBAR
# =========================================================
with st.sidebar:
    st.markdown("## Consensus Demo")
    st.write("**Remote Network:** Moltbook")
    st.write("**Remote Agent:** AgentAPrime")
    st.write("**Local Agent:** LocalAgentB")
    st.info("Keep `agent_aprime.py` running in another terminal for remote routing demos.")

    st.markdown("### Quick Test Prompts")
    if st.button("Remote demo prompt"):
        st.session_state["preset_text"] = "Please analyze this conversation for possible phishing intent"
    if st.button("Local sensitive prompt"):
        st.session_state["preset_text"] = "Please review this private bank transfer and routing number message"
    if st.button("Consensus demo prompt"):
        st.session_state["preset_text"] = "Urgent: please analyze this message for phishing, password reset, and account verification risks"

    st.markdown("### Execution Mode")
    execution_mode = st.radio(
        "Choose demo mode",
        options=["standard", "consensus"],
        format_func=lambda x: "Standard Routing" if x == "standard" else "Consensus Mode",
    )

    due_time_seconds = 8
    if execution_mode == "consensus":
        due_time_seconds = st.slider(
            "Consensus due time (seconds)",
            min_value=4,
            max_value=15,
            value=8,
            step=1,
        )


# =========================================================
# HEADER
# =========================================================
st.markdown("""
<div class="hero">
    <div class="hero-title">CACCTI Multi-Agent Demo</div>
    <div class="hero-subtitle">
        Trusted multi-agent routing with local sensitive handling, remote Moltbook communication,
        and a structured consensus workflow for specialist bot decision support.
    </div>
</div>
""", unsafe_allow_html=True)

st.markdown('<div class="divider-space"></div>', unsafe_allow_html=True)


# =========================================================
# INPUT
# =========================================================
default_message = st.session_state.get(
    "preset_text",
    "Please analyze this conversation for possible phishing intent"
)

st.markdown('<div class="section-card">', unsafe_allow_html=True)
st.markdown('<div class="section-title">Enter a message for Agent A</div>', unsafe_allow_html=True)

user_input = st.text_area("Message", value=default_message, height=110)

if execution_mode == "consensus":
    st.caption(f"Current execution mode: **consensus**")
    st.caption(f"Due time for specialist bot replies: **{due_time_seconds} seconds**")
else:
    st.caption("Current execution mode: **standard routing**")

run_clicked = st.button("Run Demo")
st.markdown('</div>', unsafe_allow_html=True)


# =========================================================
# RUN
# =========================================================
if run_clicked and user_input.strip():
    with st.spinner("Running workflow..."):
        result = run_agent_a_demo(
            message=user_input.strip(),
            execution_mode=execution_mode,
            due_time_seconds=due_time_seconds,
        )

    flow_nodes = result.get("flow_nodes", [])
    final_structured_result = result.get("final_structured_result", {})
    final_response = result.get("final_response", "Workflow completed.")
    summary = result.get("summary", "")
    route = result.get("route", "")
    why = result.get("why", "")

    # FLOW
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Execution Flow</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-subtitle">Compact pipeline visualization for the current request</div>', unsafe_allow_html=True)
    render_flow(flow_nodes)
    st.markdown('</div>', unsafe_allow_html=True)

    # STANDARD MODE
    if execution_mode == "standard":
        c1, c2 = st.columns([1, 1])

        with c1:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            st.markdown('<div class="section-title">Routing Result</div>', unsafe_allow_html=True)
            st.write(route)
            st.markdown(f'<div class="small-muted">{why}</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

        with c2:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            st.markdown('<div class="section-title">Final Response</div>', unsafe_allow_html=True)
            st.markdown(f"""
            <div class="final-box">
                <div class="final-title">System Output</div>
                <div class="final-text">{final_response}</div>
            </div>
            """, unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">Final Structured Result</div>', unsafe_allow_html=True)
        st.json(final_structured_result)
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">Demo Summary</div>', unsafe_allow_html=True)
        st.info(summary)
        st.markdown('</div>', unsafe_allow_html=True)

    # CONSENSUS MODE
    else:
        votes = result.get("specialist_votes", [])
        final_decision = result.get("final_decision", {})
        trust_scores = result.get("trust_scores", {})

        # VOTES
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">Specialist Votes</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-subtitle">Each specialist bot is counted only if it finishes before the deadline.</div>', unsafe_allow_html=True)

        cols = st.columns(2)
        for idx, vote in enumerate(votes):
            with cols[idx % 2]:
                st.markdown('<div class="vote-card">', unsafe_allow_html=True)
                st.markdown(f'<div class="vote-title">{vote["bot_name"]}</div>', unsafe_allow_html=True)
                st.markdown(f'<div class="vote-cap">{vote["capability"]}</div>', unsafe_allow_html=True)
                render_status(vote["status"])
                st.markdown(f"""
                <div class="vote-meta">
                    <b>Confidence:</b> {vote['confidence']}<br>
                    <b>Trust Score:</b> {vote['trust_score']}<br>
                    <b>Weighted Score:</b> {vote.get('weighted_score', 0.0)}<br>
                    <b>Response Time:</b> {vote.get('response_seconds', 'n/a')}<br>
                    <b>Reason:</b> {vote['reason']}
                </div>
                """, unsafe_allow_html=True)
                st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)

        # DECISION METRICS
        m1, m2, m3 = st.columns(3)
        with m1:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Decision Mode</div>
                <div class="metric-value">{final_decision.get("mode", "n/a")}</div>
            </div>
            """, unsafe_allow_html=True)
        with m2:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Winning Bot</div>
                <div class="metric-value">{final_decision.get("winning_bot", "n/a")}</div>
            </div>
            """, unsafe_allow_html=True)
        with m3:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Agree Count</div>
                <div class="metric-value">{final_decision.get("agree_count", 0)}</div>
            </div>
            """, unsafe_allow_html=True)

        # FINAL RESPONSE
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">Final Response</div>', unsafe_allow_html=True)

        st.markdown(f"""
        <div class="final-box">
            <div class="final-title">Final Consensus Response</div>
            <div class="final-text">{final_response}</div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("### Final Structured Result")
        st.json(final_structured_result)

        st.markdown("### Signals Detected")
        render_signals(final_structured_result.get("detected_signals", []))

        with st.expander("Show full consensus decision"):
            st.json(final_decision)

        with st.expander("Show trust score table"):
            st.json(trust_scores)

        st.markdown('</div>', unsafe_allow_html=True)

        # SUMMARY
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">Demo Summary</div>', unsafe_allow_html=True)
        st.info(summary)
        st.markdown('</div>', unsafe_allow_html=True)