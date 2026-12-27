"""Recompte tout depuis les réponses brutes et rend les tableaux du README : python3 bilan.py"""

import json
import math
from collections import Counter
from pathlib import Path

from nombres import en_lettres
from regle import normaliser, verifier

ICI = Path(__file__).parent


def charger(chemin: str) -> list[dict]:
    return json.loads((ICI / chemin).read_text(encoding="utf-8"))


def resultats(dossier: str) -> list[dict]:
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted((ICI / "resultats" / dossier).glob("*.json"))]


def lire(brut: str) -> str | None:
    """Le numéro noté par le modèle. Une réponse illisible compte comme « rien noté »."""
    try:
        fiche = json.loads(brut)
    except json.JSONDecodeError:
        return None
    return normaliser(fiche.get("telephone")) if isinstance(fiche, dict) else None


def issue(vrai: str | None, note: str | None) -> str:
    if note == vrai:
        return "juste"
    return "oublié" if note is None else "faux"


def issues(appels: list[dict], resultat: dict, regle: bool = False) -> list[str]:
    """L’issue de chaque appel, dans l’ordre des appels."""
    notes = {r["id"]: lire(r["brut"]) for r in resultat["reponses"]}
    return [issue(a["telephone"], verifier(a["transcription"], notes[a["id"]]) if regle else notes[a["id"]]) for a in appels]


def marge(n: int, total: int) -> tuple[int, int]:
    """Intervalle de Wilson à 95 %, en pourcentage : ce que 120 appels permettent vraiment de dire."""
    z, p = 1.96, n / total
    centre = (p + z * z / (2 * total)) / (1 + z * z / total)
    ecart = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / (1 + z * z / total)
    return round(100 * (centre - ecart)), round(100 * (centre + ecart))


def tableau(entetes: list[str], lignes: list[list]) -> str:
    rangees = [entetes, ["---"] * len(entetes), *lignes]
    return "\n".join("| " + " | ".join(map(str, r)) + " |" for r in rangees)


def tableau_des_appels() -> str:
    appels, lignes = charger("cas.json"), []
    for r in resultats("appels"):
        avant, apres = Counter(issues(appels, r)), Counter(issues(appels, r, regle=True))
        bas, haut = marge(avant["faux"], len(appels))
        lignes.append([r["modele"], f"{avant['faux']} ({bas} à {haut} %)", avant["oublié"], avant["juste"], apres["faux"], apres["oublié"]])
    lignes.sort(key=lambda l: int(l[1].split()[0]))
    return tableau(["Sur 120 appels", "Numéros faux", "Numéros oubliés", "Fiches justes", "Faux après la règle", "À redemander après la règle"], lignes)


def tranches() -> list[dict]:
    """Pour chaque modèle : les numéros faux selon leur fin, et les cases laissées vides."""
    appels, lignes = charger("tranches.json"), []
    for r in resultats("tranches"):
        faux, vides = Counter(), 0
        for appel, sortie in zip(appels, issues(appels, r), strict=True):
            faux[appel["genre"]] += sortie == "faux"
            vides += sortie == "oublié"
        lignes.append({"modele": r["modele"], "bas": faux["fin sous 70"], "haut": faux["fin de 70 à 99"], "vides": vides})
    return sorted(lignes, key=lambda l: (l["vides"], l["bas"] + l["haut"]))


def confusions() -> list[dict]:
    """Quand seule la fin est fausse : le nombre dit, celui que le modèle a écrit, et combien de fois sur combien."""
    appels, comptes, dits = charger("tranches.json"), Counter(), Counter()
    for appel in appels:
        dits.update((appel["telephone"][6:8], appel["telephone"][8:]))
    for r in resultats("tranches"):
        for appel, reponse in zip(appels, r["reponses"], strict=True):
            vrai, note = appel["telephone"], lire(reponse["brut"])
            if note and len(note) == 10 and note[:6] == vrai[:6]:
                comptes.update((r["modele"], vrai[i : i + 2], note[i : i + 2]) for i in (6, 8) if vrai[i : i + 2] != note[i : i + 2])
    return [{"modele": m, "dit": en_lettres(int(d)), "ecrit": e, "fois": n, "sur": dits[d]} for (m, d, e), n in comptes.most_common()]


def tableau_des_tranches() -> str:
    lignes = [[l["modele"], l["bas"], l["haut"], l["vides"]] for l in tranches()]
    pire = confusions()[0]
    exemple = f"{pire['modele']} écrit {pire['ecrit']} quand on dit « {pire['dit']} », {pire['fois']} fois sur {pire['sur']}."
    return tableau(["Numéros faux sur 40", "Fin de 10 à 69", "Fin de 70 à 99", "Cases vides sur 80"], lignes) + "\n\n" + exemple


def phrase_des_passages() -> str:
    appels, passages = charger("cas.json"), resultats("passages")
    tout = [issues(appels, r) for r in passages]
    faux = [i.count("faux") for i in tout]
    instables = sum(len(set(par_appel)) > 1 for par_appel in zip(*tout, strict=True))
    return (
        f"{passages[0]['modele']} a reçu {len(passages)} fois les mêmes {len(appels)} appels : "
        f"{', '.join(map(str, faux[:-1]))} et {faux[-1]} numéros faux. "
        f"Pour {instables} appels, le résultat change d’un passage à l’autre."
    )


if __name__ == "__main__":
    print(tableau_des_appels(), tableau_des_tranches(), phrase_des_passages(), sep="\n\n")
