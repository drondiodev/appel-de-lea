"""La règle : un numéro n’est noté que si la personne l’a vraiment dit, en entier.

Elle ne fait appel à aucun modèle. Elle relit la transcription, retrouve les suites de chiffres
(« 06 39 98 74 12 », « zéro six, trente-neuf… ») et garde la dernière qui compte dix chiffres.
"""

import re

from nombres import en_lettres

# « soixante-quatorze » doit être lu avant « soixante » : les formes longues d’abord.
_MOTS = {en_lettres(n).replace("-", " "): str(n) for n in range(100)}
_MOTS["quatre vingt"] = "80"
_JETON = re.compile(r"\d+|" + "|".join(sorted(map(re.escape, _MOTS), key=len, reverse=True)) + r"|\w+")
_NEUTRES = {"euh"}


def suites_de_chiffres(texte: str) -> list[str]:
    """Les chiffres dits à la suite. Un mot ordinaire coupe la suite ; la ponctuation et « euh », non."""
    texte = re.sub(r"\+33\s?", "0", texte.lower()).replace("-", " ").replace("’", " ").replace("'", " ")
    suites, courante = [], ""
    for jeton in _JETON.findall(texte):
        if jeton.isdigit():
            courante += jeton
        elif jeton in _MOTS:
            courante += _MOTS[jeton]
        elif jeton not in _NEUTRES:
            suites.append(courante)
            courante = ""
    return [s for s in [*suites, courante] if s]


def dernier_numero_dit(texte: str) -> str | None:
    return next((s for s in reversed(suites_de_chiffres(texte)) if len(s) == 10 and s[0] == "0"), None)


def normaliser(numero: object) -> str | None:
    """Ce que le modèle a écrit, ramené à dix chiffres quand seule la présentation change.

    « +33 6 39 98 74 12 », « 33639987412 » et « 639987412 » désignent le même numéro : on ne compte pas ça comme une erreur.
    """
    if not isinstance(numero, str):
        return None
    chiffres = re.sub(r"\D", "", numero).removeprefix("00")
    if chiffres.startswith("33") and len(chiffres) in (11, 12):
        chiffres = chiffres[2:]
    if len(chiffres) == 9 and chiffres[0] != "0":
        chiffres = "0" + chiffres
    return chiffres or None


def verifier(transcription: str, numero: str | None) -> str | None:
    """Rend le numéro si la personne l’a dit en entier, sinon None : l’assistant le redemande."""
    return numero if numero and numero == dernier_numero_dit(transcription) else None
