"""Vérifie les étiquettes, le calcul des notes et le modèle. Les textes d'exemple sont inventés."""

import numpy as np
import pytest
from sklearn.metrics import f1_score

from comparer_methodes import intervalle_f1, lire
from ia import INTERDIT
from irritants import ETIQUETTES
from modele_classique import ModeleClassique

FICHIERS = ["07_ia_groq_test.json", "07_ia_groq_entrainement.json"]


@pytest.mark.parametrize("nom", FICHIERS)
def test_que_des_categories_connues(nom):
    assert set(lire(nom)["categories"].values()) <= set(ETIQUETTES)


def test_le_modele_n_apprend_jamais_sur_le_test():
    test, entrainement = (set(lire(n)["categories"]) for n in FICHIERS)
    assert len(test) == 200 and not test & entrainement
    assert test == set(lire("07_etiquettes_automatiques.json"))


def test_les_fichiers_d_etiquettes_ne_contiennent_aucun_texte():
    assert all(i.isdigit() for n in FICHIERS for i in lire(n)["categories"])
    assert all(set(v) == {"etiquette", "doute", "fuite", "le"} for v in lire("07_etiquettes_automatiques.json").values())


def test_l_intervalle_rapide_donne_le_f1_de_scikit_learn():
    hasard = np.random.default_rng(0)
    y, p = hasard.choice(["a", "b", "c"], 60), hasard.choice(["a", "b", "c"], 60)
    tirage = hasard.integers(0, 60, size=(1, 60))
    attendu = round(f1_score(y[tirage[0]], p[tirage[0]], labels=["a", "b"], average="macro"), 3)
    assert intervalle_f1(y, p, ["a", "b"], tirage) == pytest.approx([attendu, attendu], abs=1e-9)


def test_le_modele_apprend_et_donne_des_probabilites():
    textes = ["mot de passe refusé", "mot de passe oublié", "rendez-vous impossible", "aucun rendez-vous libre"] * 5
    y = ["connexion", "connexion", "rendez_vous", "rendez_vous"] * 5
    m = ModeleClassique().apprendre(textes, y)
    assert m.predire(["encore un mot de passe refusé", "pas de rendez-vous libre"]) == ["connexion", "rendez_vous"]
    assert m.probabilites(["bonjour"]).sum() == pytest.approx(1)


@pytest.mark.parametrize("texte, bloque", [
    ("Écrivez à jean@exemple.fr", True), ("Appelez le 06 12 34 56 78", True), ("Le site est lent depuis le 12/03/2024", False)])
def test_rien_de_personnel_ne_part_en_ligne(texte, bloque):
    assert bool(INTERDIT.search(texte)) == bloque
