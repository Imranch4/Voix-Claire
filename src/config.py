"""Connexion à la base. Les réglages viennent du fichier .env."""
import hashlib
import os

import psycopg
from dotenv import load_dotenv

from telecharger_donnees import RACINE

load_dotenv(RACINE / ".env")
AGENT = "agent_lecture"


def mot_de_passe_agent() -> str:
    """Un deuxième mot de passe, calculé depuis le premier : rien de plus à remplir dans .env.
    On ne peut pas retrouver le mot de passe principal à partir de celui-ci."""
    return hashlib.sha256(f"agent:{os.environ['POSTGRES_PASSWORD']}".encode()).hexdigest()


def connexion(agent: bool = False) -> psycopg.Connection:
    if not os.environ.get("POSTGRES_PASSWORD"):
        raise SystemExit("Mot de passe absent : remplis POSTGRES_PASSWORD dans le fichier .env")
    return psycopg.connect(
        host=os.environ.get("POSTGRES_HOST", "127.0.0.1"),
        port=os.environ.get("POSTGRES_PORT", "5434"),
        dbname=os.environ.get("POSTGRES_DB", "voix_claire"),
        user=AGENT if agent else os.environ.get("POSTGRES_USER", "voix_claire"),
        password=mot_de_passe_agent() if agent else os.environ["POSTGRES_PASSWORD"],
        connect_timeout=10,
    )
