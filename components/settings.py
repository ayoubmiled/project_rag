import streamlit as st

from services.rag_service import available_ollama_models
from services.settings_service import save_settings


def render_settings(settings: dict) -> dict:
    st.markdown('<div class="eyebrow">CONFIGURATION</div>', unsafe_allow_html=True)
    st.title("Paramètres")
    with st.form("rag-settings"):
        models = available_ollama_models()
        options = list(dict.fromkeys([settings["llm_model"], *models]))
        llm_model = st.selectbox(
            "Modèle LLM Ollama",
            options,
            index=options.index(settings["llm_model"]),
            help="Le modèle doit être installé dans Ollama.",
        )
        embedding_model = st.text_input(
            "Modèle d'embedding Hugging Face",
            value=settings["embedding_model"],
            help="Un index Chroma distinct est utilisé pour chaque modèle.",
        )
        top_k = st.slider("Passages finaux (Top-K)", 1, 20, int(settings["top_k"]))
        retrieval_k = st.slider(
            "Candidats de recherche",
            min_value=top_k,
            max_value=100,
            value=max(top_k, int(settings["retrieval_k"])),
        )
        temperature = st.slider(
            "Température du LLM",
            min_value=0.0,
            max_value=2.0,
            value=float(settings["temperature"]),
            step=0.1,
        )
        use_reranker = st.toggle(
            "Activer le re-ranking",
            value=bool(settings["use_reranker"]),
            help="Améliore l'ordre des résultats, mais ajoute un calcul local.",
        )
        st.caption(f"Collection vectorielle actuelle : {settings['embedding_model']}")
        save = st.form_submit_button("Enregistrer les paramètres", type="primary")

    if save:
        updated = {
            **settings,
            "llm_model": llm_model,
            "embedding_model": embedding_model.strip(),
            "top_k": top_k,
            "retrieval_k": retrieval_k,
            "temperature": temperature,
            "use_reranker": use_reranker,
        }
        try:
            save_settings(updated)
        except (OSError, ValueError) as error:
            st.error(f"Impossible d'enregistrer : {error}")
        else:
            st.session_state.settings = updated
            st.success("Paramètres enregistrés.")
            if updated["embedding_model"] != settings["embedding_model"]:
                st.info(
                    "Le nouvel embedding utilise sa propre collection. "
                    "Réindexez les PDF depuis la page Documents pour y effectuer des recherches."
                )
            st.rerun()

    if not available_ollama_models():
        st.warning("Aucun modèle Ollama détecté. Lancez Ollama et installez un modèle, par exemple qwen3:1.7b.")
