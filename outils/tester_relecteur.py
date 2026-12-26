"""Vérifie que le relecteur accepte 3 bonnes preuves et en refuse 3 mauvaises. Textes INVENTÉS.

    python outils/tester_relecteur.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from enqueteur import MODELE_RELECTEUR, relire   # noqa: E402
from telecharger_donnees import RACINE           # noqa: E402

SMS = ["le code reçu par SMS est toujours refusé", "le code SMS ne marche pas", "je reçois le code mais il est déclaré expiré aussitôt"]
PAIEMENT = ["la page de paiement reste blanche après validation", "écran blanc au moment de payer", "je clique sur payer et plus rien, page vide"]
CAS = [   # nom, question, réponse, preuve, réponse attendue
    ("constat précis", "Pourquoi les commentaires « Connexion » augmentent-ils ?", "Des commentaires disent que le code reçu par SMS est refusé.", SMS, True),
    ("étape précise", "Pourquoi la démarche est-elle bloquée ?", "Des commentaires décrivent une page blanche au moment de payer.", PAIEMENT, True),
    ("SQL qui montre", "Pourquoi cette semaine-là ?", "Les commentaires se concentrent sur un seul jour, le 4 mars : 9 sur les 12 de la semaine.",
     {"requete": "select publie_le, count(*) n, sum(count(*)) over () total from commentaire group by 1", "resultat": [{"publie_le": "2025-03-04", "n": 9, "total": 12}, {"publie_le": "2025-03-06", "n": 3, "total": 12}]}, True),
    ("cause devinée", "Pourquoi le code est-il refusé ?", "Le code est refusé parce que l'horloge du service est décalée.", SMS, False),
    ("total sans rapport", "Pourquoi la page de paiement est-elle blanche ?", "La page est blanche parce que la banque ne répond pas.",
     {"requete": "select count(*) n from commentaire", "resultat": [{"n": 12}]}, False),
    ("extraits hors sujet", "Pourquoi le code est-il refusé ?", "Le code est refusé car il expire trop vite.",
     ["je n'arrive pas à joindre un conseiller", "impossible de modifier mon adresse", "je suis fatigué de ce site"], False),
]


def main() -> None:
    lignes = []
    for nom, question, reponse, preuve, attendu in CAS:
        avis, _ = relire(question, reponse, preuve)
        lignes.append({"cas": nom, "attendu": attendu, "obtenu": avis.get("soutenue"), "raison": avis.get("raison")})
        print(lignes[-1], flush=True)
    justes = sum(x["attendu"] == x["obtenu"] for x in lignes)
    (RACINE / "docs" / "resultats" / "09_relecteur.json").write_text(
        json.dumps({"modele": MODELE_RELECTEUR, "justes": justes, "cas": lignes}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"{justes} justes sur {len(lignes)}")


if __name__ == "__main__":
    main()
