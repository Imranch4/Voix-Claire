"""
La liste des tâches du projet Voix Claire, étape par étape.

Elle est utilisée par outils/creer_taches_github.py pour créer les tâches
("issues") dans GitHub et les ranger dans le tableau GitHub Projects.

Chaque tâche : étape, titre, description, fait (True si déjà terminée).
Les codes F1…F7 renvoient aux fonctions de docs/03_cahier_des_charges.md.
"""

ETAPES = {
    0: "Préparation",
    1: "Besoin",
    2: "Faisabilité",
    3: "Cahier des charges",
    4: "Architecture",
    5: "Organisation",
    6: "Données",
    7: "Classement",
    8: "Alerte",
    9: "Agent enquêteur",
    10: "Mesure d'impact",
    11: "Évaluation et mise en ligne",
    99: "Plus tard",
}

TACHES = [
    # --- Déjà faites ---
    (0, "Créer le dépôt, le .gitignore et le .env.example",
     "Dépôt privé relié au dossier, secrets et données bloqués.", True),
    (1, "Rédiger la page besoin",
     "Utilisatrice, décisions, objectifs chiffrés fixés avant les données : docs/01_besoin.md.", True),
    (2, "Télécharger une version figée et contrôler le fichier",
     "Licence, empreinte SHA-1, colonnes, dates, volume sur le numérique : docs/02_faisabilite.md.", True),
    (3, "Rédiger le cahier des charges et la liste des 10 irritants",
     "F1 à F7, exemples vérifiés mot pour mot, règles de jugement : docs/03_cahier_des_charges.md.", True),
    (4, "Rédiger l'architecture et choisir le modèle d'IA",
     "Zones de la base, droits de l'agent, Groq et Ollama : docs/04_architecture.md.", True),
    (5, "Créer la liste des tâches dans GitHub Projects",
     "outils/creer_taches_github.py et docs/05_organisation.md.", True),

    # --- 6. Données (F1) ---
    (6, "Lancer PostgreSQL avec pgvector dans Docker",
     "Une commande pour démarrer, mot de passe lu dans .env, port 5434, joignable seulement depuis le PC. (F1)", False),
    (6, "Charger le périmètre dans le schéma brut",
     "84 972 commentaires attendus. (F1)", False),
    (6, "Masquer les données personnelles",
     "E-mail, téléphone, numéro de dossier, nom. Pseudonyme supprimé. Aussi dans les réponses des services. (F1)", False),
    (6, "Remplir le schéma propre",
     "Textes masqués, dates typées, services et canaux. (F1)", False),
    (6, "Créer le compte en lecture seule de l'agent",
     "Lit propre et analyses, jamais brut. Test : une écriture doit être refusée. (F1, F4)", False),
    (6, "Écrire les tests et les lancer sur GitHub Actions",
     "Tests du masquage sur des exemples inventés, et tests de la base. (F1)", False),

    # --- 7. Classement (F2) ---
    (7, "Tirer les 200 commentaires et préparer la feuille de classement",
     "150 retenus par le filtre et 50 écartés, avec un tirage reproductible. (F2)", False),
    (7, "Classer les 200 commentaires à la main",
     "Fait par Imran, sans voir la réponse des modèles. Relever aussi toute donnée personnelle mal masquée. (F2)", False),
    (7, "Méthode 1 : mots-clés",
     "Règles écrites sans regarder les 200. (F2)", False),
    (7, "Méthode 2 : modèle classique",
     "scikit-learn, toujours noté sur des commentaires qu'il n'a pas appris. (F2)", False),
    (7, "Méthode 3 : IA générative",
     "Groq, puis Ollama en comparaison. Consigne écrite sans regarder les 200. (F2)", False),
    (7, "Comparer les méthodes et classer tous les commentaires",
     "F1 moyen avec marge d'incertitude, cible 0,70. La meilleure méthode utilisable à grande échelle est gardée. (F2)", False),
    (7, "Calculer les vecteurs",
     "multilingual-e5-small, 3 à 4 heures, avec reprise après une coupure. (F2, F4)", False),

    # --- 8. Alerte (F3) ---
    (8, "Compter les commentaires par semaine, irritant et service",
     "À la date de publication, avec le total et l'origine des avis. (F3)", False),
    (8, "Écrire la règle d'alerte",
     "Signale une hausse inhabituelle et indique si un nouveau bouton d'avis peut l'expliquer. (F3)", False),
    (8, "Tester l'alerte sur le passé",
     "Avance médiane avant le pic (cible : 14 jours) et part de fausses alertes (cible : 1 sur 3 au plus). (F3)", False),

    # --- 9. Agent (F4, F5) ---
    (9, "Donner à l'agent ses outils de lecture",
     "Une requête SELECT à la fois, durée et lignes limitées ; recherche de commentaires proches. (F4)", False),
    (9, "Dérouler les 5 pourquoi avec LangGraph",
     "Une preuve à chaque niveau, arrêt si elle manque. Groq ou Ollama selon .env. (F4)", False),
    (9, "Vérifier les preuves par programme",
     "Citations retrouvées mot pour mot et requêtes relancées : 100 % attendu. (F4)", False),
    (9, "Suivre l'agent dans Langfuse",
     "Durée, jetons et étapes de chaque enquête, textes masqués seulement. (F4)", False),
    (9, "Remplir le brouillon de fiche A3",
     "Problème, causes, actions, suivi. Validé ou corrigé par une personne. (F5)", False),
    (9, "Résister aux ordres cachés dans un commentaire",
     "Faux commentaires piégés, écrits pour le test : l'agent ne doit pas obéir. (F4)", False),

    # --- 10. Impact (F6) ---
    (10, "Chercher un vrai changement daté avec sa source officielle",
     "Nouvelle version d'un site ou nouvelle procédure. S'il n'y en a pas, le dire. (F6)", False),
    (10, "Choisir le groupe témoin",
     "Services semblables sans changement, avec la même tendance avant la date. (F6)", False),
    (10, "Mesurer l'effet en fourchette",
     "Avant et après, comparé au groupe témoin. Refaire le calcul à de fausses dates pour vérifier la méthode. (F6)", False),

    # --- 11. Évaluation et mise en ligne (F7) ---
    (11, "Noter 20 enquêtes de l'agent",
     "Fait par Imran : chaque preuve est juste ou non. Cible : 80 %. (F4)", False),
    (11, "Tester 5 cas sans preuve",
     "L'agent doit s'arrêter 5 fois sur 5. (F4)", False),
    (11, "Mesurer le temps et le coût d'une enquête",
     "Durée, jetons et appels, lus dans les traces. (F4)", False),
    (11, "Construire le modèle Power BI",
     "Relations et mesures DAX, avec le serveur MCP de Microsoft. Sauvegarde avant. (F7)", False),
    (11, "Créer les 3 pages Power BI",
     "Irritants et alertes, enquête, impact. (F7)", False),
    (11, "Vérifier 15 chiffres de Power BI avec le SQL",
     "15 sur 15 attendus. (F7)", False),
    (11, "Enregistrer la démo de 90 secondes",
     "De l'alerte à la fiche A3 remplie. (F7)", False),
    (11, "Finir le README en français et en anglais",
     "Résultats, cibles manquées, limites, licence. (F7)", False),
    (11, "Contrôler l'historique puis rendre le dépôt public",
     "Ni secret, ni donnée personnelle, ni gros fichier. Décision d'Imran.", False),

    # --- Plus tard ---
    (99, "Version 2 : ajouter d'autres thèmes que le numérique",
     "Délais, accueil, téléphone. Seulement quand la version 1 fonctionne bien.", False),
]
