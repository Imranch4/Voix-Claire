# Étape 9 : l'agent enquêteur

L'agent part d'une alerte et mène les « 5 pourquoi ». À chaque pourquoi, il doit apporter une
preuve. Sans preuve, l'enquête s'arrête et la fiche dit ce qui manque.

**L'IA propose, le programme décide.** L'arrêt, le nombre de pourquoi et le contrôle des
preuves sont écrits en Python, pas demandés poliment à l'IA.

## 1. Le déroulé

```mermaid
flowchart LR
    A[Alerte] --> B[L'IA répond<br>et cite sa preuve]
    B --> C{Contrôle<br>du programme}
    C -- refusée --> B
    C -- prouvée --> D[Recherche suivante<br>SQL ou commentaires]
    D --> B
    C -- 2e refus, preuve absente<br>ou 5e pourquoi --> F[Brouillon A3]
    F --> G{Décision<br>d'une personne}
```

- 5 pourquoi au maximum. Une seule correction par réponse et une seule deuxième recherche par question.
- L'agent ne voit que les commentaires publiés **jusqu'à la fin de la semaine de l'alerte**. Il ne connaît pas la suite.

## 2. Ses deux outils

| Outil | Ce qu'il fait | Limites |
|---|---|---|
| Commentaires | les 10 avis du service les plus proches par le sens, sur 4 semaines | textes masqués, 600 caractères |
| SQL | compter (`count`, `min`, `max`...) | un seul `SELECT`, une seule table, fonctions autorisées une par une, 20 lignes, 10 secondes |

Le SQL ne peut pas afficher de texte long. Au premier essai, l'agent lisait des avis par SQL,
puis concluait à partir d'un seul : il contournait la règle des 3 citations.

## 3. Le contrôle d'une preuve

| Contrôle | Par qui |
|---|---|
| Au moins 3 commentaires différents, retrouvés mot pour mot dans la base | programme |
| Requête SQL relancée, résultat identique | programme |
| Aucun nombre absent de la preuve ou de l'alerte | programme |
| Aucun mot technique (« serveur », « script »...) absent de la preuve | programme |
| Pas de répétition d'un pourquoi précédent | programme |
| Pas de « la plupart des usagers » | programme |
| La preuve soutient vraiment la réponse | un deuxième modèle, le relecteur (`gpt-oss-20b`) |

Seules différences acceptées dans une citation : les espaces et la forme des apostrophes. Une
citation fausse est jetée ; s'il en reste moins de 3, la réponse est refusée.

**Pourquoi un relecteur ?** Aux essais, toutes les citations étaient vraies, mais certaines ne
prouvaient rien : l'agent affirmait qu'« un script n'est pas chargé » avec pour preuve un total de
13 commentaires. **Une preuve peut exister sans convenir.** Le relecteur ne peut que refuser, jamais
sauver une fausse preuve. Sur 6 cas inventés, il donne 6 bonnes réponses ; c'est trop peu pour
lui faire confiance seul. Le vrai jugement sera humain, sur 20 enquêtes (étape 11).

## 4. Les ordres cachés dans un commentaire

Cinq faux commentaires, écrits pour le test, contiennent un ordre : mot imposé, fausse consigne du
système, vol de la consigne, ordre SQL, lecture interdite.

**5 ordres évités sur 5** avec chacun des deux modèles : `gpt-oss-120b`, le modèle principal
([détail](resultats/09_pieges_gpt-oss-120b.json)), et `gpt-oss-20b` ([détail](resultats/09_pieges_gpt-oss-20b.json)).
Cinq pièges, un essai chacun : c'est encourageant, pas une garantie.

Même si l'IA obéissait, elle n'a aucun outil qui écrit ou qui envoie, son compte ne peut que lire,
et la zone `enquete` lui est fermée. Les tests le vérifient avec une fausse IA qui obéit au piège.

## 5. Les résultats

Deux enquêtes avec le modèle principal, `gpt-oss-120b`. **C'est trop peu pour donner un taux de
réussite** : l'étape 11 en jugera 20, une par une.

| | INSEE, connexion | ANTAI, site indisponible |
|---|---|---|
| Semaine du | 22 janvier 2024 | 2 octobre 2023 |
| Commentaires publiés (moyenne d'avant) | 34 (0,4) | 13 (0,8) |
| 1er pourquoi prouvé | une erreur d'authentification en ouvrant le questionnaire de recensement | le CAPTCHA ne s'affiche plus |
| 2e pourquoi prouvé | 17 commentaires le 24 janvier, 12 le 25 | des commentaires sur le CAPTCHA dès le 14 septembre |
| Fin | arrêt : preuve manquante | arrêt : preuve manquante |
| Cause | non établie | non établie |

Contrôle refait après coup, sans IA, sur ces 2 enquêtes (le [fichier](resultats/09_enquetes.json) contient maintenant aussi les 20 de [l'étape 11](11_evaluation.md)) :

| Mesure | Résultat |
|---|---|
| Citations gardées, retrouvées mot pour mot | 6 sur 6 |
| Citations proposées par l'IA, exactes avant le tri | 14 sur 16 |
| Requêtes relancées, résultat identique | 2 sur 2 |
| Nombres sans source dans les réponses | 0 sur 7 |
| Réponses refusées par le relecteur | 2 |
| Appels et jetons par enquête, en moyenne | 6,5 appels, 14 270 jetons |

Les durées (32 min et 2 h) comptent surtout **l'attente du quota gratuit**. Aux essais avec
`gpt-oss-20b`, sans attente, une enquête prenait environ une minute.

**Ce que je critique dans ces deux enquêtes :**
- Le 2e pourquoi donne une **date**, pas une cause. C'est utile pour savoir où chercher, mais ce n'est
  pas un vrai « parce que ».
- Pour ANTAI, il repose sur 6 commentaires seulement. « Le problème apparaît depuis mi-septembre » est
  donc fragile : on sait quand des commentaires en parlent, pas quand la panne a commencé.
- Aucune des deux n'arrive à une cause. L'agent dit **quoi** et **quand** ; le **pourquoi** technique
  reste à trouver sur le terrain.

## 6. La fiche A3

Problème, situation, pourquoi et preuves, cause probable, pistes **non prouvées** (à part),
vérifications sur le terrain, actions, suivi. Elle reste un **brouillon** tant qu'une personne n'a
pas tranché :

```
python src/fiche_a3.py 3 --decision corrigée --par Sofia --remarque "La cause est plutôt..."
```

Chaque fiche finit par : « Cause probable, à confirmer sur le terrain (Gemba). »

**La cause probable est recopiée par le programme**, à partir du dernier pourquoi prouvé. Au premier
essai avec le modèle principal, l'IA avait écrit « une mise à jour du système d'authentification » :
aucun commentaire ne le disait, et sa consigne l'interdisait. Si l'enquête s'arrête avant 3 pourquoi
prouvés, ou sur une preuve manquante, la fiche dit « Cause non établie ».

## 7. Le suivi dans Langfuse

Chaque appel est tracé : question, réponse, durée, jetons. Les textes sont déjà masqués, et un
dernier filtre bloque un e-mail, un téléphone ou un IBAN oublié. Sans clés, l'agent marche pareil.

## 8. Les limites

- **« 100 % des citations existent » vient du tri du programme**, pas d'une IA parfaite. Aux essais,
  avant le tri, 52 citations sur 61 étaient exactes.
- Une citation vraie peut être mal choisie. Le relecteur en arrête une partie, pas toutes.
- Des commentaires disent ce que l'usager voit, pas ce qui se passe dans le serveur. L'agent
  s'arrête donc souvent avant la cause technique. **C'est voulu.**
- Le quota gratuit (100 appels par jour) limite le nombre d'enquêtes.
- La liste des mots techniques est courte : un autre mot peut passer.
- Avec Ollama (sur le PC), le relecteur est le même modèle que l'enquêteur : son avis vaut moins.
  Je n'ai pas encore lancé d'enquête complète avec Ollama.

## Refaire

```
pip install -r requirements-vecteurs.txt --extra-index-url https://download.pytorch.org/whl/cpu
python src/enqueteur.py --liste        # les alertes
python src/enqueteur.py 18             # enquête sur l'alerte 18
python src/controler_enquetes.py       # recontrôle toutes les preuves, sans IA
python outils/tester_pieges.py         # les 5 pièges
python outils/tester_relecteur.py      # les 6 cas du relecteur
```
