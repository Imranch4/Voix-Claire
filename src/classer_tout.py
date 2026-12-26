"""Classe les 84 972 commentaires avec le modèle classique, dans analyses.classement.

    python src/classer_tout.py

Pourquoi pas l'IA générative, mieux notée ? Son quota gratuit est de 100 appels par jour,
soit 1 000 commentaires : il faudrait environ 85 jours. Elle sert donc de professeur au modèle.
"""
import json
import time

import numpy as np
from joblib import Parallel, delayed

from comparer_methodes import RESULTATS, lire
from config import connexion
from modele_classique import ModeleClassique

METHODE = "modele_classique"
TABLE = """CREATE TABLE IF NOT EXISTS analyses.classement (
    commentaire_id bigint PRIMARY KEY,
    irritant       text NOT NULL,
    probabilite    real NOT NULL CHECK (probabilite BETWEEN 0 AND 1),
    methode        text NOT NULL
)"""


def entrainer(c) -> tuple[ModeleClassique, int]:
    categories = {int(i): k for i, k in lire("07_ia_groq_entrainement.json")["categories"].items()}
    textes = dict(c.execute("select id, titre || E'\\n' || texte from propre.commentaire where id = any(%s)", [list(categories)]))
    ids = sorted(textes)
    return ModeleClassique().apprendre([textes[i] for i in ids], [categories[i] for i in ids]), len(ids)


def main() -> None:
    debut = time.time()
    with connexion() as c:
        modele, appris = entrainer(c)
        lignes = c.execute("select id, titre || E'\\n' || texte from propre.commentaire order by id").fetchall()
        paquets = [[t for _, t in lignes[i:i + 5000]] for i in range(0, len(lignes), 5000)]
        p = np.vstack(Parallel(n_jobs=6)(delayed(modele.probabilites)(x) for x in paquets))
        noms, meilleur = modele.regression.classes_[p.argmax(1)], p.max(1)
        c.execute(TABLE)
        c.execute("truncate analyses.classement")
        with c.cursor().copy("copy analyses.classement from stdin") as copie:
            for (i, _), nom, proba in zip(lignes, noms, meilleur):
                copie.write_row((i, str(nom), round(float(proba), 4), METHODE))
        compte = c.execute("select irritant, count(*) from analyses.classement group by 1 order by 2 desc, 1").fetchall()
    r = {"methode": METHODE, "appris_sur": appris, "commentaires": len(lignes), "probabilite_mediane": round(float(np.median(meilleur)), 2),
         "repartition": dict(compte)}
    (RESULTATS / "07_classement.json").write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(r, f"{time.time() - debut:.0f} s")


if __name__ == "__main__":
    main()
