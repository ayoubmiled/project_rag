from datetime import datetime

import streamlit as st

from services.document_service import delete_document, index_document, list_documents, save_upload


def _format_size(size: int) -> str:
    if size < 1024 * 1024:
        return f"{size / 1024:.0f} Ko"
    return f"{size / (1024 * 1024):.1f} Mo"


def render_document_manager(embedding_model: str) -> None:
    st.markdown('<div class="eyebrow">BIBLIOTHÈQUE</div>', unsafe_allow_html=True)
    st.title("Gestion documentaire")
    st.caption("Ajoutez vos PDF, puis indexez-les pour les rendre consultables.")
    uploads = st.file_uploader(
        "Déposez vos fichiers PDF ici",
        type=["pdf"],
        accept_multiple_files=True,
        help="Les documents sont conservés dans le dossier local data/documents.",
    )
    if st.button("Enregistrer les fichiers", disabled=not uploads):
        progress = st.progress(0, text="Enregistrement des PDF…")
        for index, uploaded in enumerate(uploads, start=1):
            try:
                save_upload(uploaded.name, uploaded.getvalue())
            except (OSError, ValueError) as error:
                st.error(f"{uploaded.name} : {error}")
            progress.progress(index / len(uploads), text=f"{uploaded.name} enregistré")
        st.rerun()

    documents = list_documents(embedding_model)
    st.markdown(f"### Documents ({len(documents)})")
    if not documents:
        st.markdown(
            '<div class="empty-state"><div class="empty-icon">⇧</div>'
            '<strong>Aucun document pour le moment</strong><br>'
            'Déposez un fichier PDF ci-dessus pour commencer.</div>',
            unsafe_allow_html=True,
        )
        return

    for document in documents:
        with st.container(border=True):
            info, actions = st.columns([5, 2])
            with info:
                st.markdown(f"**📄 {document['display_name']}**")
                added = datetime.fromisoformat(document["added_at"]).astimezone()
                st.caption(
                    f"{_format_size(document['size'])} · Ajouté le "
                    f"{added.strftime('%d/%m/%Y à %H:%M')} · "
                    f"{document.get('chunks', 0)} chunks"
                )
                status = document.get("status", "Uploaded")
                st.caption(f"Statut : **{status}**")
                if document.get("error"):
                    st.warning(document["error"])
            with actions:
                if document.get("status") != "Indexed":
                    if st.button("Indexer", key=f"index-{document['file_name']}"):
                        progress = st.progress(0, text="Lecture du PDF…")
                        try:
                            progress.progress(0.25, text="Extraction et découpage…")
                            count = index_document(document["file_name"], embedding_model)
                            progress.progress(1.0, text="Indexation terminée")
                            if count:
                                st.success(f"{count} chunks indexés.")
                            else:
                                st.warning("Aucun chunk créé; le PDF est conservé.")
                            st.rerun()
                        except (OSError, ValueError, RuntimeError) as error:
                            st.error(f"Erreur pendant l'indexation : {error}")
                confirm = st.checkbox(
                    "Confirmer la suppression",
                    key=f"confirm-{document['file_name']}",
                )
                if st.button(
                    "Supprimer",
                    key=f"delete-{document['file_name']}",
                    disabled=not confirm,
                ):
                    try:
                        delete_document(document["file_name"])
                        st.success("Document et chunks associés supprimés.")
                        st.rerun()
                    except (OSError, ValueError, RuntimeError) as error:
                        st.error(f"Erreur pendant la suppression : {error}")
