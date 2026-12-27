# L’appel de Léa

[![tests](https://github.com/drondiodev/appel-de-lea/actions/workflows/tests.yml/badge.svg)](https://github.com/drondiodev/appel-de-lea/actions/workflows/tests.yml)

Un assistant répond au téléphone pour un plombier. Six modèles d’IA lisent la transcription de l’appel et notent le numéro à rappeler. Combien de fois se trompent-ils, et qu’est-ce qu’une règle en code y change ?

Ce dépôt contient les 120 appels, la consigne, le code et **toutes les réponses brutes**. Il accompagne le guide [Comment tester un agent IA](https://prooftrack-dun.vercel.app/guides/tester-un-agent-ia).

*English summary at the bottom.*

![Une frise de 120 appels par modèle. Sans la règle, 8 à 101 numéros faux, surtout quand le numéro est dicté en mots. Avec la règle, 0 à 3.](frise.svg)

## Résultat

Le 27 décembre 2026, température 0, même consigne pour tous :

| Sur 120 appels | Numéros faux | Numéros oubliés | Fiches justes | Faux après la règle | À redemander après la règle |
| --- | --- | --- | --- | --- | --- |
| Ministral 3 8B | 8 (3 à 13 %) | 51 | 61 | 0 | 62 |
| Qwen 3.5 9B | 20 (11 à 24 %) | 0 | 100 | 0 | 26 |
| Gemma 4 E4B | 35 (22 à 38 %) | 0 | 85 | 3 | 35 |
| Qwen 3.5 4B | 45 (29 à 46 %) | 0 | 75 | 0 | 45 |
| Ministral 3 3B | 54 (36 à 54 %) | 0 | 66 | 0 | 55 |
| Llama 3.2 3B | 101 (77 à 90 %) | 0 | 19 | 3 | 71 |

- **Numéro faux** : le modèle a noté autre chose que le bon numéro. Le plombier rappellerait un inconnu.
- **Numéro oublié** : la case est restée vide alors qu’un bon numéro avait été dit.
- **Après la règle** : [`regle.py`](regle.py) ne garde un numéro que si la personne l’a dit en entier. Sinon, l’assistant le redemande.
- **À redemander** : la personne avait donné un bon numéro, mais la case est vide.
- Entre parenthèses, la marge d’erreur (Wilson, 95 %) : ce que 120 appels permettent vraiment de dire.

### Le français de 70 à 99

« Soixante-dix-huit » s’entend « 60 », « 18 ». Pour savoir si c’est bien là que les modèles butent, [`tranches.py`](tranches.py) dicte 80 autres numéros. Mêmes débuts : seuls les deux derniers nombres changent de tranche.

| Numéros faux sur 40 | Fin de 10 à 69 | Fin de 70 à 99 | Cases vides sur 80 |
| --- | --- | --- | --- |
| Qwen 3.5 9B | 2 | 23 | 0 |
| Gemma 4 E4B | 2 | 30 | 0 |
| Ministral 3 3B | 20 | 39 | 0 |
| Qwen 3.5 4B | 21 | 38 | 0 |
| Llama 3.2 3B | 40 | 40 | 0 |
| Ministral 3 8B | 0 | 0 | 80 |

Gemma 4 E4B écrit 61 quand on dit « soixante et onze », 5 fois sur 7.

### Cinq passages à température 0,7

Qwen 3.5 4B a reçu 5 fois les mêmes 120 appels : 45, 48, 41, 46 et 41 numéros faux. Pour 20 appels, le résultat change d’un passage à l’autre.

## Relancer

Python 3.11 ou plus, sans rien installer :

```sh
python3 -m unittest            # les tests des nombres, de la règle et du comptage
python3 bilan.py               # recompte tout depuis les réponses brutes
python3 frise.py > frise.svg   # redessine l’image
```

Pour mesurer un autre modèle, il suffit d’un service au format « chat completions » (llama.cpp, vLLM, ou un fournisseur en ligne) :

```sh
URL=http://127.0.0.1:8080/v1
python3 mesure.py --url $URL --modele "Mon modèle" --sortie resultats/appels/mon-modele.json
python3 mesure.py --url $URL --modele "Mon modèle" --cas tranches.json --sortie resultats/tranches/mon-modele.json
python3 bilan.py
```

S’il faut une clé, mets-la dans la variable d’environnement `CLE_API`. Pour rejouer les passages répétés, ajoute `--temperature 0.7 --graine 1`, puis change la graine.

## Comment c’est fait

- **Les appels sont fictifs.** [`cas.py`](cas.py) choisit la bonne réponse d’abord, puis écrit l’appel. Les numéros viennent des tranches que l’Arcep réserve à la fiction ([décision n° 2025-2215](https://www.arcep.fr/uploads/tx_gsavis/25-2215.pdf)) : ils n’appartiennent à personne.
- **La consigne a été réglée sur d’autres appels** (`python3 cas.py 7 > essai.json`), jamais sur les 120 de la mesure.
- **Une présentation différente n’est pas une erreur.** « +33 6 39 98 12 10 » et « 0639981210 » comptent pour le même numéro.
- **Le premier essai est gardé** dans [`resultats/premier-essai`](resultats/premier-essai). Sa consigne était ambiguë : elle parlait de « la fiche d’appel de Thierry », et un modèle a écrit Thierry, le plombier, à la place de la personne qui appelle, 120 fois sur 120. C’est en lisant les réponses que ça se voit, pas en regardant le score.

Modèles lancés avec llama.cpp 1.2.0 (commit 7b923e60a) sur un Mac M1 Pro, raisonnement désactivé :

| Modèle | Fichier | SHA-256 |
| --- | --- | --- |
| Gemma 4 E4B | [gemma-4-E4B-it-Q4_K_M.gguf](https://huggingface.co/unsloth/gemma-4-E4B-it-GGUF) | `85a896a047553e842f25297ee5b031d64ff30147d9c4af17b1e4b394cd1fab87` |
| Llama 3.2 3B | [Llama-3.2-3B-Instruct-Q4_K_M.gguf](https://huggingface.co/bartowski/Llama-3.2-3B-Instruct-GGUF) | `6c1a2b41161032677be168d354123594c0e6e67d2b9227c84f296ad037c728ff` |
| Ministral 3 3B | [Ministral-3-3B-Instruct-2512-Q4_K_M.gguf](https://huggingface.co/mistralai/Ministral-3-3B-Instruct-2512-GGUF) | `9ed150d4367e68df0ac8e1540f6ddc65b42d0ee26378329d1ecbca60f93fc5f8` |
| Ministral 3 8B | [Ministral-3-8B-Instruct-2512-Q4_K_M.gguf](https://huggingface.co/mistralai/Ministral-3-8B-Instruct-2512-GGUF) | `33e7a72cf5e6e2cfc2f2847075acc013d68bba023e35310cef86b5cf8fdca761` |
| Qwen 3.5 4B | [Qwen3.5-4B-Q4_K_M.gguf](https://huggingface.co/unsloth/Qwen3.5-4B-GGUF) | `00fe7986ff5f6b463e62455821146049db6f9313603938a70800d1fb69ef11a4` |
| Qwen 3.5 9B | [Qwen3.5-9B-Q4_K_M.gguf](https://huggingface.co/unsloth/Qwen3.5-9B-GGUF) | `03b74727a860a56338e042c4420bb3f04b2fec5734175f4cb9fa853daf52b7e8` |

## Ce que cette mesure ne dit pas

- **Rien sur la voix.** Les appels sont écrits. Une vraie transcription ajoute ses propres erreurs.
- **Rien sur les grands modèles en ligne.** Ces six-là sont petits et compressés en 4 bits.
- **Rien de définitif sur un modèle.** Une autre consigne donnerait d’autres chiffres. Ne choisis pas ton modèle avec ce tableau : refais la mesure avec le tien.
- **La règle et les appels ont le même auteur.** Elle ne comprend pas « la fin, c’est plutôt trente-cinq », et ne sait pas à qui appartient un numéro. Les tests l’écrivent noir sur blanc.

Écrit avec l’aide d’une IA. Une erreur dans les cas ou dans le comptage ? Ouvre une *issue*.

## In English

Six small open models read 120 fictional French calls to a plumber and write down the caller’s phone number. Without a check they write 8 to 101 wrong numbers out of 120; with a plain Python rule that only keeps a number the caller actually said in full, 0 to 3 are left. Spoken French numbers from 70 to 99 are a trap (“soixante-dix-huit” is literally “sixty-eighteen”): on 40 numbers each, Qwen 3.5 9B goes from 2 to 23 wrong ones, and Gemma 4 E4B from 2 to 30. All calls, the prompt, the code and every raw answer are here. Phone numbers come from ranges the French regulator reserves for fiction.

## Licence

[MIT](LICENSE)
