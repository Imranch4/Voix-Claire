"""Étape 3 : mesure le périmètre de la version 1 et vérifie les exemples cités.

    python src/cadrage.py

Chaque exemple de docs/03_cahier_des_charges.md doit exister mot pour mot dans le
fichier officiel, et chaque exemple de ce script doit se trouver dans la page.
"""
import json

import duckdb

from faisabilite import CANAL
from telecharger_donnees import FICHIER, RACINE, SHA1_FIGE, empreinte

SORTIE = RACINE / "docs" / "resultats" / "03_cadrage.json"
PAGE = RACINE / "docs" / "03_cahier_des_charges.md"

# irritant : (identifiant du commentaire, extrait exact)
EXEMPLES = {
    "connexion": ("5731658", "depuis deux mois, je ne peux plus rien poster, car je n'arrive plus à me connecter."),
    "franceconnect": ("7408594", "FranceConnect ne fonctionne pas et la procédure pour s’inscrire est bloquée depuis plusieurs mois."),
    "compte": ("7227122", "A chaque fois que le compte n'est pas validé, il faut tout recommencer."),
    "site_indisponible": ("6716160", "Cela fait 3 jours que la page affiche \"403 Forbidden\""),
    "demarche_bloquee": ("6076192", "Et, toujours, la conclusion est : \"erreur\", sans en indiquer la cause ni la rubrique mal renseignée..."),
    "pieces_jointes": ("6270802", "Impossible de transmettre un fichier trop lourd même zippé."),
    "ergonomie": ("7453166", "Trouver la messagerie sur le site de l’agirc arrco est un véritable parcours du combattant."),
    "rendez_vous": ("7384242", "Elle vous emmène jusqu'à la dernière étape et refuse de valider (le bouton \"Confirmer\" clique dans le vide)."),
    "suivi": ("6521796", "Vous vous rendez compte que votre demande a tout bonnement disparue."),
    "appareil": ("4885924", "L'application france identité ne fonctionne pas sur mon Android version 8.0.0."),
}


def main() -> None:
    if empreinte(FICHIER) != SHA1_FIGE:
        raise SystemExit("Ce n'est pas la version figée : lance src/telecharger_donnees.py")
    db = duckdb.connect()
    db.execute(
        "create table p as select * from read_csv(?, delim=';', quote='\"', escape='\"', header=true,"
        " all_varchar=true, max_line_size=20000000, parallel=false)"
        f""" where "Ressenti usager" = 'Négatif' and "Date de publication" >= '2023-01-01'
             and regexp_matches("Canaux Typologie 1", '{CANAL}')""", [str(FICHIER)])

    page = " ".join(PAGE.read_text(encoding="utf-8").split())
    for irritant, (ident, extrait) in EXEMPLES.items():
        ligne = db.execute('select "Description" from p where "ID expérience" = ?', [ident]).fetchone()
        assert ligne, f"{irritant} : commentaire {ident} hors du périmètre"
        assert extrait in ligne[0], f"{irritant} : extrait introuvable dans {ident}"
        assert extrait in page and ident in page, f"{irritant} : exemple absent de la page"

    total, debut, fin, services, semaine = db.execute("""
        select count(*), min("Date de publication"), max("Date de publication"),
               count(distinct "Intitulé Typologie 1"),
               (select median(n) from (select count(*) n from p
                where "Date de publication" between '2023-01-02' and '2026-12-20'
                group by date_trunc('week', "Date de publication"::date)))
        from p""").fetchone()
    reponses = db.execute('select count("Réponse structure 1") from p').fetchone()[0]
    r = {
        "commentaires_du_perimetre": total, "publies_du": debut, "publies_au": fin,
        "services": services, "mediane_par_semaine": semaine, "avec_reponse": reponses,
        "exemples_verifies_mot_pour_mot": len(EXEMPLES),
    }
    SORTIE.write_text(json.dumps(r, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(r, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
