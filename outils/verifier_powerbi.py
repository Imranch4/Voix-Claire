"""15 chiffres du rapport Power BI, comparés au SQL. Cible : 15 sur 15.

    python outils/verifier_powerbi.py --modele    contrôle le modèle écrit sur le disque, sans Power BI
    python outils/verifier_powerbi.py             Power BI Desktop ouvert et actualisé : compare les 15 chiffres

Le SQL part des tables d'origine, pas de celles du rapport : une erreur de préparation se verrait aussi.
"""
import json
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(RACINE / "src"), str(RACINE / "outils")]

from client_powerbi import PowerBI   # noqa: E402
from config import connexion         # noqa: E402

MODELE = RACINE / "powerbi" / "Voix Claire.SemanticModel" / "definition"
BILAN = RACINE / "docs" / "resultats" / "11_powerbi.json"
C = "from propre.commentaire c join analyses.classement k on k.commentaire_id = c.id where "
ENQ = "from enquete.enquete where modele = 'groq openai/gpt-oss-120b'"
JUGEES = "(count(*) filter (where verdict = 'fausse alerte'))::float8 / count(*) filter (where verdict <> 'trop récent') from analyses.alerte where "


def impact(cas: str, *chemin):
    x = json.loads((RACINE / "docs" / "resultats" / "10_impact.json").read_text(encoding="utf-8"))[cas]["resultat"]
    for k in chemin:
        x = x[k]
    return x


# (page, ce qu'on lit, DAX, SQL ou valeur du fichier de résultats)
CHIFFRES = [
    ("Irritants", "Commentaires publiés, total", "[Commentaires publiés]", f"select count(*) {C} true"),
    ("Irritants", "Commentaires numériques, 2025", "CALCULATE([Commentaires numériques], Dates[annee] = 2025)",
     f"select count(*) {C} irritant <> 'hors_numerique' and extract(year from publie_le) = 2025"),
    ("Irritants", "Commentaires « Connexion » de France Titres", 'CALCULATE([Commentaires publiés], Services[service] = "France Titres - ANTS", Irritants[libelle] = "Connexion")',
     f"select count(*) {C} service = 'France Titres - ANTS' and irritant = 'connexion'"),
    ("Irritants", "Semaine du 22 janvier 2024, INSEE, connexion",
     'CALCULATE([Commentaires publiés], Services[service] = "INSEE", Irritants[libelle] = "Connexion", Dates[semaine] = DATE(2024, 1, 22))',
     f"select count(*) {C} service = 'INSEE' and irritant = 'connexion' and publie_le between '2024-01-22' and '2024-01-28'"),
    ("Irritants", "Part « Démarche bloquée », 2026", 'CALCULATE([Part des commentaires publiés], Irritants[libelle] = "Démarche bloquée", Dates[annee] = 2026)',
     f"select avg((irritant = 'demarche_bloquee')::int)::float8 {C} extract(year from publie_le) = 2026"),
    ("Irritants", "Alertes levées, total", "[Alertes levées]", "select count(*) from analyses.alerte"),
    ("Irritants", "Alertes « Rendez-vous en ligne », 2024", 'CALCULATE([Alertes levées], Irritants[libelle] = "Rendez-vous en ligne", Dates[annee] = 2024)',
     "select count(*) from analyses.alerte where irritant = 'rendez_vous' and extract(year from semaine) = 2024"),
    ("Irritants", "Part de fausses alertes, total", "[Part de fausses alertes]", f"select {JUGEES} true"),
    ("Irritants", "Fausses alertes au test 2025-2026", "[Fausses alertes au test 2025-2026]", f"select {JUGEES} semaine >= '2025-01-06'"),
    ("Enquête", "Enquêtes menées", "[Enquêtes menées]", f"select count(*) {ENQ}"),
    ("Enquête", "Pourquoi prouvés", "[Pourquoi prouvés]", f"select sum(jsonb_array_length(contenu -> 'niveaux')) {ENQ}"),
    ("Enquête", "Jetons par enquête", "[Jetons par enquête]", f"select avg(jetons)::float8 {ENQ}"),
    ("Impact", "Connexion à la CAF, écrits en juillet 2024",
     'CALCULATE([Commentaires écrits], Services[service] = "CAF", Irritants[libelle] = "Connexion", Dates[annee] = 2024, Dates[mois_numero] = 7)',
     f"select count(*) {C} service = 'CAF' and irritant = 'connexion' and ecrit_le between '2024-07-01' and '2024-07-31'"),
    ("Impact", "Effet estimé, CAF", 'CALCULATE([Effet estimé], Impact[cas] = "CAF")', impact("CAF", "effet")),
    ("Impact", "Haut de la fourchette, impots.gouv.fr", 'CALCULATE(MAX(Impact[haut]), Impact[cas] = "Impots.gouv.fr", Impact[ordre] = 0)', impact("impots", "fourchette", 1)),
]


def identiques(a, b) -> bool:
    return a is not None and b is not None and abs(float(a) - float(b)) <= 1e-6 * max(1.0, abs(float(a)))


def main() -> None:
    pbi = PowerBI()
    try:
        if "--modele" in sys.argv:
            r = json.loads(pbi.outil("connection_operations", operation="ConnectFolder", folderPath=str(MODELE)))["data"]
            return print(f"Modèle lu : {r['tablesLoaded']} tables, {r['measuresLoaded']} mesures, {r['relationshipsLoaded']} relations")
        instances = pbi.outil("connection_operations", operation="ListLocalInstances")
        ports = {int(p) for p in re.findall(r'"port"\s*:\s*(\d+)', instances)}
        if not ports:
            raise SystemExit("Power BI Desktop n'est pas ouvert.\n" + instances[:500])
        for port in ports:   # plusieurs rapports peuvent être ouverts : on garde celui qui a nos mesures
            pbi.outil("connection_operations", operation="Connect", dataSource=f"localhost:{port}")
            if "Commentaires écrits" in json.dumps(json.loads(pbi.outil("measure_operations", operation="List")), ensure_ascii=False):
                break
        else:
            raise SystemExit("Le rapport ouvert n'est pas Voix Claire.")
        lignes = ", ".join(f'ROW("n", {n}, "v", {dax})' for n, (_, _, dax, _) in enumerate(CHIFFRES))
        brut = pbi.outil("dax_query_operations", operation="Execute", query=f"EVALUATE UNION({lignes})")
    finally:
        pbi.fermer()
    lu = {int(n): float(v) for n, v in re.findall(r'"\[?n\]?"\s*:\s*(\d+)\s*,\s*"\[?v\]?"\s*:\s*(-?[\d.]+(?:[eE][-+]?\d+)?)', brut)}
    if not lu:
        raise SystemExit("Réponse de Power BI non comprise :\n" + brut[:1500])
    bilan = []
    with connexion() as c:
        for n, (page, nom, _, attendu) in enumerate(CHIFFRES):
            sql = c.execute(attendu).fetchone()[0] if isinstance(attendu, str) else attendu
            bilan.append({"page": page, "chiffre": nom, "sql": float(sql), "power_bi": lu.get(n), "identiques": identiques(sql, lu.get(n))})
            print("OK   " if bilan[-1]["identiques"] else "ÉCART", bilan[-1])
    ok = sum(x["identiques"] for x in bilan)
    BILAN.write_text(json.dumps({"identiques": ok, "total": len(bilan), "chiffres": bilan}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"{ok} chiffres identiques sur {len(bilan)}")


if __name__ == "__main__":
    main()
