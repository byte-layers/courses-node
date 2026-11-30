"""Scènes du bit « WebSocket » (courses-node/websocket-protocol), kit Feuilleté.

L'exemple de la stack node-realtime : un guichet dont le numéro appelé avance toutes les trois secondes, affiché par une page.
Dessin, le même que pour http-polling et server-sent-events :
- la page (le navigateur) = un bloc bleu (b), devant (en bas) ;
- le serveur Node.js = un bloc neutre (n), derrière (en haut) ; sa carte dit le numéro appelé ;
- une requête HTTP = un paquet pervenche (v) ; une trame WebSocket = un paquet vert (g) ;
- le lien, pointillé avant, devient un trait plein une fois la poignée de main faite.
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools" / "scenes"))
from paths import outputs
from scene_kit import flat_hosts, G, L, scene, send, wait, write, hud

ents = [
    {"id": "srv", "kind": "node", "at": G(0, -6), "tone": "n", "title": "serveur Node.js", "icon": "⚙",
     "detail": "Le **serveur** accepte la demande de passage à WebSocket, puis écrit et lit des **trames** sur la même connexion."},
    {"id": "page", "kind": "node", "at": G(0, 6), "tone": "b", "title": "page", "icon": "▣",
     "detail": "La **page** ouvre le canal avec `new WebSocket('ws://…')`, envoie avec `send()` et reçoit dans `onmessage`."},
]
steps = []

REQ = [
    "GET / HTTP/1.1",
    "Host: localhost:3060",
    "Connection: Upgrade",
    "Upgrade: websocket",
    "Sec-WebSocket-Version: 13",
    "Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==",
    "",
    "HTTP/1.1 101 Switching Protocols",
    "Connection: Upgrade",
    "Upgrade: websocket",
    "Sec-WebSocket-Accept: s3pPLMBiTxaQ9kYGzzhZRbK+xOo=",
]

# ---------- 1. la poignée de main
steps.append({
    "id": "handshake", "label": "poignée de main", "title": "La poignée de main : une requête HTTP qui demande à changer de protocole",
    "body": ["Le canal s'ouvre par une requête HTTP ordinaire, avec `Upgrade: websocket` ; le serveur répond `101`."],
    "labels": "left",
    "show": [{"id": "srv", "label": "numéro 7"}, {"id": "page", "label": "new WebSocket(…)"}],
    "links": [L("page", "srv", dashed=True)],
    "widgets": [{"kind": "editor", "title": "la poignée de main", "lang": "text", "lines": REQ}],
    "script": [
        wait(700),
        {"do": "line", "n": 1},
        send(["page", "srv"], label="GET + Upgrade", tone="v"),
        scene(say="La page envoie une requête **HTTP** ordinaire, `GET /`, sur le port du serveur.",
              set=[{"id": "page", "label": "demande le passage"}]),
        wait(900),
        {"do": "line", "n": 4},
        scene(say="`Connection: Upgrade` et `Upgrade: websocket` : « gardons cette connexion, mais **changeons de protocole** ».",
              set=[{"id": "srv", "label": "lit la demande"}]),
        wait(1000),
        {"do": "line", "n": 6},
        scene(say="`Sec-WebSocket-Key` : une valeur au hasard, que le serveur doit transformer pour prouver qu'il parle WebSocket.",
              set=[{"id": "srv", "label": "calcule l'Accept"}]),
        wait(1000),
        {"do": "line", "n": 8},
        send(["srv", "page"], label="101", tone="g"),
        scene(say="Le serveur répond `101 Switching Protocols` : la réponse HTTP est finie, la connexion, elle, reste ouverte.",
              set=[{"id": "srv", "label": "numéro 7, canal ouvert"}, {"id": "page", "label": "canal ouvert"}],
              unlink=[{"from": "page", "to": "srv"}], link=[L("page", "srv")]),
        wait(900),
        {"do": "line", "n": 11},
        scene(say="Dès lors, plus de requêtes ni de réponses : des **trames**, dans les deux sens, sur cette connexion TCP.",
              set=[{"id": "page", "label": "readyState : OPEN"}]),
        wait(2400),
    ],
})

# ---------- 2. dans les deux sens
steps.append({
    "id": "both-ways", "label": "deux sens", "title": "Un canal dans les deux sens",
    "body": ["Le serveur envoie quand il veut, la page aussi, sur la même connexion."],
    "labels": "left",
    "hud": [{"label": "connexions", "value": "1"}, {"label": "trames", "value": "0"}],
    "show": [{"id": "srv", "label": "numéro 7"}, {"id": "page", "label": "affiche 7"}],
    "links": [L("page", "srv")],
    "script": [
        wait(700),
        scene(set=[{"id": "srv", "label": "numéro 8"}], ms=400),
        send(["srv", "page"], label='{"number":8}', tone="g"),
        scene(say="Le numéro passe à 8 : le serveur **écrit une trame**, sans que la page ait rien demandé.",
              set=[{"id": "page", "label": "affiche 8"}], hud=[hud("trames", "1")]),
        wait(1000),
        send(["page", "srv"], label="next", tone="b"),
        scene(say="Un clic sur « suivant » : la page **envoie** à son tour une trame, `next`, sur le même canal.",
              set=[{"id": "srv", "label": "appelle le suivant"}], hud=[hud("trames", "2")]),
        wait(600),
        scene(set=[{"id": "srv", "label": "numéro 9"}], ms=400),
        send(["srv", "page"], label='{"number":9}', tone="g"),
        scene(say="Le serveur répond par le nouveau numéro. Trois messages, **une** connexion, toujours ouverte.",
              set=[{"id": "page", "label": "affiche 9"}], hud=[hud("trames", "3", "g")]),
        wait(2400),
    ],
})

# ---------- 3. le poids d'un message
steps.append({
    "id": "frames", "label": "le poids", "title": "Une trame pèse quelques octets de plus que son contenu",
    "body": ["Une requête HTTP répète ses en-têtes à chaque fois ; une trame n'ajoute que quelques octets."],
    "labels": "left",
    "hud": [{"label": "en HTTP", "value": "—"}, {"label": "en WebSocket", "value": "—"}],
    "show": [{"id": "srv", "label": "numéro 9"}, {"id": "page", "label": "affiche 9"}],
    "links": [L("page", "srv")],
    "script": [
        wait(700),
        send(["page", "srv"], label="GET /number", reply="9", tone="v"),
        scene(say="En polling, chaque numéro coûte une requête et une réponse, avec leurs **en-têtes** : souvent plusieurs centaines d'octets pour un chiffre.",
              hud=[hud("en HTTP", "en-têtes + 1 chiffre", "r")]),
        wait(1400),
        scene(set=[{"id": "srv", "label": "numéro 10"}], ms=400),
        send(["srv", "page"], label="10", tone="g"),
        scene(say="Sur un canal WebSocket, une trame du serveur ajoute **2 octets** à son contenu pour un message court ; une trame de la page, 6.",
              set=[{"id": "page", "label": "affiche 10"}], hud=[hud("en WebSocket", "2 octets + 1 chiffre", "g")]),
        wait(1400),
        scene(say="Pour des messages petits et fréquents (un chat, un jeu, des cours de bourse), la différence compte.",
              set=[{"id": "srv", "label": "numéro 10, des trames"}]),
        wait(2400),
    ],
})

# ---------- 4. et dans Node.js ?
terminal = {"kind": "terminal", "title": "vous@poste — bash", "prompt": "vous@poste", "cwd": "~/byte-layers/node/realtime"}
steps.append({
    "id": "node", "label": "dans Node.js", "title": "Node.js 24 sait ouvrir un canal, pas en accepter",
    "body": ["Le client WebSocket est global depuis Node.js 22 ; le serveur demande un paquet, comme `ws`."],
    "labels": "left",
    "show": [{"id": "srv", "label": "node:http seul"}, {"id": "page", "title": "client Node.js", "icon": ">_", "tone": "i", "label": None}],
    "links": [L("page", "srv", dashed=True)],
    "widgets": [terminal],
    "script": [
        wait(600),
        {"do": "type", "text": "node -p \"typeof WebSocket\""},
        {"do": "output", "text": "function"},
        scene(say="Comme le navigateur, Node.js 24 a un **client** WebSocket global : `new WebSocket('ws://…')` marche dans un script.",
              set=[{"id": "page", "label": "new WebSocket(…)"}]),
        wait(1200),
        {"do": "type", "text": "node -p \"typeof require('node:http').WebSocketServer\""},
        {"do": "output", "text": "undefined"},
        scene(say="Mais aucun **serveur** WebSocket dans `node:http` : il ne sait pas répondre `101` tout seul.",
              set=[{"id": "srv", "label": "pas de serveur WebSocket", "tone": "r"}]),
        wait(1200),
        {"do": "type", "text": "npm install ws"},
        {"do": "output", "text": "added 1 package"},
        scene(say="Le paquet `ws` s'attache au serveur HTTP et fait la poignée de main ; **Socket.io** ajoute par-dessus salons et reconnexion.",
              set=[{"id": "srv", "label": "node:http + ws", "tone": "n"}], unlink=[{"from": "page", "to": "srv"}],
              link=[L("page", "srv")]),
        wait(2600),
    ],
})

lesson = {
    "format": "bl-scenes/0.3", "id": "websocket-protocol", "title": "WebSocket", "lang": "fr", "kit": "feuillete",
    "legend": [{"tone": "b", "label": "page"}, {"tone": "v", "label": "requête HTTP"},
               {"tone": "g", "label": "trame WebSocket"}],
    "entities": ents, "steps": steps,
}
flat_hosts(lesson)
write(lesson, *outputs(HERE, "websocket.scene.json", "websocket-protocol"))
