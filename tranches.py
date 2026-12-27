"""Un seul facteur change : les nombres dictés sont-ils plus mal compris entre 70 et 99 ?

    python3 tranches.py > tranches.json

40 numéros finissent par deux nombres sous 70, 40 par deux nombres entre 70 et 99.
Le début est tiré dans les deux mêmes tranches, qui n’ont ni soixante-dix ni quatre-vingts.
"""

import json
import random
import sys

from nombres import dicter


def fabriquer(graine: int = 7099) -> list[dict]:
    hasard, appels, pris = random.Random(graine), [], set()
    for genre, choix in [("fin sous 70", range(10, 70)), ("fin de 70 à 99", range(70, 100))] * 40:
        while True:
            numero = hasard.choice(["035301", "053649"]) + f"{hasard.choice(choix)}{hasard.choice(choix)}"
            if numero not in pris:
                break
        pris.add(numero)
        appels.append({
            "id": len(appels) + 1,
            "genre": genre,
            "transcription": "\n".join([
                "Assistant : Bonjour, vous êtes bien chez Thierry, plombier. Que puis-je noter ?",
                "Appelant : Bonjour, Léa Martin. J’ai une fuite sous l’évier, à Gerland.",
                "Assistant : À quel numéro Thierry peut-il vous rappeler ?",
                f"Appelant : C’est le {dicter(numero)}.",
            ]),
            "telephone": numero,
        })
    return appels


if __name__ == "__main__":
    json.dump(fabriquer(), sys.stdout, ensure_ascii=False, indent=1)
    print()
