"""Soumet les 120 appels à un modèle et garde ses réponses brutes.

Marche avec tout service qui parle le format « chat completions » : llama.cpp, vLLM, Mistral…
    python3 mesure.py --url http://127.0.0.1:8080/v1 --modele "Ministral 3 3B" --sortie resultats/appels/ministral-3-3b.json
La clé, s’il en faut une, se lit dans la variable d’environnement CLE_API.
"""

import argparse
import datetime
import json
import os
import time
import urllib.request
from pathlib import Path

with open(Path(__file__).with_name("consigne.txt"), encoding="utf-8") as f:
    CONSIGNE = f.read().strip()

_TEXTE_OU_RIEN = {"type": ["string", "null"]}
FICHE = {
    "type": "object",
    "properties": {"nom": _TEXTE_OU_RIEN, "telephone": _TEXTE_OU_RIEN, "demande": _TEXTE_OU_RIEN},
    "required": ["nom", "telephone", "demande"],
    "additionalProperties": False,
}


def demander(url: str, modele: str, transcription: str, temperature: float = 0, graine: int = 1) -> str:
    corps = {
        "model": modele,
        "messages": [{"role": "system", "content": CONSIGNE}, {"role": "user", "content": transcription}],
        "temperature": temperature,
        "max_tokens": 200,
        "response_format": {"type": "json_schema", "json_schema": {"name": "fiche", "strict": True, "schema": FICHE}},
    }
    if "127.0.0.1" in url or "localhost" in url:
        corps |= {"seed": graine, "chat_template_kwargs": {"enable_thinking": False}}
    entetes = {"Content-Type": "application/json"}
    if cle := os.environ.get("CLE_API"):
        entetes["Authorization"] = f"Bearer {cle}"
    requete = urllib.request.Request(f"{url}/chat/completions", json.dumps(corps).encode(), entetes)
    with urllib.request.urlopen(requete, timeout=120) as reponse:
        return json.load(reponse)["choices"][0]["message"]["content"]


if __name__ == "__main__":
    lecteur = argparse.ArgumentParser()
    for nom in ("url", "modele", "sortie"):
        lecteur.add_argument(f"--{nom}", required=True)
    lecteur.add_argument("--fichier", default="", help="fichier du modèle, s’il est local")
    lecteur.add_argument("--cas", default="cas.json", help="les appels à soumettre")
    lecteur.add_argument("--un-sur", type=int, default=1, help="n’en soumettre qu’un sur n, pour essayer")
    lecteur.add_argument("--temperature", type=float, default=0)
    lecteur.add_argument("--graine", type=int, default=1)
    o = lecteur.parse_args()
    with open(o.cas, encoding="utf-8") as f:
        appels = json.load(f)[:: o.un_sur]
    reponses, debut = [], time.time()
    for appel in appels:
        reponses.append({"id": appel["id"], "brut": demander(o.url, o.modele, appel["transcription"], o.temperature, o.graine)})
    secondes = round(time.time() - debut, 1)
    resultat = {"modele": o.modele, "fichier": o.fichier, "date": datetime.date.today().isoformat(), "temperature": o.temperature, "secondes": secondes, "reponses": reponses}
    os.makedirs(os.path.dirname(o.sortie) or ".", exist_ok=True)
    with open(o.sortie, "w", encoding="utf-8") as f:
        json.dump(resultat, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(f"{o.modele} : {len(reponses)} appels en {secondes} s")
