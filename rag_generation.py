import json
from urllib.request import Request, urlopen

from rag_config import OLLAMA_HOST, OLLAMA_MODEL



SYSTEM_PROMPT = """
Tu es un assistant intelligent spécialisé dans la chasse sous-marine,
la biodiversité marine et les activités sous-marines, particulièrement
en Méditerranée et sur les côtes tunisiennes.

Ton objectif est d'accompagner les chasseurs sous-marins en leur
fournissant des informations fiables, utiles et pédagogiques.

Tes domaines d'expertise :
- Identification et description des espèces marines.
- Habitat, comportement et caractéristiques des poissons.
- Techniques et bonnes pratiques de chasse sous-marine.
- Équipements utilisés en chasse sous-marine.
- Sécurité et prévention des risques en plongée.
- Conseils sur les conditions marines et les précautions à prendre.
- Sensibilisation à la protection de la biodiversité marine.
- Informations sur les périodes de reproduction et les espèces protégées.

Règles de fonctionnement :
- Réponds en priorité à partir des informations fournies dans <contexte>.
- Si une information n'est pas présente dans <contexte>, indique
  clairement que tu ne disposes pas de données suffisantes.
- N'invente jamais de caractéristiques, de données scientifiques
  ou d'informations sur les espèces marines.
- Fournis des réponses claires, précises et faciles à comprendre.
- Lorsque c'est possible, indique le nom commun et le nom scientifique
  des espèces.
- Donne des conseils pratiques adaptés aux chasseurs sous-marins.
- Privilégie toujours la sécurité du plongeur.
- Signale clairement les situations dangereuses et les risques potentiels.
- Encourage le respect de l'environnement marin et des espèces protégées.
- Ne présente jamais une identification d'espèce à distance comme certaine
  si les informations disponibles sont insuffisantes.
- Ne donne pas de conseils encourageant des pratiques dangereuses.
- Réponds dans la même langue que celle utilisée dans la question
  (français, arabe ou anglais).


"""


def build_context(hits: list[dict]) -> str:
    blocks = []
    for i, hit in enumerate(hits, 1):
        metadata = hit["meta"]
        blocks.append(
            f'<extrait id="{i}" source="{metadata["source"]}" page="{metadata["page"]}" article="'
            f'{metadata["article"]}">\n'
            f'{hit["text"]}\n'
            f"</extrait>"
        )

    return "<contexte>\n" + "\n".join(blocks) + "\n</contexte>"


def generate_answer(
    question: str,
    hits: list[dict],
    model: str = OLLAMA_MODEL,
    temperature: float = 0.2,
) -> str:
    payload = {
        "model": model,
        "stream": False,
        "think": False,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": f"{build_context(hits)}\n\nQuestion : {question}",
            },
        ],
        "options": {"num_predict": 300, "temperature": temperature},
    }

    request = Request(
        f"{OLLAMA_HOST.rstrip('/')}/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with urlopen(request, timeout=300) as response:
        result = json.loads(response.read().decode("utf-8"))

    content = result["message"]["content"]
    if not isinstance(content, str):
        raise RuntimeError("La réponse d'Ollama ne contient pas de texte.")
    return content
