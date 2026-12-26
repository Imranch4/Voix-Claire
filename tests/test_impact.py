"""La méthode retrouve-t-elle un effet connu, et n'en invente-t-elle pas ? Chiffres inventés, sans base."""
import numpy as np
import pytest

from impact import EXCLUS, SEMAINES, choisir_temoins, effet, evolution, fausses_dates, hasard, mesurer, meme_saison

JOUR = 7 * 101   # même historique que la CAF
FIN = 7 * 140


def serie(par_jour: float, facteur: float = 1.0, graine: int = 0) -> np.ndarray:
    niveau = np.full(FIN, float(par_jour))
    niveau[JOUR:] *= facteur
    return np.random.default_rng(graine).poisson(niveau).astype(float)


def test_retrouve_un_doublement():
    r = mesurer({"S": serie(3, 2, 1), "A": serie(3, 1, 2), "B": serie(3, 1, 3)}, "S", JOUR, ["A", "B"])
    assert 1.7 < r["effet"] < 2.3 and r["effet_visible"]


def test_une_hausse_generale_n_est_pas_un_effet():
    r = mesurer({"S": serie(3, 2, 1), "A": serie(3, 2, 2), "B": serie(3, 2, 3)}, "S", JOUR, ["A", "B"])
    assert not r["effet_visible"] and r["fourchette"][0] < 1 < r["fourchette"][1]


def test_effet_invente_rarement_sans_changement():
    vus = sum(mesurer({"S": serie(1, 1, g), "A": serie(3, 1, g + 500)}, "S", JOUR, ["A"])["effet_visible"] for g in range(40))
    assert vus <= 4


def test_la_fourchette_contient_l_effet_et_la_plus_large_est_gardee():
    r = mesurer({"S": serie(1, 1.5, 4), "A": serie(3, 1, 5)}, "S", JOUR, ["A"])
    assert r["fourchette"][0] <= r["fourchette_hasard"][0] <= r["effet"] <= r["fourchette_hasard"][1] <= r["fourchette"][1]


def test_les_fausses_dates_ne_voient_jamais_l_apres():
    s, t = serie(3, 1, 1), serie(3, 1, 2)
    avant = fausses_dates(s, t, JOUR)
    s[JOUR:] = 999
    assert fausses_dates(s, t, JOUR) == avant and max(avant) + 7 * SEMAINES <= JOUR and len(avant) > 3


def test_les_temoins_sont_choisis_sans_voir_l_apres():
    exclu = next(iter(EXCLUS))
    monte = serie(1, 1, 3)
    monte[JOUR - 7 * SEMAINES:JOUR] *= 5
    series = {"S": serie(1, 1, 1), "A": serie(1, 1, 2), "Petit": np.zeros(FIN), "Monte": monte, exclu: serie(1, 1, 4)}
    avis = choisir_temoins(series, "S", JOUR)
    assert avis["A"] is None and "Petit" not in avis and "tendance" in avis["Monte"] and avis[exclu] == EXCLUS[exclu]
    for v in series.values():
        v[JOUR:] = 999
    assert choisir_temoins(series, "S", JOUR) == avis


def test_la_meme_saison_enleve_un_pic_annuel():
    """Un pic chaque année, juste avant la date : avant / après voit une fausse baisse, la même saison non."""
    s, t = np.full(FIN, 1.0), np.full(FIN, 1.0)
    for annee in (JOUR - 364, JOUR):
        s[annee - 140:annee - 80] = 6
    assert np.exp(effet(s, t, JOUR)) < 0.5
    assert meme_saison(s, t, JOUR)["effet"] == 1


def test_hors_des_donnees_refuse():
    with pytest.raises(ValueError):
        evolution(np.ones(FIN), 7, SEMAINES)
    with pytest.raises(ValueError):
        evolution(np.ones(FIN), FIN - 7, SEMAINES)


def test_calcul_a_la_main():
    s, t = np.zeros(FIN), np.zeros(FIN)
    s[JOUR - 1], s[JOUR], t[JOUR - 1], t[JOUR] = 10, 30, 20, 20   # le jour du changement compte dans « après »
    assert effet(s, t, JOUR) == pytest.approx(np.log(30.5 / 10.5))
    assert hasard(s, t, JOUR) == hasard(s, t, JOUR)   # même graine, même résultat
