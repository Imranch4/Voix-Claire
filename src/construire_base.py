"""Étape 6 : construit la base en une commande (brut -> masquage -> propre).

    python src/construire_base.py

Tout se fait dans une seule transaction : si une erreur arrive, la base reste comme avant.
"""
import json
import os
import re
import time
from concurrent.futures import ProcessPoolExecutor

import duckdb
from psycopg import sql

from config import AGENT, connexion, mot_de_passe_agent
from faisabilite import CANAL
from masquage import masquer
from telecharger_donnees import FICHIER, RACINE, SHA1_FIGE, empreinte

SORTIE = RACINE / "docs" / "resultats" / "06_donnees.json"
ATTENDU = 84_972
ETIQUETTES = ["[NOM]", "[EMAIL]", "[TELEPHONE]", "[NUMERO]", "[ADRESSE]", "[DATE]", "[PLAQUE]", "[IBAN]"]
COLONNES = """"ID expérience", "Écrit le", "Date de publication", "Pseudonyme usager", "Titre", "Description",
    "Intitulé région usager", "Intitulé Typologie 1", "Canaux Typologie 1", "Intitulé structure 1",
    "Clé de tracking", "Démarches modérées", "Tags Métiers", "Date de premiere réponse", "Expériences Similaires",
    "Réponse structure 1", "Intitulé structure 2", "Réponse structure 2", "Intitulé structure  3", "Réponse structure  3\""""


def lire_perimetre() -> list[tuple]:
    db = duckdb.connect()
    return db.execute(
        f"""select {COLONNES} from read_csv(?, delim=';', quote='"', escape='"', header=true,
            all_varchar=true, max_line_size=20000000, parallel=false)
            where "Ressenti usager" = 'Négatif' and "Date de publication" >= '2023-01-01'
              and regexp_matches("Canaux Typologie 1", '{CANAL}')
            order by "ID expérience"::bigint""", [str(FICHIER)]).fetchall()


def liste(valeur: str | None) -> list[str]:
    return [v.strip() for v in (valeur or "").split(",") if v.strip()]


def preparer(l: tuple) -> tuple[tuple, list[tuple]]:
    """Une ligne brute -> une ligne propre et ses réponses, textes masqués."""
    pseudo = l[3]
    commentaire = (int(l[0]), l[1], l[2], l[7], l[9], l[6], liste(l[8]), l[10], l[11], liste(l[12]),
                   int(l[14] or 0), masquer(l[4], pseudo), masquer(l[5], pseudo))
    reponses = [(int(l[0]), rang, structure, l[13], texte) for rang, structure, brut in
                ((1, l[9], l[15]), (2, l[16], l[17]), (3, l[18], l[19])) if (texte := masquer(brut, pseudo))]
    return commentaire, reponses


def copier(cur, table: str, lignes: list[tuple], types: list[str] | None = None) -> None:
    with cur.copy(f"COPY {table} FROM STDIN") as copie:
        if types:
            copie.set_types(types)
        for ligne in lignes:
            copie.write_row(ligne)


def main() -> None:
    debut = time.time()
    if empreinte(FICHIER) != SHA1_FIGE:
        raise SystemExit("Ce n'est pas la version figée : lance src/telecharger_donnees.py")
    conn = connexion()   # tout de suite, pour signaler un mot de passe absent avant le long calcul
    lignes = lire_perimetre()
    assert len(lignes) == ATTENDU, f"{len(lignes)} lignes au lieu de {ATTENDU}"
    print(f"Lecture : {len(lignes)} commentaires ({time.time() - debut:.0f} s). Masquage…", flush=True)

    # On laisse deux cœurs libres pour que le PC reste utilisable.
    with ProcessPoolExecutor(max(1, min(6, (os.cpu_count() or 2) - 2))) as equipe:
        prepares = list(equipe.map(preparer, lignes, chunksize=500))
    commentaires = [c for c, _ in prepares]
    reponses = [r for _, rs in prepares for r in rs]
    print(f"Masquage fini ({time.time() - debut:.0f} s). Chargement…", flush=True)

    with conn, conn.cursor() as cur:
        cur.execute((RACINE / "sql" / "01_schemas.sql").read_text(encoding="utf-8"))
        cur.execute("TRUNCATE propre.commentaire CASCADE")
        copier(cur, "brut.commentaire", lignes)
        copier(cur, "propre.commentaire", commentaires,
               ["int8", "text", "text", "text", "text", "text", "text[]", "text", "text", "text[]", "int4", "text", "text"])
        copier(cur, "propre.reponse", reponses)
        droits = (RACINE / "sql" / "02_droits_agent.sql").read_text(encoding="utf-8")
        cur.execute(droits.replace(':"base"', sql.Identifier(conn.info.dbname).as_string(cur)))
        cur.execute(sql.SQL("ALTER ROLE {} PASSWORD {}").format(sql.Identifier(AGENT), sql.Literal(mot_de_passe_agent())))
    with connexion() as c2:
        c2.autocommit = True
        c2.execute("ANALYZE")

    def compter(textes: list[str]) -> dict[str, int]:
        return {e: sum(e in t for t in textes) for e in ETIQUETTES}

    masque = re.compile("|".join(map(re.escape, ETIQUETTES)))
    textes = [f"{c[11]}\n{c[12]}" for c in commentaires]
    r = {
        "commentaires": len(commentaires), "reponses": len(reponses),
        "commentaires_avec_un_masque": sum(bool(masque.search(t)) for t in textes),
        "commentaires_par_masque": compter(textes),
        "reponses_par_masque": compter([x[4] for x in reponses]),
    }
    SORTIE.write_text(json.dumps(r, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(r, ensure_ascii=False, indent=2))
    print(f"Base prête en {time.time() - debut:.0f} s")


if __name__ == "__main__":
    main()
