"""Méthode 3 : classer avec l'IA générative, 10 commentaires par appel.

    python src/classer_ia.py --jeu test            les 200 du tirage
    python src/classer_ia.py --jeu entrainement    d'autres commentaires, pour apprendre au modèle classique
    options : --fournisseur ollama   --nombre 400

Chaque réponse est enregistrée tout de suite : en cas de quota fini, on relance plus tard.
Seuls les numéros et les catégories sont enregistrés, jamais les textes.
"""
import argparse
import hashlib
import json

from config import connexion
from consigne_ia import CONSIGNE, message
from ia import QuotaEpuise, demander_json
from irritants import ETIQUETTES
from mots_cles import classer
from telecharger_donnees import RACINE

RESULTATS = RACINE / "docs" / "resultats"
PAQUET = 10
LONGUEUR_MAX = 1500   # caractères : 9 commentaires sur 10 tiennent en entier


def ids_du_test() -> list[int]:
    ids = json.loads((RESULTATS / "07_echantillon.json").read_text(encoding="utf-8"))["ids"]
    return [int(i) for groupe in ids.values() for i in groupe]


def ids_entrainement(c, nombre: int) -> list[int]:
    """Au hasard, hors des 200 : 3 sur 4 parlent sans doute du numérique (d'après les mots-clés)."""
    exclus = set(ids_du_test())
    tri = lambda i: hashlib.sha256(f"voix-claire|entrainement|{i}".encode()).hexdigest()
    candidats = sorted((i for (i,) in c.execute("select id from propre.commentaire").fetchall() if i not in exclus), key=tri)[:nombre * 6]
    textes = {i: (t, x) for i, t, x in c.execute("select id, titre, texte from propre.commentaire where id = any(%s)", [candidats]).fetchall()}
    num = [i for i in candidats if classer(*textes[i]) != "hors_numerique"]
    hors = [i for i in candidats if classer(*textes[i]) == "hors_numerique"]
    melange = []
    while len(melange) < nombre and len(num) >= 3 and hors:
        melange += [num.pop(0), num.pop(0), num.pop(0), hors.pop(0)]
    return melange[:nombre]


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--jeu", choices=["test", "entrainement"], required=True)
    p.add_argument("--fournisseur", choices=["groq", "ollama"], default="groq")
    p.add_argument("--nombre", type=int, default=400)
    a = p.parse_args()
    sortie = RESULTATS / f"07_ia_{a.fournisseur}_{a.jeu}.json"
    etat = json.loads(sortie.read_text(encoding="utf-8")) if sortie.exists() else {"categories": {}, "appels": 0, "jetons": 0, "secondes": 0}

    with connexion(agent=True) as c:
        ids = ids_du_test() if a.jeu == "test" else ids_entrainement(c, a.nombre)
        textes = {i: (t, x[:LONGUEUR_MAX]) for i, t, x in
                  c.execute("select id, titre, texte from propre.commentaire where id = any(%s)", [ids]).fetchall()}
    for tour in range(3):   # un oubli ou une catégorie inconnue est redemandé
        reste = [i for i in ids if str(i) not in etat["categories"]]
        for debut in range(0, len(reste), PAQUET):
            paquet = reste[debut:debut + PAQUET]
            try:
                reponse, mesure = demander_json(CONSIGNE, message([textes[i] for i in paquet]), a.fournisseur)
            except QuotaEpuise as e:
                print(e)
                return
            for x in reponse.get("resultats", []):
                n = x.get("numero")
                if isinstance(n, int) and 1 <= n <= len(paquet) and x.get("categorie") in ETIQUETTES:
                    etat["categories"][str(paquet[n - 1])] = x["categorie"]
            etat["appels"] += 1
            etat["jetons"] += mesure["jetons"]
            etat["secondes"] = round(etat["secondes"] + mesure["secondes"], 1)
            sortie.write_text(json.dumps(etat, indent=1) + "\n", encoding="utf-8", newline="\n")
            print(f"{len(etat['categories'])}/{len(ids)}  {mesure}", flush=True)


if __name__ == "__main__":
    main()
