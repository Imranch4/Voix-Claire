"""Écrit tout le projet Power BI (modèle TMDL et 3 pages PBIR) à partir de ce fichier.

    python outils/creer_powerbi.py       (Power BI Desktop FERMÉ, sinon il écrasera ces fichiers)

Le modèle lit les tables du schéma « rapport », préparées par src/rapport.py. Aucun mot de passe n'est écrit ici.
"""
import json
import uuid
from pathlib import Path

DOSSIER = Path(__file__).resolve().parent.parent / "powerbi"
NOM = "Voix Claire"
RAPPORT, MODELE = DOSSIER / f"{NOM}.Report", DOSSIER / f"{NOM}.SemanticModel"
SCHEMAS = "https://developer.microsoft.com/json-schemas/fabric"
THEME = "Fluent2-CY26SU12"
SERVEUR, BASE = "127.0.0.1:5434", "voix_claire"
NOTE = "Commentaires publiés sur Services Publics+ (Licence Ouverte 2.0), pas tous les usagers. Projet personnel, sans lien avec Framatome."


def identifiant(*morceaux: str) -> str:
    """Toujours le même pour le même objet : Git ne montre que les vrais changements."""
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "voix-claire/" + "/".join(morceaux)))


# ------------------------------------------------------------ Le modèle

T, E, D, J, B = "string", "int64", "double", "dateTime", "boolean"
ENTIER, UN, DEUX, POURCENT = "#,0", "#,0.0", "0.00", "0.0 %;-0.0 %;0.0 %"

# table Power BI : (table SQL, {colonne: type}, [(mesure, DAX, format, explication)])
TABLES = {
    "Dates": ("jour", {"jour": J, "annee": E, "mois_numero": E, "mois": T, "debut_mois": J, "semaine": J}, []),
    "Irritants": ("irritant", {"irritant": T, "libelle": T, "suivi_par_l_alerte": B}, []),
    "Services": ("service", {"service": T}, []),
    "Commentaires": ("commentaire", {"id": E, "service": T, "irritant": T, "publie_le": J, "ecrit_le": J}, [
        ("Commentaires publiés", "COUNTROWS ( Commentaires )", ENTIER, "Commentaires négatifs sur une démarche en ligne, à leur date de publication."),
        ("Commentaires numériques", 'CALCULATE ( [Commentaires publiés], KEEPFILTERS ( Irritants[irritant] <> "hors_numerique" ) )', ENTIER,
         "Sans ceux qui ne parlent pas d'un problème numérique."),
        ("Part des commentaires publiés", "DIVIDE ( [Commentaires publiés], CALCULATE ( [Commentaires publiés], REMOVEFILTERS ( Irritants ) ) )", POURCENT,
         "Part des commentaires publiés, jamais « des usagers »."),
        ("Commentaires écrits", "CALCULATE ( [Commentaires publiés], USERELATIONSHIP ( Commentaires[ecrit_le], Dates[jour] ) )", ENTIER,
         "Le même compte, à la date d'écriture : c'est elle qui sert à mesurer un impact."),
    ]),
    "Alertes": ("alerte", {"alerte_id": E, "service": T, "irritant": T, "semaine": J, "nombre": E, "habituel": D, "nouveau_bouton": B, "verdict": T}, [
        ("Alertes levées", "COUNTROWS ( Alertes )", ENTIER, "Au moins 10 commentaires dans la semaine, et 2 fois la moyenne des 8 semaines d'avant."),
        ("Fausses alertes", 'CALCULATE ( [Alertes levées], KEEPFILTERS ( Alertes[verdict] = "fausse alerte" ) )', ENTIER, "Aucun pic dans les 8 semaines."),
        ("Part de fausses alertes", 'DIVIDE ( [Fausses alertes], CALCULATE ( [Alertes levées], KEEPFILTERS ( Alertes[verdict] <> "trop récent" ) ) )', POURCENT,
         "Parmi les alertes qu'on peut déjà juger."),
        ("Fausses alertes au test 2025-2026", "CALCULATE ( [Part de fausses alertes], Dates[jour] >= DATE ( 2025, 1, 6 ) )", POURCENT,
         "Le chiffre honnête : la règle a été choisie sur 2023-2024. Cible : 33,3 % au plus."),
    ]),
    "Enquêtes": ("enquete", {"enquete_id": E, "alerte_id": E, "libelle": T, "origine": T, "fin": T, "nb_pourquoi": E, "appels": E, "jetons": E,
                             "secondes": D, "conclusion": T, "ce_qui_manque": T, "etat_fiche": T}, [
        ("Enquêtes menées", "COUNTROWS ( 'Enquêtes' )", ENTIER, "Enquêtes de l'agent avec le modèle principal."),
        ("Enquêtes menées au total", "CALCULATE ( [Enquêtes menées], REMOVEFILTERS () )", ENTIER, "Ne change pas quand on choisit une enquête."),
        ("Pourquoi prouvés", "SUM ( 'Enquêtes'[nb_pourquoi] )", ENTIER, "Chaque preuve a été vérifiée par le programme."),
        ("Pourquoi par enquête", "DIVIDE ( [Pourquoi prouvés], [Enquêtes menées] )", UN, "Sur 5 au maximum."),
        ("Appels par enquête", "AVERAGE ( 'Enquêtes'[appels] )", UN, "Appels à l'IA. Le quota gratuit est de 100 par jour."),
        ("Jetons par enquête", "AVERAGE ( 'Enquêtes'[jetons] )", ENTIER, "Agent et relecteur."),
        ("Conclusion de l'enquête", "SELECTEDVALUE ( 'Enquêtes'[conclusion], \"Choisis une enquête dans la liste.\" )", None, "Écrite par le programme, pas par l'IA."),
        ("Ce qui manque", "SELECTEDVALUE ( 'Enquêtes'[ce_qui_manque], \"\" )", None, "Ce qu'il faudrait vérifier pour aller plus loin."),
    ]),
    "Pourquoi": ("pourquoi", {"enquete_id": E, "rang": E, "pourquoi": T, "reponse": T, "type_preuve": T, "preuve": T}, []),
    "Impact": ("impact", {"cas": T, "date_changement": J, "calcul": T, "ordre": E, "avant": E, "apres": E, "temoins_avant": E, "temoins_apres": E,
                          "effet": D, "bas": D, "haut": D, "verdict": T}, [
        ("Effet estimé", "CALCULATE ( SELECTEDVALUE ( Impact[effet] ), KEEPFILTERS ( Impact[ordre] = 0 ) )", DEUX, "1 = aucun effet. Règle écrite avant le calcul."),
        ("Fourchette de l'effet", 'CALCULATE ( "de × " & FORMAT ( SELECTEDVALUE ( Impact[bas] ), "0.00" ) & " à × " & FORMAT ( SELECTEDVALUE ( Impact[haut] ), "0.00" ), '
         'KEEPFILTERS ( Impact[ordre] = 0 ) )', None, "Si elle contient 1, on ne peut pas conclure."),
        ("Verdict de la mesure", "CALCULATE ( SELECTEDVALUE ( Impact[verdict] ), KEEPFILTERS ( Impact[ordre] = 0 ) )", None, "Résultat officiel."),
        ("Variation avant / après sans témoin", "CALCULATE ( DIVIDE ( SELECTEDVALUE ( Impact[apres] ), SELECTEDVALUE ( Impact[avant] ) ) - 1, KEEPFILTERS ( Impact[ordre] = 0 ) )",
         "+0 %;-0 %;0 %", "Le chiffre trompeur : il oublie les saisons."),
    ]),
}
# (de, vers, active)
RELATIONS = [("Commentaires.publie_le", "Dates.jour", True), ("Commentaires.ecrit_le", "Dates.jour", False),
             ("Commentaires.irritant", "Irritants.irritant", True), ("Commentaires.service", "Services.service", True),
             ("Alertes.semaine", "Dates.jour", True), ("Alertes.irritant", "Irritants.irritant", True), ("Alertes.service", "Services.service", True),
             ("Enquêtes.alerte_id", "Alertes.alerte_id", True), ("Pourquoi.enquete_id", "Enquêtes.enquete_id", True)]
CLES = {"Dates": "jour", "Irritants": "irritant", "Services": "service", "Alertes": "alerte_id", "Enquêtes": "enquete_id"}
TRI = {("Dates", "mois"): "mois_numero", ("Impact", "calcul"): "ordre"}


def nom_tmdl(nom: str) -> str:
    return nom if nom.isidentifier() else "'" + nom.replace("'", "''") + "'"


def table_tmdl(nom: str) -> str:
    source, colonnes, mesures = TABLES[nom]
    l = [f"table {nom_tmdl(nom)}", f"\tlineageTag: {identifiant(nom)}"] + (["\tdataCategory: Time"] if nom == "Dates" else []) + [""]
    for m, dax, forme, aide in mesures:
        l += [f"\t/// {aide}", f"\tmeasure {nom_tmdl(m)} = {dax}"] + ([f"\t\tformatString: {forme}"] if forme else []) + [f"\t\tlineageTag: {identifiant(nom, 'mesure', m)}", ""]
    for c, type_ in colonnes.items():
        l += [f"\tcolumn {c}", f"\t\tdataType: {type_}"] + (["\t\tisKey"] if CLES.get(nom) == c else [])
        l += {E: ["\t\tformatString: 0"], J: ["\t\tformatString: dd/mm/yyyy"], D: ["\t\tformatString: 0.00"]}.get(type_, [])
        l += [f"\t\tlineageTag: {identifiant(nom, c)}", "\t\tsummarizeBy: none", f"\t\tsourceColumn: {c}"]
        l += [f"\t\tsortByColumn: {TRI[nom, c]}"] if (nom, c) in TRI else []
        l += ["", "\t\tannotation SummarizationSetBy = User"] + (["", "\t\tannotation UnderlyingDateTimeDataType = Date"] if type_ == J else []) + [""]
    l += [f"\tpartition {nom_tmdl('rapport ' + source)} = m", "\t\tmode: import", "\t\tsource =", "\t\t\t\tlet",
          f'\t\t\t\t    Source = PostgreSQL.Database("{SERVEUR}", "{BASE}"),', f'\t\t\t\t    Lignes = Source{{[Schema="rapport",Item="{source}"]}}[Data]',
          "\t\t\t\tin", "\t\t\t\t    Lignes", "", "\tannotation PBI_ResultType = Table", ""]
    return "\n".join(l)


def ecrire(chemin: Path, contenu) -> None:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    texte = contenu if isinstance(contenu, str) else json.dumps(contenu, ensure_ascii=False, indent=2) + "\n"
    chemin.write_text(texte, encoding="utf-8", newline="\n")


def plateforme(genre: str) -> dict:
    return {"$schema": f"{SCHEMAS}/gitIntegration/platformProperties/2.0.0/schema.json", "metadata": {"type": genre, "displayName": NOM},
            "config": {"version": "2.0", "logicalId": identifiant(genre)}}


def ecrire_modele() -> None:
    d = MODELE / "definition"
    ecrire(MODELE / ".platform", plateforme("SemanticModel"))
    ecrire(MODELE / "definition.pbism", {"version": "4.2", "settings": {}})
    ecrire(d / "database.tmdl", "database\n\tcompatibilityLevel: 1606\n")
    ordre = json.dumps([f"rapport {t[0]}" for t in TABLES.values()], ensure_ascii=False)
    ecrire(d / "model.tmdl", "\n".join([
        "model Model", "\tculture: fr-FR", "\tdefaultPowerBIDataSourceVersion: powerBI_V3", "\tsourceQueryCulture: fr-FR", "\tdataAccessOptions",
        "\t\tlegacyRedirects", "\t\treturnErrorValuesAsNull", "", "annotation __PBI_TimeIntelligenceEnabled = 0", "", f"annotation PBI_QueryOrder = {ordre}", "",
        *(f"ref table {nom_tmdl(t)}" for t in TABLES), ""]))
    for t in TABLES:
        ecrire(d / "tables" / f"{t}.tmdl", table_tmdl(t))
    cle = lambda x: ".".join(nom_tmdl(m) for m in x.split("."))
    ecrire(d / "relationships.tmdl", "\n".join(
        f"relationship {identifiant(a, b)}\n" + ("" if active else "\tisActive: false\n") + f"\tfromColumn: {cle(a)}\n\ttoColumn: {cle(b)}\n"
        for a, b, active in RELATIONS))


# ------------------------------------------------------------ Les pages

def lit(v: str) -> dict:
    return {"expr": {"Literal": {"Value": v}}}


def txt(v: str) -> dict:
    return lit("'" + v.replace("'", "''") + "'")


def verifier(table: str, nom: str, mesure: bool) -> None:
    connus = [m[0] for m in TABLES[table][2]] if mesure else TABLES[table][1]
    assert nom in connus, f"{table}[{nom}] n'existe pas"


def mes(table: str, nom: str, affiche: str | None = None) -> dict:
    verifier(table, nom, True)
    return {"field": {"Measure": {"Expression": {"SourceRef": {"Entity": table}}, "Property": nom}},
            "queryRef": f"{table}.{nom}", "nativeQueryRef": nom} | ({"displayName": affiche} if affiche else {})


def col(table: str, nom: str, affiche: str | None = None) -> dict:
    verifier(table, nom, False)
    return {"field": {"Column": {"Expression": {"SourceRef": {"Entity": table}}, "Property": nom}},
            "queryRef": f"{table}.{nom}", "nativeQueryRef": nom} | ({"displayName": affiche} if affiche else {})


def visuel(genre: str, roles: dict, titre: str | None = None, tri: tuple | None = None, objets: dict | None = None) -> dict:
    q = {"queryState": {r: {"projections": [p | ({"active": True} if "Column" in p["field"] and r in ("Category", "Values") and genre != "tableEx" else {})
                                            for p in ps]} for r, ps in roles.items()}}
    if tri:
        q["sortDefinition"] = {"sort": [{"field": tri[0]["field"], "direction": tri[1]}], "isDefaultSort": False}
    v = {"visualType": genre, "query": q, "drillFilterOtherVisuals": True} | ({"objects": objets} if objets else {})
    if titre:
        v["visualContainerObjects"] = {"title": [{"properties": {"show": lit("true"), "text": txt(titre)}}]}
    return v


def carte(table: str, mesure: str) -> dict:
    return visuel("cardVisual", {"Data": [mes(table, mesure)]})


def liste(table: str, nom: str, entete: str, unique: bool = False, deroulante: bool = False) -> dict:
    objets = {"data": [{"properties": {"mode": txt("Dropdown" if deroulante else "Basic")}}], "header": [{"properties": {"text": txt(entete)}}]}
    if unique:
        objets["selection"] = [{"properties": {"singleSelect": lit("true")}}]
    return visuel("slicer", {"Values": [col(table, nom)]}, objets=objets)


def note(t: str, taille: int = 12, gras: bool = False) -> dict:
    style = {"fontSize": f"{taille}pt"} | ({"fontWeight": "bold"} if gras else {})
    return {"visualType": "textbox", "drillFilterOtherVisuals": True, "objects": {"general": [{"properties": {"paragraphs": [
        {"textRuns": [{"value": x, "textStyle": style}]} for x in t.split("\n")]}}]}}


def filtre(table: str, nom: str, valeurs: list[str], sauf: bool = False) -> dict:
    verifier(table, nom, False)
    dans = {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "f"}}, "Property": nom}}],
                   "Values": [[{"Literal": {"Value": v}}] for v in valeurs]}}
    return {"name": identifiant("filtre", table, nom, *valeurs).replace("-", "")[:20], "type": "Categorical",
            "field": {"Column": {"Expression": {"SourceRef": {"Entity": table}}, "Property": nom}},
            "filter": {"Version": 2, "From": [{"Name": "f", "Entity": table, "Type": 0}],
                       "Where": [{"Condition": {"Not": {"Expression": dans}} if sauf else dans}]}}


def page_irritants() -> list:
    numerique = [filtre("Irritants", "irritant", ["'hors_numerique'"], sauf=True)]
    return [
        (20, 10, 1440, 60, note("Irritants et alertes : de quoi parlent les commentaires, et qu'est-ce qui monte ?", 24, True)),
        (1480, 0, 190, 200, liste("Dates", "annee", "Année")),
        (1680, 0, 220, 200, liste("Services", "service", "Service", deroulante=True)),
        *((20 + i * 288, 80, 276, 115, carte(t, m)) for i, (t, m) in enumerate([
            ("Commentaires", "Commentaires publiés"), ("Commentaires", "Commentaires numériques"), ("Alertes", "Alertes levées"),
            ("Alertes", "Part de fausses alertes"), ("Alertes", "Fausses alertes au test 2025-2026")])),
        (20, 210, 760, 400, visuel("clusteredBarChart", {"Category": [col("Irritants", "libelle", "Irritant")], "Y": [mes("Commentaires", "Commentaires publiés")]},
                                   "Commentaires publiés par irritant (problèmes numériques)", (mes("Commentaires", "Commentaires publiés"), "Descending")), numerique),
        (800, 210, 1100, 400, visuel("lineChart", {"Category": [col("Dates", "semaine", "Semaine")], "Y": [mes("Commentaires", "Commentaires publiés")],
                                                   "Series": [col("Irritants", "libelle", "Irritant")]},
                                     "Commentaires publiés par semaine : les 5 irritants suivis par l'alerte", (col("Dates", "semaine"), "Ascending")),
         [filtre("Irritants", "suivi_par_l_alerte", ["true"])]),
        (20, 625, 1880, 355, visuel("tableEx", {"Values": [
            col("Alertes", "alerte_id", "N°"), col("Alertes", "semaine", "Semaine du"), col("Alertes", "service", "Service"), col("Irritants", "libelle", "Irritant"),
            col("Alertes", "nombre", "Commentaires"), col("Alertes", "habituel", "Moyenne des 8 semaines d'avant"),
            col("Alertes", "nouveau_bouton", "Nouveau bouton d'avis ?"), col("Alertes", "verdict", "Vu après coup")]},
                                    "Les alertes, de la plus récente à la plus ancienne", (col("Alertes", "semaine"), "Descending"))),
        (20, 990, 1880, 85, note("L'alerte détecte la hausse la semaine même, elle ne l'annonce pas à l'avance. Cibles manquées : 14 jours d'avance, et 33,3 % de fausses alertes au plus.\n"
                                 "Irritants attribués par un modèle qui se trompe parfois : lire les ordres de grandeur. « Suivi », « appareil » et « ergonomie » sont fragiles. " + NOTE)),
    ]


def page_enquete() -> list:
    return [
        (20, 10, 1880, 60, note("Enquête : les pourquoi de l'agent, avec leurs preuves", 24, True)),
        (20, 80, 520, 660, liste("Enquêtes", "libelle", "Choisis une enquête", unique=True)),
        *((560 + i * 338, 80, 326, 115, carte("Enquêtes", m)) for i, m in enumerate(["Pourquoi prouvés", "Appels par enquête", "Jetons par enquête", "Enquêtes menées au total"])),
        (560, 210, 1340, 530, visuel("tableEx", {"Values": [col("Pourquoi", "rang", "N°"), col("Pourquoi", "pourquoi", "Pourquoi ?"), col("Pourquoi", "reponse", "Réponse"),
                                                            col("Pourquoi", "type_preuve", "Type de preuve"), col("Pourquoi", "preuve", "Preuve")]},
                                     "Chaque réponse a une preuve vérifiée par le programme", (col("Pourquoi", "rang"), "Ascending"))),
        (20, 755, 930, 225, visuel("tableEx", {"Values": [col("Enquêtes", "conclusion", "Conclusion, écrite par le programme"), col("Enquêtes", "fin", "Fin de l'enquête")]}, "Ce que l'enquête montre")),
        (970, 755, 930, 225, visuel("tableEx", {"Values": [col("Enquêtes", "ce_qui_manque", "À vérifier"), col("Enquêtes", "etat_fiche", "État de la fiche")]}, "Ce qui manque")),
        (20, 990, 1880, 85, note("Cause probable, à confirmer sur le terrain (Gemba). Une citation vraie peut être mal choisie : une personne juge les preuves.\n"
                                 "Les commentaires sont masqués. L'agent ne peut que lire. " + NOTE)),
    ]


def page_impact() -> list:
    caf = [filtre("Services", "service", ["'CAF'"]), filtre("Irritants", "irritant", ["'connexion'"]), filtre("Dates", "annee", ["2023L", "2024L", "2025L"])]
    return [
        (20, 10, 1400, 60, note("Impact : le code ajouté à la connexion a-t-il changé les commentaires négatifs ?", 24, True)),
        (1480, 0, 420, 200, liste("Impact", "cas", "Cas étudié", unique=True)),
        *((20 + i * 360, 80, 348, 115, carte("Impact", m)) for i, m in enumerate(
            ["Verdict de la mesure", "Effet estimé", "Fourchette de l'effet", "Variation avant / après sans témoin"])),
        (20, 210, 920, 480, visuel("clusteredColumnChart", {"Category": [col("Dates", "mois", "Mois")], "Series": [col("Dates", "annee", "Année")],
                                                            "Y": [mes("Commentaires", "Commentaires écrits")]},
                                   "Le piège des saisons : commentaires « connexion » de la CAF, par mois d'écriture", (col("Dates", "mois"), "Ascending")), caf),
        (960, 210, 940, 480, note(
            "Comment lire cette page\n\n"
            "• Effet × 1 = aucun changement. × 2 = deux fois plus de commentaires que chez les témoins.\n"
            "• Si la fourchette contient 1, on ne peut pas conclure. C'est le cas ici, pour les deux services.\n"
            "• « Aucun effet visible » ne veut pas dire « aucun effet » : il y a trop peu de commentaires.\n\n"
            "Pourquoi un simple avant / après trompe\n\n"
            "• À la CAF, il annoncerait une baisse de 42 %.\n"
            "• Mais chaque été, des bailleurs n'arrivent pas à déclarer leurs loyers. Ce pic est dans « avant », pas dans « après ».\n\n"
            "La règle de calcul a été écrite avant de voir le résultat.", 14)),
        (20, 705, 1880, 275, visuel("tableEx", {"Values": [
            col("Impact", "cas", "Service"), col("Impact", "calcul", "Calcul"), col("Impact", "avant", "Avant"), col("Impact", "apres", "Après"),
            col("Impact", "temoins_avant", "Témoins avant"), col("Impact", "temoins_apres", "Témoins après"), col("Impact", "effet", "Effet (×)"),
            col("Impact", "bas", "Bas (×)"), col("Impact", "haut", "Haut (×)"), col("Impact", "verdict", "Verdict")]},
                                    "Le résultat officiel et ses variantes")),
        (20, 990, 1880, 85, note("26 semaines avant et après (13 pour une variante), comparées à des services dont la connexion n'a pas changé. Le but du code est la sécurité, pas de réduire les plaintes.\n" + NOTE)),
    ]


def ecrire_pages() -> None:
    ecrire(DOSSIER / f"{NOM}.pbip", {"version": "1.0", "artifacts": [{"report": {"path": f"{NOM}.Report"}}], "settings": {"enableAutoRecovery": True}})
    ecrire(RAPPORT / ".platform", plateforme("Report"))
    ecrire(RAPPORT / "definition.pbir", {"version": "4.0", "datasetReference": {"byPath": {"path": f"../{NOM}.SemanticModel"}}})
    d = RAPPORT / "definition"
    ecrire(d / "version.json", {"$schema": f"{SCHEMAS}/item/report/definition/versionMetadata/1.0.0/schema.json", "version": "2.0.0"})
    ecrire(d / "report.json", {
        "$schema": f"{SCHEMAS}/item/report/definition/report/3.5.0/schema.json",
        "themeCollection": {"baseTheme": {"name": THEME, "reportVersionAtImport": {"visual": "2.16.0", "report": "3.5.0", "page": "2.4.0"}, "type": "SharedResources"}},
        "resourcePackages": [{"name": "SharedResources", "type": "SharedResources", "items": [{"name": THEME, "path": f"BaseThemes/{THEME}.json", "type": "BaseTheme"}]}],
        "settings": {"useStylableVisualContainerHeader": True, "exportDataMode": "AllowSummarized", "defaultDrillFilterOtherVisuals": True,
                     "allowChangeFilterTypes": True, "useEnhancedTooltips": True, "useDefaultAggregateDisplayName": True}})
    pages = {"irritants": ("Irritants et alertes", page_irritants()), "enquete": ("Enquête", page_enquete()), "impact": ("Impact", page_impact())}
    noms = {p: identifiant("page", p).replace("-", "")[:20] for p in pages}
    for ancien in (d / "pages").glob("*/visuals/*/visual.json"):
        ancien.unlink()
        ancien.parent.rmdir()
    for p, (titre, visuels) in pages.items():
        for i, (x, y, w, h, v, *f) in enumerate(visuels):
            nom = identifiant("visuel", p, str(i)).replace("-", "")[:20]
            ecrire(d / "pages" / noms[p] / "visuals" / nom / "visual.json", {
                "$schema": f"{SCHEMAS}/item/report/definition/visualContainer/2.16.0/schema.json", "name": nom,
                "position": {"x": x, "y": y, "z": (i + 1) * 1000, "height": h, "width": w, "tabOrder": (i + 1) * 1000}, "visual": v}
                | ({"filterConfig": {"filters": f[0]}} if f else {}))
        ecrire(d / "pages" / noms[p] / "page.json", {"$schema": f"{SCHEMAS}/item/report/definition/page/2.2.0/schema.json", "name": noms[p],
                                                    "displayName": titre, "displayOption": "FitToPage", "height": 1080, "width": 1920})
    ecrire(d / "pages" / "pages.json", {"$schema": f"{SCHEMAS}/item/report/definition/pagesMetadata/1.1.0/schema.json",
                                        "pageOrder": list(noms.values()), "activePageName": noms["irritants"]})


def main() -> None:
    ecrire_modele()
    ecrire_pages()
    print(f"{len(TABLES)} tables, {sum(len(t[2]) for t in TABLES.values())} mesures, {len(RELATIONS)} relations, 3 pages")


if __name__ == "__main__":
    main()
