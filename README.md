# Voix Claire : l'agent enquêteur de la satisfaction

[English version](README.en.md)

**But :** passer de milliers de commentaires publics à une cause probable, une action, puis une preuve que l'action a marché ou non.

1. **Alerte** : un problème qui monte vite est signalé la semaine même.
2. **Agent enquêteur** : une IA mène les « 5 pourquoi ». À chaque « pourquoi », elle doit apporter une preuve (une requête SQL ou 3 commentaires cités). Sans preuve, elle s'arrête et dit ce qui manque.
3. **Mesure d'impact** : comparer avant et après un changement, mais aussi avec des services semblables qui n'ont pas changé.

L'agent propose une cause **probable**. Seul le terrain (Gemba) peut la confirmer.

```mermaid
flowchart LR
    A[Fichier public] --> B[Masquage]
    B --> C[(PostgreSQL)]
    C --> D[12 catégories]
    D --> E[Alerte]
    E --> F[Agent<br>5 pourquoi]
    F --> G[Fiche A3<br>brouillon]
    G --> H{Une personne<br>décide}
    C --> I[Mesure d'impact]
    C --> J[Power BI]
```

## Démonstration

▶️ **[Vidéo de 90 secondes, sans son](docs/captures/demo_90s.mp4)**

![Page Irritants et alertes](docs/captures/1_irritants_alertes.png)
![Page Enquête](docs/captures/2_enquete.png)
![Page Impact](docs/captures/3_impact.png)

Le rapport n'est pas publié en ligne : la publication demande une licence Power BI payante.

## Résultats

**Les 15 preuves vérifiées sont toutes justes, l'alerte voit un problème la semaine où il monte, et l'agent a évité 5 pièges sur 5.**

| Question | Cible | Résultat | Atteinte ? |
|---|---|---|---|
| Les preuves gardées par l'agent sont-elles justes ? | 80 % | 15 sur 15, jugées par une personne | oui |
| L'agent s'abstient-il quand il n'y a pas de preuve ? | 5 sur 5 | 4 sur 5 | presque |
| L'alerte prévient-elle 14 jours avant le pic ? | 14 jours | 0 jour : elle voit le pic la semaine même | non |
| Combien de fausses alertes ? | 1 sur 3 au plus | 22 sur 63 (34,9 %) | presque |
| Le classement est-il bon ? | F1 ≥ 0,70 | comparé à des étiquettes automatiques | à vérifier |

**Ce que j'ai appris :**

- **L'agent s'arrête le plus souvent quand la preuve manque.** Les commentaires disent ce que l'usager voit, pas ce qui se passe dans le serveur. Sur 20 alertes tirées au sort, il n'a établi aucune cause, et 9 enquêtes n'ont aucun « pourquoi » prouvé ([étape 11](docs/11_evaluation.md)).
- **Les services témoins évitent une fausse conclusion.** À la CAF, les commentaires de connexion baissent de 42 % après l'arrivée d'un code de vérification. Avec des services témoins, l'effet n'est plus visible : on ne peut pas conclure ([étape 10](docs/10_impact.md)).

## Données

Source : [Liste des expériences partagées par les usagers](https://www.data.gouv.fr/datasets/liste-des-experiences-partagees-par-les-usagers), programme Services Publics+, Direction interministérielle de la transformation publique (DITP), version du 25 décembre 2026, [Licence Ouverte 2.0](https://www.etalab.gouv.fr/licence-ouverte-open-licence).

Le fichier contient 176 449 commentaires publiés de mars 2019 à décembre 2026. Il n'est pas copié dans ce dépôt : un script le télécharge.

Pour bien lire les chiffres :

- Ce sont des **usagers de services publics**, pas des salariés qui jugent leur informatique. Ces données servent d'équivalent public d'une enquête de satisfaction IT.
- Les personnes qui publient un avis **ne représentent pas tous les usagers**. Les résultats se lisent donc « X % des commentaires publiés », jamais « X % des usagers ».

## Périmètre et suite

- **Périmètre :** les commentaires publiés sur Services Publics+. Les 200 étiquettes qui servent à comparer les méthodes de classement viennent d'un outil automatique : les notes mesurent un accord entre méthodes.
- **La suite :** faire relire ces étiquettes, et calculer l'alerte chaque jour sur 7 jours glissants.

Le détail est dans [Périmètre et suite](docs/perimetre.md).

## Documentation

- [Étape 1 : le besoin](docs/01_besoin.md)
- [Étape 2 : la faisabilité](docs/02_faisabilite.md)
- [Étape 3 : le cahier des charges et les 10 irritants](docs/03_cahier_des_charges.md)
- [Étape 4 : l'architecture et le choix du modèle d'IA](docs/04_architecture.md)
- [Étape 5 : l'organisation](docs/05_organisation.md)
- [Étape 6 : les données et le masquage](docs/06_donnees.md)
- [Étape 7 : le classement](docs/07_classement.md)
- [Étape 8 : l'alerte](docs/08_alerte.md)
- [Étape 9 : l'agent enquêteur](docs/09_agent.md)
- [Étape 10 : la mesure d'impact](docs/10_impact.md)
- [Étape 11 : l'évaluation](docs/11_evaluation.md)
- [Périmètre et suite](docs/perimetre.md)

## Sécurité

- Noms, e-mails, téléphones et numéros sont masqués **avant** tout envoi à une IA en ligne. Un prénom rare peut encore passer ([détail](docs/perimetre.md)).
- L'agent ne peut que lire. Il n'a aucun outil pour écrire ou envoyer.
- Un commentaire est une donnée, jamais un ordre : 5 pièges évités sur 5 ([étape 9](docs/09_agent.md)).

## Lancer le projet

Il faut Python 3.13, Docker et, pour l'agent, une clé gratuite Groq à mettre dans `.env` (modèle : `.env.example`).

```
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
docker compose up -d
.venv\Scripts\python src\telecharger_donnees.py
.venv\Scripts\python src\construire_base.py
.venv\Scripts\python src\classer_tout.py
.venv\Scripts\python src\alerte.py
```

La recherche par le sens, utilisée par l'agent, demande en plus `requirements-vecteurs.txt` puis `src\vecteurs.py` (long sur un PC sans carte graphique). La suite est expliquée dans chaque page.

## Lien avec Flux Clair

Voix Claire est le deuxième volet de [Flux Clair](https://github.com/Imranch4/Flux-Clair) : Flux Clair mesure le processus, Voix Claire mesure le ressenti. Seule la méthode est commune : les données ne viennent ni des mêmes services ni des mêmes personnes.

## Avertissement

Projet personnel. Il n'a **aucun lien officiel** avec Services Publics+. Les noms de marques appartiennent à leurs propriétaires.

## Licence

Le code est sous [licence MIT](LICENSE). Les données restent sous leur propre licence (Licence Ouverte 2.0).
