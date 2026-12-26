"""Compte les commentaires par semaine, puis signale les hausses inhabituelles.

    python src/alerte.py            construit analyses.volume_semaine et analyses.alerte, et note la règle
    python src/alerte.py --regler   montre les essais faits sur 2023-2024 pour choisir la règle

Le pic et la fausse alerte ont été définis à l'étape 3, avant de voir ces résultats.
La règle est choisie sur 2023-2024 et notée sur 2025-2026, qu'elle n'a jamais vus.
"""
import json
import sys
from dataclasses import dataclass
from datetime import date, timedelta

import numpy as np

from config import connexion
from telecharger_donnees import RACINE

# Irritants dont le F1 dépasse 0,60 à l'étape 7. Les autres sont trop mal reconnus.
SUIVIS = ["connexion", "franceconnect", "site_indisponible", "rendez_vous", "demarche_bloquee"]
LUNDI_0 = date(2023, 1, 2)
MEMOIRE = 8                                      # semaines regardées avant et après
TEST_DES = (date(2025, 1, 6) - LUNDI_0).days // 7   # première semaine du test
MINIMUMS, RAPPORTS = (3, 4, 5, 6, 8, 10), (1.5, 2.0, 2.5, 3.0, 4.0)


@dataclass(frozen=True)
class Regle:
    minimum: int      # commentaires dans la semaine
    rapport: float    # combien de fois le niveau habituel


def debuts_de_pic(v: np.ndarray) -> list[int]:
    """Semaines ≥ 10 et ≥ 3 fois la médiane des 8 précédentes ; un pic qui dure ne compte qu'une fois."""
    pics = [s for s in range(MEMOIRE, len(v)) if v[s] >= 10 and v[s] >= 3 * np.median(v[s - MEMOIRE:s])]
    return [s for i, s in enumerate(pics) if i == 0 or s - pics[i - 1] > MEMOIRE]


def alertes(v: np.ndarray, regle: Regle) -> list[int]:
    """Ne regarde que le passé. Après une alerte, silence pendant 8 semaines."""
    sorties, derniere = [], -99
    for s in range(MEMOIRE, len(v)):
        if s - derniere > MEMOIRE and v[s] >= regle.minimum and v[s] >= regle.rapport * v[s - MEMOIRE:s].mean():
            sorties.append(s)
            derniere = s
    return sorties


def juger(s: int, pics: list[int], fin: int) -> tuple[str, int | None]:
    """Compare une alerte aux pics : verdict et semaine du pic."""
    for p in pics:
        if s < p <= s + MEMOIRE:
            return "avant le pic", p
        if p <= s <= p + MEMOIRE:
            return "pendant le pic", p
    return ("trop récent" if s + MEMOIRE >= fin else "fausse alerte"), None


def noter(series: dict, regle: Regle, debut: int, fin: int) -> dict:
    """Note la règle sur les semaines [debut, fin[ : les pics d'après « fin » ne sont pas regardés."""
    verdicts, avances = [], []
    for v in series.values():
        pics = debuts_de_pic(v[:fin])
        sonne = alertes(v[:fin], regle)
        verdicts += [juger(s, pics, fin)[0] for s in sonne if s >= debut]
        for p in pics:
            if p >= debut:   # alerte la plus ancienne dans les 8 semaines avant le pic, sinon None
                avances.append(next((7 * (p - s) for s in sonne if p - MEMOIRE <= s <= p), None))
    jugees = [x for x in verdicts if x != "trop récent"]
    vues = [a for a in avances if a is not None]
    return {"minimum": regle.minimum, "rapport": regle.rapport, "alertes_jugees": len(jugees),
            "avant_le_pic": jugees.count("avant le pic"), "pendant_le_pic": jugees.count("pendant le pic"),
            "fausses": jugees.count("fausse alerte"),
            "part_fausses": round(jugees.count("fausse alerte") / len(jugees), 3) if jugees else None,
            "pics": len(avances), "pics_annonces_avant": sum(a > 0 for a in vues), "pics_vus_la_semaine_meme": vues.count(0),
            "pics_manques": len(avances) - len(vues), "avance_mediane_jours": float(np.median(vues)) if vues else None,
            "pics_annonces_14_jours_avant": sum(a >= 14 for a in vues)}


def lire_series(c) -> dict:
    lignes = c.execute("select service, irritant, (semaine - %s) / 7, nombre from analyses.volume_semaine where irritant = any(%s)",
                       [LUNDI_0, SUIVIS]).fetchall()
    fin = c.execute("select (max(semaine) - %s) / 7 + 1 from analyses.volume_semaine", [LUNDI_0]).fetchone()[0]
    series = {}
    for service, irritant, s, n in sorted(lignes):
        series.setdefault((service, irritant), np.zeros(fin, int))[s] = n
    return series


def choisir(essais: list[dict]) -> Regle:
    """Au plus 1 fausse alerte sur 3, puis le plus de pics annoncés, le moins de manqués, le moins de fausses."""
    possibles = [e for e in essais if e["part_fausses"] is not None and e["part_fausses"] <= 1 / 3]
    m = min(possibles, key=lambda e: (-e["pics_annonces_avant"], e["pics_manques"], e["part_fausses"]))
    return Regle(m["minimum"], m["rapport"])


def hasard(series: dict, regle: Regle, debut: int, fin: int) -> dict:
    """Ce que donneraient autant d'alertes, dans les mêmes séries, mais une semaine au hasard."""
    parts = []
    for v in series.values():
        sonne = [s for s in alertes(v, regle) if debut <= s < fin - MEMOIRE]
        if sonne:
            verdicts = [juger(s, debuts_de_pic(v), fin)[0] for s in range(debut, fin - MEMOIRE)]
            parts += [[verdicts.count(k) / len(verdicts) for k in ("avant le pic", "pendant le pic", "fausse alerte")]] * len(sonne)
    return dict(zip(("avant_le_pic", "pendant_le_pic", "fausses"), np.mean(parts, axis=0).round(3).tolist()))


def lister(series: dict, regle: Regle, boutons: dict) -> list[tuple]:
    lignes = []
    for (service, irritant), v in series.items():
        pics = debuts_de_pic(v)
        for s in alertes(v, regle):
            verdict, pic = juger(s, pics, len(v))
            jour = lambda n: None if n is None else LUNDI_0 + timedelta(weeks=n)
            lignes.append((service, irritant, jour(s), int(v[s]), round(float(v[s - MEMOIRE:s].mean()), 2),
                           2 * boutons.get((service, irritant, s), 0) >= int(v[s]), verdict, jour(pic),
                           7 * (pic - s) if verdict == "avant le pic" else None))
    return [(n, *x) for n, x in enumerate(sorted(lignes, key=lambda x: (x[2], x[0], x[1])), 1)]


def main() -> None:
    with connexion() as c:
        c.execute((RACINE / "sql" / "03_alertes.sql").read_text(encoding="utf-8"))
        series = lire_series(c)
        fin = len(next(iter(series.values())))
        essais = [noter(series, Regle(m, r), MEMOIRE, TEST_DES) for m in MINIMUMS for r in RAPPORTS]
        if "--regler" in sys.argv:
            for e in essais:
                print(e)
        regle = choisir(essais)
        boutons = {(a, b, s): n for a, b, s, n in c.execute(
            "select service, irritant, (semaine - %s) / 7, nombre_nouveau_bouton from analyses.volume_semaine", [LUNDI_0])}
        lignes = lister(series, regle, boutons)
        with c.cursor() as cur:
            cur.executemany("insert into analyses.alerte values (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)", lignes)
    r = {"irritants_suivis": SUIVIS, "series": len(series), "semaines": fin,
         "regle": {"minimum": regle.minimum, "rapport": regle.rapport},
         "reglage_2023_2024": noter(series, regle, MEMOIRE, TEST_DES), "test_2025_2026": noter(series, regle, TEST_DES, fin),
         "hasard_2025_2026": hasard(series, regle, TEST_DES, fin),
         # Pour comparer : la règle la plus sensible, qui annonce le plus de pics
         "regle_sensible_2025_2026": noter(series, Regle(4, 1.5), TEST_DES, fin),
         "hasard_regle_sensible": hasard(series, Regle(4, 1.5), TEST_DES, fin),
         "alertes": len(lignes), "alertes_nouveau_bouton": sum(x[6] for x in lignes), "essais_2023_2024": essais}
    (RACINE / "docs" / "resultats" / "08_alerte.json").write_text(
        json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    for k, v in r.items():
        if k != "essais_2023_2024":
            print(k, v)


if __name__ == "__main__":
    main()
