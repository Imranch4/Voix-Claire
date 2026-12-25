"""Méthode 1 : classer avec des mots-clés.

Règles écrites avant le classement à la main des 200 commentaires. On lit les règles de
haut en bas : la première qui correspond gagne. L'ordre suit « Quand on hésite » du
cahier des charges. Un commentaire sans aucune règle est « hors numérique ».
"""
import re
import unicodedata

SITE = r"(?:site|page|portail|plateforme|serveur|application|appli|service en ligne)"
ECHEC = r"(?:impossible|n.arrive (?:pas|plus)|ne peux (?:pas|plus)|n.ai pas (?:pu|reussi)|echec|echoue|refuse|bloque|ne fonctionne (?:pas|plus)|ne marche (?:pas|plus)|probleme|erreur)"

REGLES = [
    ("appareil", rf"(?:telephone|smartphone|iphone|android|navigateur|ordinateur|tablette|mac).{{0,50}}(?:incompatible|pas compatible|non compatible|trop ancien|pas pris en charge|plus pris en charge)"
                 rf"|(?:oblig|impos|exig|il faut|necessite).{{0,40}}smartphone|(?:pas|sans) (?:de |d.)?smartphone"),
    ("franceconnect", rf"(?:france ?connect|france identite|identite numerique).{{0,120}}{ECHEC}|{ECHEC}.{{0,120}}(?:france ?connect|france identite|identite numerique)"),
    ("rendez_vous", rf"(?:rendez.?vous|\brdv\b|creneau).{{0,120}}(?:{SITE}|en ligne|internet|aucun|disponib|{ECHEC})|{ECHEC}.{{0,60}}(?:rendez.?vous|\brdv\b|creneau)"),
    ("pieces_jointes", rf"(?:telecharg|televers|joindre|deposer|upload|transmettre|transferer|scan).{{0,60}}(?:piece|document|fichier|photo|justificatif|pdf|attestation).{{0,100}}{ECHEC}"
                       rf"|{ECHEC}.{{0,80}}(?:telecharg|televers|upload|joindre (?:un|une|des|le|la|les))|fichier.{{0,30}}(?:trop (?:lourd|gros|volumineux)|endommage|corrompu)"),
    ("site_indisponible", rf"{SITE}.{{0,40}}(?:indisponible|inaccessible|en maintenance|hors service|en panne|sature|tres lent|trop lent|ne repond|ne s.ouvre|ne charge|\bhs\b)|page blanche|erreur (?:403|404|50[0-4])|en maintenance"),
    ("compte", r"(?:creer|creation|ouvrir|activer|activation|supprimer|suppression|fusionner|modifier|changer|rattacher).{0,40}(?:\bcompte\b|espace (?:personnel|perso|particulier|pro)|adresse (?:mail|e-mail|electronique)|numero de telephone)"
               r"|compte.{0,30}(?:existe deja|deja existant|desactive|supprime)"),
    ("connexion", rf"{ECHEC}.{{0,60}}(?:connect|connexion|identifi|acceder a mon (?:compte|espace))|(?:connect|connexion).{{0,40}}{ECHEC}"
                  r"|mot de passe|identifiant.{0,40}(?:incorrect|invalide|inconnu|perdu|oublie)|code (?:de securite|de verification|sms|de confirmation|d.acces).{0,60}(?:pas|jamais)"),
    ("demarche_bloquee", rf"message d.erreur|erreur technique|probleme technique|\bbug|dysfonctionnement|captcha|(?:formulaire|champ|case|bouton|rubrique|paiement|demarche|declaration|saisie|validation).{{0,60}}{ECHEC}"
                         r"|impossible de (?:valider|finaliser|payer|terminer|enregistrer|continuer|soumettre|declarer)|une erreur (?:est survenue|s.est produite)"),
    ("suivi", rf"(?:espace|compte|{SITE}).{{0,60}}(?:pas a jour|n.apparai|disparu|errone|incorrect|affiche)|(?:releve|historique|statut|suivi).{{0,40}}(?:pas a jour|disparu|errone|faux|incomplet)"),
    ("ergonomie", rf"(?:{SITE}|navigation|interface|parcours|demarche en ligne).{{0,60}}(?:complique|complexe|confus|pas clair|incomprehensible|pas intuitif|peu intuitif|illisible|mal fait|mal concu|labyrinthe)"
                  r"|usine a gaz|tourne en rond|ergonomi|parcours du combattant.{0,60}(?:site|internet|en ligne)"),
]
REGLES = [(nom, re.compile(motif)) for nom, motif in REGLES]


def simplifier(texte: str) -> str:
    """Minuscules, sans accents, sur une seule ligne."""
    sans_accent = unicodedata.normalize("NFKD", texte.lower())
    return " ".join("".join(c for c in sans_accent if not unicodedata.combining(c)).replace("’", "'").split())


def classer(titre: str, texte: str) -> str:
    t = simplifier(f"{titre} . {texte}")
    return next((nom for nom, motif in REGLES if motif.search(t)), "hors_numerique")
