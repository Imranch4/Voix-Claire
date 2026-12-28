"""Prépare les tables lues par Power BI (schéma « rapport »).

    python src/rapport.py       à relancer avant d'actualiser le rapport
"""
import json

from alerte import SUIVIS
from campagne import TIRAGE
from config import connexion
from fiche_a3 import cause
from irritants import ETIQUETTES
from telecharger_donnees import RACINE


def texte_preuve(n: dict) -> tuple[str, str]:
    if n["outil"] == "sql":
        lignes = [" ; ".join(f"{k} = {v}" for k, v in ligne.items()) for ligne in n["resultat"][:8]]
        reste = len(n["resultat"]) - 8
        return "Requête SQL", "\n".join(lignes + ([f"... et {reste} autres lignes"] if reste > 0 else []))
    return f"{len(n['citations'])} commentaires", "\n".join(f"« {' '.join(x['extrait'].split())} » (n° {x['id']})" for x in n["citations"])


def lignes_impact(impact: dict) -> list[tuple]:
    lignes = []
    for cas in impact.values():
        for ordre, (nom, r) in enumerate([("Règle prévue (résultat officiel)", cas["resultat"]), *cas["variantes"].items()]):
            lignes.append((cas["service"], cas["date"], nom if ordre == 0 else f"Variante : {nom}", ordre, r["avant"], r["apres"], r["temoins_avant"],
                           r["temoins_apres"], r["effet"], *r["fourchette"], "effet visible" if r["effet_visible"] else "on ne peut pas conclure"))
    return lignes


def main() -> None:
    impact = json.loads((RACINE / "docs" / "resultats" / "10_impact.json").read_text(encoding="utf-8"))
    tirage = json.loads(TIRAGE.read_text(encoding="utf-8"))
    with connexion() as c:
        c.execute((RACINE / "sql" / "05_rapport.sql").read_text(encoding="utf-8"))
        with c.cursor() as cur:
            cur.executemany("insert into rapport.irritant values (%s, %s, %s)", [(k, v[0], k in SUIVIS) for k, v in ETIQUETTES.items()])
            cur.executemany(f"insert into rapport.impact values ({', '.join(['%s'] * 12)})", lignes_impact(impact))
            for i, a, appels, jetons, secondes, statut, etat, r in c.execute("""select id, alerte_id, appels, jetons, secondes, statut, decision, contenu
                    from enquete.enquete where modele = %s order by id""", [tirage["modele"]]).fetchall():
                conclusion = cause(r).replace("**", "") if r["niveaux"] else "Cause non établie : aucun pourquoi prouvé."
                cur.execute(f"insert into rapport.enquete values ({', '.join(['%s'] * 12)})", (
                    i, a, f"n° {i} · {r['alerte']['service']} · {r['alerte']['irritant']} · {r['alerte']['semaine_du']}",
                    "évaluation" if a in tirage["alertes"] else "mise au point", statut, len(r["niveaux"]), appels, jetons, secondes, conclusion, r["manque"], etat))
                cur.executemany("insert into rapport.pourquoi values (%s, %s, %s, %s, %s, %s)",
                                [(i, rang, n["pourquoi"], n["reponse"], *texte_preuve(n)) for rang, n in enumerate(r["niveaux"], 1)])
        for t in ("irritant", "jour", "service", "commentaire", "alerte", "enquete", "pourquoi", "impact"):
            print(f"rapport.{t:12}", c.execute(f"select count(*) from rapport.{t}").fetchone()[0])


if __name__ == "__main__":
    main()
