import streamlit as st

from config import DEFAULT_SETTINGS, ROOT_DIR
from components.chat import render_chat
from components.dashboard import render_dashboard
from components.document_manager import render_document_manager
from components.history import render_history
from components.settings import render_settings
from components.sidebar import render_sidebar
from services.document_service import get_index_stats, list_documents
from services.history_service import load_conversations, new_conversation, save_conversations
from services.settings_service import load_settings, save_settings


st.set_page_config(
    page_title="AI Document Assistant",
    page_icon=str(ROOT_DIR / "assets" / "assistant-icon.png"),
    layout="wide",
    initial_sidebar_state="expanded",
)


def apply_theme(theme: str) -> None:
    dark = theme == "Sombre"
    background = "#0e1424" if dark else "#f5f7fb"
    surface = "#161f33" if dark else "#ffffff"
    text = "#edf2ff" if dark else "#17213a"
    muted = "#9ca9c2" if dark else "#69758f"
    border = "#26324a" if dark else "#e5e9f2"
    st.markdown(
        f"""
        <style>
        :root {{
          --app-bg: {background}; --surface: {surface}; --text: {text};
          --muted: {muted}; --border: {border}; --accent: #6857e8;
        }}
        .stApp {{ background: var(--app-bg); color: var(--text); }}
        [data-testid="stSidebar"] {{ background: #10182b; }}
        [data-testid="stSidebar"] * {{ color: #e7ecfa; }}
        .block-container {{ max-width: 1280px; padding-top: 2rem; padding-bottom: 4rem; }}
        .brand-copy {{ font-size:14px; line-height:1.25; }}
        .brand-copy span {{ color:#aab5cc; font-size:12px; }}
        .sidebar-footer {{ margin-top:2rem; padding:12px; color:#98a5bf;
          border:1px solid #29334b; border-radius:12px; font-size:12px; }}
        .connection {{ font-size:13px; margin:.5rem 0 1rem; }}
        .eyebrow {{ color:#7568e8; font-weight:700; font-size:11px; letter-spacing:.14em; }}
        .metric-card {{ background:var(--surface); border:1px solid var(--border);
          border-radius:18px; padding:20px; min-height:130px;
          box-shadow:0 5px 24px rgba(20,33,66,.04); }}
        .metric-label,.metric-caption {{ color:var(--muted); font-size:13px; }}
        .metric-value {{ font-size:28px; font-weight:700; color:var(--text); margin:10px 0 2px; }}
        .empty-state {{ text-align:center; padding:42px 18px; margin-top:12px;
          border:1px dashed var(--border); border-radius:20px; background:var(--surface);
          color:var(--muted); line-height:1.8; }}
        .empty-state strong {{ color:var(--text); }}
        .empty-icon {{ font-size:32px; color:#7568e8; margin-bottom:8px; }}
        .document-row {{ display:flex; align-items:center; gap:14px; padding:14px 16px;
          margin:8px 0; border:1px solid var(--border); border-radius:14px;
          background:var(--surface); }}
        .file-icon {{ background:#eeeaff; color:#5c4ed0; border-radius:10px;
          padding:9px; font-size:11px; font-weight:700; }}
        .document-meta {{ flex:1; color:var(--text); }}
        .document-meta small {{ display:block; color:var(--muted); margin-top:4px; }}
        .status-pill {{ color:#287c64; background:#e4f7f0; border-radius:99px;
          padding:5px 10px; font-size:11px; }}
        .chat-empty {{ color:var(--muted); border:1px dashed var(--border);
          border-radius:16px; padding:22px; margin:12px 0 20px; }}
        [data-testid="stChatMessage"] {{ border-radius:16px; }}
        div.stButton > button[kind="primary"] {{ border:0; border-radius:12px;
          background:linear-gradient(135deg,#7668ef,#5848d8); }}
        div[data-testid="stFileUploader"] {{ background:var(--surface);
          border:1px dashed var(--border); border-radius:18px; padding:8px; }}
        </style>
        """,
        unsafe_allow_html=True,
    )


if "settings" not in st.session_state:
    try:
        st.session_state.settings = load_settings()
    except (OSError, ValueError) as error:
        st.error(f"Impossible de lire data/settings.json : {error}")
        st.session_state.settings = DEFAULT_SETTINGS.copy()

if "conversations" not in st.session_state:
    try:
        st.session_state.conversations = load_conversations()
    except (OSError, ValueError) as error:
        st.error(f"Impossible de lire l'historique des conversations : {error}")
        st.session_state.conversations = []
if "active_conversation_id" not in st.session_state:
    latest = st.session_state.conversations[-1] if st.session_state.conversations else new_conversation()
    if not st.session_state.conversations:
        st.session_state.conversations.append(latest)
    st.session_state.active_conversation_id = latest["id"]
if "question_count" not in st.session_state:
    st.session_state.question_count = sum(
        message["role"] == "user"
        for conversation in st.session_state.conversations
        for message in conversation.get("messages", [])
    )

apply_theme(st.session_state.settings["theme"])
page, current_settings = render_sidebar(st.session_state.settings)
if current_settings != st.session_state.settings:
    st.session_state.settings = current_settings
    try:
        save_settings(current_settings)
    except (OSError, ValueError) as error:
        st.error(f"Impossible d'enregistrer le thème : {error}")

if page == "Dashboard":
    try:
        stats = get_index_stats(st.session_state.settings["embedding_model"])
        documents = list_documents(st.session_state.settings["embedding_model"])

        def start_chat() -> None:
            conversation = new_conversation()
            st.session_state.conversations.append(conversation)
            st.session_state.active_conversation_id = conversation["id"]
            st.session_state.active_page = "Chat Assistant"
            save_conversations(st.session_state.conversations)
            st.rerun()

        render_dashboard(stats, documents, start_chat)
    except (OSError, ValueError, RuntimeError) as error:
        st.error(f"Impossible de lire la base documentaire : {error}")
elif page == "Chat Assistant":
    render_chat(st.session_state.settings)
elif page == "Documents":
    render_document_manager(st.session_state.settings["embedding_model"])
elif page == "Historique":
    render_history()
elif page == "Paramètres":
    render_settings(st.session_state.settings)
