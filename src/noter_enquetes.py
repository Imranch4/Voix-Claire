"""Étape 11 : la page où une personne juge les preuves de l'agent.

    python src/noter_enquetes.py            ouvre la page (visible sur ce PC seulement)
    python src/noter_enquetes.py --bilan    calcule le résultat

Chaque réponse est enregistrée tout de suite : on peut s'arrêter et reprendre.
Le champ « secondes » est le temps entre deux clics, pas le temps de lecture.
"""
import datetime
import json
import os
import sys
import webbrowser
from collections import Counter
from http.server import BaseHTTPRequestHandler, HTTPServer

from campagne import TIRAGE, faites
from config import connexion
from telecharger_donnees import RACINE

NOTES = RACINE / "docs" / "resultats" / "11_notes.json"
BILAN = RACINE / "docs" / "resultats" / "11_bilan.json"
AVIS = {"juste": "Juste", "faux": "Pas juste", "doute": "Je ne sais pas"}
CIBLE = 0.80
METHODE = "Une seule personne, auteur du projet : toutes les preuves lues, avis notés sur papier, puis saisis dans la page."
PORT = 8766
HOTE = f"127.0.0.1:{PORT}"

PAGE = """<!doctype html><html lang="fr"><meta charset="utf-8"><title>Juger les preuves</title>
<style>
:root{color-scheme:light dark}
body{font:17px/1.55 system-ui,sans-serif;margin:0;background:light-dark(#f5f6f8,#15181d);color:light-dark(#1c2430,#e6e9ee)}
main{max-width:900px;margin:auto;padding:20px}
header{display:flex;gap:14px;align-items:center;flex-wrap:wrap;margin-bottom:16px}progress{flex:1;min-width:140px;height:12px}
section,aside{background:light-dark(#fff,#1e232b);border:1px solid light-dark(#d9dee6,#343b47);border-radius:10px;padding:18px;margin-bottom:14px}
h2{font-size:14px;margin:0 0 6px;opacity:.7;font-weight:600}h1{font-size:20px;margin:0 0 4px}.reponse{font-size:19px}
blockquote{margin:0 0 14px;padding:0 0 0 14px;border-left:3px solid light-dark(#c4ccd8,#444d5c);white-space:pre-wrap;overflow-wrap:anywhere}
mark{background:light-dark(#ffe89a,#6a5510);color:inherit;border-radius:3px}
pre{white-space:pre-wrap;overflow-wrap:anywhere;font-size:14px}table{border-collapse:collapse}td,th{border:1px solid light-dark(#d9dee6,#343b47);padding:4px 10px;text-align:left}
button{font:inherit;color:inherit;background:light-dark(#fff,#1e232b);border:1px solid light-dark(#c4ccd8,#444d5c);border-radius:8px;padding:9px 16px;cursor:pointer}
button:hover,button:focus-visible{border-color:#2f6fde;outline:2px solid #2f6fde55}.pris{background:light-dark(#dbe8ff,#23406f)}
#choix{display:flex;gap:10px;flex-wrap:wrap}input{font:inherit;color:inherit;background:transparent;width:100%;box-sizing:border-box;margin-top:12px;padding:8px;border:1px solid light-dark(#c4ccd8,#444d5c);border-radius:8px}
</style><main>
<header><button id="avant">← Précédent</button><progress id="barre"></progress><strong id="compte"></strong><button id="suite">Suivant →</button></header>
<aside><strong>La question :</strong> la preuve montre-t-elle vraiment ce que dit la réponse ? Tu ne juges pas si la cause est vraie dans la réalité : seulement si la preuve suffit à dire cette phrase.</aside>
<section><h2 id="info"></h2><h1 id="pourquoi"></h1><p class="reponse" id="reponse"></p></section>
<section><h2 id="genre"></h2><div id="preuve"></div></section>
<section><div id="choix"></div><input id="raison" placeholder="Pourquoi ? (facultatif, utile surtout si ce n'est pas juste)"></section>
</main><script>
const D=__DONNEES__,A=__AVIS__,R=__NOTES__,$=i=>document.getElementById(i),el=(t,x)=>{const e=document.createElement(t);if(x!==undefined)e.textContent=x;return e};
let k=D.findIndex(d=>!R[d.id]),vu=0;if(k<0)k=0;
Object.entries(A).forEach(([c,n])=>{const b=el("button",n);b.dataset.c=c;b.onclick=()=>choisir(c);$("choix").append(b)});
function citation(c){const b=el("blockquote"),i=c.texte.indexOf(c.extrait);if(i<0){b.textContent=c.texte+"\\n\\nPassage cité : « "+c.extrait+" »"}else b.append(c.texte.slice(0,i),el("mark",c.extrait),c.texte.slice(i+c.extrait.length));return b}
function tableau(l){const t=el("table"),n=Object.keys(l[0]||{}),h=el("tr");n.forEach(x=>h.append(el("th",x)));t.append(h);l.forEach(r=>{const tr=el("tr");n.forEach(x=>tr.append(el("td",r[x]===null?"vide":String(r[x]))));t.append(tr)});return t}
function voir(){vu=Date.now();const d=D[k],r=R[d.id]||{};$("info").textContent=d.info;$("pourquoi").textContent=d.pourquoi;$("reponse").textContent=d.reponse;$("raison").value=r.raison||"";
 $("preuve").replaceChildren(...(d.requete?[el("pre",d.requete),tableau(d.resultat)]:d.citations.map(citation)));$("genre").textContent=d.requete?"Preuve : une requête et son résultat":"Preuve : "+d.citations.length+" commentaires publiés (passage cité surligné)";
 document.querySelectorAll("#choix button").forEach(b=>b.classList.toggle("pris",b.dataset.c===r.avis));
 const f=D.filter(d=>R[d.id]).length;$("barre").max=D.length;$("barre").value=f;$("compte").textContent=`Preuve ${k+1} · ${f} / ${D.length} jugées`+(f===D.length?" · Terminé, merci !":"");scrollTo(0,0)}
async function choisir(avis){const id=D[k].id,r={avis,raison:$("raison").value.trim(),secondes:Math.round((Date.now()-vu)/1000)};
 const x=await fetch("/note",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({id,...r})}).catch(()=>null);
 if(!x||!x.ok)return alert("Réponse NON enregistrée. La page est-elle toujours lancée dans le terminal ?");R[id]=r;if(k<D.length-1)k++;voir()}
$("avant").onclick=()=>{if(k>0)k--;voir()};$("suite").onclick=()=>{if(k<D.length-1)k++;voir()};voir()</script></html>"""


def lire_notes() -> dict:
    return json.loads(NOTES.read_text(encoding="utf-8")) if NOTES.exists() else {}


def preuves() -> tuple[list[dict], int, int]:
    """Une ligne par pourquoi « prouvé ». Les textes complets sont relus dans la base."""
    tirage = json.loads(TIRAGE.read_text(encoding="utf-8"))
    lignes = []
    with connexion() as c:
        fait = faites(c, tirage)
        for alerte in (a for a in tirage["alertes"] if a in fait):
            r = c.execute("select contenu from enquete.enquete where id = %s", [fait[alerte]]).fetchone()[0]
            a = r["alerte"]
            for rang, n in enumerate(r["niveaux"], 1):
                x = {"id": f"{fait[alerte]}-{rang}", "pourquoi": n["pourquoi"], "reponse": n["reponse"],
                     "info": f"{a['service']} · {a['irritant']} · semaine du {a['semaine_du']} · pourquoi n° {rang}"}
                if n["outil"] == "sql":
                    x |= {"requete": n["recherche"], "resultat": n["resultat"]}
                else:
                    x["citations"] = [{"extrait": y["extrait"], "texte": c.execute(
                        "select titre || E'\\n' || texte from propre.commentaire where id = %s", [y["id"]]).fetchone()[0]} for y in n["citations"]]
                lignes.append(x)
    return lignes, len(fait), len(tirage["alertes"])


def bilan(ids: list[str], notes: dict) -> dict:
    """« Je ne sais pas » ne compte pas comme juste : le doute ne profite pas à l'agent."""
    jugees = [notes[i] for i in ids if i in notes]
    n = Counter(x["avis"] for x in jugees)
    part = n["juste"] / len(jugees) if jugees else None
    return {"preuves": len(ids), "jugees": len(jugees), **{k: n[k] for k in AVIS}, "part_juste": part and round(part, 3),
            "cible": CIBLE, "cible_atteinte": part >= CIBLE if jugees and len(jugees) == len(ids) else None,
            "methode": METHODE}


def main() -> None:
    donnees, faites_, prevues = preuves()
    print(f"{faites_} enquêtes sur {prevues}, {len(donnees)} preuves à juger")
    if "--bilan" in sys.argv:
        r = {"enquetes": faites_, "prevues": prevues, **bilan([d["id"] for d in donnees], lire_notes())}
        BILAN.write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        return print(json.dumps(r, ensure_ascii=False, indent=1))
    if not donnees:
        raise SystemExit("Aucune preuve à juger pour l'instant : lance d'abord python src/campagne.py")
    connus = {d["id"] for d in donnees}
    js = lambda v: json.dumps(v, ensure_ascii=False).replace("<", "\\u003c")

    class Page(BaseHTTPRequestHandler):
        def log_message(self, *args) -> None:
            pass

        def repondre(self, code: int, corps: bytes = b"") -> None:
            self.send_response(code)
            for cle, v in (("Content-Type", "text/html; charset=utf-8"), ("Content-Length", str(len(corps))), ("Cache-Control", "no-store")):
                self.send_header(cle, v)
            self.end_headers()
            self.wfile.write(corps)

        def do_GET(self) -> None:
            if self.path != "/" or self.headers.get("Host") != HOTE:
                return self.repondre(404)
            self.repondre(200, PAGE.replace("__AVIS__", js(AVIS)).replace("__NOTES__", js(lire_notes())).replace("__DONNEES__", js(donnees)).encode())

        def do_POST(self) -> None:
            if self.path != "/note" or self.headers.get("Origin") != f"http://{HOTE}":   # seule notre page peut écrire
                return self.repondre(403)
            r = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            if r.get("id") not in connus or r.get("avis") not in AVIS:
                return self.repondre(400)
            notes = lire_notes()
            notes[r["id"]] = {"avis": r["avis"], "raison": str(r.get("raison", ""))[:500], "secondes": int(r.get("secondes", 0)),
                              "le": datetime.datetime.now().isoformat(timespec="seconds")}
            provisoire = NOTES.with_suffix(".tmp")
            provisoire.write_text(json.dumps(notes, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
            os.replace(provisoire, NOTES)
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
