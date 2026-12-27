"""Les nombres de 0 à 99 en français, dans les deux sens."""

_UNITES = "zéro un deux trois quatre cinq six sept huit neuf dix onze douze treize quatorze quinze seize dix-sept dix-huit dix-neuf".split()
_DIZAINES = {20: "vingt", 30: "trente", 40: "quarante", 50: "cinquante", 60: "soixante", 80: "quatre-vingt"}


def en_lettres(n: int) -> str:
    """74 → « soixante-quatorze », 81 → « quatre-vingt-un »."""
    if n < 20:
        return _UNITES[n]
    base = max(d for d in _DIZAINES if d <= n)
    reste = n - base
    if reste == 0:
        return "quatre-vingts" if base == 80 else _DIZAINES[base]
    if reste in (1, 11) and base != 80:
        return f"{_DIZAINES[base]} et {_UNITES[reste]}"
    return f"{_DIZAINES[base]}-{_UNITES[reste]}"


def dicter(numero: str) -> str:
    """« 0639987412 » → « zéro six, trente-neuf, quatre-vingt-dix-huit, soixante-quatorze, douze »."""
    paires = [numero[i : i + 2] for i in range(0, len(numero), 2)]
    return ", ".join(f"zéro {en_lettres(int(p[1]))}" if p[0] == "0" else en_lettres(int(p)) for p in paires)
