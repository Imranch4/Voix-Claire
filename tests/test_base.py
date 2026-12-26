"""La base construite : bon contenu, textes masqués, agent en lecture seule."""
from datetime import date

import psycopg
import pytest

from config import connexion
from telecharger_donnees import RACINE


@pytest.fixture(scope="module")
def base():
    with connexion() as c:
        yield c


@pytest.fixture
def agent():
    with connexion(agent=True) as c:
        yield c
        c.rollback()


def un(c, requete):
    return c.execute(requete).fetchone()[0]


def test_aucune_ligne_perdue(base):
    assert un(base, "select count(*) from brut.commentaire") == 84_972
    assert un(base, "select count(*) from propre.commentaire") == 84_972


def test_perimetre(base):
    assert un(base, "select min(publie_le) >= '2023-01-01' from propre.commentaire")
    assert un(base, """select count(*) from propre.commentaire
        where not canaux && array['Démarche en ligne', 'Compte ou espace personnel']""") == 0


def test_reponses_completes(base):
    attendu = un(base, "select count(reponse_1) + count(reponse_2) + count(reponse_3) from brut.commentaire")
    assert un(base, "select count(*) from propre.reponse") == attendu


def test_pas_de_texte_vide(base):
    assert un(base, "select count(*) from propre.commentaire where titre = '' or texte = ''") == 0


@pytest.mark.parametrize("table", ["propre.commentaire", "propre.reponse"])
@pytest.mark.parametrize("filtre, motif", [
    # Le filtre simple écarte vite les textes sans risque ; le motif précis juge les autres.
    ("%@%", r"[\w.+-]+@[\w-]+\.[a-z]{2,}"),                  # e-mail
    ("%0%", r"(^|[^\d/-])0[1-9]( ?\d\d){4}([^\d]|$)"),       # téléphone
    ("%FR%", r"\mFR\d\d( ?\d{4}){4}"),                       # IBAN
])
def test_rien_de_visible_apres_masquage(base, table, filtre, motif):
    n = base.execute(f"select count(*) from {table} where texte like %s and texte ~* %s", [filtre, motif]).fetchone()[0]
    assert n == 0


def test_pas_de_pseudonyme_dans_propre(base):
    assert un(base, """select count(*) from information_schema.columns
        where table_schema = 'propre' and column_name like '%pseudo%'""") == 0


def test_agent_lit_propre(agent):
    assert un(agent, "select count(*) from propre.commentaire") == 84_972


@pytest.mark.parametrize("requete", [
    "select * from brut.commentaire limit 1",
    "delete from propre.commentaire",
    "update propre.commentaire set texte = ''",
    "create table propre.pirate (x int)",
    "create temp table pirate (x int)",
    "drop table propre.reponse",
    "set role voix_claire",
    "select pg_read_file('/etc/passwd')",
    "copy propre.commentaire to program 'cat'",
])
@pytest.mark.parametrize("sans_garde_fou", [False, True])
def test_agent_ne_peut_rien_d_autre(agent, requete, sans_garde_fou):
    """Même si l'agent coupe le mode « lecture seule », ses droits le bloquent."""
    if sans_garde_fou:
        agent.execute("set transaction read write")
    with pytest.raises((psycopg.errors.InsufficientPrivilege, psycopg.errors.ReadOnlySqlTransaction)) as erreur:
        agent.execute(requete)
    if sans_garde_fou:
        assert isinstance(erreur.value, psycopg.errors.InsufficientPrivilege)


def test_chaque_commentaire_est_classe_une_fois(base):
    assert un(base, """select count(*) from propre.commentaire c
        join analyses.classement k on k.commentaire_id = c.id""") == 84_972
    assert un(base, "select count(*) from analyses.classement") == 84_972


def test_l_agent_lit_le_classement(agent):
    assert un(agent, "select count(distinct irritant) from analyses.classement") <= 12


def test_les_volumes_par_semaine_ne_perdent_rien(base):
    assert un(base, "select sum(nombre) from analyses.volume_semaine") == un(
        base, "select count(*) from propre.commentaire where service is not null")


def test_l_agent_lit_les_alertes(agent):
    assert un(agent, "select count(*) from analyses.alerte") > 0


FIN = date(2024, 1, 28)


def test_le_sql_de_l_agent_ne_voit_pas_la_suite(agent):
    from outils_agent import lancer_sql
    assert lancer_sql(agent, "select max(publie_le) as m from commentaire", FIN)[0]["m"] <= "2024-01-28"
    assert len(lancer_sql(agent, "select id, count(*) n from commentaire group by id order by id", FIN)) == 20
    assert lancer_sql(agent, "select count(*) n from commentaire where texte like '%mise à jour%' and titre <> 'set; drop'", FIN)[0]["n"] > 0


@pytest.mark.parametrize("requete", [
    "delete from propre.commentaire", "select * from propre.commentaire", "select 1; select 2", "select * from brut.commentaire",
    "select * from commentaire) r; drop table x; --", "select pg_sleep(20)", "select set_config('a.b', 'c', false)", "with x as (select 1) select * from x",
    "select count(colonne_inconnue) from commentaire", "", "select texte from commentaire", "select max(texte) from commentaire", "select query_to_xml('select * from propre.reponse', true, true, '')",
    "select \"pg_sleep\"(20)", "select current_setting('port')", "select * from \"propre\".commentaire",
])
def test_le_sql_dangereux_est_refuse(agent, requete):
    from outils_agent import RequeteRefusee, lancer_sql
    with pytest.raises(RequeteRefusee):
        lancer_sql(agent, requete, FIN)


def test_l_agent_ne_touche_pas_aux_enquetes(agent, base):
    base.execute((RACINE / "sql" / "04_enquetes.sql").read_text(encoding="utf-8"))
    base.commit()
    for requete in ("select * from enquete.enquete", "update enquete.enquete set decision = 'validée', decide_par = 'agent'"):
        with pytest.raises((psycopg.errors.InsufficientPrivilege, psycopg.errors.ReadOnlySqlTransaction)):
            agent.execute(requete)
        agent.rollback()
