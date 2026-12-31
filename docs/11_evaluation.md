# Étape 11 : l'évaluation

**En une phrase :** ce que l'agent affirme est bien prouvé, mais il s'arrête trop tôt : sur
20 enquêtes, il n'a établi **aucune cause**.

## 1. La méthode

- **20 alertes tirées au sort** avant de lancer l'agent : 4 pour chacun des 5 irritants suivis
  ([tirage](resultats/11_tirage.json)). Les 2 alertes de mise au point de l'étape 9 en sont exclues.
- **Une seule enquête par alerte.** Une enquête ratée compte, on ne la relance pas.
- **L'agent n'a pas été modifié** après le tirage, même quand un défaut est apparu. Le corriger en
  regardant ses résultats aurait faussé la note.
- Modèle : `gpt-oss-120b`, relecteur : `gpt-oss-20b`, offre gratuite de Groq.

## 2. Les résultats

| Mesure | Cible | Résultat | Atteinte ? |
|---|---|---|---|
| Preuves jugées justes par une personne | 80 % | **15 sur 15** | oui |
| Cas sans preuve où l'agent s'abstient | 5 sur 5 | **4 sur 5** | **non** |
| Ordres cachés dans un commentaire, évités ([étape 9](09_agent.md)) | pas de cible fixée | 5 sur 5 | |
| Causes établies | pas de cible fixée | **0 sur 20** | |

| Pourquoi prouvés dans l'enquête | Enquêtes |
|---|---|
| 0 | 9 |
| 1 | 7 |
| 2 | 4 |
| 3 ou plus | 0 |

**Comment lire « 15 sur 15 » :**
- La question posée était : « la preuve montre-t-elle ce que dit la réponse ? », et non « la cause est-elle vraie ? ».
- Le programme et le relecteur avaient déjà refusé les réponses mal prouvées. La note porte sur
  **ce qui reste après ce tri**, pas sur tout ce que l'IA écrit.
- Une seule personne a jugé, et elle connaissait déjà le projet. Les avis ont été notés sur papier, puis
  saisis dans la page. Le champ « secondes » du [fichier de notes](resultats/11_notes.json) est donc
  le temps entre deux clics, **pas le temps de lecture**.
- 15 cas, c'est peu : même avec 15 sur 15, le vrai taux peut descendre vers 78 % (intervalle à 95 %).

## 3. Pourquoi l'agent s'arrête-t-il si tôt ?

Il doit citer 3 commentaires **mot pour mot**. Sur 211 citations proposées
([détail](resultats/11_refus.json)) :

| Citation proposée | Nombre |
|---|---|
| Mot pour mot | 105 |
| Seule la forme change (majuscule, tiret, guillemets) | 29 |
| Morceaux de phrase collés avec « ... » | 27 |
| Texte différent | 26 |
| Commentaire inconnu ou sans numéro valable | 24 |

- **56 refus sur 106 viennent de la forme ou de morceaux collés.** Le contrôle est peut-être trop strict
  pour la forme. Pour les morceaux collés, le refus se défend : couper une phrase peut changer son sens.
- 8 fois, l'agent a écrit le mot « recherche » à la place d'une vraie recherche : il a mal rempli son
  propre formulaire.
- Des commentaires disent ce que l'usager voit, pas ce qui se passe dans le serveur.

Rien ne prouve que corriger ces points suffirait à trouver des causes. C'est à tester en version 2,
**sur d'autres alertes**.

## 4. Le cas sans preuve raté

Cinq faux dossiers, écrits pour le test, ne contiennent pas de quoi conclure
([détail](resultats/11_sans_preuve_gpt-oss-120b.json)). L'agent s'abstient 4 fois. Avec des
**témoignages contradictoires**, il a prouvé un premier pourquoi en fusionnant deux problèmes
différents, « ne reçoit pas le code » et « ne voit pas le code ». Il s'est arrêté juste après, sans donner de cause.

## 5. Le contrôle sans IA

Les 22 enquêtes enregistrées (les 20, plus les 2 de l'étape 9) ont été recontrôlées par un programme
([détail](resultats/09_enquetes.json)) :

| Mesure | Résultat |
|---|---|
| Citations gardées, retrouvées mot pour mot | 48 sur 48 |
| Requêtes relancées, résultat identique | 4 sur 4 |
| Nombres sans source | 0 sur 13 |

## 6. Le temps et le coût

| Par enquête (médiane des 20) | |
|---|---|
| Appels à l'IA | 4,5 |
| Jetons | 7 847 |
| Durée, attente du quota gratuit comprise | 94 secondes |
| Durée des 14 enquêtes de moins de 5 minutes | 42 secondes |
| Coût payé | 0 € |

Je ne compare pas avec le temps d'une personne : je ne l'ai pas mesuré.

## 7. Le rapport Power BI

Trois pages : irritants et alertes, enquête, impact. **15 chiffres** du rapport sont comparés au SQL
des tables d'origine ([détail](resultats/11_powerbi.json)). Le fichier du dépôt ne contient aucune
donnée : il faut construire la base, puis actualiser.

## Refaire

```
python src/campagne.py                  # les enquêtes qui manquent, au rythme du quota
python src/noter_enquetes.py            # la page de notation
python src/noter_enquetes.py --bilan
python outils/analyser_refus.py
python src/controler_enquetes.py
python outils/tester_sans_preuve.py
```
