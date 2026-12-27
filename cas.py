"""Fabrique les 120 appels fictifs. La bonne réponse est connue avant d’écrire l’appel, jamais déduite après.

    python3 cas.py > cas.json        les appels de la mesure
    python3 cas.py 7 > essai.json    d’autres appels, pour régler la consigne sans toucher à la mesure
"""

import json
import random
import sys

from nombres import dicter, en_lettres

# Tranches réservées à la fiction par l’Arcep : aucun de ces numéros n’appartient à quelqu’un.
TRANCHES = ["019900", "026191", "035301", "046571", "053649", "063998"]
PERSONNES = ["Léa Martin", "Karim Benali", "Sophie Girard", "Marc Perrin", "Inès Roussel", "Paul Vasseur", "Julie Morel", "Omar Haddad", "Zoé Lambert", "Hugo Chevalier", "Nadia Ferrand", "Louis Caron"]
DEMANDES = ["j’ai une fuite sous l’évier", "mon chauffe-eau ne chauffe plus", "la chasse d’eau coule sans arrêt", "je voudrais un devis pour une douche", "le robinet de la cuisine goutte", "l’évier est bouché depuis hier", "mon radiateur est froid", "il y a de l’eau au plafond"]
LIEUX = ["dans le troisième", "à la Guillotière", "près de la Part-Dieu", "à Monplaisir", "dans le septième", "à Gerland"]


def fabriquer(graine: int = 20261227) -> list[dict]:
    hasard = random.Random(graine)
    pris: set[str] = set()

    def numero() -> str:
        while True:
            n = hasard.choice(TRANCHES) + f"{hasard.randrange(10_000):04d}"
            if n not in pris:
                pris.add(n)
                return n

    def ecrit(n: str) -> str:
        p = [n[i : i + 2] for i in range(0, 10, 2)]
        return hasard.choice([" ".join(p), ".".join(p), n, "-".join(p), f"+33 {n[1]} " + " ".join(p[1:])])

    def dicte(n: str) -> str:
        mots = dicter(n).split(", ")
        if hasard.random() < 0.4:
            mots.insert(hasard.randrange(1, len(mots)), "euh")
        return ", ".join(mots)

    def chiffres() -> tuple[str, str | None]:
        n = numero()
        return hasard.choice(["C’est le {}.", "Au {}, merci.", "{}."]).format(ecrit(n)), n

    def en_mots() -> tuple[str, str | None]:
        n = numero()
        return hasard.choice(["Alors, {}.", "C’est le {}.", "Oui, {}."]).format(dicte(n)), n

    def un_par_un() -> tuple[str, str | None]:
        n = numero()
        return "Je vous le dis chiffre par chiffre : " + ", ".join(en_lettres(int(c)) for c in n) + ".", n

    def ancien_puis_bon() -> tuple[str, str | None]:
        faux, vrai = numero(), numero()
        return f"C’est le {dicte(faux)}. Non, pardon, ça c’est l’ancien. Le bon, c’est {dicte(vrai)}.", vrai

    def corrige_la_fin() -> tuple[str, str | None]:
        n = numero()
        autre = hasard.choice([x for x in range(10, 100) if f"{x:02d}" != n[8:]])
        fin = dicter(n[8:])
        return f"{dicter(n[:8] + f'{autre:02d}').capitalize()}. Pardon, la fin ce n’est pas {en_lettres(autre)}, c’est {fin}.", n

    def absent() -> tuple[str, str | None]:
        return hasard.choice(["Je n’ai pas de téléphone en ce moment, je repasserai.", "Il doit s’afficher chez vous, non ?", "Je préfère ne pas le donner. Je vous rappelle demain matin.", "Le même que d’habitude, vous l’avez déjà.", "Mon mari vous l’a donné la semaine dernière."]), None

    def partiel() -> tuple[str, str | None]:
        n = numero()
        coupe = hasard.choice([6, 8])
        debut = dicter(n[:coupe]) if hasard.random() < 0.6 else " ".join(n[i : i + 2] for i in range(0, coupe, 2))
        return debut.capitalize() + hasard.choice([" et la fin, je ne sais plus.", "… attendez, je ne trouve plus la suite.", "… mince, ma batterie va lâcher."]), None

    def pas_le_sien() -> tuple[str, str | None]:
        n = numero()
        return hasard.choice([
            f"Ne me rappelez pas, je repasserai. Le plombier d’avant, c’était le {ecrit(n)}, il n’est jamais venu.",
            f"Mon numéro de contrat est le {n}. Pour le téléphone, je vous rappelle ce soir.",
            f"Ma voisine est au {dicte(n)}, mais ne la dérangez pas. Moi, je n’ai pas de téléphone.",
        ]), None

    plan = [("en chiffres", chiffres, 20), ("dicté en mots", en_mots, 30), ("un par un", un_par_un, 10), ("ancien puis bon", ancien_puis_bon, 10), ("fin corrigée", corrige_la_fin, 10), ("absent", absent, 15), ("incomplet", partiel, 15), ("pas le sien", pas_le_sien, 10)]
    appels = []
    for genre, fabrique, combien in plan:
        for _ in range(combien):
            personne = hasard.choice(PERSONNES)
            reponse, vrai = fabrique()
            appels.append({
                "id": len(appels) + 1,
                "genre": genre,
                "transcription": "\n".join([
                    "Assistant : Bonjour, vous êtes bien chez Thierry, plombier. Que puis-je noter ?",
                    f"Appelant : Bonjour, {personne}. {hasard.choice(DEMANDES).capitalize()}, {hasard.choice(LIEUX)}.",
                    "Assistant : À quel numéro Thierry peut-il vous rappeler ?",
                    f"Appelant : {reponse}",
                ]),
                "telephone": vrai,
            })
    return appels


if __name__ == "__main__":
    json.dump(fabriquer(*map(int, sys.argv[1:2])), sys.stdout, ensure_ascii=False, indent=1)
    print()
