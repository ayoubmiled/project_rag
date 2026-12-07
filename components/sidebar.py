import streamlit as st

from config import ROOT_DIR
from services.rag_service import check_ollama


PAGES = [
    "Dashboard",
    "Chat Assistant",
    "Documents",
    "Historique",
    "Paramètres",
]


def render_sidebar(settings: dict) -> tuple[str, dict]:
    settings = settings.copy()
    with st.sidebar:
        brand_icon, brand_text = st.columns([1, 4], vertical_alignment="center")
        with brand_icon:
            st.image(str(ROOT_DIR / "assets" / "assistant-icon.png"), width=56)
        with brand_text:
            st.markdown(
                '<div class="brand-copy"><strong>Assistant intelligent pour les '
                "chasseurs sous-marins</strong><br>"
                "<span>pour les chasseurs sous-marins</span></div>",
                unsafe_allow_html=True,
            )
        st.caption("Votre espace de recherche documentaire")
        st.divider()
        selected = st.radio(
            "Navigation",
            PAGES,
            label_visibility="collapsed",
            key="active_page",
        )
        st.divider()
        dark_mode = st.toggle("Mode sombre", value=settings["theme"] == "Sombre")
        settings["theme"] = "Sombre" if dark_mode else "Clair"
        is_online = check_ollama()
        status_color = "#27c48f" if is_online else "#f0a451"
        status_label = "Ollama connecté" if is_online else "Ollama hors ligne"
        st.markdown(
            f'<div class="connection"><span style="color:{status_color}">●</span> '
            f'{status_label}</div>',
            unsafe_allow_html=True,
        )
        st.caption(f"LLM · {settings['llm_model']}")
        st.caption(f"Embeddings · {settings['embedding_model']}")
        st.markdown(
            '<div class="sidebar-footer">Documents privés · index local</div>',
            unsafe_allow_html=True,
        )
    return selected, settings
