"""Recontrôle toutes les enquêtes enregistrées, sans IA et sans croire ce que l'agent a noté.

    python src/controler_enquetes.py

Chaque citation est recherchée dans la base, chaque requête est relancée, chaque nombre est recherché dans sa preuve.
"""
import json
from collections import Counter
from datetime import date, timedelta

import outils_agent as outils
from config import connexion
from telecharger_donnees import RACINE
from verifier_preuves import CITATIONS_MIN, _espaces, nombres, nombres_inventes


def main() -> None:
    n, modeles, statuts = Counter(), Counter(), Counter()
    with connexion() as admin:
        enquetes = admin.execute("select id, modele, statut, appels, jetons, secondes, contenu from enquete.enquete order by id").fetchall()
    with connexion(agent=True) as c:
        c.autocommit = True
        for _, modele, statut, _, _, _, r in enquetes:
            modeles[modele] += 1
            statuts[statut] += 1
            fin = date.fromisoformat(r["alerte"]["semaine_du"]) + timedelta(days=6)
            for x in r["journal"]:   # ce que l'IA a proposé avant le tri
                n["citations_proposees"] += x.get("citations_proposees", 0)
                n["citations_proposees_exactes"] += x.get("citations_exactes", 0)
                n["refus_du_relecteur"] += x.get("relecteur", {}).get("soutenue", True) is not True
                n["preuves_refusees"] += x["verdict"] == "refusé"
            for niveau in r["niveaux"]:
                n["pourquoi_prouves"] += 1
                if niveau["outil"] == "sql":
                    n["requetes"] += 1
                    preuve = outils.lancer_sql(c, niveau["recherche"], fin)
                    n["requetes_identiques"] += preuve == niveau["resultat"]
                else:
                    preuve = [x["extrait"] for x in niveau["citations"]]
                    n["pourquoi_avec_moins_de_3_citations"] += len({x["id"] for x in niveau["citations"]}) < CITATIONS_MIN
                    for x in niveau["citations"]:
                        n["citations"] += 1
                        n["citations_retrouvees"] += _espaces(x["extrait"]) in _espaces(outils.lire_texte(c, x["id"]))
                n["nombres"] += len(nombres(niveau["reponse"]))
                n["nombres_sans_source"] += len(nombres_inventes(niveau["reponse"], r["alerte"], preuve))
    moyenne = lambda i: round(sum(e[i] for e in enquetes) / len(enquetes), 1) if enquetes else None
    bilan = {"enquetes": len(enquetes), "modeles": dict(modeles), "fins": dict(statuts),
             "fiches_a3": sum(e[6]["a3"] is not None for e in enquetes), "appels_en_moyenne": moyenne(3),
             "jetons_en_moyenne": moyenne(4), "secondes_en_moyenne": moyenne(5), **dict(n)}
    (RACINE / "docs" / "resultats" / "09_enquetes.json").write_text(
        json.dumps(bilan, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(bilan, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
