"""Rassemble toutes les réponses dans un seul fichier : c’est lui que lit la page du guide.

    python3 exporter.py > mesure.json
"""

import json
import sys

from bilan import charger, confusions, issues, lire, resultats, tranches
from regle import dernier_numero_dit


def nom_note(brut: str) -> str:
    try:
        return str(json.loads(brut).get("nom") or "")
    except json.JSONDecodeError:
        return ""


def exporter() -> dict:
    appels = charger("cas.json")
    genres = list(dict.fromkeys(a["genre"] for a in appels))
    passages = [issues(appels, r) for r in resultats("passages")]

    return {
        "genres": genres,
        "appels": [
            {
                "genre": genres.index(a["genre"]),
                "dit": a["transcription"].split("Appelant : ")[-1],
                "vrai": a["telephone"],
                "relu": dernier_numero_dit(a["transcription"]),
            }
            for a in appels
        ],
        "modeles": [{"nom": r["modele"], "notes": [lire(x["brut"]) for x in r["reponses"]]} for r in resultats("appels")],
        # La première consigne, ambiguë : ce que deux modèles en ont fait.
        "premier": [
            {
                "nom": r["modele"],
                "faux": issues(appels, r).count("faux"),
                "oublies": issues(appels, r).count("oublié"),
                "thierry": sum("thierry" in nom_note(x["brut"]).lower() for x in r["reponses"]),
            }
            for r in resultats("premier-essai")
        ],
        # Mêmes appels, même modèle, température 0,7 : ce qui change d’un passage à l’autre.
        "passages": {
            "faux": [p.count("faux") for p in passages],
            "instables": sum(len(set(par_appel)) > 1 for par_appel in zip(*passages, strict=True)),
        },
        # 80 numéros dont seule la fin change de tranche, puis la confusion la plus fréquente.
        "tranches": [{"nom": t["modele"], "bas": t["bas"], "haut": t["haut"], "vides": t["vides"]} for t in tranches()],
        "confusion": confusions()[0],
    }


if __name__ == "__main__":
    json.dump(exporter(), sys.stdout, ensure_ascii=False, separators=(",", ":"))
    print()
