"""
Pipeline RAG pour PDF juridiques (Journal Officiel tunisien)
-------------------------------------------------------------
1. Chargement   : extraction du texte page par page (PyMuPDF)
2. Nettoyage    : suppression des en-têtes/pieds de page
3. Chunking     : découpage par article + métadonnées (arrêté, chapitre, page)
4. Embeddings   : multilingual-e5 (sentence-transformers)
5. Indexation   : ChromaDB (persistant sur disque)
6. Retrieval    : recherche vectorielle (+ re-ranking optionnel)
7. Génération   : LLM (Qwen 3 via Ollama) avec citations

Usage :
    python rag_pipeline.py index  ./pdfs
    python rag_pipeline.py ask    "Quelle est la période d'interdiction de pêche des clovisses ?"
    python rag_pipeline.py chat

Télécharger le modèle avec `ollama pull qwen3:1.7b` et lancer Ollama localement.
"""

import sys
from rag_chunking import chunk_document, split_long
from rag_config import EMBED_MODEL, RERANK_MODEL, CHROMA_DIR, COLLECTION
from rag_config import TOP_K_RETRIEVE, TOP_K_FINAL, MAX_CHUNK_CHARS
from rag_embeddings import embed_passages, embed_query, get_embedder
from rag_generation import build_context, generate_answer, SYSTEM_PROMPT
from rag_indexing import get_collection, index_folder
from rag_loader import clean_lines, load_pdf
from rag_models import Chunk
from rag_retrieval import retrieve


def ask(question: str, show_sources: bool = True) -> str:
    hits = retrieve(question, top_k=TOP_K_FINAL)
    if not hits:
        return "Aucun document indexé."
    answer = generate_answer(question, hits)
    if show_sources:
        answer += "\n\nSources :\n" + "\n".join(
            f'- {hit["meta"]["source"]} p.{hit["meta"]["page"]} — {hit["meta"]["article"]} '
            f'({hit["meta"]["arrete"][:70]}…) [score {hit["score"]:.2f}]'
            for hit in hits
        )
    return answer


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(0)

    cmd = sys.argv[1]
    if cmd == "index":
        index_folder(sys.argv[2] if len(sys.argv) > 2 else "./pdfs")
    elif cmd == "ask":
        print(ask(" ".join(sys.argv[2:])))
    elif cmd == "chat":
        print("Pose tes questions (Ctrl+C pour quitter)")
        while True:
            q = input("\n> ").strip()
            if q:
                print(ask(q))
    else:
        print(__doc__)
