# AI Document Assistant

Application RAG locale pour ajouter des PDF, les indexer dans ChromaDB et poser des questions avec des sources citées. L'interface est construite avec Streamlit; les réponses sont générées par un modèle Ollama local.

## Architecture

```text
app.py                    Application et navigation Streamlit
components/                Dashboard, chat, documents, historique, paramètres
services/                  RAG, persistance des documents, historique, paramètres
rag_loader.py              Extraction et nettoyage du texte PDF
rag_chunking.py            Découpage par article
rag_embeddings.py          Embeddings Hugging Face
rag_indexing.py             Indexation et accès à ChromaDB
rag_retrieval.py            Recherche vectorielle et re-ranking
rag_generation.py           Génération de réponse avec Ollama
data/documents/             PDF téléversés
data/*.json                 Historique, manifeste et paramètres locaux
chroma_db/                  Index vectoriel persistant
```

## Installation

Dans PowerShell, depuis le dossier du projet :

```powershell
.\NLP\Scripts\Activate.ps1
python -m pip install -r requirements.txt
ollama pull qwen3:1.7b
```

Ollama doit être lancé sur `http://localhost:11434`. Si le service n'est pas déjà actif, lancez `ollama serve` dans un autre terminal.

## Démarrage

Depuis la racine du projet :

```powershell
streamlit run app.py
```

Streamlit affiche l'adresse locale de l'application dans le terminal. Ajoutez vos fichiers dans **Documents**, puis cliquez sur **Indexer** avant de poser vos questions dans **Chat Assistant**.

## Paramètres et données

Les paramètres se règlent depuis l'onglet **Paramètres**. Les PDF téléversés restent dans `data/documents/`; leur suppression dans l'interface retire également leurs chunks de l'index. Un PDF qui ne génère aucun chunk est conservé et signalé comme erreur.

Chaque modèle d'embedding utilise sa propre collection ChromaDB. Après avoir changé de modèle, réindexez les documents depuis la page **Documents**. Les conversations, paramètres et métadonnées des documents sont enregistrés localement sous `data/`.

Les modèles d'embedding Hugging Face peuvent nécessiter un premier téléchargement. Le modèle conversationnel est exécuté localement par Ollama.
