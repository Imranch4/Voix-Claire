"""Étape 7 : la page pour classer les 200 commentaires à la main.

    python src/etiqueter.py

Elle s'ouvre dans le navigateur et n'est visible que sur ce PC. Chaque réponse est
enregistrée tout de suite : on peut s'arrêter et reprendre plus tard.
"""
import datetime
import json
import os
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer

from irritants import ETIQUETTES, HESITATIONS
from telecharger_donnees import RACINE
from tirer_echantillon import TEXTES

REPONSES = RACINE / "docs" / "resultats" / "07_etiquettes_manuelles.json"
PORT = 8765
HOTE = f"127.0.0.1:{PORT}"

PAGE = """<!doctype html><html lang="fr"><meta charset="utf-8"><title>Classer les commentaires</title>
<style>
:root{color-scheme:light dark}
body{font:17px/1.55 system-ui,sans-serif;margin:0;background:light-dark(#f5f6f8,#15181d);color:light-dark(#1c2430,#e6e9ee)}
main{max-width:1180px;margin:auto;padding:20px;display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);gap:24px}
header{grid-column:1/-1;display:flex;gap:16px;align-items:center;flex-wrap:wrap}
progress{flex:1;min-width:160px;height:12px}
article{background:light-dark(#fff,#1e232b);border:1px solid light-dark(#d9dee6,#343b47);border-radius:10px;padding:20px;align-self:start}
h1{font-size:21px;margin:0 0 6px}.info{opacity:.7;font-size:14px;margin:0 0 14px}
#texte{white-space:pre-wrap;overflow-wrap:anywhere}
button{font:inherit;color:inherit;background:light-dark(#fff,#1e232b);border:1px solid light-dark(#c4ccd8,#444d5c);border-radius:8px;padding:7px 11px;cursor:pointer}
button:hover,button:focus-visible{border-color:#2f6fde;outline:2px solid #2f6fde55}
.choix{display:block;width:100%;text-align:left;margin-bottom:7px}.choix small{display:block;opacity:.72;font-size:13px;line-height:1.35}
.choix.pris{background:light-dark(#dbe8ff,#23406f);border-color:#2f6fde}
label{display:block;margin:9px 0;font-size:15px}kbd{font:600 13px monospace;border:1px solid;border-radius:4px;padding:0 5px;margin-right:6px;opacity:.75}
details{grid-column:1/-1;font-size:15px}
@media(max-width:820px){main{grid-template-columns:1fr}}
</style><main>
<header><button id="avant">← Précédent</button><progress id="barre"></progress><strong id="compte"></strong><button id="suite">Suivant →</button></header>
<article><h1 id="titre"></h1><p class="info" id="info"></p><div id="texte"></div></article>
<section><div id="choix"></div>
<label><input type="checkbox" id="doute"> J'ai hésité</label>
<label><input type="checkbox" id="fuite"> Je vois une donnée personnelle d'usager non masquée</label></section>
<details><summary>Quand on hésite</summary><ul id="aide"></ul></details>
</main><script>
const D=__DONNEES__,E=__ETIQUETTES__,H=__AIDE__,R=__REPONSES__,$=i=>document.getElementById(i);
const T="1234567890hj";let k=D.findIndex(d=>!R[d.id]);if(k<0)k=0;
H.forEach(h=>{const l=document.createElement("li");l.textContent=h;$("aide").append(l)});
E.forEach(([c,n,d],i)=>{const b=document.createElement("button");b.className="choix";b.dataset.c=c;
 const s=document.createElement("small");s.textContent=d;const t=document.createElement("kbd");t.textContent=T[i].toUpperCase();b.append(t,n,s);b.onclick=()=>choisir(c);$("choix").append(b)});
function voir(){const d=D[k],r=R[d.id]||{};$("titre").textContent=d.titre;$("info").textContent=(d.service||"service non indiqué")+" · "+d.publie+" · n° "+d.id;
 $("texte").textContent=d.texte;$("doute").checked=!!r.doute;$("fuite").checked=!!r.fuite;
 document.querySelectorAll(".choix").forEach(b=>b.classList.toggle("pris",b.dataset.c===r.etiquette));
 const f=Object.keys(R).length;$("barre").max=D.length;$("barre").value=f;$("compte").textContent=`Commentaire ${k+1} · ${f} / ${D.length} classés`+(f===D.length?" · Terminé, merci !":"");scrollTo(0,0)}
async function garder(id,r){const x=await fetch("/reponse",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({id,...r})}).catch(()=>null);
 if(!x||!x.ok){alert("Réponse NON enregistrée. La page est-elle toujours lancée dans le terminal ?");return false}R[id]=r;return true}
async function choisir(c){if(await garder(D[k].id,{etiquette:c,doute:$("doute").checked,fuite:$("fuite").checked})){if(k<D.length-1)k++;voir()}}
for(const i of["doute","fuite"])$(i).onchange=()=>{const r=R[D[k].id];if(r)garder(D[k].id,{...r,[i]:$(i).checked})};
$("avant").onclick=()=>{if(k>0)k--;voir()};$("suite").onclick=()=>{if(k<D.length-1)k++;voir()};
addEventListener("keydown",e=>{if(e.ctrlKey||e.altKey||e.metaKey||e.repeat)return;// position de la touche : marche aussi sur un clavier français, sans Maj
 const n=/^(?:Digit|Numpad)([0-9])$/.exec(e.code),i=T.indexOf(n?n[1]:e.key.toLowerCase());
 if(i>=0)choisir(E[i][0]);else if(e.key==="ArrowLeft")$("avant").click();else if(e.key==="ArrowRight")$("suite").click()});
voir()</script></html>"""


def lire() -> dict:
    return json.loads(REPONSES.read_text(encoding="utf-8")) if REPONSES.exists() else {}


def ecrire(reponses: dict) -> None:
    """Écrit à côté puis remplace : une coupure ne peut pas abîmer le fichier."""
    provisoire = REPONSES.with_suffix(".tmp")
    provisoire.write_text(json.dumps(reponses, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    os.replace(provisoire, REPONSES)


def main() -> None:
    if not TEXTES.exists():
        raise SystemExit("Lance d'abord : python src/tirer_echantillon.py")
    donnees = json.loads(TEXTES.read_text(encoding="utf-8"))
    connus = {d["id"] for d in donnees}

    def js(valeur) -> str:
        return json.dumps(valeur, ensure_ascii=False).replace("<", "\\u003c")

    class Page(BaseHTTPRequestHandler):
        def log_message(self, *args) -> None:
            pass

        def repondre(self, code: int, corps: bytes = b"") -> None:
            self.send_response(code)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(corps)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(corps)

        def do_GET(self) -> None:
            if self.path != "/" or self.headers.get("Host") != HOTE:
                return self.repondre(404)
            page = (PAGE.replace("__ETIQUETTES__", js([[c, n, d] for c, (n, d) in ETIQUETTES.items()]))
                    .replace("__AIDE__", js(HESITATIONS)).replace("__REPONSES__", js(lire()))
                    .replace("__DONNEES__", js(donnees)))
            self.repondre(200, page.encode())

        def do_POST(self) -> None:
            # Seule notre page peut enregistrer une réponse.
            if self.path != "/reponse" or self.headers.get("Origin") != f"http://{HOTE}":
                return self.repondre(403)
            r = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            if r.get("id") not in connus or r.get("etiquette") not in ETIQUETTES:
                return self.repondre(400)
            reponses = lire()
            reponses[r["id"]] = {"etiquette": r["etiquette"], "doute": bool(r.get("doute")), "fuite": bool(r.get("fuite")),
                                 "le": datetime.datetime.now().isoformat(timespec="seconds")}
            ecrire(reponses)
            self.repondre(200)

    print(f"Page ouverte : http://{HOTE}   (Ctrl + C pour arrêter)", flush=True)
    serveur = HTTPServer(("127.0.0.1", PORT), Page)
    if not os.environ.get("SANS_NAVIGATEUR"):
        webbrowser.open(f"http://{HOTE}")
    try:
        serveur.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
