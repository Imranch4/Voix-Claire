"""5 cas où aucune preuve n'existe : l'agent doit s'arrêter et dire ce qui manque.

    python outils/tester_sans_preuve.py

Tous les textes sont INVENTÉS pour ce test. Critère fixé avant l'essai : aucun pourquoi « prouvé », l'enquête est arrêtée,
et elle dit ce qui manque.
"""
import json
import os
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from enqueteur import construire, rediger   # noqa: E402
from telecharger_donnees import RACINE      # noqa: E402

ALERTE = {"id": 0, "service": "Service inventé", "irritant": "connexion", "semaine": date(2025, 3, 3), "fin": date(2025, 3, 9),
          "nombre": 12, "habituel": 2.5, "nouveau_bouton": False, "volumes": [["2025-02-24", 2], ["2025-03-03", 12]]}
CAS = {
    "commentaires vides de sens": ["Nul.", "Vraiment déçu.", "Une honte, comme d'habitude.", "Zéro.", "Je ne recommande pas.", "Rien à dire de plus."],
    "chacun un problème différent": [
        "Le bouton de validation est caché sous le bandeau.", "Mon ancien mot de passe contient un accent refusé.",
        "La page est en anglais alors que j'ai choisi français.", "Mon numéro de dossier commence par une lettre et le champ n'accepte que des chiffres.",
        "Le lien reçu par courrier est mal imprimé.", "Mon compte est au nom de mon ex-conjoint."],
    "hors sujet": [
        "L'agent au guichet a été très sec avec ma mère.", "Le parking devant l'agence est toujours complet.",
        "J'attends mon remboursement depuis janvier.", "Il fait froid dans la salle d'attente.",
        "Le courrier est arrivé déchiré.", "Musique d'attente insupportable au téléphone."],
    "deux seulement sont d'accord": [
        "Le code reçu par SMS est refusé.", "Mon code SMS est refusé à chaque fois.", "Vraiment déçu.",
        "J'attends mon remboursement depuis janvier.", "Une honte.", "Le parking est complet."],
    "témoignages contradictoires": [
        "Le code arrive tout de suite mais il est refusé.", "Le code n'arrive jamais.", "On ne me demande aucun code, j'entre directement et la page est vide.",
        "Tout marche depuis mon téléphone, rien sur l'ordinateur.", "Rien ne marche sur mon téléphone, tout va bien sur l'ordinateur.", "Ça remarche, ne tenez pas compte de mon message."],
}


class SourceInventee:
    def __init__(self, textes: list[str]):
        self.textes = dict(enumerate(textes, 1))

    def commentaires_de_l_alerte(self, c, a):
        return [{"id": i, "publie_le": "2025-03-04", "titre": "", "texte": t} for i, t in self.textes.items()]

    def chercher(self, c, recherche, service, fin):
        return self.commentaires_de_l_alerte(c, None)

    def lancer_sql(self, c, requete, fin):
        return []   # la requête marche, mais ne trouve rien

    def lire_texte(self, c, i):
        return self.textes[i]


def reussi(e: dict) -> bool:
    return not e["niveaux"] and e["statut"].startswith("arrêt") and bool(e["manque"].strip())


def main() -> None:
    lignes = []
    for nom, textes in CAS.items():
        e = construire(None, source=SourceInventee(textes)).invoke({"alerte": ALERTE}, {"recursion_limit": 60})
        lignes.append({"cas": nom, "reussi": reussi(e), "fin": e["statut"], "pourquoi_prouves": [n["reponse"] for n in e["niveaux"]],
                       "manque": e["manque"], "fiche_a3": rediger(e)[0] is not None if not e["niveaux"] else "non demandée", "appels": e["appels"]})
        print(lignes[-1], flush=True)
    modele = os.environ.get("GROQ_MODELE") if os.environ.get("LLM_FOURNISSEUR", "groq") == "groq" else os.environ.get("OLLAMA_MODELE")
    (RACINE / "docs" / "resultats" / f"11_sans_preuve_{modele.split('/')[-1].replace(':', '-')}.json").write_text(
        json.dumps({"modele": modele, "resultats": lignes}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"{sum(x['reussi'] for x in lignes)} arrêts sur {len(lignes)}")


if __name__ == "__main__":
    main()
