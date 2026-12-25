"""Télécharge les commentaires Services Publics+ et vérifie que le fichier est complet.

Le fichier officiel change tous les jours. Pour que nos chiffres restent vérifiables,
on travaille sur une version figée, reconnue par son empreinte SHA-1 (une signature :
si un seul caractère du fichier change, elle change).

    python src/telecharger_donnees.py              version figée du projet
    python src/telecharger_donnees.py --derniere   version du jour (chiffres différents)
"""
import argparse
import hashlib
import json
import sys
import urllib.request
from pathlib import Path

JEU = "64c062e02590f67d0f9f7201"
API = f"https://www.data.gouv.fr/api/1/datasets/{JEU}/"
URL_FIGEE = (
    "https://static.data.gouv.fr/resources/liste-des-experiences-partagees-par-les-usagers/"
    "91ea5a74-35f9-48d3-86cb-4407bf766927/20261225-073611/export-experiences.csv"
)
SHA1_FIGE = "b74800331d547e636a8028f632cb64c3b5090d82"
RACINE = Path(__file__).resolve().parents[1]
FICHIER = RACINE / "data" / "raw" / "export-experiences.csv"


def empreinte(chemin: Path) -> str:
    with chemin.open("rb") as f:
        return hashlib.file_digest(f, "sha1").hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--derniere", action="store_true", help="prendre la version du jour")
    args = parser.parse_args()

    url, sha1, cible = URL_FIGEE, SHA1_FIGE, FICHIER
    if args.derniere:
        with urllib.request.urlopen(API, timeout=60) as r:
            ressource = json.load(r)["resources"][0]
        url, sha1 = ressource["url"], ressource["checksum"]["value"]
        cible = FICHIER.with_name("export-experiences-derniere.csv")

    if cible.exists() and empreinte(cible) == sha1:
        print(f"Déjà présent et complet : {cible.name}")
        return

    cible.parent.mkdir(parents=True, exist_ok=True)
    partiel = cible.with_suffix(".partiel.csv")
    print("Téléchargement (environ 290 Mo)…")
    with urllib.request.urlopen(url, timeout=60) as r, partiel.open("wb") as f:
        while bloc := r.read(1 << 20):
            f.write(bloc)
    if empreinte(partiel) != sha1:
        partiel.unlink()
        sys.exit("Fichier incomplet ou modifié : l'empreinte ne correspond pas.")
    partiel.replace(cible)
    print(f"Fichier complet, empreinte vérifiée : {cible.name}")


if __name__ == "__main__":
    main()
