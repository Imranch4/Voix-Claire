"""Appelle l'IA générative : Groq (en ligne) ou Ollama (sur le PC), selon .env."""
import json
import os
import re
import time

import httpx2 as httpx
from dotenv import load_dotenv

from telecharger_donnees import RACINE

load_dotenv(RACINE / ".env")
# Dernier contrôle avant un envoi en ligne : le masquage a déjà eu lieu, ceci est un filet.
INTERDIT = re.compile(r"[\w.+-]+@[\w-]+\.[a-z]{2,}|(?<![\d/-])0[1-9](?:[ .]?\d\d){4}(?!\d)|\bFR\d\d(?: ?\d{4}){4}", re.I)


class QuotaEpuise(RuntimeError):
    """Le quota du jour est fini : il faut reprendre plus tard."""


def demander_json(consigne: str, message: str, fournisseur: str | None = None, jetons_max: int = 2500,
                  modele: str | None = None) -> tuple[dict, dict]:
    """Renvoie la réponse (JSON) et sa mesure : jetons et secondes."""
    fournisseur = fournisseur or os.environ.get("LLM_FOURNISSEUR", "groq")
    messages = [{"role": "system", "content": consigne}, {"role": "user", "content": message}]
    debut = time.time()
    if fournisseur == "ollama":
        r = httpx.post("http://127.0.0.1:11434/api/chat", timeout=600, json={
            "model": os.environ.get("OLLAMA_MODELE", "qwen2.5:7b"), "messages": messages, "stream": False,
            "format": "json", "options": {"temperature": 0, "num_ctx": 8192, "num_predict": jetons_max}})
        r.raise_for_status()
        d = r.json()
        return json.loads(d["message"]["content"]), {
            "jetons": d.get("prompt_eval_count", 0) + d.get("eval_count", 0), "secondes": round(time.time() - debut, 1)}

    if INTERDIT.search(message):
        raise ValueError("Donnée personnelle possible : texte non envoyé.")
    for essai in range(6):
        r = httpx.post("https://api.groq.com/openai/v1/chat/completions", timeout=120,
                       headers={"Authorization": f"Bearer {os.environ['GROQ_API_KEY'].strip()}"},
                       json={"model": modele or os.environ.get("GROQ_MODELE", "openai/gpt-oss-120b"), "messages": messages,
                             "temperature": 0, "max_completion_tokens": jetons_max, "reasoning_effort": "low",
                             "response_format": {"type": "json_object"}})
        if r.status_code == 429:
            attente = float(r.headers.get("retry-after", 30))
            if attente > float(os.environ.get("ATTENTE_MAX", 120)):   # secondes ; à augmenter pour laisser tourner la nuit
                raise QuotaEpuise(f"Quota Groq fini, réessayer dans {attente / 60:.0f} min")
            time.sleep(attente + 1)
            continue
        if r.status_code >= 500 or (r.status_code == 400 and "json_validate_failed" in r.text):
            time.sleep(3)
            continue
        if r.status_code >= 400:   # sans l'en-tête, donc sans la clé
            raise RuntimeError(f"Groq a répondu {r.status_code} : {r.text[:300]}")
        d = r.json()
        return json.loads(d["choices"][0]["message"]["content"]), {
            "jetons": d["usage"]["total_tokens"], "secondes": round(time.time() - debut, 1)}
    raise RuntimeError("Groq ne répond pas après 6 essais")
