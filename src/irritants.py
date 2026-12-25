"""Les 10 irritants et les 2 étiquettes hors liste (voir docs/03_cahier_des_charges.md).

Une seule source pour tout le projet : page de classement, mots-clés, consigne de l'IA.
"""

IRRITANTS = {
    "connexion": ("Connexion",
                  "L'usager a un compte mais ne peut pas y entrer : identifiant, mot de passe, code non reçu."),
    "franceconnect": ("FranceConnect et identité numérique",
                      "L'échec vient de FranceConnect, FranceConnect+, France Identité ou de l'Identité Numérique La Poste."),
    "compte": ("Gestion du compte",
               "Impossible de créer, activer, modifier, fusionner ou supprimer un compte."),
    "site_indisponible": ("Site indisponible ou lent",
                          "Le site ou la page entière ne s'ouvre pas, est en maintenance ou très lent."),
    "demarche_bloquee": ("Démarche bloquée",
                         "Le site s'ouvre, mais la démarche casse : message d'erreur, champ qui refuse une réponse juste, "
                         "bouton inactif, paiement impossible."),
    "pieces_jointes": ("Pièces jointes et documents",
                       "Impossible d'envoyer ou de télécharger un document : taille, format, fichier abîmé."),
    "ergonomie": ("Site difficile à utiliser",
                  "Tout fonctionne, mais l'usager ne trouve pas ou ne comprend pas."),
    "rendez_vous": ("Rendez-vous en ligne",
                    "Impossible de réserver en ligne : outil en panne ou aucun créneau affiché."),
    "suivi": ("Suivi et informations affichées",
              "L'espace en ligne montre une information fausse, ancienne ou disparue."),
    "appareil": ("Appareil imposé ou incompatible",
                 "Il faut un smartphone, ou bien le téléphone ou le navigateur n'est pas accepté."),
}
AUTRES = {
    "hors_numerique": ("Hors numérique",
                       "Retard de dossier, téléphone injoignable, accueil, désaccord sur un droit."),
    "autre_numerique": ("Autre numérique",
                        "Vrai problème numérique qui n'entre dans aucune case."),
}
ETIQUETTES = IRRITANTS | AUTRES

HESITATIONS = [
    "La connexion échoue et le texte cite FranceConnect comme cause : franceconnect, pas connexion.",
    "Aucune page ne s'ouvre, même avant la connexion : site_indisponible, pas connexion.",
    "L'erreur arrive en envoyant un fichier : pieces_jointes, pas demarche_bloquee.",
    "L'erreur arrive en prenant un rendez-vous : rendez_vous, pas demarche_bloquee.",
    "Le texte dit que l'appareil est la cause : appareil, avant tous les autres.",
    "Le dossier est en retard, mais son état affiché est juste : hors_numerique.",
    "Le texte parle seulement d'un agent ou du téléphone : hors_numerique.",
]
