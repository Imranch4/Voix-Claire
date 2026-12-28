"""Petit client du serveur MCP officiel de Microsoft « Power BI Modeling » (déjà installé avec npx)."""
import json
import queue
import subprocess
import threading


class PowerBI:
    def __init__(self):
        self.p = subprocess.Popen(["cmd", "/c", "npx", "-y", "@microsoft/powerbi-modeling-mcp@1.0.2", "--start"], text=True, encoding="utf-8",
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        self.lignes, self.n = queue.Queue(), 0
        threading.Thread(target=lambda: [self.lignes.put(x) for x in self.p.stdout], daemon=True).start()
        self._demander("initialize", {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "voix-claire", "version": "1"}})
        self._envoyer({"jsonrpc": "2.0", "method": "notifications/initialized"})

    def _envoyer(self, message: dict) -> None:
        self.p.stdin.write(json.dumps(message) + "\n")
        self.p.stdin.flush()

    def _demander(self, methode: str, parametres: dict) -> dict:
        self.n += 1
        self._envoyer({"jsonrpc": "2.0", "id": self.n, "method": methode, "params": parametres})
        while True:
            m = json.loads(self.lignes.get(timeout=90))
            if m.get("id") == self.n and "method" not in m:
                if "error" in m:
                    raise RuntimeError(m["error"])
                return m["result"]

    def outil(self, nom: str, **demande) -> str:
        r = self._demander("tools/call", {"name": nom, "arguments": {"request": demande}})
        texte = "\n".join(x.get("text") or x.get("resource", {}).get("text", "") for x in r["content"])
        if r.get("isError"):
            raise RuntimeError(texte)
        return texte

    def fermer(self) -> None:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(self.p.pid)], capture_output=True)   # seulement le serveur lancé ici
