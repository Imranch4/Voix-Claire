# Étape 3 : le cahier des charges

Chiffres et exemples vérifiés par [`src/cadrage.py`](../src/cadrage.py) : chaque extrait
cité existe mot pour mot dans le fichier officiel.

## 1. Le périmètre

Les commentaires **négatifs**, publiés **depuis janvier 2023**, dont le canal est
« Démarche en ligne » ou « Compte ou espace personnel » : **84 972 commentaires** sur
262 services, soit 405 par semaine (médiane). 74 041 ont une réponse du service.

Tous ne parlent pas d'un problème numérique (voir l'[étape 2](02_faisabilite.md)). On ne
les écarte pas avec des mots-clés : c'est le classement (étape 7) qui fera le tri.

**Pourquoi 2023 ?** Avant, il y a trop peu de commentaires chaque semaine pour voir une
hausse. **Pourquoi seulement les négatifs ?** On cherche des irritants.

## 2. Ce que fait la version 1

| # | Fonction | Résultat attendu |
|---|---|---|
| F1 | **Préparer** les commentaires : nettoyer, masquer les données personnelles, ranger dans PostgreSQL | une base rechargeable en une commande, avec des tests |
| F2 | **Classer** chaque commentaire dans un irritant | 3 méthodes comparées, la meilleure est gardée |
| F3 | **Alerter** quand un irritant monte de façon inhabituelle | une liste d'alertes datées, testée sur le passé |
| F4 | **Enquêter** : l'agent mène les 5 pourquoi, avec une preuve à chaque niveau | une enquête lisible, ou un arrêt qui dit ce qui manque |
| F5 | **Rédiger** un brouillon de fiche A3 (problème, causes, actions, suivi) | un document validé ou corrigé par une personne |
| F6 | **Mesurer** l'effet d'un changement, avec un groupe témoin | un effet en fourchette, ou la méthode seule si aucun cas réel n'est trouvé |
| F7 | **Montrer** : rapport Power BI de 3 pages et démo de 90 secondes | 15 chiffres identiques au SQL, une vidéo |

## 3. Les 10 irritants

Un commentaire reçoit **un seul irritant : ce qui bloque l'usager en premier.**

| # | Irritant | Définition | Exemple réel (n° du commentaire) |
|---|---|---|---|
| 1 | **Connexion** | L'usager a un compte mais ne peut pas y entrer : identifiant, mot de passe, code non reçu | « depuis deux mois, je ne peux plus rien poster, car je n'arrive plus à me connecter. » (5731658) |
| 2 | **FranceConnect et identité numérique** | L'échec vient de FranceConnect, FranceConnect+, France Identité ou de l'Identité Numérique La Poste | « FranceConnect ne fonctionne pas et la procédure pour s’inscrire est bloquée depuis plusieurs mois. » (7408594) |
| 3 | **Gestion du compte** | Impossible de créer, activer, modifier, fusionner ou supprimer un compte | « A chaque fois que le compte n'est pas validé, il faut tout recommencer. » (7227122) |
| 4 | **Site indisponible ou lent** | Le site ou la page entière ne s'ouvre pas, est en maintenance ou très lent | « Cela fait 3 jours que la page affiche "403 Forbidden" » (6716160) |
| 5 | **Démarche bloquée** | Le site s'ouvre, mais la démarche casse : message d'erreur, champ qui refuse une réponse juste, bouton inactif, paiement impossible | « Et, toujours, la conclusion est : "erreur", sans en indiquer la cause ni la rubrique mal renseignée... » (6076192) |
| 6 | **Pièces jointes et documents** | Impossible d'envoyer ou de télécharger un document : taille, format, fichier abîmé | « Impossible de transmettre un fichier trop lourd même zippé. » (6270802) |
| 7 | **Site difficile à utiliser** | Tout fonctionne, mais l'usager ne trouve pas ou ne comprend pas | « Trouver la messagerie sur le site de l’agirc arrco est un véritable parcours du combattant. » (7453166) |
| 8 | **Rendez-vous en ligne** | Impossible de réserver en ligne : outil en panne ou aucun créneau affiché | « Elle vous emmène jusqu'à la dernière étape et refuse de valider (le bouton "Confirmer" clique dans le vide). » (7384242) |
| 9 | **Suivi et informations affichées** | L'espace en ligne montre une information fausse, ancienne ou disparue | « Vous vous rendez compte que votre demande a tout bonnement disparue. » (6521796) |
| 10 | **Appareil imposé ou incompatible** | Il faut un smartphone, ou bien le téléphone ou le navigateur n'est pas accepté | « L'application france identité ne fonctionne pas sur mon Android version 8.0.0. » (4885924) |

Deux étiquettes complètent la liste, sans être des irritants :

- **Hors numérique** : retard de dossier, téléphone injoignable, accueil, désaccord sur un droit.
- **Autre numérique** : vrai problème numérique qui n'entre dans aucune case. Si cette
  étiquette dépasse 10 % des commentaires numériques, la liste sera revue.

### Quand on hésite

| Situation | Choix |
|---|---|
| La connexion échoue et le texte cite FranceConnect comme cause | 2, pas 1 |
| Aucune page ne s'ouvre, même avant la connexion | 4, pas 1 |
| L'erreur arrive en envoyant un fichier | 6, pas 5 |
| L'erreur arrive en prenant un rendez-vous | 8, pas 5 |
| Le texte dit que l'appareil est la cause | 10, avant tous les autres |
| Le dossier est en retard, mais son état affiché est juste | hors numérique |
| Le texte parle seulement d'un agent ou du téléphone | hors numérique |

L'irritant 8 mélange deux causes : une panne de l'outil et un manque de créneaux.
C'est voulu : l'usager vit la même chose. L'enquête devra les séparer.

## 4. Les règles de jugement, fixées avant les résultats

**Classement (étape 7)**

- 200 commentaires sont tirés au hasard : **150 parmi ceux que le filtre de l'étape 2
  retient et 50 parmi ceux qu'il écarte**. Avec un tirage simple, trop peu parleraient du
  numérique. On corrige ensuite ce déséquilibre par des poids pour parler de l'ensemble.
- Les règles de mots-clés et la consigne donnée à l'IA sont écrites **sans regarder** ces 200.
- Le modèle classique est toujours noté sur des commentaires qu'il n'a pas appris.
- Le F1 moyen porte sur les irritants qui ont **au moins 5 exemples**. Les autres sont
  déclarés « trop rares pour être jugés ».

**Alerte (étape 8)**

- On compte par semaine, à la **date de publication**, par irritant et par service.
- **Pic** : une semaine avec au moins 10 commentaires et au moins 3 fois la médiane des
  8 semaines précédentes.
- **Fausse alerte** : une alerte sans aucun pic dans les 8 semaines qui suivent.
- Une hausse due à un nouveau bouton d'avis est signalée comme telle.

**Agent (étape 9)**

- **Preuve acceptée** : une requête SQL avec son résultat, ou au moins 3 commentaires
  différents cités avec leur numéro.
- Cinq « pourquoi » au maximum. **Sans preuve, l'agent s'arrête** et écrit ce qui manque.
- La dernière ligne de chaque enquête rappelle : « cause probable, à confirmer sur le terrain ».

## 5. Ce que la version 1 ne fait pas

- **Pas de temps réel** : on travaille sur la version figée du 25 décembre 2026.
- **Pas d'avis positifs ou neutres** dans la recherche d'irritants, ni d'autres thèmes
  que le numérique.
- **Pas de réponse aux usagers**, et aucun message envoyé à un service public.
- **Pas de décision automatique** : l'agent lit et propose, il ne modifie rien.
- **Pas de classement des administrations** : plus d'avis ne veut pas dire moins bon
  service, car tous n'affichent pas le bouton d'avis de la même façon.
- **Pas d'analyse des personnes** : ni usagers, ni agents.
- **Pas de publication web du rapport** Power BI : la licence du compte étudiant ne le permet pas.

## 6. Les exigences générales

- **Reproductible** : tout se relance avec des scripts, depuis le téléchargement.
- **Gratuit** : aucun service payant.
- **Sûr** : aucun secret et aucune donnée brute sur GitHub ; aucun texte non masqué
  envoyé à une IA en ligne.
- **Prudent** : un commentaire est une donnée, jamais un ordre pour l'agent.
- **Testé** : des tests automatiques sur GitHub Actions dès l'étape 6.
- **Honnête** : on écrit « X % des commentaires publiés », et chaque cible manquée est dite.
