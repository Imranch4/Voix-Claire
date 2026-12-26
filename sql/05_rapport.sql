-- Les tables du rapport Power BI. Reconstruites par src/rapport.py. Aucun texte d'usager, sauf les citations des enquêtes (masquées).
DROP SCHEMA IF EXISTS rapport CASCADE;
CREATE SCHEMA rapport;

CREATE TABLE rapport.irritant (irritant text PRIMARY KEY, libelle text NOT NULL, suivi_par_l_alerte boolean NOT NULL);

CREATE TABLE rapport.jour AS
SELECT g::date AS jour, extract(year FROM g)::int AS annee, extract(month FROM g)::int AS mois_numero,
       (ARRAY['janv.','févr.','mars','avril','mai','juin','juil.','août','sept.','oct.','nov.','déc.'])[extract(month FROM g)::int] AS mois,
       date_trunc('month', g)::date AS debut_mois, date_trunc('week', g)::date AS semaine
FROM generate_series(date '2023-01-01', date '2026-12-31', '1 day') g;

CREATE TABLE rapport.commentaire AS
SELECT c.id, coalesce(c.service, 'Non indiqué') AS service, k.irritant, c.publie_le, c.ecrit_le
FROM propre.commentaire c JOIN analyses.classement k ON k.commentaire_id = c.id;

CREATE TABLE rapport.service AS SELECT DISTINCT service FROM rapport.commentaire;

CREATE TABLE rapport.alerte AS
SELECT id AS alerte_id, service, irritant, semaine, nombre, round(habituel::numeric, 1)::float8 AS habituel,
       CASE WHEN nouveau_bouton THEN 'oui' ELSE 'non' END AS nouveau_bouton, verdict FROM analyses.alerte;

CREATE TABLE rapport.enquete (
    enquete_id int PRIMARY KEY, alerte_id int NOT NULL, libelle text NOT NULL, origine text NOT NULL, fin text NOT NULL, nb_pourquoi int NOT NULL,
    appels int NOT NULL, jetons int NOT NULL, secondes float8 NOT NULL, conclusion text NOT NULL, ce_qui_manque text, etat_fiche text NOT NULL
);
CREATE TABLE rapport.pourquoi (
    enquete_id int NOT NULL REFERENCES rapport.enquete, rang int NOT NULL, pourquoi text NOT NULL, reponse text NOT NULL,
    type_preuve text NOT NULL, preuve text NOT NULL, PRIMARY KEY (enquete_id, rang)
);
CREATE TABLE rapport.impact (
    cas text NOT NULL, date_changement date NOT NULL, calcul text NOT NULL, ordre int NOT NULL, avant int NOT NULL, apres int NOT NULL,
    temoins_avant int NOT NULL, temoins_apres int NOT NULL, effet float8 NOT NULL, bas float8 NOT NULL, haut float8 NOT NULL, verdict text NOT NULL
);
