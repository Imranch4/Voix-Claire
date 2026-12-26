"""Choisit les réglages du modèle classique, sur le jeu d'entraînement seulement.

    python src/regler_modele.py

Validation croisée en 5 parts : on apprend sur 4, on note sur la 5e, et on tourne.
Les 200 commentaires du test ne sont jamais regardés ici.
"""
import json
from collections import Counter
from itertools import product

import numpy as np
from joblib import Parallel, delayed
from sklearn.metrics import f1_score
from sklearn.model_selection import StratifiedKFold

from comparer_methodes import MIN_EXEMPLES, lire
from config import connexion
from irritants import IRRITANTS
from modele_classique import ModeleClassique
from telecharger_donnees import RACINE

GRILLE = list(product((False, True), (1.0, 10.0), (False, True)))   # vecteurs, C, groupes de lettres


def noter(reglage, textes, y, sens, juges) -> dict:
    avec_sens, c, avec_lettres = reglage
    predits = np.empty(len(y), dtype=object)
    for apprend, note in StratifiedKFold(5, shuffle=True, random_state=42).split(textes, y):
        m = ModeleClassique(avec_sens, c, avec_lettres).apprendre([textes[i] for i in apprend], list(y[apprend]), sens[apprend])
        predits[note] = m.predire([textes[i] for i in note], sens[note])
    return {"avec_sens": avec_sens, "c": c, "avec_lettres": avec_lettres, "accord_simple": round(float((predits == y).mean()), 3),
            "f1_moyen": round(float(f1_score(list(y), list(predits), labels=juges, average="macro", zero_division=0)), 3)}


def main() -> None:
    categories = {int(i): k for i, k in lire("07_ia_groq_entrainement.json")["categories"].items()}
    ids = sorted(categories)
    with connexion(agent=True) as c:
        lignes = {i: (t, np.fromstring(v[1:-1], sep=",")) for i, t, v in c.execute(
            """select c.id, c.titre || E'\\n' || c.texte, v.vecteur::text from propre.commentaire c
               join analyses.vecteur v on v.commentaire_id = c.id where c.id = any(%s)""", [ids])}
    y = np.array([categories[i] for i in ids])
    effectifs = Counter(y.tolist())
    juges = [k for k in IRRITANTS if effectifs[k] >= MIN_EXEMPLES]
    textes, sens = [lignes[i][0] for i in ids], np.array([lignes[i][1] for i in ids])
    notes = Parallel(n_jobs=4)(delayed(noter)(r, textes, y, sens, juges) for r in GRILLE)
    notes.sort(key=lambda n: -n["f1_moyen"])
    (RACINE / "docs" / "resultats" / "07_reglages.json").write_text(json.dumps(
        {"commentaires": len(ids), "effectifs": dict(effectifs.most_common()), "essais": notes}, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8", newline="\n")
    print(effectifs)
    for n in notes:
        print(n)


if __name__ == "__main__":
    main()
