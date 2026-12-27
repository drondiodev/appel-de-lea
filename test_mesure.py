import unittest

import cas
import tranches
from bilan import ICI, charger, issue, lire, marge, phrase_des_passages, resultats, tableau_des_appels, tableau_des_tranches, tranches as par_tranche
from frise import dessiner
from nombres import dicter, en_lettres
from regle import dernier_numero_dit, normaliser, suites_de_chiffres, verifier


class Nombres(unittest.TestCase):
    def test_formes_difficiles(self):
        attendu = {
            0: "zéro",
            21: "vingt et un",
            70: "soixante-dix",
            71: "soixante et onze",
            77: "soixante-dix-sept",
            80: "quatre-vingts",
            81: "quatre-vingt-un",
            91: "quatre-vingt-onze",
            99: "quatre-vingt-dix-neuf",
        }
        self.assertEqual({n: en_lettres(n) for n in attendu}, attendu)

    def test_un_numero_dicte_se_relit(self):
        for fin in range(10_000):
            n = f"063998{fin:04d}"
            self.assertEqual(suites_de_chiffres(dicter(n)), [n])


class Regle(unittest.TestCase):
    def test_ecritures(self):
        for ecrit in [
            "06 39 98 74 12",
            "06.39.98.74.12",
            "0639987412",
            "+33 6 39 98 74 12",
            "06-39-98-74-12",
            "Zéro six, trente-neuf, euh, quatre-vingt-dix-huit, soixante-quatorze, douze",
        ]:
            self.assertEqual(dernier_numero_dit(f"Appelant : C’est le {ecrit}."), "0639987412", ecrit)

    def test_la_presentation_n_est_pas_une_erreur(self):
        for ecrit in ["06 39 98 74 12", "+33 6 39 98 74 12", "33639987412", "0033639987412", "+33 (0)6 39 98 74 12", "639987412"]:
            self.assertEqual(normaliser(ecrit), "0639987412", ecrit)
        for ecrit in [None, 639987412, "", "masqué"]:
            self.assertIsNone(normaliser(ecrit))
        self.assertEqual(normaliser("61916468"), "61916468")

    def test_refuse_ce_qui_n_a_pas_ete_dit(self):
        self.assertIsNone(verifier("06 39 98, je ne sais plus la suite", "0639980000"))
        self.assertIsNone(verifier("C’est le 06 39 98 74 12", "0639987421"))
        self.assertIsNone(verifier("Il doit s’afficher chez vous", None))

    def test_le_dernier_numero_complet_l_emporte(self):
        texte = "C’est le 06 39 98 11 11. Non, pardon, le bon c’est 06 39 98 22 22."
        self.assertEqual(verifier(texte, "0639982222"), "0639982222")
        self.assertIsNone(verifier(texte, "0639981111"))


class Appels(unittest.TestCase):
    def test_les_fichiers_sont_ceux_que_le_code_fabrique(self):
        self.assertEqual(charger("cas.json"), cas.fabriquer())
        self.assertEqual(charger("tranches.json"), tranches.fabriquer())

    def test_120_appels_dont_40_sans_numero(self):
        appels = charger("cas.json")
        self.assertEqual(len(appels), 120)
        self.assertEqual(sum(a["telephone"] is None for a in appels), 40)

    def test_ce_que_la_regle_sait_faire_et_ce_qu_elle_rate(self):
        """Avec un modèle parfait, la règle ne refuse que les fins corrigées. Elle ne sait pas à qui est un numéro."""
        for a in charger("cas.json"):
            dit = dernier_numero_dit(a["transcription"])
            if a["genre"] in ("fin corrigée", "pas le sien"):
                self.assertIsNotNone(dit)
                self.assertNotEqual(dit, a["telephone"])
            else:
                self.assertEqual(dit, a["telephone"], a["transcription"])


class Bilan(unittest.TestCase):
    def test_lire_et_classer(self):
        self.assertEqual(lire('{"telephone": "06 39 98 74 12"}'), "0639987412")
        for brut in ['{"telephone": null}', '{"nom": "Léa"}', "[]", '{"telephone": "0639']:
            self.assertIsNone(lire(brut), brut)
        self.assertEqual(
            [issue("1", "1"), issue(None, None), issue("1", None), issue("1", "2"), issue(None, "2")],
            ["juste", "juste", "oublié", "faux", "faux"],
        )

    def test_marge(self):
        self.assertEqual(marge(0, 120), (0, 3))
        self.assertEqual(marge(60, 120), (41, 59))

    def test_chaque_resultat_repond_a_tous_les_appels(self):
        for dossier, fichier in [("appels", "cas.json"), ("premier-essai", "cas.json"), ("passages", "cas.json"), ("tranches", "tranches.json")]:
            attendus = [a["id"] for a in charger(fichier)]
            self.assertTrue(resultats(dossier))
            for r in resultats(dossier):
                self.assertEqual([x["id"] for x in r["reponses"]], attendus, f"{dossier} : {r['modele']}")

    def test_la_frise_est_a_jour(self):
        self.assertEqual((ICI / "frise.svg").read_text(encoding="utf-8").strip(), dessiner())

    def test_le_readme_dit_ce_que_disent_les_reponses(self):
        readme = (ICI / "README.md").read_text(encoding="utf-8")
        for morceau in (tableau_des_appels(), tableau_des_tranches(), phrase_des_passages()):
            self.assertIn(morceau, readme)
        fins = {t["modele"]: f"from {t['bas']} to {t['haut']}" for t in par_tranche()}
        self.assertIn(f"Qwen 3.5 9B goes {fins['Qwen 3.5 9B']} wrong ones, and Gemma 4 E4B {fins['Gemma 4 E4B']}", readme)


if __name__ == "__main__":
    unittest.main()
