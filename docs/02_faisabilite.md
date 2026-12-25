# Étape 2 : la faisabilité

**Conclusion : oui, les données suffisent**, avec une réserve importante : le thème
numérique ne peut pas être repéré par de simples mots-clés (partie 4).

Tous les chiffres viennent de [`src/faisabilite.py`](../src/faisabilite.py) et sont
enregistrés dans [`02_faisabilite.json`](resultats/02_faisabilite.json).

## 1. La source et la licence

| | |
|---|---|
| Fichier | [Liste des expériences partagées par les usagers](https://www.data.gouv.fr/datasets/liste-des-experiences-partagees-par-les-usagers) |
| Producteur | Direction interministérielle de la transformation publique (DITP) |
| Licence | [Licence Ouverte 2.0](https://www.etalab.gouv.fr/licence-ouverte-open-licence) : réutilisation permise, en citant la source et la date de mise à jour |
| Version utilisée | celle du 25 décembre 2026, 294 Mo |
| Mise à jour | chaque jour |

Le fichier change chaque jour. On travaille donc sur une **version figée**, reconnue par
son empreinte SHA-1. Sinon, les chiffres du projet bougeraient sans cesse.

## 2. Le contenu réel

- **176 449 commentaires**, 70 colonnes, écrits du 22 mars 2019 au 24 décembre 2026.
- Aucune ligne mal formée et aucun identifiant en double. Deux outils différents (DuckDB
  et Python) trouvent le même total.
- Ressenti : 122 922 négatifs (69,7 %), 41 256 positifs (23,4 %), 12 271 neutres (7,0 %).
- Un commentaire est publié 1 jour après son écriture (médiane) ; 1 sur 10 attend 8 jours
  ou plus.

Colonnes utiles : titre, description, ressenti, dates d'écriture et de publication,
service concerné (« typologie »), structure, canal, réponse, tags métier, origine de l'avis.

**La documentation officielle ne correspond pas tout à fait au fichier :**

| La documentation dit | Le fichier contient |
|---|---|
| Description de 100 à 2 000 caractères | de 5 à 7 875 caractères |
| Dates avec l'heure | la date seule |
| Rien sur ces colonnes | pseudonyme, démarche, origine de l'avis (« clé de tracking »), audio, similarité avec une réponse d'IA |

## 3. Combien de commentaires sur le numérique ?

Premier filtre : le canal est « Démarche en ligne » ou « Compte ou espace personnel »,
**et** le texte contient au moins un mot du thème.

| | Commentaires |
|---|---|
| Canal numérique | 138 543 |
| Canal numérique et mot du thème | 37 859 |
| … dont ressenti négatif | **31 971** |

| Sujet (un commentaire peut en avoir plusieurs) | Commentaires négatifs |
|---|---|
| Connexion | 14 584 |
| Bug | 12 268 |
| Compte | 6 335 |
| Formulaire et pièces jointes | 4 710 |
| Site indisponible | 3 385 |

Est-ce suffisant pour chaque brique ?

| Brique | Constat | Suffisant ? |
|---|---|---|
| Classement | 31 971 commentaires pour en tirer 200 | oui |
| Alerte | 133 commentaires par semaine (médiane 2023-2026, de 50 à 238) | oui par irritant fréquent, difficile pour les rares |
| Test de l'alerte sur le passé | 117 cas où un service reçoit au moins 10 commentaires en une semaine et 3 fois son niveau habituel | oui |
| Groupe témoin | 49 services ont au moins 100 commentaires | oui |

« Niveau habituel » : la médiane des 8 semaines précédentes. Les 117 cas peuvent compter
plusieurs semaines d'un même pic.

**Période conseillée : à partir de janvier 2023.** Avant, il y a trop peu de commentaires
chaque semaine. Le choix final sera fait à l'étape 3.

## 4. Les problèmes trouvés

1. **Le filtre par mots se trompe.** Sur 30 commentaires retenus tirés au hasard, environ
   25 parlent vraiment d'un problème numérique. Sur 20 commentaires écartés du même canal,
   environ 5 en parlent aussi. Or 67 845 commentaires négatifs sont écartés : le filtre
   pourrait donc en manquer des milliers. Cette estimation est grossière (très petit
   échantillon) ; la vraie mesure viendra à l'étape 7. *Conséquence : les 200 commentaires
   à classer seront tirés aussi parmi les écartés.*
2. **Le canal ne suffit pas non plus.** « Démarche en ligne » est souvent coché pour un
   retard de dossier, qui n'est pas un problème de site.
3. **La collecte change avec le temps.** Des boutons d'avis apparaissent sur de nouveaux
   sites : `DINUM_v2` arrive en septembre 2024 (32 056 avis), `SPP_JDMA` en avril 2026
   (5 196 avis). Une hausse peut donc venir d'un nouveau bouton. *Conséquence : l'alerte
   suivra des parts et vérifiera l'origine des avis.*
4. **Les commentaires arrivent avec du retard.** *Conséquence : pour tester l'alerte sur le
   passé, on utilisera la date de publication. Sinon, on tricherait en utilisant des avis
   pas encore visibles ce jour-là.*
5. **Il reste des données à masquer**, malgré la modération officielle :

| Motif trouvé | Commentaires | Réponses des services |
|---|---|---|
| E-mail | 901 | 7 121 |
| Téléphone | 1 052 | 5 887 |
| Suite de 7 chiffres ou plus | 757 | 1 713 |

   Une partie sont des coordonnées de services, pas d'usagers. Les noms ne sont pas comptés
   ici : ils sont plus difficiles à repérer. *Conséquence : on masque tout, et la colonne
   « pseudonyme » est supprimée, car elle peut contenir un vrai nom.*

## 5. Refaire ces contrôles

```
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python src\telecharger_donnees.py
.venv\Scripts\python src\faisabilite.py
```
