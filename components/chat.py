from datetime import datetime, timezone

import streamlit as st

from services.history_service import new_conversation, save_conversations
from services.rag_service import answer_question


def _active_conversation() -> dict:
    conversations = st.session_state.conversations
    active_id = st.session_state.active_conversation_id
    conversation = next((item for item in conversations if item["id"] == active_id), None)
    if conversation is None:
        conversation = new_conversation()
        conversations.append(conversation)
        st.session_state.active_conversation_id = conversation["id"]
    return conversation


def _show_message(message: dict) -> None:
    with st.chat_message(message["role"]):
        if message["role"] == "assistant":
            st.markdown(message["content"])
            if message.get("sources"):
                with st.expander(f"Sources utilisées ({len(message['sources'])})"):
                    for source in message["sources"]:
                        metadata = source["meta"]
                        st.markdown(
                            f"**{metadata.get('source', 'PDF')} · "
                            f"page {metadata.get('page', '?')} · "
                            f"{metadata.get('article', 'Article non précisé')}** "
                            f"· pertinence {source['score']:.2f}"
                        )
                        st.caption(source["text"])
            with st.expander("Copier la réponse"):
                st.code(message["content"], language=None)
        else:
            st.markdown(message["content"])


def render_chat(settings: dict) -> None:
    st.markdown('<div class="eyebrow">ASSISTANT DOCUMENTAIRE</div>', unsafe_allow_html=True)
    st.title("Chat Assistant")
    conversations = st.session_state.conversations
    controls = st.columns([1, 1, 5])
    with controls[0]:
        if st.button("＋ Nouveau"):
            conversation = new_conversation()
            conversations.append(conversation)
            st.session_state.active_conversation_id = conversation["id"]
            save_conversations(conversations)
            st.rerun()
    with controls[1]:
        if st.button("Effacer la conversation"):
            conversation = _active_conversation()
            conversation["messages"] = []
            conversation["title"] = "Nouvelle conversation"
            save_conversations(conversations)
            st.rerun()

    conversation = _active_conversation()
    for message in conversation["messages"]:
        _show_message(message)

    question = st.chat_input("Posez une question sur vos documents…")
    if not question:
        if not conversation["messages"]:
            st.markdown(
                '<div class="chat-empty">Posez une question sur le contenu de vos PDF. '
                'Les réponses incluent les pages et extraits utilisés.</div>',
                unsafe_allow_html=True,
            )
        return

    conversation["messages"].append({"role": "user", "content": question})
    if conversation["title"] == "Nouvelle conversation":
        conversation["title"] = question[:72]
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"):
        with st.spinner("Recherche des passages et génération de la réponse…"):
            try:
                answer, sources = answer_question(
                    question,
                    top_k=int(settings["top_k"]),
                    retrieval_k=int(settings["retrieval_k"]),
                    embedding_model=settings["embedding_model"],
                    llm_model=settings["llm_model"],
                    temperature=float(settings["temperature"]),
                    use_reranker=bool(settings["use_reranker"]),
                )
                st.markdown(answer)
                if sources:
                    with st.expander(f"Sources utilisées ({len(sources)})"):
                        for source in sources:
                            metadata = source["meta"]
                            st.markdown(
                                f"**{metadata.get('source', 'PDF')} · "
                                f"page {metadata.get('page', '?')} · "
                                f"{metadata.get('article', 'Article non précisé')}** "
                                f"· pertinence {source['score']:.2f}"
                            )
                            st.caption(source["text"])
                with st.expander("Copier la réponse"):
                    st.code(answer, language=None)
                conversation["messages"].append({
                    "role": "assistant",
                    "content": answer,
                    "sources": sources,
                })
                now = datetime.now(timezone.utc).isoformat()
                conversation["updated_at"] = now
                st.session_state.question_count += 1
                save_conversations(conversations)
            except (OSError, ValueError, RuntimeError) as error:
                st.error(f"Le pipeline RAG a échoué : {error}")
                conversation["messages"].append({
                    "role": "assistant",
                    "content": f"Erreur du pipeline RAG : {error}",
                    "sources": [],
                })
                save_conversations(conversations)
