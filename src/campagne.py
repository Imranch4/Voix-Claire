"""Étape 11 : tire 20 alertes au sort, puis lance une enquête sur chacune. Peut être arrêté et relancé.

    python src/campagne.py --tirer     tire les 20 alertes (une seule fois)
    python src/campagne.py             lance les enquêtes qui manquent, en attendant le quota gratuit
    python src/campagne.py --etat      où en est-on ?
"""
import json
import os
import random
import sys
import time

import httpx2 as httpx

from alerte import SUIVIS
from config import connexion
from enqueteur import enqueter
from fiche_a3 import enregistrer
from ia import QuotaEpuise
from telecharger_donnees import RACINE

TIRAGE = RACINE / "docs" / "resultats" / "11_tirage.json"
DEJA_VUES = {13, 18}   # alertes de mise au point (étape 9)
PAR_IRRITANT, GRAINE, ESSAIS = 4, 11, 4


def tirer(alertes: list[tuple[int, str]]) -> list[int]:
    """4 alertes par irritant, mélangées : si le quota manque, ce qui est fait reste varié."""
    alea = random.Random(GRAINE)
    groupes = [alea.sample(sorted(n for n, i in alertes if i == irritant and n not in DEJA_VUES), PAR_IRRITANT) for irritant in SUIVIS]
    return [n for rang in zip(*groupes) for n in rang]


def faites(c, tirage: dict) -> dict[int, int]:
    """Alerte → première enquête enregistrée depuis le tirage : pas de deuxième chance pour une enquête ratée."""
    lignes = c.execute("""select alerte_id, min(id) from enquete.enquete where alerte_id = any(%s) and lancee_le >= %s and modele = %s
        group by 1""", [tirage["alertes"], tirage["tire_le"], tirage["modele"]]).fetchall()
    return dict(lignes)


def main() -> None:
    if "--tirer" in sys.argv:
        if TIRAGE.exists():
            raise SystemExit("Le tirage existe déjà : on ne le refait pas.")
        with connexion() as c:
            alertes = c.execute("select id, irritant from analyses.alerte order by id").fetchall()
            maintenant = c.execute("select now()::text").fetchone()[0]
        TIRAGE.write_text(json.dumps({"tire_le": maintenant, "graine": GRAINE, "modele": f"groq {os.environ['GROQ_MODELE']}",
                                      "alertes": tirer(alertes)}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    tirage = json.loads(TIRAGE.read_text(encoding="utf-8"))
    with connexion() as c:
        fait = faites(c, tirage)
    print(f"{len(fait)} enquêtes faites sur {len(tirage['alertes'])} ; alertes : {tirage['alertes']}", flush=True)
    if "--etat" in sys.argv or "--tirer" in sys.argv:
        return
    os.environ.setdefault("ATTENTE_MAX", "7200")
    for numero in (n for n in tirage["alertes"] if n not in fait):
        for essai in range(ESSAIS):
            try:
                r = enqueter(numero)
                n = enregistrer(r)
                print(time.strftime("%d/%m %H:%M"), f"alerte {numero} → enquête {n} : {r['statut']}, {len(r['niveaux'])} pourquoi, "
                      f"{r['appels']} appels, {r['secondes']:.0f} s", flush=True)
                break
            except (QuotaEpuise, RuntimeError, httpx.HTTPError, ValueError) as x:   # panne ou quota : rien n'est enregistré, on recommence
                print(time.strftime("%d/%m %H:%M"), f"alerte {numero}, essai {essai + 1} : {type(x).__name__} {str(x)[:200]}", flush=True)
                time.sleep(600)


if __name__ == "__main__":
    main()
