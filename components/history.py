from datetime import datetime

import streamlit as st

from services.history_service import new_conversation, save_conversations


def render_history() -> None:
    st.markdown('<div class="eyebrow">ESPACE PERSONNEL</div>', unsafe_allow_html=True)
    st.title("Historique des recherches")
    conversations = sorted(
        st.session_state.conversations,
        key=lambda item: item.get("updated_at", ""),
        reverse=True,
    )
    if not conversations:
        st.info("Vos conversations apparaîtront ici après votre première question.")
        return

    for conversation in conversations:
        with st.container(border=True):
            title, action = st.columns([5, 1])
            with title:
                st.markdown(f"**{conversation['title']}**")
                timestamp = datetime.fromisoformat(
                    conversation.get("updated_at", conversation["created_at"])
                ).astimezone()
                st.caption(
                    f"{timestamp.strftime('%d/%m/%Y à %H:%M')} · "
                    f"{len(conversation['messages'])} messages"
                )
                for message in conversation["messages"][-2:]:
                    st.markdown(
                        f"**{'Vous' if message['role'] == 'user' else 'Assistant'} :** "
                        f"{message['content'][:180]}"
                    )
            with action:
                if st.button("Ouvrir", key=f"open-{conversation['id']}"):
                    st.session_state.active_conversation_id = conversation["id"]
                    st.session_state.active_page = "Chat Assistant"
                    st.rerun()
    if st.button("＋ Nouvelle conversation"):
        conversation = new_conversation()
        st.session_state.conversations.append(conversation)
        st.session_state.active_conversation_id = conversation["id"]
        save_conversations(st.session_state.conversations)
        st.session_state.active_page = "Chat Assistant"
        st.rerun()
