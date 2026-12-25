"""Étape 2 : contrôle le fichier et compte les commentaires sur le numérique.

    python src/faisabilite.py

Écrit seulement des totaux dans docs/resultats/02_faisabilite.json : aucun texte
d'usager ne sort du PC.
"""
import csv
import json

import duckdb

from telecharger_donnees import FICHIER, RACINE, SHA1_FIGE, empreinte

SORTIE = RACINE / "docs" / "resultats" / "02_faisabilite.json"

# Première définition du thème numérique : le canal ET au moins un mot du thème.
# C'est un filtre provisoire, pas le classement final (étape 7).
CANAL = r"Démarche en ligne|Compte ou espace"
MOTS = {
    "connexion": r"\bconnect(er|e|es|ion|ions)\b|\bidentifiants?\b|mots? de passe|france ?connect|authentifi"
                 r"|\bcode (de securite|de verification|sms|de confirmation|d.activation)",
    "compte": r"(mon|votre|le|un|ce|son|leur|nouveau|de) (compte|espace) (personnel|en ligne|usager|particulier"
              r"|client|ants|ameli|impots|caf|professionnel|perso|prive|adherent)"
              r"|(creer|creation|acceder a|acces a|activer|supprimer|bloque|suppression)"
              r"( de| d.un| un| mon| le)* (compte|espace)\b",
    "formulaire": r"formulaires?.{0,60}(en ligne|site|bloqu|valid|erreur|fonctionn|rempl)"
                  r"|(telecharg|televers|joindre|deposer|upload|scann?er).{0,60}"
                  r"(document|piece|fichier|photo|justificatif|pdf)|\b(pdf|jpe?g)\b",
    "bug": r"\b(bug|bugs|bogue|bogues|bugge|beug|beugue?)\b|message d.erreur|erreur technique|probleme technique"
           r"|dysfonctionnement|page blanche|\berreur [0-9]{3}\b"
           r"|(site|page|application|appli|plateforme|serveur|lien|bouton).{0,40}"
           r"(ne (fonctionne|marche|repond|s.ouvre|s.affiche|charge)|bloqu|plant|erreur|hs\b)",
    "site indisponible": r"(site|page|serveur|service|application|appli|plateforme|portail)( internet| web)?.{0,40}"
                         r"(indisponible|inaccessible|en maintenance|hors service|en panne|sature|ne repond)"
                         r"|indisponibilite|maintenance",
}
# Motifs simples : ils trouvent aussi des coordonnées de services, pas seulement d'usagers.
PERSONNEL = {
    "e-mail": r"[\w.+-]+@[\w-]+\.\w{2,}",
    "téléphone": r"(\+33|\b0)\s?[1-9]([\s.-]?\d{2}){4}\b",
    "suite de 7 chiffres ou plus": r"\b\d{7,}\b",
}


def lignes_mal_formees() -> tuple[int, int, int]:
    """Deuxième lecture, avec un autre outil : même nombre de lignes et de colonnes ?"""
    csv.field_size_limit(10**9)
    with FICHIER.open(encoding="utf-8-sig", newline="") as f:
        lecteur = csv.reader(f, delimiter=";")
        largeur = len(next(lecteur))
        total = mauvaises = 0
        for ligne in lecteur:
            total += 1
            mauvaises += len(ligne) != largeur
    return total, largeur, mauvaises


def main() -> None:
    if empreinte(FICHIER) != SHA1_FIGE:
        raise SystemExit("Ce n'est pas la version figée : lance src/telecharger_donnees.py")

    db = duckdb.connect()
    db.execute(
        "create table e as select * from read_csv(?, delim=';', quote='\"', escape='\"', header=true,"
        " all_varchar=true, max_line_size=20000000, parallel=false)", [str(FICHIER)])
    themes = ", ".join(f"regexp_matches(t, '{m}') as \"{nom}\"" for nom, m in MOTS.items())
    db.execute(f"""create table c as
        select *, ({' or '.join(f'"{n}"' for n in MOTS)}) as mot,
               coalesce(regexp_matches("Canaux Typologie 1", '{CANAL}'), false) as canal,
               "Ressenti usager" = 'Négatif' as negatif
        from (select *, {themes} from
              (select *, lower(strip_accents("Titre" || ' . ' || "Description")) as t from e))""")
    un = lambda sql, p=None: db.execute(sql, p or []).fetchone()[0]
    paires = lambda sql: dict(db.execute(sql).fetchall())

    total, colonnes, mauvaises = lignes_mal_formees()
    assert total == un("select count(*) from c"), "les deux lectures ne trouvent pas le même total"

    retenu = "mot and canal and negatif"
    r = {
        "empreinte_sha1": SHA1_FIGE,
        "lignes": total,
        "colonnes": colonnes,
        "lignes_mal_formees": mauvaises,
        "identifiants_en_double": total - un('select count(distinct "ID expérience") from c'),
        "textes_en_double": total - un("select count(distinct t) from c"),
        "ecrit_du": un('select min("Écrit le") from c'),
        "ecrit_au": un('select max("Écrit le") from c'),
        "ressenti": paires('select "Ressenti usager", count(*) from c group by 1 order by 2 desc'),
        "par_annee": paires('select left("Écrit le", 4), count(*) from c group by 1 order by 1'),
        "longueur_description_min_mediane_max": list(db.execute(
            'select min(length("Description")), median(length("Description")), max(length("Description")) from c').fetchone()),
        "delai_publication_jours_mediane_p90_p99": un(
            """select quantile_cont(date_diff('day', "Écrit le"::date, "Date de publication"::date), [0.5, 0.9, 0.99]) from c"""),
        "canal_numerique": un("select count(*) from c where canal"),
        "numerique": un("select count(*) from c where mot and canal"),
        "numerique_negatif": un(f"select count(*) from c where {retenu}"),
        "canal_negatif_sans_mot": un("select count(*) from c where canal and negatif and not mot"),
        "numerique_negatif_par_annee": paires(
            f'select left("Écrit le", 4), count(*) from c where {retenu} group by 1 order by 1'),
        "numerique_negatif_par_sujet": {n: un(f'select count(*) from c where {retenu} and "{n}"') for n in MOTS},
        "numerique_negatif_par_semaine_2023_2026_min_mediane_max": list(db.execute(f"""
            select min(n), median(n), max(n) from (select count(*) n from c where {retenu}
            and "Écrit le" >= '2023-01-02' and "Écrit le" < '2026-12-21'
            group by date_trunc('week', "Écrit le"::date))""").fetchone()),
        "services_avec_100_commentaires_ou_plus": un(f"""select count(*) from (select 1 from c where {retenu}
            and "Intitulé Typologie 1" is not null group by "Intitulé Typologie 1" having count(*) >= 100)"""),
        "principaux_services": paires(f"""select "Intitulé Typologie 1", count(*) from c where {retenu}
            group by 1 order by 2 desc limit 8"""),
        "pics_service_semaine": un(f"""
            with s as (select "Intitulé Typologie 1" as service, date_trunc('week', "Écrit le"::date)::date as sem,
                              count(*) n from c where {retenu} and "Écrit le" >= '2022-11-01' group by all),
                 g as (select a.service, b.sem, coalesce(s.n, 0) n from (select distinct service from s) a
                       cross join (select distinct sem from s) b left join s on s.service = a.service and s.sem = b.sem),
                 m as (select *, median(n) over (partition by service order by sem
                       rows between 8 preceding and 1 preceding) as avant from g)
            select count(*) from m where sem >= '2023-01-02' and n >= 10 and n >= 3 * greatest(avant, 1)"""),
        "origine_des_avis": {
            cle or "(vide)": {"commentaires": n, "du": du, "au": au} for cle, n, du, au in db.execute(
                'select "Clé de tracking", count(*), min("Écrit le"), max("Écrit le") from c group by 1 order by 2 desc limit 6').fetchall()},
        "motifs_personnels_commentaires": {
            n: un('select count(*) from c where regexp_matches("Titre" || \' \' || "Description", ?)', [m]) for n, m in PERSONNEL.items()},
        "motifs_personnels_reponses": {
            n: un('select count(*) from c where regexp_matches("Réponse structure 1", ?)', [m]) for n, m in PERSONNEL.items()},
    }
    SORTIE.parent.mkdir(parents=True, exist_ok=True)
    SORTIE.write_text(json.dumps(r, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(SORTIE.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
