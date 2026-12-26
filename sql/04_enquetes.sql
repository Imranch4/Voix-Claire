-- Les enquêtes et leurs fiches A3. Le compte de l'agent n'a aucun droit ici.
CREATE TABLE IF NOT EXISTS enquete.enquete (
    id         int GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    alerte_id  int NOT NULL,
    lancee_le  timestamptz NOT NULL DEFAULT now(),
    modele     text NOT NULL,
    statut     text NOT NULL,
    niveaux    int NOT NULL CHECK (niveaux BETWEEN 0 AND 5),
    appels     int NOT NULL,
    jetons     int NOT NULL,
    secondes   real NOT NULL,
    contenu    jsonb NOT NULL,           -- pourquoi, preuves, fiche A3, journal complet
    decision   text NOT NULL DEFAULT 'brouillon' CHECK (decision IN ('brouillon', 'validée', 'corrigée', 'rejetée')),
    decide_par text,
    decide_le  timestamptz,
    remarque   text,
    CHECK (decision = 'brouillon' OR decide_par IS NOT NULL)
);
