# Voix Claire : l'agent enquêteur de la satisfaction

> 🚧 Projet en construction.

**But :** passer de milliers de commentaires à une cause probable, une action, puis une preuve que l'action a marché ou non.

Trois briques prévues :

1. **Agent enquêteur** : un agent IA mène les « 5 pourquoi ». À chaque « pourquoi », il doit apporter une preuve (une requête SQL ou des commentaires cités). Sans preuve, il s'arrête et dit ce qui manque.
2. **Alerte sur les irritants naissants** : un problème qui monte vite est signalé la semaine même. Le but de départ, prévenir 14 jours avant, **n'est pas atteint** ([étape 8](docs/08_alerte.md)).
3. **Mesure d'impact** : comparer avant et après une action, mais aussi avec des services semblables qui n'ont pas changé.

L'agent propose une cause **probable**. Seul le terrain (Gemba) peut la confirmer.

## Données

Source : [Liste des expériences partagées par les usagers](https://www.data.gouv.fr/datasets/liste-des-experiences-partagees-par-les-usagers), programme Services Publics+, Direction interministérielle de la transformation publique (DITP), version du 25 décembre 2026, [Licence Ouverte 2.0](https://www.etalab.gouv.fr/licence-ouverte-open-licence).

Le fichier contient 176 449 commentaires publiés de mars 2019 à décembre 2026. Il n'est pas copié dans ce dépôt : un script le télécharge.

Deux limites à garder en tête :

- Ce sont des **usagers de services publics**, pas des salariés qui jugent leur informatique. Ces données servent d'équivalent public d'une enquête de satisfaction IT.
- Les personnes qui publient un avis **ne représentent pas tous les usagers**. Les résultats se lisent donc « X % des commentaires publiés », jamais « X % des usagers ».

## Limite du classement

Les 200 étiquettes qui servent à comparer les méthodes viennent d'un **outil automatique**, pas d'une lecture humaine. Les notes mesurent donc un accord entre méthodes automatiques. La cible fixée au départ (F1 ≥ 0,70) est **non vérifiée**. Détails : [étape 7](docs/07_classement.md).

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

## Lien avec Flux Clair

Voix Claire est le deuxième volet de [Flux Clair](https://github.com/Imranch4/Flux-Clair) : Flux Clair mesure le processus, Voix Claire mesure le ressenti. Seule la méthode est commune : les données ne viennent ni des mêmes services ni des mêmes personnes.

## Avertissement

Projet personnel d'apprentissage, réalisé pour un portfolio. Il n'a **aucun lien officiel** avec Framatome ni avec Services Publics+. Les noms de marques appartiennent à leurs propriétaires.
