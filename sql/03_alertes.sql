-- Volumes par semaine (à la date de publication) et alertes. Reconstruit par src/alerte.py.
DROP TABLE IF EXISTS analyses.volume_semaine;
CREATE TABLE analyses.volume_semaine AS
WITH boutons AS (  -- première apparition de chaque bouton d'avis dans chaque service
    SELECT service, origine, min(publie_le) AS arrive_le
    FROM propre.commentaire WHERE service IS NOT NULL AND origine IS NOT NULL GROUP BY 1, 2
)
SELECT c.service, k.irritant, date_trunc('week', c.publie_le)::date AS semaine,
       count(*)::int AS nombre,
       -- avis venus d'un bouton arrivé depuis moins de 8 semaines dans ce service
       (count(*) FILTER (WHERE b.arrive_le > c.publie_le - 56 AND b.arrive_le > DATE '2023-02-27'))::int AS nombre_nouveau_bouton
FROM propre.commentaire c
JOIN analyses.classement k ON k.commentaire_id = c.id
LEFT JOIN boutons b USING (service, origine)
WHERE c.service IS NOT NULL
GROUP BY 1, 2, 3;
ALTER TABLE analyses.volume_semaine ADD PRIMARY KEY (service, irritant, semaine);
COMMENT ON TABLE analyses.volume_semaine IS 'Commentaires publiés par service, irritant et semaine (lundi). Une semaine absente = 0.';

DROP TABLE IF EXISTS analyses.alerte;
CREATE TABLE analyses.alerte (
    id              int PRIMARY KEY,
    service         text NOT NULL,
    irritant        text NOT NULL,
    semaine         date NOT NULL,     -- l'alerte sonne à la fin de cette semaine
    nombre          int NOT NULL,
    habituel        real NOT NULL,     -- moyenne des 8 semaines précédentes
    nouveau_bouton  boolean NOT NULL,  -- la moitié des avis au moins vient d'un bouton récent
    verdict         text NOT NULL CHECK (verdict IN ('avant le pic', 'pendant le pic', 'fausse alerte', 'trop récent')),
    pic_le          date,
    avance_jours    int
);
