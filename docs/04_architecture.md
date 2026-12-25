# Étape 4 : l'architecture

## 1. Le schéma

```mermaid
flowchart TD
    A[Fichier officiel<br>data.gouv.fr] --> B[Nettoyage et masquage<br>Python]
    B --> C[(PostgreSQL + pgvector<br>textes masqués)]
    C --> D[Classement en irritants<br>scikit-learn]
    D --> C
    C --> E[Alerte<br>SQL et Python]
    E --> F[Agent enquêteur<br>LangGraph, lecture seule]
    C --> F
    F --> G[Brouillon de fiche A3]
    G --> H{Validation<br>par une personne}
    C --> I[Mesure d'impact<br>groupe témoin]
    C --> J[Rapport Power BI]
    E --> J
    I --> J
    F -. trace .-> K[Langfuse]
```

Tout tourne sur le PC, sauf deux services en ligne : le modèle d'IA (si on choisit
Groq) et Langfuse. Ils ne reçoivent que des **textes masqués**.

## 2. Le rôle de chaque outil

| Outil | Rôle | Pourquoi lui |
|---|---|---|
| Python | nettoyer, masquer, calculer | un seul langage pour tout le projet |
| PostgreSQL (Docker) | ranger les données et répondre en SQL | l'agent prouve ses chiffres par des requêtes que l'on peut relancer |
| pgvector | trouver des commentaires de sens proche | évite une deuxième base |
| sentence-transformers | transformer un texte en vecteur (une liste de nombres qui résume son sens) | gratuit, et rien ne sort du PC |
| scikit-learn | modèle classique de classement et mesures (F1) | rapide : c'est lui qui peut traiter tous les commentaires |
| LangGraph | dérouler l'enquête étape par étape | l'arrêt sans preuve est une règle du programme, pas une demande polie à l'IA |
| Langfuse | garder la trace de chaque appel : question, réponse, durée, jetons | on peut expliquer pourquoi l'agent a conclu cela |
| Power BI | montrer les résultats | demandé par l'offre visée |
| GitHub Actions | relancer les tests à chaque envoi | une erreur se voit tout de suite |

## 3. La base : quatre zones

| Zone (schéma) | Contenu | L'agent peut lire ? |
|---|---|---|
| `brut` | le périmètre, tel que publié | **non** |
| `propre` | textes masqués, sans pseudonyme | oui |
| `analyses` | irritants, vecteurs, volumes par semaine, alertes | oui |
| `enquete` | enquêtes, preuves, fiches A3 | non : c'est le programme qui y écrit |

## 4. L'agent

```mermaid
flowchart LR
    S[Alerte] --> P[Poser un pourquoi]
    P --> R[Chercher une preuve<br>SQL ou commentaires]
    R --> V{Preuve vérifiée<br>par le programme ?}
    V -- oui, moins de 5 pourquoi --> P
    V -- oui, 5e pourquoi --> A3[Brouillon A3]
    V -- non --> X[Arrêt : ce qui manque]
    X --> A3
```

**Il a le droit de :** lire `propre` et `analyses`, chercher des commentaires proches,
proposer une cause probable et une action.

**Il n'a pas le droit de :** modifier ou supprimer une donnée, lire `brut`, aller sur
internet, envoyer un message, valider sa propre fiche.

Ces interdictions ne reposent pas sur la bonne volonté de l'IA :

| Risque | Protection |
|---|---|
| L'agent modifie la base | un compte PostgreSQL à part, avec le seul droit de lecture |
| Une requête trop lourde | une seule requête `SELECT` à la fois, durée et nombre de lignes limités |
| L'agent invente une citation ou un chiffre | le programme recherche chaque citation mot pour mot et relance chaque requête |
| Un commentaire contient un ordre (« ignore tes consignes… ») | les commentaires sont présentés comme des données, et l'agent n'a aucun outil qui écrit ou envoie |
| Une donnée personnelle part en ligne | masquage avant le stockage dans `propre`, contrôle avant chaque envoi |

## 5. Le modèle d'IA : le choix

Limites lues le 25 décembre 2026 sur les pages officielles. Elles peuvent changer.

| | Groq, offre gratuite (`gpt-oss-120b`) | Ollama (`qwen2.5:7b`), sur le PC |
|---|---|---|
| Limites | [100 demandes et 200 000 jetons par jour, 8 000 jetons par minute](https://console.groq.com/docs/rate-limits) | aucune |
| Vitesse | rapide, mais freinée par ces limites | 17 s pour classer un seul commentaire court (un essai, hors chargement) |
| Données | envoyées aux États-Unis ; [pas conservées par défaut, sauf panne ou abus : 30 jours au plus](https://console.groq.com/docs/your-data) | ne sortent pas du PC |
| Risque | l'offre gratuite peut changer | trop lent pour une enquête complète |

*Jeton : un morceau de mot. C'est l'unité de compte des modèles d'IA.*

**Décision : Groq pour les enquêtes, Ollama en comparaison et en secours.** Un réglage
dans `.env` permet de passer de l'un à l'autre.

**Écarté : l'offre gratuite de Gemini.** Ses [conditions](https://ai.google.dev/gemini-api/terms)
exigent un service payant dès que l'application est ouverte à des utilisateurs en Europe.

### Ce que ce choix impose

- **L'IA générative ne peut pas classer les 84 972 commentaires.** Sur le PC, à 17 s
  chacun, il faudrait environ 17 jours sans arrêt. Avec Groq, le quota du jour ne suffit
  pas non plus. On la compare donc sur les 200 commentaires, puis **le modèle classique
  classe l'ensemble**. Si l'IA générative est nettement meilleure, elle pourra étiqueter
  un échantillon plus grand pour entraîner le modèle classique.
- **Environ 12 enquêtes par jour**, si une enquête demande 8 appels (estimation, à
  mesurer à l'étape 9). Les 20 enquêtes à noter prendront donc au moins 2 jours.
- **Les vecteurs sont calculés une seule fois**, sur le PC, avec `multilingual-e5-small` :
  7 textes par seconde (mesuré sur 300 commentaires), soit 3 à 4 heures pour tout. Le
  calcul devra pouvoir reprendre après une coupure.
- **Option à activer sur le compte Groq** : *Zero Data Retention*, pour qu'aucun texte ne
  soit conservé.

## 6. Le suivi avec Langfuse

L'[offre gratuite Hobby](https://langfuse.com/pricing) comprend 50 000 unités par mois,
2 utilisateurs et 30 jours d'accès aux données. C'est assez pour ce projet, mais les
traces importantes seront aussi enregistrées dans la zone `enquete`, car elles
disparaîtront de Langfuse après 30 jours.

## 7. Le coût

**0 €.** Aucune carte bancaire et aucun service payant.
