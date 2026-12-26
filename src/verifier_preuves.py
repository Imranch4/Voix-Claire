"""Contrôle les preuves de l'agent. Ici, aucune IA : seulement des comparaisons exactes.

Preuve acceptée (règle de l'étape 3) :
- au moins 3 commentaires différents, cités mot pour mot avec leur numéro ;
- ou une requête SQL dont le résultat, relancé, est identique.
Dans les deux cas, chaque nombre écrit dans la réponse doit se trouver dans la preuve ou dans l'alerte.

Ce contrôle prouve que la preuve EXISTE. Il ne prouve pas qu'elle est pertinente : cela, une personne le juge.
"""
import json
import re

CITATION_MIN = 15   # caractères : une citation d'un mot ne prouve rien
CITATIONS_MIN = 3


# Les personnes qui publient un avis ne représentent pas tous les usagers.
GENERALISATION = re.compile(r"(plupart|majorité|moitié|totalité|ensemble|tous|toutes|%|pour cent)\s+(des|les|d['’])\s*(usag|utilisat|citoyen|personnes|gens)", re.I)


# Ces mots décrivent l'intérieur du site. Si aucun commentaire cité ne les écrit, l'agent les a devinés.
TECHNIQUE = re.compile(r"\b(serveurs?|scripts?|javascript|api|base de données|configurations?|code source|pare-feu|proxy|surcharges?|"
                       r"surchargée?s?|certificats?|migrations?|déploiements?|algorithmes?|réseau|bugs?|mises? à jour|maintenances?)\b", re.I)


def technique_devinee(texte: str, preuve: str) -> list[str]:
    mots = {m.lower() for m in TECHNIQUE.findall(texte)} - {m.lower() for m in TECHNIQUE.findall(preuve)}
    return ["cause technique absente de la preuve : " + ", ".join(sorted(mots))] if mots else []


def tourne_en_rond(texte: str, precedentes: list[str]) -> list[str]:
    """Vrai si la réponse reprend au moins 7 mots importants sur 10 d'une réponse précédente."""
    mots = lambda t: set(re.findall(r"\w{4,}", t.lower()))
    m = mots(texte)
    return ["la réponse répète un pourquoi précédent"] if m and any(len(m & mots(p)) / len(m) >= 0.7 for p in precedentes) else []


def generalise(texte: str) -> list[str]:
    m = GENERALISATION.search(texte)
    return [f"« {m.group(0)}… » : parle des commentaires publiés, pas de tous les usagers"] if m else []


def _espaces(texte: str) -> str:
    """Seules différences tolérées : les espaces et la forme des apostrophes."""
    return " ".join(texte.replace("’", "'").split())


def nombres(texte: str) -> set[str]:
    """« 1 200 » → 1200, « 3,5 » → 3.5, « 12,0 » → 12."""
    texte = re.sub(r"(?<=\d)[   ](?=\d{3}(?!\d))", "", texte)
    trouves = re.findall(r"\d+(?:[.,]\d+)?", texte)
    return {re.sub(r"\.0+$", "", n.replace(",", ".")).lstrip("0") or "0" for n in trouves}


def nombres_inventes(texte: str, *sources) -> list[str]:
    connus = set()
    for s in sources:
        connus |= nombres(s if isinstance(s, str) else json.dumps(s, ensure_ascii=False, default=str))
    return sorted(nombres(texte) - connus)


def verifier_citations(citations: list, montres: list[dict], lire_texte) -> tuple[list[dict], list[str]]:
    """Renvoie les citations exactes et les problèmes. Une citation fausse est jetée ; il doit en rester 3.
    « lire_texte » va chercher le texte dans la base."""
    problemes, bons = [], {}
    ids_montres = {m["id"] for m in montres}
    for x in citations if isinstance(citations, list) else []:
        numero, extrait = (x.get("id"), x.get("extrait")) if isinstance(x, dict) else (None, None)
        if not isinstance(numero, int) or numero not in ids_montres:
            problemes.append(f"commentaire {numero} : il n'a pas été montré à l'agent")
        elif not isinstance(extrait, str) or len(extrait.strip()) < CITATION_MIN:
            problemes.append(f"commentaire {numero} : citation trop courte")
        elif _espaces(extrait) not in _espaces(lire_texte(numero)):
            problemes.append(f"commentaire {numero} : citation introuvable mot pour mot")
        else:
            bons.setdefault(numero, x)
    if len(bons) < CITATIONS_MIN:
        problemes.append(f"{len(bons)} commentaire(s) bien cité(s), il en faut {CITATIONS_MIN}")
    return list(bons.values()), problemes


def verifier_sql(resultat: list[dict], relance: list[dict]) -> list[str]:
    if any("refus" in ligne for ligne in resultat):
        return ["la recherche avait été refusée"]
    if not resultat:
        return ["la requête n'a donné aucune ligne"]
    return [] if resultat == relance else ["la requête relancée ne donne pas le même résultat"]
