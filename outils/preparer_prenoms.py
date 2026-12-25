"""Fabrique src/prenoms_insee.txt : les prénoms donnés au moins 500 fois en France depuis 1900.

Source : Insee, Fichier des prénoms (édition 2023), Licence Ouverte 2.0.
https://www.insee.fr/fr/statistiques/8205621

    python outils/preparer_prenoms.py
"""
import collections
import csv
import hashlib
import io
import urllib.request
import zipfile
from pathlib import Path

URL = "https://www.insee.fr/fr/statistiques/fichier/8205621/prenoms-2023-nat_csv.zip"
SHA256 = "03b3d2d49d9fe3169283a842121f765dd1389d8bdb4081ecfe7dd9d272005963"
SORTIE = Path(__file__).resolve().parents[1] / "src" / "prenoms_insee.txt"

demande = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
contenu = urllib.request.urlopen(demande, timeout=60).read()
if hashlib.sha256(contenu).hexdigest() != SHA256:
    raise SystemExit("Le fichier de l'Insee a changé : vérifier avant de l'utiliser.")

archive = zipfile.ZipFile(io.BytesIO(contenu))
total = collections.Counter()
with archive.open(archive.namelist()[0]) as f:
    for ligne in csv.DictReader(io.TextIOWrapper(f, "utf-8-sig"), delimiter=";"):
        total[ligne["preusuel"].lower()] += int(ligne["nombre"])

prenoms = sorted(p for p, n in total.items() if n >= 500 and len(p) >= 3 and not p.startswith("_"))
SORTIE.write_text("\n".join(prenoms) + "\n", encoding="utf-8", newline="\n")
print(f"{len(prenoms)} prénoms écrits dans {SORTIE.name}")
