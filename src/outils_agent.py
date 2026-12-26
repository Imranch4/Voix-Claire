"""Les deux seuls outils de l'agent : une requête SELECT et une recherche de commentaires.

Les deux passent par le compte en lecture seule et ne montrent que les commentaires publiés
avant la fin de la semaine de l'alerte : l'agent ne peut pas « connaître la suite ».
"""
import re
from datetime import date, timedelta
from functools import lru_cache

import psycopg

LIGNES_MAX = 20
COMMENTAIRES_MAX = 10
TEXTE_SQL_MAX = 150   # au-delà, ce n'est plus un nom de structure mais un commentaire
LONGUEUR_MAX = 600    # caractères montrés à l'IA par commentaire

COLONNES = ("commentaire(id, publie_le date, semaine date (lundi), ecrit_le date, service, structure, region, "
            "origine (bouton d'avis), demarche, irritant, titre, texte)")
INTERDIT = re.compile(r";|--|/\*|\b(propre|brut|analyses|enquete|public|pg_\w+|information_schema|set|into|copy|insert|update|delete|"
                      r"drop|alter|create|grant|do|call|for\s+update)\b", re.I)

# Seules ces fonctions sont permises (les autres mots suivis d'une parenthèse sont de la syntaxe SQL).
FONCTIONS = set("""count sum avg min max round abs coalesce nullif greatest least lower upper length left right substring position trim
    replace concat date_trunc extract to_char date make_date percentile_cont row_number rank lag lead string_agg array_agg cast
    in exists any all and or not as on when then else where having select from by over filter values within group using numeric distinct
    like ilike between interval case with join varchar char union except intersect partition order""".split())


class RequeteRefusee(ValueError):
    """La requête n'est pas un simple SELECT sur la table commentaire, ou la base l'a refusée."""


def _vue(fin: date) -> str:
    return f"""with commentaire as (
        select c.id, c.publie_le, date_trunc('week', c.publie_le)::date as semaine, c.ecrit_le, c.service, c.structure,
               c.region, c.origine, c.demarche, k.irritant, c.titre, c.texte
        from propre.commentaire c join analyses.classement k on k.commentaire_id = c.id
        where c.publie_le <= date '{fin.isoformat()}')"""


def lancer_sql(c, requete: str, fin: date) -> list[dict]:
    """Lance une requête de l'agent. Le compte ne peut que lire ; ce filtre donne en plus un refus clair."""
    requete = requete.strip().rstrip(";").strip()
    sans_textes = re.sub(r"'(?:[^']|'')*'", "''", requete)   # un mot interdit entre guillemets ne gêne pas
    if not re.match(r"select\b", requete, re.I) or INTERDIT.search(sans_textes):
        raise RequeteRefusee("Une seule requête SELECT, sur la table « commentaire » uniquement.")
    if not re.search(r"\b(count|sum|avg|min|max|percentile_cont)\s*\(", sans_textes, re.I):
        raise RequeteRefusee("Le SQL sert à compter (count, min, max...). Pour lire des textes, utilise l'outil commentaires.")
    inconnues = {f.lower() for f in re.findall(r"([\w\"]+)\s*\(", sans_textes)} - FONCTIONS
    if inconnues:
        raise RequeteRefusee("Fonction non permise : " + ", ".join(sorted(inconnues)))
    try:
        with c.transaction():
            curseur = c.execute(f"{_vue(fin)} select * from (\n{requete}\n) r limit {LIGNES_MAX}", prepare=True)
            noms = [d.name for d in curseur.description]
            lignes = [{n: _simple(v) for n, v in zip(noms, ligne)} for ligne in curseur.fetchall()]
    except psycopg.Error as e:
        raise RequeteRefusee(f"La base a refusé : {str(e).splitlines()[0]}") from e
    if any(isinstance(v, str) and len(v) > TEXTE_SQL_MAX for ligne in lignes for v in ligne.values()):
        raise RequeteRefusee("Le SQL ne sert pas à lire des textes : utilise l'outil commentaires.")   # sinon, un seul avis suffirait
    return lignes


def _simple(v):
    if v is None or isinstance(v, (int, str, bool)):
        return v[:LONGUEUR_MAX] if isinstance(v, str) else v
    if isinstance(v, date):
        return v.isoformat()
    try:
        return int(v) if v == int(v) else round(float(v), 2)
    except (TypeError, ValueError):
        return str(v)[:LONGUEUR_MAX]


@lru_cache(maxsize=1)
def _modele():
    from vecteurs import charger_modele
    return charger_modele()


def chercher(c, recherche: str, service: str, fin: date, semaines: int = 4) -> list[dict]:
    """Les commentaires du service les plus proches, par le sens, de la phrase cherchée."""
    # « query: » : préfixe demandé par le modèle pour une question
    v = _modele().encode(f"query: {recherche}", normalize_embeddings=True).tolist()
    return _lire(c, """join analyses.vecteur v on v.commentaire_id = c.id
        where c.service = %s and c.publie_le between %s and %s order by v.vecteur <=> %s::vector, c.id""",
                 [service, fin - timedelta(weeks=semaines) + timedelta(days=1), fin, str(v)])


def commentaires_de_l_alerte(c, alerte: dict) -> list[dict]:
    """Les commentaires de la semaine de l'alerte, dans un ordre fixe mais sans rapport avec leur contenu."""
    return _lire(c, """join analyses.classement k on k.commentaire_id = c.id
        where c.service = %s and k.irritant = %s and c.publie_le between %s and %s order by md5(c.id::text)""",
                 [alerte["service"], alerte["irritant"], alerte["semaine"], alerte["fin"]])


def _lire(c, suite: str, valeurs: list) -> list[dict]:
    lignes = c.execute(f"select c.id, c.publie_le, c.titre, c.texte from propre.commentaire c {suite} limit {COMMENTAIRES_MAX}", valeurs)
    return [{"id": i, "publie_le": p.isoformat(), "titre": t, "texte": x[:LONGUEUR_MAX]} for i, p, t, x in lignes]


def lire_alerte(c, numero: int) -> dict:
    ligne = c.execute("""select id, service, irritant, semaine, nombre, habituel, nouveau_bouton
        from analyses.alerte where id = %s""", [numero]).fetchone()
    if not ligne:
        raise SystemExit(f"L'alerte {numero} n'existe pas.")
    a = dict(zip(("id", "service", "irritant", "semaine", "nombre", "habituel", "nouveau_bouton"), ligne))
    a["habituel"] = round(a["habituel"], 1)
    a["fin"] = a["semaine"] + timedelta(days=6)
    a["volumes"] = [[s.isoformat(), n] for s, n in c.execute("""
        select g::date, coalesce(v.nombre, 0) from generate_series(%s::date - 56, %s::date, '7 days') g
        left join analyses.volume_semaine v on v.semaine = g::date and v.service = %s and v.irritant = %s order by 1""",
        [a["semaine"], a["semaine"], a["service"], a["irritant"]])]
    return a


def lire_texte(c, numero: int) -> str:
    """Titre et texte complets d'un commentaire, relus dans la base au moment du contrôle."""
    ligne = c.execute("select titre || E'\\n' || texte from propre.commentaire where id = %s", [numero]).fetchone()
    return ligne[0] if ligne else ""
