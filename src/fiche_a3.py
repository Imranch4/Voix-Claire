"""Enregistre une enquête, écrit sa fiche A3, et garde la décision d'une personne.

    python src/fiche_a3.py 3                                          affiche la fiche de l'enquête n° 3
    python src/fiche_a3.py 3 --decision validée --par Sofia
    python src/fiche_a3.py 3 --decision corrigée --par Sofia --remarque "La cause est plutôt ..."

L'agent ne peut pas valider sa propre fiche : son compte n'a aucun droit sur cette table.
"""
import argparse
import json
import os

from config import connexion
from telecharger_donnees import RACINE


def enregistrer(r: dict) -> int:
    fournisseur = os.environ.get("LLM_FOURNISSEUR", "groq")
    modele = os.environ.get("GROQ_MODELE" if fournisseur == "groq" else "OLLAMA_MODELE", "")
    with connexion() as c:
        c.execute((RACINE / "sql" / "04_enquetes.sql").read_text(encoding="utf-8"))
        return c.execute("""insert into enquete.enquete (alerte_id, modele, statut, niveaux, appels, jetons, secondes, contenu)
            values (%s, %s, %s, %s, %s, %s, %s, %s) returning id""",
            [r["alerte"]["id"], f"{fournisseur} {modele}", r["statut"], len(r["niveaux"]), r["appels"], r["jetons"], r["secondes"],
             json.dumps(r, ensure_ascii=False, default=str)]).fetchone()[0]


ABOUTIES = ("cause probable atteinte", "5 pourquoi atteints")


def cause(r: dict) -> str:
    """Écrite par le programme : l'IA y glissait des causes sans preuve, même quand la consigne l'interdisait."""
    dernier = r["niveaux"][-1]["reponse"]
    if r["statut"] in ABOUTIES:
        return dernier
    return f"**Cause non établie** : l'enquête s'est arrêtée avant. Dernier constat prouvé : {dernier}"


def _liste(elements: list[str]) -> str:
    return "\n".join(f"- {x}" for x in elements)


def rendre(r: dict, numero: int, decision: str = "brouillon", par: str | None = None, remarque: str | None = None) -> str:
    a, a3 = r["alerte"], r["a3"]
    lignes = [f"# Enquête {numero} : {a['irritant']}, {a['service']}",
              f"**État de la fiche : {decision}**" + (f" (par {par})" if par else " (à valider par une personne)"), ""]
    if remarque:
        lignes += [f"**Remarque :** {remarque}", ""]
    lignes += ["## 1. Problème", a3["probleme"] if a3 else "Pas de fiche complète : " + " ; ".join(r["problemes_a3"]) + ".", "",
               "## 2. Situation",
               f"Semaine du {a['semaine_du']} : **{a['commentaires_cette_semaine']} commentaires publiés**, contre "
               f"{str(a['moyenne_des_8_semaines_avant']).replace('.', ',')} par semaine en moyenne sur les 8 semaines d'avant."]
    if a["hausse_liee_a_un_nouveau_bouton_d_avis"]:
        lignes.append("⚠️ La hausse peut venir d'un nouveau bouton d'avis, et pas d'un problème nouveau.")
    lignes += ["", "## 3. Les pourquoi et leurs preuves"]
    for i, n in enumerate(r["niveaux"], 1):
        lignes += ["", f"**{i}. {n['pourquoi']}**", "", n["reponse"], ""]
        if n["outil"] == "sql":
            lignes += ["```sql", n["recherche"], "```", "Résultat : `" + json.dumps(n["resultat"][:5], ensure_ascii=False) + "`"
                       + (f" (5 lignes sur {len(n['resultat'])})" if len(n["resultat"]) > 5 else "")]
        else:
            lignes += [f"> « {' '.join(x['extrait'].split())} » (commentaire {x['id']})\n>" for x in n["citations"]]
    lignes += ["", f"**Fin de l'enquête :** {r['statut']}."]
    if r["manque"]:
        lignes.append(f"**Ce qui manque :** {r['manque']}")
    if a3:
        lignes += ["", "## 4. Cause probable", cause(r), "", "**Pistes non prouvées :**", _liste(a3["pistes"]), "", "## 5. À vérifier sur le terrain", _liste(a3["verifications_terrain"]),
                   "", "## 6. Actions proposées", _liste(a3["actions"]), "", "## 7. Suivi", _liste(a3["suivi"])]
    return "\n".join(lignes + ["", f"*{r['rappel']}*"])


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("numero", type=int)
    p.add_argument("--decision", choices=["validée", "corrigée", "rejetée"])
    p.add_argument("--par")
    p.add_argument("--remarque")
    a = p.parse_args()
    if a.decision and not a.par:
        p.error("--par est obligatoire : une décision porte le nom d'une personne")
    if a.decision == "corrigée" and not a.remarque:
        p.error("--remarque est obligatoire pour une correction")
    with connexion() as c:
        if a.decision:
            c.execute("update enquete.enquete set decision = %s, decide_par = %s, decide_le = now(), remarque = %s where id = %s",
                      [a.decision, a.par, a.remarque, a.numero])
        ligne = c.execute("select contenu, decision, decide_par, remarque from enquete.enquete where id = %s", [a.numero]).fetchone()
    print(rendre(ligne[0], a.numero, *ligne[1:]) if ligne else f"L'enquête {a.numero} n'existe pas.")


if __name__ == "__main__":
    main()
