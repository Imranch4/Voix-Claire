import pytest


@pytest.fixture(autouse=True)
def aucun_envoi_en_ligne(monkeypatch):
    """Les tests n'appellent ni Langfuse ni Groq, même si les clés sont dans .env."""
    for cle in ("LANGFUSE_PUBLIC_KEY", "LANGFUSE_SECRET_KEY", "GROQ_API_KEY"):
        monkeypatch.delenv(cle, raising=False)
