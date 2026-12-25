"""Étape 7 : tire au hasard les 200 commentaires à classer à la main.

    python src/tirer_echantillon.py

150 parmi ceux que le filtre de l'étape 2 retient, 50 parmi ceux qu'il écarte. Le tirage
donne toujours le même résultat. Les textes (masqués) restent sur le PC, dans data/interim.
"""
import hashlib
import json

import duckdb

from cadrage import EXEMPLES
from faisabilite import CANAL, MOTS
from masquage import masquer
from telecharger_donnees import FICHIER, RACINE, SHA1_FIGE, empreinte

TEXTES = RACINE / "data" / "interim" / "echantillon_200.json"
SORTIE = RACINE / "docs" / "resultats" / "07_echantillon.json"
TAILLES = {"retenu": 150, "ecarte": 50}


def hasard(ident: str, usage: str) -> str:
    """Un ordre au hasard, mais toujours le même : pas de choix possible de notre part."""
    return hashlib.sha256(f"voix-claire|{usage}|{ident}".encode()).hexdigest()


def main() -> None:
    if empreinte(FICHIER) != SHA1_FIGE:
        raise SystemExit("Ce n'est pas la version figée : lance src/telecharger_donnees.py")
    mots = " or ".join(f"regexp_matches(t, '{m}')" for m in MOTS.values())
    lignes = duckdb.connect().execute(f"""
        select id, service, publie, pseudo, titre, texte, ({mots}) from (
            select "ID expérience" id, "Intitulé Typologie 1" service, "Date de publication" publie,
                   "Pseudonyme usager" pseudo, "Titre" titre, "Description" texte,
                   lower(strip_accents("Titre" || ' . ' || "Description")) t
            from read_csv(?, delim=';', quote='"', escape='"', header=true, all_varchar=true,
                          max_line_size=20000000, parallel=false)
            where "Ressenti usager" = 'Négatif' and "Date de publication" >= '2023-01-01'
              and regexp_matches("Canaux Typologie 1", '{CANAL}'))""", [str(FICHIER)]).fetchall()

    deja_cites = {ident for ident, _ in EXEMPLES.values()}   # connus d'avance : ils fausseraient la note
    groupes = {"retenu": [], "ecarte": []}
    for ligne in lignes:
        groupes["retenu" if ligne[6] else "ecarte"].append(ligne)
    tirage = []
    for groupe, taille in TAILLES.items():
        possibles = sorted((l for l in groupes[groupe] if l[0] not in deja_cites), key=lambda l: hasard(l[0], "tirage"))
        tirage += [(l, groupe) for l in possibles[:taille]]
    tirage.sort(key=lambda x: hasard(x[0][0], "ordre"))      # mélangé : le groupe ne se devine pas

    TEXTES.parent.mkdir(parents=True, exist_ok=True)
    TEXTES.write_text(json.dumps(
        [{"id": l[0], "service": l[1], "publie": l[2], "titre": masquer(l[4], l[3]), "texte": masquer(l[5], l[3])}
         for l, _ in tirage], ensure_ascii=False, indent=1), encoding="utf-8")
    SORTIE.write_text(json.dumps({
        "population": {g: len(v) for g, v in groupes.items()},
        "tires": TAILLES,
        "ids": {g: [l[0] for l, gr in tirage if gr == g] for g in TAILLES},
    }, indent=1) + "\n", encoding="utf-8", newline="\n")
    print({g: len(v) for g, v in groupes.items()}, "->", TAILLES)


if __name__ == "__main__":
    main()
