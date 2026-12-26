# Étape 10 : la mesure d'impact

**Question :** quand un service change quelque chose, les commentaires négatifs changent-ils aussi,
ou auraient-ils changé de toute façon ?

## 1. Le changement choisi

La CAF a ajouté un **code de vérification** à la connexion (double authentification) le
**10 décembre 2024**. Le [communiqué officiel](https://www.caf.fr/professionnels/presse/publications/l-acces-l-espace-mon-compte-sur-caffr-desormais-securise-avec-une-double-authentification)
porte cette date et dit « à partir d'aujourd'hui ».

Le but de la CAF est la **sécurité**, pas de réduire les plaintes. Je mesure donc un effet de bord :
le code a-t-il fait publier plus de commentaires négatifs sur la connexion ?

| Cas étudié | Décision |
|---|---|
| CAF, 10 décembre 2024 | **cas principal** : date sûre, changement national |
| [impots.gouv.fr, 25 juin 2025](https://www.service-public.gouv.fr/particuliers/actualites/A18387) | **vérification** : même changement, mais juste après la saison des déclarations |
| [Assurance retraite](https://www.lassuranceretraite.fr/portail-info/sites/pub/hors-menu/actualites-nationales/actif/2024/securite-espace-personnel.html) | écartée : la page donne une date de mise à jour, pas de lancement |

## 2. La règle, écrite avant le calcul

Elle a été commitée **avant** de calculer l'effet : l'historique Git le montre.

- **Mesure :** nombre de commentaires négatifs « connexion », à la date où ils sont **écrits**.
- **Périodes :** 26 semaines avant, 26 semaines après.
- **Effet :** (après / avant) du service, divisé par (après / avant) des témoins. 1 = aucun effet.
- **Témoins :** au moins 15 commentaires « connexion » dans l'année d'avant, et une évolution proche de
  celle du service (écart de 2 fois au plus). Seules les données **d'avant** sont regardées. Un service
  dont la connexion a changé aussi est exclu.
- **Fourchette :** la plus large des deux entre le hasard des semaines (95 %) et l'erreur vue à de
  fausses dates.
- **Verdict :** « effet visible » seulement si toute la fourchette est du même côté de 1.

**Vérification sur données simulées**, sans aucun changement réel : la règle voit un faux effet dans
4 à 12 % des essais. Avec le hasard des semaines seul, ce serait 7 à 23 %
([détail](resultats/10_verification.json)).

## 3. Le résultat : on ne peut pas conclure

| | CAF (principal) | impots.gouv.fr (vérification) |
|---|---|---|
| Commentaires « connexion », avant → après | 76 → 44 | 29 → 28 |
| Témoins, avant → après | 56 → 30 (3 services) | 175 → 158 (10 services) |
| **Effet estimé** | **× 1,08** | **× 1,07** |
| **Fourchette** | **× 0,15 à × 7,83** | **× 0,46 à × 2,49** |
| Verdict | aucun effet visible | aucun effet visible |

**« Aucun effet visible » ne veut pas dire « aucun effet ».** Pour la CAF, la fourchette est si large
qu'elle n'apprend presque rien : il aurait fallu un effet d'environ × 7 pour le voir. Pour
impots.gouv.fr, un effet supérieur à × 2,5 est peu probable, c'est tout.

Quatre variantes prévues (13 semaines, irritants élargis, sans les nouveaux boutons d'avis, tous les
commentaires) donnent le même verdict ([détail](resultats/10_impact.json)).

## 4. Le piège qu'un simple avant / après aurait raté

Sans témoins, on lirait : « les commentaires de connexion de la CAF ont baissé de 42 % grâce au code ».
**C'est faux.** Chaque été, ces commentaires bondissent :

| Juillet 2023 | Juillet 2024 | Juillet 2025 |
|---|---|---|
| 28 | 28 | 24 |

Sur huit commentaires tirés au hasard entre juin et début décembre 2024, six parlent clairement de
bailleurs qui n'arrivent pas à déclarer des loyers. C'est un autre portail, sans rapport avec le code. La période
« avant » contient ce pic, la période « après » non.

## 5. Ce que j'ai regardé après coup

Ces pistes sont venues **en voyant les données**. Elles ne remplacent pas le résultat du § 3.

- **Même saison, un an plus tôt (CAF) :** 16 commentaires, puis 44. Comparé à 22 témoins, l'effet
  serait de × 2,1. Mais à de fausses dates, le même calcul donne jusqu'à × 0,28, un écart plus grand
  encore. **C'est un indice, pas une preuve.**
- **Des commentaires parlent bien du code.** À la CAF, 11 en 26 semaines après la date, contre 4
  avant, dont 2 hors sujet. Ils décrivent surtout un code qui n'arrive pas ou qui arrive trop tard.
- **Deux commentaires CAF parlent d'un code par e-mail avant le 10 décembre** (4 octobre et
  3 décembre 2024). Le déploiement a peut-être commencé plus tôt pour certains comptes.

## 6. Ce que je ferais avec les données internes

Le calcul marche ; ce sont les données publiques qui sont trop maigres. En entreprise, je demanderais :

1. le **nombre de connexions** et d'échecs par jour, pas seulement les plaintes ;
2. un **déploiement par vagues** : la moitié des comptes d'abord, l'autre ensuite. Le deuxième groupe
   devient un vrai témoin ;
3. la date et le périmètre exacts de chaque vague.

## 7. Les limites

- Peu de commentaires : environ 2 par semaine pour la CAF.
- Trois petits témoins seulement pour la CAF. Mon critère de tendance a refusé la plupart des grands
  services, à cause de ce pic d'été.
- Les fausses dates se chevauchent : elles ne sont pas 13 essais indépendants.
- L'irritant « connexion » est attribué par un modèle qui se trompe parfois (étape 7).
- Un commentaire publié n'est pas un usager. Ces chiffres ne disent rien de l'utilité du code pour la
  sécurité.

## Refaire

```
python src/impact.py                 # les deux cas
python outils/verifier_impact.py     # les simulations
```
