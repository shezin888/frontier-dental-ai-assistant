import streamlit as st
import requests
import uuid

API_URL = "http://127.0.0.1:8000/api/chat"

st.set_page_config(
    page_title="Frontier Dental Assistant",
    page_icon="🦷",
    layout="wide",
    initial_sidebar_state="expanded"
)


if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

if "messages" not in st.session_state:
    st.session_state.messages = []

if "pending_prompt" not in st.session_state:
    st.session_state.pending_prompt = None


st.markdown(
    """
    <style>
    .stApp {
        background: #f5f7f9;
    }

    .main .block-container {
        padding-top: 1.2rem;
        padding-bottom: 2rem;
        max-width: 1200px;
    }

    /* Hide Streamlit top decoration/header/footer */
    header[data-testid="stHeader"] {
        background: transparent;
    }

    div[data-testid="stToolbar"] {
        display: none;
    }

    div[data-testid="stDecoration"] {
        display: none;
    }

    #MainMenu {
        visibility: hidden;
    }

    footer {
        visibility: hidden;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: #ffffff;
        border-right: 1px solid #dbe3e8;
    }

    section[data-testid="stSidebar"] .block-container {
        padding-top: 1.2rem;
    }

    .sidebar-card {
        background: #f8fbfc;
        border: 1px solid #dbe3e8;
        border-radius: 14px;
        padding: 14px;
        margin-bottom: 14px;
    }

    /* Header */
    .fd-header {
        background: linear-gradient(90deg, #2fc7c1 0%, #25b4b8 100%);
        border-radius: 18px;
        padding: 22px 28px;
        color: white;
        box-shadow: 0 8px 24px rgba(37, 180, 184, 0.18);
        margin-bottom: 18px;
    }

    .fd-header-title {
        font-size: 2rem;
        font-weight: 700;
        line-height: 1.2;
        margin-bottom: 6px;
    }

    .fd-header-subtitle {
        font-size: 1rem;
        opacity: 0.95;
    }

    .fd-chip-row {
        display: flex;
        gap: 10px;
        flex-wrap: wrap;
        margin-bottom: 18px;
    }

    .fd-chip {
        background: #ffffff;
        border: 1px solid #cfe5e7;
        color: #25b4b8;
        padding: 8px 14px;
        border-radius: 999px;
        font-size: 0.9rem;
        font-weight: 600;
    }

    .fd-welcome {
        background: #ffffff;
        border: 1px solid #dde6eb;
        border-radius: 16px;
        padding: 18px 20px;
        margin-bottom: 18px;
        box-shadow: 0 4px 18px rgba(0,0,0,0.03);
    }

    .fd-welcome h4 {
        margin: 0 0 8px 0;
        color: #1f2d3a;
    }

    .fd-welcome p {
        margin: 0;
        color: #5f6f7a;
    }

    div[data-testid="stChatMessage"] {
        background: transparent !important;
        border: none !important;
        padding-top: 0.2rem !important;
        padding-bottom: 0.2rem !important;
    }

    div[data-testid="stChatMessageContent"] {
        background: transparent !important;
        border: none !important;
        padding: 0 !important;
        color: #1f2d3a !important;
    }

    .msg-row {
        display: flex;
        margin: 10px 0;
    }

    .msg-row.user {
        justify-content: flex-end;
    }

    .msg-row.assistant {
        justify-content: flex-start;
    }

    .msg-bubble {
        max-width: 78%;
        padding: 14px 16px;
        border-radius: 18px;
        font-size: 0.98rem;
        line-height: 1.6;
        box-shadow: 0 4px 14px rgba(0,0,0,0.05);
        word-wrap: break-word;
        white-space: pre-wrap;
    }

    .msg-bubble.user {
        background: #25b4b8;
        color: white !important;
        border-bottom-right-radius: 6px;
    }

    .msg-bubble.assistant {
        background: #ffffff;
        color: #1f2d3a !important;
        border: 1px solid #dbe3e8;
        border-bottom-left-radius: 6px;
    }

    .msg-bubble.user p,
    .msg-bubble.user span,
    .msg-bubble.user div {
        color: white !important;
    }

    .msg-bubble.assistant p,
    .msg-bubble.assistant span,
    .msg-bubble.assistant div,
    .msg-bubble.assistant li {
        color: #1f2d3a !important;
    }

    .source-box {
        background: #f8fbfc;
        border: 1px solid #dbe3e8;
        border-radius: 12px;
        padding: 12px;
        margin-bottom: 10px;
    }

    .source-title {
        font-weight: 700;
        color: #1f2d3a;
        margin-bottom: 4px;
    }

    .source-meta {
        font-size: 0.86rem;
        color: #61707c;
        word-break: break-word;
    }

    .handoff-box {
        background: #eefbfb;
        border: 1px solid #bfe8e6;
        border-left: 5px solid #25b4b8;
        border-radius: 14px;
        padding: 14px 16px;
        margin-top: 10px;
        color: #1f2d3a;
    }

    .stButton > button {
        width: 100%;
        border-radius: 12px;
        border: 1px solid #d6e3e8;
        background: white;
        color: #1f2d3a;
        font-weight: 600;
        padding: 0.65rem 1rem;
    }

    .stButton > button:hover {
        border-color: #25b4b8;
        color: #25b4b8;
        background: #f7ffff;
    }
    
    .stButton > button[data-testid="baseButton-primary"] {
        background-color: #FF4B4B !important;
        color: white !important;
        border: none !important;
    }

    .stButton > button[data-testid="baseButton-primary"]:hover {
        background-color: #D33636 !important;
        color: white !important;
    }
        
    /* Bottom input area */
    div[data-testid="stChatInput"] {
        background: transparent !important;
        border-top: none !important;
        padding-top: 0.75rem;
    }

    div[data-testid="stChatInput"] > div {
        background: transparent !important;
    }

    div[data-testid="stChatInput"] textarea {
        background: white !important;
        color: #1f2d3a !important;
        border: 1px solid #dbe3e8 !important;
        border-radius: 14px !important;
    }

    div[data-testid="stChatInput"] textarea::placeholder {
        color: #7c8a96 !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)



with st.sidebar:
    st.markdown("## Frontier Dental")

    if st.button("🗑 End Chat", type="primary"):
        st.session_state.messages = []
        st.session_state.session_id = str(uuid.uuid4())
        st.session_state.pending_prompt = None
        st.rerun()

    st.markdown("### Quick Questions")

    if st.button("What are your shipping options?"):
        st.session_state.pending_prompt = "What are your shipping options?"

    if st.button("How can I track my order?"):
        st.session_state.pending_prompt = "How can I track my order?"

    if st.button("What is your return policy?"):
        st.session_state.pending_prompt = "What is your return policy?"

    if st.button("How do I contact support?"):
        st.session_state.pending_prompt = "How do I contact support?"


st.markdown(
    """
    <div class="fd-header">
        <div class="fd-header-title">🦷 Frontier Dental Assistant</div>
        <div class="fd-header-subtitle">
            Quick support for shipping, tracking, returns, products, and customer help.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="fd-chip-row">
        <div class="fd-chip">Shipping</div>
        <div class="fd-chip">Tracking</div>
        <div class="fd-chip">Returns</div>
        <div class="fd-chip">Products</div>
        <div class="fd-chip">Support</div>
    </div>
    """,
    unsafe_allow_html=True,
)

if not st.session_state.messages:
    st.markdown(
        """
        <div class="fd-welcome">
            <h4>Welcome</h4>
            <p>
                Ask anything about Frontier Dental support, including shipping timelines,
                order tracking, return policy, products, or how to contact the team.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_bubble(role: str, content: str):
    safe_content = content.replace("<", "&lt;").replace(">", "&gt;")
    role_class = "user" if role == "user" else "assistant"

    st.markdown(
        f"""
        <div class="msg-row {role_class}">
            <div class="msg-bubble {role_class}">{safe_content}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


for msg in st.session_state.messages:
    with st.chat_message(msg["role"], avatar="🧑" if msg["role"] == "user" else "🦷"):
        render_bubble(msg["role"], msg["content"])

        if msg["role"] == "assistant" and msg.get("sources"):
            with st.expander("Retrieved Sources"):
                for src in msg["sources"]:
                    title = src.get("title", "Untitled")
                    url = src.get("url", "No URL available")
                    distance = src.get("distance")
                    distance_text = f"distance: {distance:.4f}" if distance is not None else "distance: N/A"

                    st.markdown(
                        f"""
                        <div class="source-box">
                            <div class="source-title">{title}</div>
                            <div class="source-meta">{url}</div>
                            <div class="source-meta">{distance_text}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

        if msg["role"] == "assistant" and msg.get("handoff_required"):
            st.markdown(
                """
                <div class="handoff-box">
                    <strong>Need more help?</strong><br>
                    Our team can follow up within 24 business hours.<br><br>
                    <strong>Phone:</strong> (111) 111-1111<br>
                    <strong>Email:</strong> email@email.com
                </div>
                """,
                unsafe_allow_html=True,
            )


user_input = None

if st.session_state.pending_prompt:
    user_input = st.session_state.pending_prompt
    st.session_state.pending_prompt = None
else:
    user_input = st.chat_input("Ask about shipping, products, returns, tracking...")



if user_input:
    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    with st.chat_message("user", avatar="🧑"):
        render_bubble("user", user_input)

    payload = {
        "session_id": st.session_state.session_id,
        "user_message": user_input
    }

    with st.chat_message("assistant", avatar="🦷"):
        with st.spinner("Thinking..."):
            try:
                response = requests.post(API_URL, json=payload, timeout=60)
                response.raise_for_status()
                data = response.json()

                answer = data.get("answer", "No response received.")
                sources = data.get("sources", [])
                handoff_required = data.get("handoff_required", False)

            except Exception:
                answer = "Sorry, I couldn't connect to the backend."
                sources = []
                handoff_required = False

        render_bubble("assistant", answer)

        if sources:
            with st.expander("Retrieved Sources"):
                for src in sources:
                    title = src.get("title", "Untitled")
                    url = src.get("url", "No URL available")
                    distance = src.get("distance")
                    distance_text = f"distance: {distance:.4f}" if distance is not None else "distance: N/A"

                    st.markdown(
                        f"""
                        <div class="source-box">
                            <div class="source-title">{title}</div>
                            <div class="source-meta">{url}</div>
                            <div class="source-meta">{distance_text}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

        if handoff_required:
            st.markdown(
                """
                <div class="handoff-box">
                    <strong>Need more help?</strong><br>
                    Our team can follow up within 24 business hours.<br><br>
                    <strong>Phone:</strong> (416) 281-3681<br>
                    <strong>Email:</strong> smile@frontierdental.com
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer,
        "sources": sources,
        "handoff_required": handoff_required
    })