"""Mesure l'effet d'un changement daté, en le comparant à des services qui n'ont pas changé.

    python src/impact.py

Effet = (après / avant) du service, divisé par (après / avant) du groupe témoin.
1 = aucun effet ; 2 = deux fois plus de commentaires que sans le changement ; 0,5 = deux fois moins.
La règle a été écrite et commitée avant le premier calcul (docs/10_impact.md).
"""
import json
from datetime import date

import numpy as np

from config import connexion
from telecharger_donnees import RACINE

JOUR_0 = date(2023, 1, 2)
SEMAINES = 26          # avant et après
MINIMUM = 15           # commentaires « connexion » dans l'année d'avant, pour être témoin
TENDANCE_MAX = 2.0     # évolution avant la date : au plus 2 fois plus ou moins que celle du service étudié
BLOC = 4               # semaines tirées ensemble : deux semaines qui se suivent se ressemblent
TIRAGES = 5000
CONNEXION = ["connexion"]
CONNEXION_LARGE = ["connexion", "franceconnect", "compte"]
CODE = r"double.{0,3}authentif|deux facteurs|2 ?fa\y|code (de )?(v[ée]rif|s[ée]curit|confirm)|code.{0,30}(mail|sms|courriel)"

# Jamais témoins : leur connexion a changé aussi (ou à une date inconnue), ou ils servent de porte d'entrée aux autres.
EXCLUS = {
    "Carsat": "code de sécurité ajouté vers novembre 2024",
    "Agence France Travail (AFT)": "code de connexion ajouté progressivement, date de début inconnue",
    "Franceconnect": "sert à se connecter aux autres services",
    "CAF": "code ajouté le 10 décembre 2024",
    "Impots.gouv.fr": "code ajouté le 25 juin 2025",
    "Service des Impôts des particuliers": "même site que impots.gouv.fr",
}
CAS = {
    "CAF": {"service": "CAF", "date": date(2024, 12, 10), "role": "cas principal",
            "source": "https://www.caf.fr/professionnels/presse/publications/l-acces-l-espace-mon-compte-sur-caffr-desormais-securise-avec-une-double-authentification"},
    "impots": {"service": "Impots.gouv.fr", "date": date(2025, 6, 25), "role": "cas de vérification",
               "source": "https://www.service-public.gouv.fr/particuliers/actualites/A18387"},
}


def total(v: np.ndarray, debut: int, semaines: int) -> float:
    """Somme de « semaines » semaines à partir du jour « debut ». Refuse de sortir des données."""
    if debut < 0 or debut + 7 * semaines > len(v):
        raise ValueError("période hors des données")
    return float(v[debut:debut + 7 * semaines].sum())


def evolution(v: np.ndarray, jour: int, semaines: int) -> float:
    """Logarithme de après / avant. Le 0,5 évite une division par zéro."""
    return float(np.log((total(v, jour, semaines) + 0.5) / (total(v, jour - 7 * semaines, semaines) + 0.5)))


def effet(service: np.ndarray, temoin: np.ndarray, jour: int, semaines: int = SEMAINES) -> float:
    return evolution(service, jour, semaines) - evolution(temoin, jour, semaines)


def choisir_temoins(series: dict, nom: str, jour: int) -> dict:
    """Ne regarde que l'année AVANT le changement. Renvoie chaque candidat et la raison de son refus (None = gardé)."""
    milieu = jour - 7 * SEMAINES
    tendance = evolution(series[nom], milieu, SEMAINES)
    avis = {}
    for s, v in series.items():
        if s == nom or total(v, milieu - 7 * SEMAINES, 2 * SEMAINES) < MINIMUM:
            continue
        ecart = float(np.exp(abs(evolution(v, milieu, SEMAINES) - tendance)))
        avis[s] = EXCLUS.get(s) or (f"tendance différente (écart × {ecart:.1f})" if ecart > TENDANCE_MAX else None)
    return avis


def hasard(service: np.ndarray, temoin: np.ndarray, jour: int, semaines: int = SEMAINES, graine: int = 0) -> tuple[float, float]:
    """Fourchette à 95 % : on retire des blocs de semaines au hasard, les mêmes pour le service et les témoins."""
    alea = np.random.default_rng(graine)
    logs = np.zeros(TIRAGES)
    for signe, debut in ((-1, jour - 7 * semaines), (1, jour)):
        departs = alea.integers(0, semaines, (TIRAGES, -(-semaines // BLOC)))
        choix = ((departs[:, :, None] + np.arange(BLOC)) % semaines).reshape(TIRAGES, -1)[:, :semaines]
        for sens, v in ((1, service), (-1, temoin)):
            semaine = v[debut:debut + 7 * semaines].reshape(semaines, 7).sum(axis=1)
            logs += signe * sens * np.log(semaine[choix].sum(axis=1) + 0.5)
    return tuple(np.percentile(logs, [2.5, 97.5]).tolist())


def fausses_dates(service: np.ndarray, temoin: np.ndarray, jour: int, semaines: int = SEMAINES) -> dict[int, float]:
    """Le même calcul à des dates où rien n'a été annoncé, toutes les 4 semaines, sans toucher au vrai « après »."""
    return {j: effet(service, temoin, j, semaines) for j in range(jour - 7 * semaines, 7 * semaines - 1, -28)}


def mesurer(series: dict, nom: str, jour: int, temoins: list[str], semaines: int = SEMAINES) -> dict:
    service, groupe = series[nom], sum(series[t] for t in temoins)
    e = effet(service, groupe, jour, semaines)
    bas, haut = hasard(service, groupe, jour, semaines)
    faux = fausses_dates(service, groupe, jour, semaines)
    bruit = max(map(abs, faux.values()))
    # On garde la plus large des deux fourchettes : hasard des semaines, ou erreur vue aux fausses dates.
    bas_final, haut_final = min(bas, e - bruit), max(haut, e + bruit)
    autres = {t: effet(series[t], groupe - series[t], jour, semaines) for t in temoins}
    r = lambda x: round(float(np.exp(x)), 2)
    un_an_avant = effet(service, groupe, jour - 364, semaines) if jour - 364 >= 7 * semaines else None
    return {"avant": int(total(service, jour - 7 * semaines, semaines)), "apres": int(total(service, jour, semaines)),
            "temoins_avant": int(total(groupe, jour - 7 * semaines, semaines)), "temoins_apres": int(total(groupe, jour, semaines)),
            "effet": r(e), "fourchette_hasard": [r(bas), r(haut)], "fourchette": [r(bas_final), r(haut_final)],
            "effet_visible": bool(bas_final > 0 or haut_final < 0),
            "fausses_dates": {date.fromordinal(JOUR_0.toordinal() + j).isoformat(): r(x) for j, x in faux.items()},
            "meme_date_un_an_avant": None if un_an_avant is None else r(un_an_avant),
            "faux_services": {t: r(x) for t, x in autres.items()},
            "faux_services_aussi_forts": sum(abs(x) >= abs(e) for x in autres.values())}


def meme_saison(service: np.ndarray, temoin: np.ndarray, jour: int, semaines: int = SEMAINES) -> dict:
    """AJOUTÉ APRÈS COUP : compare « après » aux mêmes semaines un an plus tôt, pour enlever l'effet des saisons.
    C'est une piste, pas le résultat officiel : l'idée est venue en regardant les données."""
    avant = jour - 364
    e = lambda j: sum(s * np.log((total(v, j, semaines) + 0.5) / (total(v, j - 364, semaines) + 0.5)) for s, v in ((1, service), (-1, temoin)))
    # Une fausse date n'est possible que si son « après » finit avant le vrai changement, et si l'année d'avant existe.
    faux = {date.fromordinal(JOUR_0.toordinal() + j).isoformat(): round(float(np.exp(e(j))), 2) for j in range(jour - 7 * semaines, 363, -28)}
    return {"un_an_avant": int(total(service, avant, semaines)), "apres": int(total(service, jour, semaines)),
            "temoins_un_an_avant": int(total(temoin, avant, semaines)), "temoins_apres": int(total(temoin, jour, semaines)),
            "effet": round(float(np.exp(e(jour))), 2), "fausses_dates": faux}


def lire(c, irritants: list[str] | None = None, motif: str | None = None, sans_nouveau_bouton: bool = False) -> dict:
    """Commentaires par service et par jour, à la date d'ÉCRITURE : c'est elle qui suit le changement."""
    lignes = c.execute("""
        with boutons as (select service, origine, min(publie_le) arrive_le from propre.commentaire group by 1, 2)
        select c.service, c.ecrit_le - %(j0)s::date, count(*)
        from propre.commentaire c join analyses.classement k on k.commentaire_id = c.id
        left join boutons b on b.service = c.service and b.origine is not distinct from c.origine
        where c.service is not null and c.ecrit_le >= %(j0)s
          and (%(irritants)s::text[] is null or k.irritant = any(%(irritants)s))
          and (%(motif)s::text is null or c.titre || ' ' || c.texte ~* %(motif)s)
          and (not %(sans)s or b.arrive_le < date '2023-03-01')
        group by 1, 2""", {"j0": JOUR_0, "irritants": irritants, "motif": motif, "sans": sans_nouveau_bouton}).fetchall()
    fin = c.execute("select max(ecrit_le) - %s::date + 1 from propre.commentaire", [JOUR_0]).fetchone()[0]
    series: dict = {}
    for service, jour, n in lignes:
        series.setdefault(service, np.zeros(fin))[jour] = n
    return series


def main() -> None:
    sortie = {}
    with connexion() as c:
        base, large, sans = lire(c, CONNEXION), lire(c, CONNEXION_LARGE), lire(c, CONNEXION, sans_nouveau_bouton=True)
        tout, code = lire(c), lire(c, motif=CODE)
    vide = np.zeros(len(next(iter(tout.values()))))
    for cle, cas in CAS.items():
        nom, jour = cas["service"], (cas["date"] - JOUR_0).days
        avis = choisir_temoins(base, nom, jour)
        temoins = sorted(s for s, raison in avis.items() if raison is None)
        complet = lambda series: {s: series.get(s, vide) for s in (nom, *temoins)}
        tous = [s for s in avis if s not in EXCLUS]
        sortie[cle] = {
            "service": nom, "date": cas["date"].isoformat(), "role": cas["role"], "source": cas["source"], "semaines": SEMAINES,
            "temoins": temoins, "candidats_refuses": {s: x for s, x in avis.items() if x},
            "resultat": mesurer(base, nom, jour, temoins),
            "variantes": {
                "13 semaines": mesurer(base, nom, jour, temoins, 13),
                "connexion, FranceConnect et compte": mesurer(complet(large), nom, jour, temoins),
                "sans les nouveaux boutons d'avis": mesurer(complet(sans), nom, jour, temoins),
                "tous les commentaires": mesurer(complet(tout), nom, jour, temoins)},
            "apres_coup": {"meme_saison_un_an_avant": meme_saison(base[nom], sum(base[t] for t in tous), jour),
                           "temoins": len(tous),
                           "par_mois": {f"{a}-{m:02}": int(base[nom][(date(a, m, 1) - JOUR_0).days:(date(a + m // 12, m % 12 + 1, 1) - JOUR_0).days].sum())
                                        for a in (2023, 2024, 2025) for m in range(1, 13) if (a, m) > (2023, 1)}},
            "commentaires_sur_un_code": {"avant": int(total(code.get(nom, vide), jour - 7 * SEMAINES, SEMAINES)),
                                         "apres": int(total(code.get(nom, vide), jour, SEMAINES))}}
    (RACINE / "docs" / "resultats" / "10_impact.json").write_text(
        json.dumps(sortie, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(sortie, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
