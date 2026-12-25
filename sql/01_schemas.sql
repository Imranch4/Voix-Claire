-- Les quatre zones de la base (voir docs/04_architecture.md).
CREATE EXTENSION IF NOT EXISTS vector;

CREATE SCHEMA IF NOT EXISTS brut;      -- tel que publié : interdit à l'agent
CREATE SCHEMA IF NOT EXISTS propre;    -- textes masqués
CREATE SCHEMA IF NOT EXISTS analyses;   -- irritants, vecteurs, alertes
CREATE SCHEMA IF NOT EXISTS enquete;   -- enquêtes et fiches A3, écrites par le programme

DROP TABLE IF EXISTS brut.commentaire;
CREATE TABLE brut.commentaire (
    id text, ecrit_le text, publie_le text, pseudonyme text, titre text, description text,
    region text, service text, canaux text, structure text, origine text, demarche text,
    tags_metier text, date_reponse text, similaires text,
    reponse_1 text, structure_2 text, reponse_2 text, structure_3 text, reponse_3 text
);

-- TRUNCATE plutôt que DROP : les tables d'analyse pourront pointer vers celles-ci.
CREATE TABLE IF NOT EXISTS propre.commentaire (
    id            bigint PRIMARY KEY,
    ecrit_le      date NOT NULL,
    publie_le     date NOT NULL,
    service       text,             -- « typologie » dans le fichier officiel
    structure     text,
    region        text,
    canaux        text[] NOT NULL,
    origine       text,             -- bouton d'avis utilisé (« clé de tracking »)
    demarche      text,
    tags_metier   text[] NOT NULL,
    similaires    integer NOT NULL, -- personnes qui disent avoir vécu la même chose
    titre         text NOT NULL,    -- masqué
    texte         text NOT NULL,    -- masqué
    CHECK (publie_le >= ecrit_le)
);
CREATE INDEX IF NOT EXISTS commentaire_publie ON propre.commentaire (publie_le);
CREATE INDEX IF NOT EXISTS commentaire_service ON propre.commentaire (service, publie_le);

CREATE TABLE IF NOT EXISTS propre.reponse (
    commentaire_id bigint NOT NULL REFERENCES propre.commentaire (id),
    rang           smallint NOT NULL CHECK (rang BETWEEN 1 AND 3),
    structure      text,
    premiere_reponse_le date,
    texte          text NOT NULL,   -- masqué
    PRIMARY KEY (commentaire_id, rang)
);

COMMENT ON TABLE propre.commentaire IS 'Commentaires négatifs publiés depuis janvier 2023 sur une démarche ou un compte en ligne. Textes masqués.';
COMMENT ON COLUMN propre.commentaire.publie_le IS 'Date à utiliser pour les alertes : avant, le commentaire n''était pas visible.';
