"""Calcule un vecteur par commentaire : une liste de 384 nombres qui résume son sens.

    python src/vecteurs.py                 tous les commentaires
    python src/vecteurs.py --comparaison   seulement ceux de la comparaison (environ 2 minutes)

Le calcul dure plusieurs heures sur ce PC. On peut l'arrêter (Ctrl + C) et le relancer :
il reprend là où il en était, et ne recalcule que les textes qui ont changé.
"""
import json
import sys
import time

import torch
from pgvector.psycopg import register_vector
from sentence_transformers import SentenceTransformer

from config import connexion
from telecharger_donnees import RACINE

MODELE = "intfloat/multilingual-e5-small"
PAQUET = 512
JETONS_MAX = 256   # au-delà, la fin du texte est ignorée : deux fois plus de texte = bien plus lent

TABLE = """CREATE TABLE IF NOT EXISTS analyses.vecteur (
    commentaire_id bigint PRIMARY KEY,
    empreinte      text NOT NULL,      -- md5 du texte : dit si le vecteur est encore à jour
    vecteur        vector(384) NOT NULL
)"""
A_FAIRE = """from propre.commentaire c left join analyses.vecteur v on v.commentaire_id = c.id
    where v.empreinte is distinct from md5(c.titre || E'\\n' || c.texte)
    and (%(ids)s::bigint[] is null or c.id = any(%(ids)s))"""


def charger_modele() -> SentenceTransformer:
    modele = SentenceTransformer(MODELE, device="cpu")
    modele.max_seq_length = JETONS_MAX
    return modele


def ids_comparaison() -> list[int]:
    dossier = RACINE / "docs" / "resultats"
    lus = [json.loads((dossier / f"07_ia_groq_{jeu}.json").read_text(encoding="utf-8")) for jeu in ("test", "entrainement")]
    return [int(i) for d in lus for i in d["categories"]]


def main() -> None:
    choix = {"ids": ids_comparaison() if "--comparaison" in sys.argv else None}
    torch.set_num_threads(4)   # laisse de la place pour utiliser le PC en même temps
    with connexion() as c:
        c.execute(TABLE)
        c.commit()
        register_vector(c)
        reste = c.execute(f"select count(*) {A_FAIRE}", choix).fetchone()[0]
        print(f"{reste} vecteurs à calculer", flush=True)
        if not reste:
            return
        modele, debut, faits = charger_modele(), time.time(), 0
        while lignes := c.execute(
                f"select c.id, c.titre || E'\\n' || c.texte, md5(c.titre || E'\\n' || c.texte) {A_FAIRE} order by c.id limit {PAQUET}", choix).fetchall():
            # « passage: » : préfixe demandé par ce modèle pour les textes rangés dans la base
            vecteurs = modele.encode([f"passage: {t}" for _, t, _ in lignes], batch_size=32, normalize_embeddings=True)
            with c.cursor() as cur:
                cur.executemany("""insert into analyses.vecteur values (%s, %s, %s)
                    on conflict (commentaire_id) do update set empreinte = excluded.empreinte, vecteur = excluded.vecteur""",
                                [(i, e, v) for (i, _, e), v in zip(lignes, vecteurs)])
            c.commit()
            faits += len(lignes)
            vitesse = faits / (time.time() - debut)
            print(f"{faits}/{reste}  {vitesse:.1f}/s  reste {(reste - faits) / vitesse / 60:.0f} min", flush=True)


if __name__ == "__main__":
    main()
