"""Compare les 3 méthodes de classement sur les 200 commentaires du tirage.

    python src/comparer_methodes.py

ATTENTION : les étiquettes de référence sont AUTOMATIQUES (aucune lecture humaine). Les
notes mesurent donc un accord entre méthodes automatiques, pas une exactitude.
"""
import json

import numpy as np
from sklearn.metrics import cohen_kappa_score, precision_recall_fscore_support

from config import connexion
from irritants import ETIQUETTES, IRRITANTS
from modele_classique import ModeleClassique
from mots_cles import classer
from telecharger_donnees import RACINE

RESULTATS = RACINE / "docs" / "resultats"
MIN_EXEMPLES = 5


def lire(nom: str) -> dict:
    return json.loads((RESULTATS / nom).read_text(encoding="utf-8"))


def f1_moyen(y, p, juges) -> float:
    return precision_recall_fscore_support(y, p, labels=juges, average="macro", zero_division=0)[2]


def intervalle_f1(y, p, juges, tirages) -> list[float]:
    """Même F1 que scikit-learn, mais calculé d'un bloc pour tous les tirages (bien plus rapide)."""
    f1 = []
    for k in juges:
        vrai, predit = (y == k)[tirages], (p == k)[tirages]
        total = vrai.sum(1) + predit.sum(1)
        f1.append(np.divide(2 * (vrai & predit).sum(1), total, out=np.zeros(len(tirages)), where=total > 0))
    return [round(float(b), 3) for b in np.percentile(np.mean(f1, axis=0), [2.5, 97.5])]


def main() -> None:
    reference = {int(i): v["etiquette"] for i, v in lire("07_etiquettes_automatiques.json").items()}
    groq = {int(i): c for i, c in lire("07_ia_groq_test.json")["categories"].items()}
    entrainement = {int(i): c for i, c in lire("07_ia_groq_entrainement.json")["categories"].items()}
    assert not set(reference) & set(entrainement), "un commentaire de test est dans l'entraînement"
    ids = sorted(set(reference) & set(groq))
    with connexion() as c:
        a_lire = ids + list(entrainement)
        textes = {i: (t, x) for i, t, x in c.execute("select id, titre, texte from propre.commentaire where id = any(%s)", [a_lire])}
    joindre = lambda liste: ["\n".join(textes[i]) for i in liste]

    appris = sorted(entrainement)
    modele = ModeleClassique().apprendre(joindre(appris), [entrainement[i] for i in appris])
    y = np.array([reference[i] for i in ids])
    methodes = {
        "mots_cles": np.array([classer(*textes[i]) for i in ids]),
        "modele_classique": np.array(modele.predire(joindre(ids))),
        "ia_groq": np.array([groq[i] for i in ids]),
    }
    if (RESULTATS / "07_ia_ollama_test.json").exists():
        ollama = {int(i): c for i, c in lire("07_ia_ollama_test.json")["categories"].items()}
        if set(ids) <= set(ollama):
            methodes["ia_ollama"] = np.array([ollama[i] for i in ids])

    juges = [k for k in IRRITANTS if (y == k).sum() >= MIN_EXEMPLES]
    tirages = np.random.default_rng(42).integers(0, len(ids), size=(1000, len(ids)))
    r = {"reference": "étiquettes automatiques, non lues par une personne", "commentaires": len(ids),
         "entrainement": len(entrainement),
         "irritants_juges": juges, "trop_rares": [k for k in IRRITANTS if k not in juges], "methodes": {}}
    for nom, p in methodes.items():
        prec, rap, f1, n = precision_recall_fscore_support(y, p, labels=juges, average=None, zero_division=0)
        r["methodes"][nom] = {
            "f1_moyen": round(f1_moyen(y, p, juges), 3), "intervalle_95": intervalle_f1(y, p, juges, tirages),
            "accord_simple": round(float((y == p).mean()), 3), "kappa": round(cohen_kappa_score(y, p), 3),
            "numerique_ou_non": round(float(((y == "hors_numerique") == (p == "hors_numerique")).mean()), 3),
            "par_irritant": {k: {"precision": round(a, 2), "rappel": round(b, 2), "f1": round(f, 2), "exemples": int(m)}
                             for k, a, b, f, m in zip(juges, prec, rap, f1, n)}}
    noms = list(methodes)
    r["accord_entre_methodes_kappa"] = {f"{a} / {b}": round(cohen_kappa_score(methodes[a], methodes[b]), 3)
                                        for i, a in enumerate(noms) for b in noms[i + 1:]}
    r["repartition"] = {nom: {k: int((p == k).sum()) for k in ETIQUETTES} for nom, p in {"reference": y, **methodes}.items()}
    (RESULTATS / "07_comparaison.json").write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    for nom, m in r["methodes"].items():
        print(nom, {k: v for k, v in m.items() if k != "par_irritant"})
    print(r["accord_entre_methodes_kappa"], r["trop_rares"])


if __name__ == "__main__":
    main()
