# Étape 6 : les données

## 1. Le résultat

**84 972 commentaires** et **77 120 réponses** de services sont dans PostgreSQL, sans
aucune ligne perdue. Une seule commande reconstruit tout, en moins de 2 minutes :

```
docker compose up -d
.venv\Scripts\python src\construire_base.py
```

| Zone | Contenu |
|---|---|
| `brut` | les commentaires tels que publiés ; l'agent n'y a pas accès |
| `propre` | `commentaire` et `reponse` : textes masqués, dates vérifiées, listes de canaux et de tags |
| `analyses`, `enquete` | vides pour l'instant (étapes 7 à 9) |

Le chargement est **tout ou rien** : si une erreur arrive au milieu, la base reste comme avant.

## 2. Le masquage

Le site officiel modère déjà les textes, mais des données personnelles restent. Le script
[`masquage.py`](../src/masquage.py) les remplace par une étiquette.

| Étiquette | Commentaires concernés | Réponses concernées |
|---|---|---|
| `[NOM]` | 1 505 | 32 764 |
| `[TELEPHONE]` | 703 | 9 667 |
| `[EMAIL]` | 513 | 4 457 |
| `[NUMERO]` (dossier, sécurité sociale, référence) | 374 | 1 184 |
| `[ADRESSE]` | 71 | 608 |
| `[DATE]` (de naissance) | 43 | 0 |
| `[PLAQUE]` | 7 | 17 |
| `[IBAN]` | 0 | 1 |

En tout, **3 058 commentaires (3,6 %)** contiennent au moins un masque. Dans les réponses,
beaucoup de noms sont des pseudonymes (« Bonjour Alex75 ») ou des signatures d'agents, et
beaucoup de numéros sont ceux des services.

### Comment un nom est trouvé

1. **Après un indice** : « Mme … », « je m'appelle … », « mon fils … », « Cordialement, … ».
2. **Par la liste des prénoms de l'Insee** : 5 194 prénoms donnés au moins 500 fois depuis
   1900 ([source](https://www.insee.fr/fr/statistiques/8205621), Licence Ouverte 2.0). Le
   nom de famille qui suit est masqué aussi.
3. **Par le pseudonyme de l'auteur**, s'il est recopié dans le texte.

### Ce que l'on garde exprès

Les codes d'erreur (`Y010009`), les dates, les numéros de formulaire et les adresses de
sites : l'enquête en a besoin. Certains mots sont aussi des prénoms (« France », « Claire »,
« Avril ») : ils ne sont masqués qu'après un indice.

### Pourquoi des règles, et pas une IA ?

Une règle s'explique, se teste et donne toujours le même résultat. Et envoyer les textes à
une IA en ligne *pour les masquer* reviendrait à envoyer des textes non masqués.

### Les limites

- **Un nom peut encore passer** : prénom rare ou étranger absent de la liste, nom écrit en
  minuscules, nom de famille seul. En cherchant ce qui restait, on en a vu quelques-uns.
- **Un mot peut être masqué à tort** : un numéro de loi, ou une personne connue.
- Une vraie fuite a été trouvée à l'étape 7 : un prénom rare, absent de la liste, après
  « mon prénom véritable est ». Une règle a été ajoutée. La relecture à la main des 200
  commentaires, prévue au départ, n'a pas été faite : « 0 donnée personnelle visible » n'est
  donc **pas prouvé**.

## 3. Ce que l'on a retiré

| Retiré de `propre` | Pourquoi |
|---|---|
| Pseudonyme | peut être un vrai nom |
| Département | la région suffit ; moins on en garde, moins on peut reconnaître quelqu'un |
| « Posté comme » | inutile pour l'enquête |

## 4. Le compte de l'agent

`agent_lecture` peut lire `propre` et `analyses`, et rien d'autre. Neuf attaques sont
testées, chacune deux fois : avec le mode « lecture seule », puis **après l'avoir coupé**.
Elles échouent toutes, car ce sont les droits de la base qui bloquent.

Exemples : lire `brut`, supprimer des lignes, créer une table, prendre l'identité de
l'administrateur, lire un fichier du serveur.

Une requête est aussi arrêtée après 10 secondes.

## 5. Les tests

**69 tests** : 39 sur le masquage (avec des exemples **inventés**, jamais de vrais textes)
et 30 sur la base. GitHub Actions les lance à chaque pull request, après avoir tout
reconstruit depuis zéro, et vérifie que les totaux de cette page sont identiques.
