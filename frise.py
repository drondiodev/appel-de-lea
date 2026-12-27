"""Dessine les 120 appels de chaque modèle, sans puis avec la règle : python3 frise.py > frise.svg"""

from collections import Counter

from bilan import charger, issues, resultats

PAS, TRAIT, HAUT, RANG = 7, 4.5, 32, 46
GAUCHE, LARGEUR = 208, 1180
# La hauteur dit le résultat, la couleur ne fait que le confirmer.
HAUTEURS = {"faux": 32, "oublié": 16, "juste": 4}
COULEURS = {"faux": "#c93522", "oublié": "#131d33", "juste": "#8a92a3"}
LEGENDE = {"faux": "numéro faux", "oublié": "à redemander", "juste": "fiche juste"}


def traits(x: float, bas: float, suite: list[str]) -> list[str]:
    """Un trait par appel ; ceux qui ont la même issue forment un seul tracé."""
    formes = []
    for issue, h in HAUTEURS.items():
        trace = "".join(f"M{x + PAS * i:g} {bas - h:g}h{TRAIT}v{h}h-{TRAIT}z" for i, s in enumerate(suite) if s == issue)
        if trace:
            formes.append(f'<path d="{trace}" fill="{COULEURS[issue]}"/>')
    return formes


def texte(x: float, y: float, contenu: str, taille: int = 19, style: str = "") -> str:
    return f'<text x="{x:g}" y="{y:g}" font-size="{taille}"{style}>{contenu}</text>'


def types_d_appel(bas: float, genres: list[str]) -> list[str]:
    formes, debut = [], 0
    for genre, nombre in Counter(genres).items():
        # Sur dix appels, la place manque : le premier mot passe au-dessus des autres.
        lignes = genre.split(" ", 1) if nombre <= 10 else [genre]
        for n, ligne in enumerate(reversed(lignes)):
            formes.append(texte(GAUCHE + PAS * debut, bas - 19 * n, ligne, 16, ' fill="#4c576c"'))
        debut += nombre
    return formes


def panneau(haut: float, titre: str, rangs: list[tuple[str, list[str]]]) -> list[str]:
    faux = [suite.count("faux") for _, suite in rangs]
    appels = len(rangs[0][1])
    formes = [texte(32, haut, f"{titre} : {min(faux)} à {max(faux)} numéros faux sur {appels} appels", 27, ' font-weight="600"')]
    for n, (modele, suite) in enumerate(rangs):
        bas = haut + 72 + HAUT + RANG * n
        formes += [texte(32, bas, modele), *traits(GAUCHE, bas, suite), texte(GAUCHE + PAS * appels + 16, bas, f"{faux[n]} faux")]
    return formes


def dessiner() -> str:
    appels = charger("cas.json")
    ordre = sorted(resultats("appels"), key=lambda r: issues(appels, r).count("faux"))
    formes, x = [], 32
    for issue, nom in LEGENDE.items():
        formes += [*traits(x, 50, [issue]), texte(x + 14, 50, nom)]
        x += 40 + 10 * len(nom)
    pas = 72 + RANG * len(ordre) + 56
    for n, (titre, regle) in enumerate([("Sans la règle", False), ("Avec la règle", True)]):
        haut = 108 + pas * n
        formes += panneau(haut, titre, [(r["modele"], issues(appels, r, regle)) for r in ordre])
        formes += types_d_appel(haut + 60, [a["genre"] for a in appels])
    hauteur = 108 + pas * 2 - 40
    return "\n".join(
        [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {LARGEUR} {hauteur}" role="img" '
            'font-family="system-ui, -apple-system, Segoe UI, Helvetica, Arial, sans-serif" fill="#131d33">',
            "<title>Le numéro noté par chaque modèle sur 120 appels, sans puis avec la règle</title>",
            f'<rect width="{LARGEUR}" height="{hauteur}" fill="#f4f3ef"/>',
            *formes,
            "</svg>",
        ]
    )


if __name__ == "__main__":
    print(dessiner())
