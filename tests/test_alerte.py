"""La règle d'alerte, sur de petites séries inventées, puis sur la base."""
import numpy as np
import pytest

from alerte import Regle, alertes, choisir, debuts_de_pic, juger

CALME = [2] * 8
REGLE = Regle(10, 2.0)


@pytest.mark.parametrize("semaine, pic", [(9, False), (10, True)])
def test_un_pic_demande_10_commentaires(semaine, pic):
    assert bool(debuts_de_pic(np.array(CALME + [semaine]))) == pic


def test_un_pic_demande_3_fois_la_mediane():
    assert debuts_de_pic(np.array([4] * 8 + [11])) == []
    assert debuts_de_pic(np.array([4] * 8 + [12])) == [8]


def test_un_pic_qui_dure_compte_une_seule_fois():
    assert debuts_de_pic(np.array(CALME + [20, 25, 22])) == [8]


def test_l_alerte_ne_regarde_jamais_le_futur():
    v = np.random.default_rng(1).poisson(6, 80)
    v[40] = 30
    for coupe in range(9, 80):
        assert alertes(v[:coupe], REGLE) == [s for s in alertes(v, REGLE) if s < coupe]


def test_silence_apres_une_alerte():
    assert alertes(np.array(CALME + [10, 40, 90]), REGLE) == [8]


@pytest.mark.parametrize("alerte, pics, attendu", [
    (10, [12], ("avant le pic", 12)), (10, [18], ("avant le pic", 18)), (10, [19], ("fausse alerte", None)),
    (10, [10], ("pendant le pic", 10)), (10, [], ("fausse alerte", None)), (95, [], ("trop récent", None))])
def test_verdict(alerte, pics, attendu):
    assert juger(alerte, pics, 100) == attendu


def test_le_choix_respecte_une_fausse_sur_trois():
    essai = lambda m, avant, fausses: {"minimum": m, "rapport": 2.0, "pics_annonces_avant": avant, "pics_manques": 0, "part_fausses": fausses}
    assert choisir([essai(3, 30, 0.8), essai(8, 5, 0.33), essai(10, 2, 0.1)]).minimum == 8
