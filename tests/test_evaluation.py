"""Étape 11 : le tirage, les notes et les tables du rapport. Sans base ni IA."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))

from alerte import SUIVIS
from campagne import DEJA_VUES, tirer
from noter_enquetes import bilan
from rapport import lignes_impact, texte_preuve
from telecharger_donnees import RACINE

ALERTES = [(n, SUIVIS[n % 5]) for n in range(1, 101)]


def test_tirage_equilibre_et_reproductible():
    t = tirer(ALERTES)
    assert len(set(t)) == 20 and not DEJA_VUES & set(t) and t == tirer(ALERTES[::-1])
    assert [n % 5 for n in t].count(0) == 4
    assert len({n % 5 for n in t[:5]}) == 5   # les 5 premières couvrent les 5 irritants


def test_le_doute_ne_profite_pas_a_l_agent():
    note = lambda avis: {"avis": avis, "secondes": 20}
    r = bilan(["a", "b", "c", "d"], {"a": note("juste"), "b": note("juste"), "c": note("juste"), "d": note("doute")})
    assert (r["part_juste"], r["cible_atteinte"]) == (0.75, False)


def test_pas_de_verdict_tant_que_tout_n_est_pas_juge():
    assert bilan(["a", "b"], {"a": {"avis": "juste", "secondes": 9}})["cible_atteinte"] is None
    assert bilan([], {})["part_juste"] is None


def test_texte_des_preuves():
    assert texte_preuve({"outil": "sql", "resultat": [{"n": 3}] * 10}) == ("Requête SQL", "n = 3\n" * 8 + "... et 2 autres lignes")
    assert texte_preuve({"outil": "commentaires", "citations": [{"id": 7, "extrait": "le\ncode"}]}) == ("1 commentaires", "« le code » (n° 7)")


def test_le_resultat_officiel_de_l_impact_est_en_premier():
    lignes = lignes_impact(json.loads((RACINE / "docs" / "resultats" / "10_impact.json").read_text(encoding="utf-8")))
    assert len(lignes) == 10 and [x[2] for x in lignes if x[3] == 0] == ["Règle prévue (résultat officiel)"] * 2


def test_genre_des_citations_refusees():
    from outils.analyser_refus import genre
    texte = "Écran blanc du site\nImpossible de valider mon dossier depuis lundi matin."
    assert genre("Impossible de valider mon dossier", texte) == "mot_pour_mot"
    assert genre("impossible de valider mon dossier", texte) == "forme_seulement"
    assert genre("Écran blanc du site... depuis lundi matin", texte) == "morceaux_colles"
    assert genre("Le serveur est tombé", texte) == "texte_different"
