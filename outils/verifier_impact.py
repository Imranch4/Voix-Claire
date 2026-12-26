"""Combien de fois la méthode de l'étape 10 voit-elle un effet qui n'existe pas ? Données simulées, sans base.

    python outils/verifier_impact.py        (~1 min)
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import impact   # noqa: E402

JOUR, FIN, ESSAIS = 7 * 101, 140, 300   # même historique que la CAF


def simuler(alea, par_jour: float, derive: float) -> np.ndarray:
    """Un niveau qui dérive lentement d'une semaine à l'autre, sans aucun changement à la date étudiée."""
    x = np.zeros(FIN)
    for i in range(1, FIN):
        x[i] = 0.8 * x[i - 1] + alea.normal(0, derive)
    return alea.poisson(np.repeat(par_jour * np.exp(x), 7)).astype(float)


def main() -> None:
    impact.TIRAGES = 1000
    alea, lignes = np.random.default_rng(1), []
    for nom, derive in (("aucune", 0), ("moyenne", 0.15), ("forte", 0.3)):
        seul = regle = 0
        for _ in range(ESSAIS):
            s, t = simuler(alea, 0.25, derive), simuler(alea, 1.5, derive / 3)
            r = impact.mesurer({"S": s, "T": t, "V": np.zeros(len(t))}, "S", JOUR, ["T", "V"])
            seul += r["fourchette_hasard"][0] > 1 or r["fourchette_hasard"][1] < 1
            regle += r["effet_visible"]
        lignes.append({"derive": nom, "faux_effets_hasard_seul": round(seul / ESSAIS, 3), "faux_effets_regle": round(regle / ESSAIS, 3)})
        print(lignes[-1], flush=True)
    (Path(__file__).resolve().parent.parent / "docs" / "resultats" / "10_verification.json").write_text(
        json.dumps({"essais": ESSAIS, "resultats": lignes}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
