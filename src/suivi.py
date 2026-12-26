"""Envoie la trace des enquêtes à Langfuse, si les clés sont dans .env. Sinon, ne fait rien.

Seuls des textes déjà masqués passent ici, avec le même contrôle qu'avant un envoi à Groq.
"""
import json
import os
from contextlib import contextmanager

from ia import INTERDIT


@contextmanager
def etape(nom: str, entree, genre: str = "span", **details):
    """Usage : with etape("nom", entree) as noter: ... noter(sortie, jetons=12)"""
    if not (os.environ.get("LANGFUSE_PUBLIC_KEY") and os.environ.get("LANGFUSE_SECRET_KEY")):
        yield lambda *a, **k: None
        return
    from langfuse import get_client
    with get_client().start_as_current_observation(name=nom, as_type=genre, input=_sur(entree), **details) as o:
        def noter(sortie, jetons: int | None = None):
            o.update(output=_sur(sortie), **({"usage_details": {"total": jetons}} if jetons else {}))
        yield noter


def _sur(x):
    return "[texte retiré : donnée personnelle possible]" if INTERDIT.search(json.dumps(x, ensure_ascii=False, default=str)) else x


def terminer() -> None:
    if os.environ.get("LANGFUSE_PUBLIC_KEY") and os.environ.get("LANGFUSE_SECRET_KEY"):
        from langfuse import get_client
        get_client().flush()
