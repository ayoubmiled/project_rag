import streamlit as st

from config import ROOT_DIR


def render_dashboard(stats: dict, documents: list[dict], on_new_chat) -> None:
    st.markdown('<div class="eyebrow">ESPACE DE TRAVAIL</div>', unsafe_allow_html=True)
    title, icon = st.columns([5, 1])
    with title:
        st.title(
            "Bonjour, bienvenue dans votre assistant intelligent pour les chasseurs sous-marins"
        )
    with icon:
        st.image(str(ROOT_DIR / "assets" / "assistant-icon.png"), width=112)
    st.markdown(
        "Interrogez vos documents et retrouvez des réponses **ancrées dans leurs sources**."
    )
    if st.button("＋  Commencer une conversation", type="primary"):
        on_new_chat()

    st.markdown("<div class='section-gap'></div>", unsafe_allow_html=True)
    metrics = st.columns(4)
    values = [
        ("Documents indexés", stats["documents"], "PDF avec passages disponibles"),
        ("Chunks", stats["chunks"], "Passages vectorisés"),
        ("Questions posées", st.session_state.get("question_count", 0), "Dans l'historique"),
        ("Base vectorielle", stats["status"], "ChromaDB local"),
    ]
    for column, (label, value, caption) in zip(metrics, values):
        with column:
            st.markdown(
                f'<div class="metric-card"><div class="metric-label">{label}</div>'
                f'<div class="metric-value">{value}</div>'
                f'<div class="metric-caption">{caption}</div></div>',
                unsafe_allow_html=True,
            )

    st.markdown("### Documents récents")
    if not documents:
        st.markdown(
            '<div class="empty-state"><div class="empty-icon">▤</div>'
            '<strong>Votre espace est prêt</strong><br>'
            'Ajoutez un PDF pour commencer à explorer son contenu.</div>',
            unsafe_allow_html=True,
        )
    else:
        for document in documents[:5]:
            status = document.get("status", "Uploaded")
            st.markdown(
                f'<div class="document-row"><span class="file-icon">PDF</span>'
                f'<div class="document-meta"><strong>{document["display_name"]}</strong>'
                f'<small>{document.get("chunks", 0)} chunks · '
                f'{document.get("added_at", "")[:10]}</small></div>'
                f'<span class="status-pill">{status}</span></div>',
                unsafe_allow_html=True,
            )
