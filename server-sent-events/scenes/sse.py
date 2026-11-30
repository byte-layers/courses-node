"""Scènes du bit « Les Server-Sent Events » (courses-node/server-sent-events), kit Feuilleté.

L'exemple de la stack node-realtime : un guichet dont le numéro appelé avance toutes les trois secondes, affiché par une page.
Dessin, le même que pour http-polling :
- la page (le navigateur) = un bloc bleu (b), devant (en bas) : c'est elle qui ouvre la requête ;
- le serveur Node.js = un bloc neutre (n), derrière (en haut) ; sa carte dit le numéro appelé ;
- une requête = un paquet pervenche (v) de la page vers le serveur ;
- un événement du flux = un paquet vert (g) du serveur vers la page ; une coupure = rouge (r) ;
- ce qui attend est estompé (dim).
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools" / "scenes"))
from paths import outputs
from scene_kit import flat_hosts, G, L, scene, send, wait, write, hud

ents = [
    {"id": "srv", "kind": "node", "at": G(0, -6), "tone": "n", "title": "serveur Node.js", "icon": "⚙",
     "detail": "Le **serveur** garde la réponse ouverte et y écrit un **événement** à chaque nouveau numéro."},
    {"id": "page", "kind": "node", "at": G(0, 6), "tone": "b", "title": "page", "icon": "▣",
     "detail": "La **page** ouvre le flux avec `new EventSource('/events')` et reçoit chaque événement dans `onmessage`."},
]
steps = []
R, M = "requêtes", "événements reçus"

# ---------- 1. un flux : une requête, une réponse qui ne finit pas
stream = [
    wait(600),
    send(["page", "srv"], label="GET /events", tone="v"),
    scene(say="La page ouvre **une** requête, `GET /events`, avec `new EventSource('/events')`.",
          hud=[hud(R, "1")]),
    wait(900),
    scene(say="Le serveur répond `200` avec `Content-Type: text/event-stream`… et **ne termine pas** la réponse.",
          set=[{"id": "srv", "label": "flux ouvert"}, {"id": "page", "label": "écoute le flux"}]),
    wait(1200),
]
for i, n in enumerate([8, 9, 10], start=1):
    stream.append(scene(set=[{"id": "srv", "label": f"numéro {n}"}], ms=400))
    stream.append(send(["srv", "page"], label=f"data: {n}", tone="g"))
    say = None
    if i == 1:
        say = "Le numéro passe à 8 : le serveur **écrit** un événement dans la réponse toujours ouverte."
    elif i == 3:
        say = "Une requête, trois numéros nouveaux, et pas une réponse pour rien : c'est le serveur qui **pousse**."
    stream.append(scene(say=say, set=[{"id": "page", "label": f"affiche {n}"}], hud=[hud(M, str(i), "g")], ms=300))
    stream.append(wait(700))
stream.append(wait(1800))
steps.append({
    "id": "stream", "label": "un flux", "title": "Une requête, une réponse qui ne se termine pas",
    "body": ["La page ouvre une requête ; le serveur garde la réponse ouverte et y écrit un événement à chaque changement."],
    "labels": "left",
    "hud": [{"label": R, "value": "0"}, {"label": M, "value": "0"}],
    "show": [{"id": "srv", "label": "numéro 7"}, {"id": "page", "label": "affiche 7"}],
    "links": [L("page", "srv")],
    "script": stream,
})

# ---------- 2. le format, vu avec curl
terminal = {"kind": "terminal", "title": "vous@poste — bash", "prompt": "vous@poste", "cwd": "~/byte-layers/node/realtime"}
steps.append({
    "id": "format", "label": "le format", "title": "Le format : des lignes de texte, une ligne vide entre deux événements",
    "body": ["Un flux SSE est du texte : `data:` puis la valeur, et une ligne vide qui ferme l'événement."],
    "labels": "left",
    "show": [{"id": "srv", "label": "numéro 7"}, {"id": "page", "title": "curl", "icon": ">_", "tone": "i", "label": None}],
    "links": [L("page", "srv")],
    "widgets": [terminal],
    "script": [
        wait(600),
        {"do": "type", "text": "curl -N http://localhost:3060/events"},
        send(["page", "srv"], label="GET /events", tone="v"),
        {"do": "output", "text": "data: 7"},
        {"do": "output", "text": ""},
        scene(say="`curl -N` affiche la réponse au fil de l'eau : une ligne `data: 7`, puis une **ligne vide** qui termine l'événement.",
              set=[{"id": "srv", "label": "flux ouvert"}]),
        wait(1200),
        scene(set=[{"id": "srv", "label": "numéro 8"}], ms=400),
        send(["srv", "page"], label="data: 8", tone="g"),
        {"do": "output", "text": "data: 8"},
        {"do": "output", "text": ""},
        scene(say="Trois secondes plus tard, deux lignes de plus. curl n'a rien redemandé : c'est la **même** réponse qui continue.",
              set=[{"id": "srv", "label": "numéro 8, flux ouvert"}]),
        wait(1200),
        {"do": "output", "text": "^C"},
        scene(say="D'autres champs existent : `id:` numérote l'événement, `event:` lui donne un nom, `retry:` règle le délai de reconnexion.",
              set=[{"id": "srv", "label": "flux fermé", "dim": True}]),
        wait(2600),
    ],
})

# ---------- 3. la reconnexion automatique
steps.append({
    "id": "reconnect", "label": "reconnexion", "title": "Le flux coupé, EventSource se reconnecte seul",
    "body": ["Quand la connexion tombe, le navigateur rouvre le flux, en disant le dernier événement reçu."],
    "labels": "left",
    "hud": [{"label": "dernier id reçu", "value": "9"}],
    "show": [{"id": "srv", "label": "numéro 9"}, {"id": "page", "label": "affiche 9"}],
    "links": [L("page", "srv")],
    "script": [
        wait(700),
        scene(say="Le serveur redémarre : la connexion tombe.",
              set=[{"id": "srv", "label": "redémarre…", "tone": "r", "dim": True}, {"id": "page", "label": "flux coupé", "tone": "r"}],
              unlink=[{"from": "page", "to": "srv"}]),
        wait(1300),
        scene(say="`EventSource` attend quelques secondes (`retry:`), puis **rouvre** le flux, sans une ligne de code de ta part.",
              set=[{"id": "srv", "label": "numéro 10", "tone": "n", "dim": False}, {"id": "page", "label": "se reconnecte…", "tone": "b"}],
              link=[L("page", "srv")]),
        send(["page", "srv"], label="Last-Event-ID: 9", tone="v"),
        scene(say="Si les événements portaient un `id:`, il envoie l'en-tête `Last-Event-ID` : le serveur sait d'où reprendre.",
              hud=[hud("dernier id reçu", "9 (envoyé)")]),
        wait(900),
        send(["srv", "page"], label="id: 10, data: 10", tone="g"),
        scene(say="Le serveur renvoie ce que la page a manqué, et le flux reprend.",
              set=[{"id": "page", "label": "affiche 10"}], hud=[hud("dernier id reçu", "10", "g")]),
        wait(2400),
    ],
})

# ---------- 4. un seul sens
steps.append({
    "id": "one-way", "label": "un seul sens", "title": "Du serveur vers la page, et c'est tout",
    "body": ["Le flux ne va que dans un sens. Pour parler au serveur, la page fait une requête ordinaire, à côté."],
    "labels": "left",
    "show": [{"id": "srv", "label": "numéro 10"}, {"id": "page", "label": "affiche 10"}],
    "links": [L("page", "srv")],
    "script": [
        wait(600),
        scene(say="Le flux est **à sens unique** : la page ne peut rien écrire dans la réponse qu'elle reçoit.",
              set=[{"id": "page", "label": "veut « suivant »"}]),
        wait(1000),
        send(["page", "srv"], label="POST /number/next", reply="204", tone="v"),
        scene(say="Pour appeler le numéro suivant, elle envoie une **requête à part**, un `fetch` ordinaire.",
              set=[{"id": "srv", "label": "numéro 11"}]),
        wait(500),
        send(["srv", "page"], label="data: 11", tone="g"),
        scene(say="Le nouveau numéro, lui, revient par le flux, comme les autres.",
              set=[{"id": "page", "label": "affiche 11"}]),
        wait(2400),
    ],
})

lesson = {
    "format": "bl-scenes/0.3", "id": "server-sent-events", "title": "Les Server-Sent Events", "lang": "fr", "kit": "feuillete",
    "legend": [{"tone": "b", "label": "page"}, {"tone": "v", "label": "requête"},
               {"tone": "g", "label": "événement"}, {"tone": "r", "label": "coupure"}],
    "entities": ents, "steps": steps,
}
flat_hosts(lesson)
write(lesson, *outputs(HERE, "sse.scene.json", "server-sent-events"))
