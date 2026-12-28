"""Étape 11 : pourquoi le programme a-t-il refusé des citations ? Lecture seule, sans IA, sur les 20 enquêtes tirées au sort.

    python outils/analyser_refus.py

Une même citation reproposée au deuxième essai est comptée deux fois.
"""
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path
from statistics import median

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from campagne import TIRAGE, faites          # noqa: E402
from config import connexion                 # noqa: E402
from fiche_a3 import ABOUTIES                # noqa: E402
from telecharger_donnees import RACINE       # noqa: E402
from verifier_preuves import _espaces        # noqa: E402


def souple(texte: str) -> str:
    """Efface les différences de forme : majuscules, tirets, guillemets, points au bord."""
    t = re.sub("[\u2010-\u2015\u2212]", "-", unicodedata.normalize("NFKC", texte).lower())
    t = t.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    return " ".join(t.split()).strip(' ."…')


def genre(extrait: str, texte: str) -> str:
    if _espaces(extrait) in _espaces(texte):
        return "mot_pour_mot"
    if souple(extrait) and souple(extrait) in souple(texte):
        return "forme_seulement"
    morceaux = [m for m in map(souple, re.split(r"\.{3}|…", extrait)) if m]
    if len(morceaux) > 1 and all(m in souple(texte) for m in morceaux):
        return "morceaux_colles"
    return "texte_different"


def main() -> None:
    tirage = json.loads(TIRAGE.read_text(encoding="utf-8"))
    genres = Counter()
    with connexion() as c:
        lignes = c.execute("select statut, appels, jetons, secondes, contenu from enquete.enquete where id = any(%s) order by id",
                           [list(faites(c, tirage).values())]).fetchall()
        for *_, r in lignes:
            for etape in r["journal"]:
                reponse = etape.get("reponse")
                for x in (reponse.get("citations") or [] if isinstance(reponse, dict) else []):
                    if not isinstance(x, dict) or not str(x.get("id", "")).isdigit():
                        genres["sans_numero_valable"] += 1
                        continue
                    trouve = c.execute("select coalesce(titre, '') || E'\\n' || texte from propre.commentaire where id = %s", [int(x["id"])]).fetchone()
                    genres[genre(str(x.get("extrait", "")), trouve[0]) if trouve else "commentaire_inconnu"] += 1
    bilan = {"enquetes": len(lignes), "causes_proposees": sum(x[0] in ABOUTIES for x in lignes),
             "enquetes_par_nombre_de_pourquoi": dict(sorted(Counter(len(x[4]["niveaux"]) for x in lignes).items())),
             "appels_medians": median(x[1] for x in lignes), "jetons_medians": median(x[2] for x in lignes),
             "secondes_medianes_attente_comprise": round(float(median(x[3] for x in lignes)), 1),
             "secondes_medianes_des_enquetes_de_moins_de_5_minutes": round(float(median(x[3] for x in lignes if x[3] < 300)), 1),
             "enquetes_de_moins_de_5_minutes": sum(x[3] < 300 for x in lignes),
             "citations": sum(genres.values()), "citations_par_genre": dict(genres.most_common())}
    (RACINE / "docs" / "resultats" / "11_refus.json").write_text(json.dumps(bilan, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(bilan, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
