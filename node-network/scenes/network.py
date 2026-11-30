"""Scènes du bit « Node.js et le réseau : TCP, UDP, HTTP » (courses-node/node-network), kit Feuilleté.

L'exemple : un petit serveur TCP de dix lignes qui renvoie en majuscules ce qu'on lui écrit, testé avec `nc` ;
un capteur qui envoie une température en UDP ; un serveur HTTP qu'on interroge à la main.

Dessin, une règle par sorte :
- un programme Node.js qui écoute (serveur) = un bloc node pervenche (v), au fond (en haut) ;
- un client = un bloc program bleu (b) devant (en bas) : `nc`, `curl` ou un script Node ;
- le port = le `sub` de la carte du serveur.
Couleurs des paquets : TCP bleu (b), UDP jaune (y), HTTP vert (g) ; un paquet perdu ou refusé est rose (r).
Lecture : le client devant, le serveur derrière ; les flèches vont vers l'arrière.
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools" / "scenes"))
from paths import outputs
from scene_kit import flat_hosts, G, L, scene, send, wait, write, hud

ents = [
    {"id": "srv", "kind": "node", "at": G(2, -6), "tone": "v", "title": "serveur", "sub": "port 3040", "icon": "JS",
     "detail": "Un **serveur** : un programme qui ouvre un **port** et attend qu'on lui parle. Ici, un programme Node.js."},
    {"id": "cli", "kind": "program", "at": G(-5, 4), "tone": "b", "title": "client",
     "detail": "Un **client** : le programme qui prend l'initiative de parler au serveur. `nc`, `curl`, un navigateur, "
               "ou un autre programme Node.js."},
    # étape TCP
    {"id": "echo", "kind": "node", "at": G(2, -6), "tone": "v", "title": "tcp-echo.js", "sub": "port 3040", "icon": "JS",
     "detail": "Le serveur TCP de dix lignes : il renvoie en majuscules chaque ligne reçue."},
    {"id": "nc", "kind": "program", "at": G(-5, 4), "tone": "b", "title": "nc",
     "detail": "`nc` (*netcat*) ouvre une connexion TCP et y envoie ce qu'on tape, ligne par ligne."},
    # étape UDP
    {"id": "recv", "kind": "node", "at": G(4, -6), "tone": "v", "title": "udp-recepteur.js", "sub": "port 3040", "icon": "JS"},
    {"id": "sensor", "kind": "program", "at": G(-6, 4), "tone": "y", "title": "udp-emetteur.js",
     "detail": "Un émetteur : il envoie un **datagramme**, un message isolé, puis s'arrête, sans attendre de réponse."},
    {"id": "nowhere", "kind": "node", "at": G(-6, -8), "tone": "n", "title": "port 3041", "sub": "personne n'écoute", "dim": True},
    # étape HTTP
    {"id": "web", "kind": "node", "at": G(2, -6), "tone": "v", "title": "http-bonjour.js", "sub": "port 3041", "icon": "JS",
     "detail": "Un serveur HTTP écrit avec le module `node:http` : sous le capot, il écoute en TCP comme les autres."},
    {"id": "nc2", "kind": "program", "at": G(-5, 4), "tone": "b", "title": "nc",
     "detail": "On tape la requête HTTP à la main : ce n'est que du texte envoyé sur une connexion TCP."},
]
steps = []

# ---------- 1. deux rôles
steps.append({
    "id": "roles", "label": "Client, serveur", "title": "Le serveur écoute, le client se connecte",
    "body": ["Node.js sait tenir les deux rôles : écouter sur un port, ou se connecter à un autre programme."],
    "hud": [{"label": "serveur", "value": "—"}, {"label": "connexion", "value": "—"}],
    "labels": "left",
    "show": [{"id": "srv", "label": None}],
    "script": [
        wait(700),
        scene(say="Le **serveur** démarre et ouvre un **port**, un numéro de porte sur la machine : `listen(3040)`.",
              set=[{"id": "srv", "label": "listen(3040)"}], hud=[hud("serveur", "écoute", "g")]),
        wait(900),
        scene(say="Le **client** connaît l'adresse et le port du serveur : il prend l'initiative de se connecter.",
              show=["cli"], link=[L("cli", "srv")], hud=[hud("connexion", "ouverte", "b")]),
        send(["cli", "srv"], tone="b", label="demande", reply="réponse"),
        scene(say="Le client parle, le serveur répond. Les deux sont de simples programmes, et Node.js sait écrire l'un et l'autre.",
              set=[{"id": "cli", "label": "connect(3040)"}]),
        wait(2200),
    ],
})

# ---------- 2. TCP
steps.append({
    "id": "tcp", "label": "TCP", "title": "TCP : une connexion, des octets dans l'ordre",
    "body": ["`nc localhost 3040` ouvre une connexion TCP vers le serveur de dix lignes ; chaque ligne tapée revient en majuscules."],
    "hud": [{"label": "connexion", "value": "—"}],
    "labels": "left",
    "show": [{"id": "echo", "label": "node tcp-echo.js"}],
    "widgets": [{"kind": "terminal", "title": "terminal 2", "prompt": "léa@pc", "cwd": "~"}],
    "script": [
        wait(600),
        {"do": "type", "text": "nc localhost 3040"},
        scene(say="`nc` ouvre une **connexion** TCP vers le port 3040 : elle reste ouverte tant qu'aucun des deux ne la ferme.",
              show=["nc"], link=[L("nc", "echo")], hud=[hud("connexion", "ouverte", "b")]),
        send(["echo", "nc"], tone="b", label="Bonjour !"),
        {"do": "output", "text": "Bonjour ! Tapez une ligne."},
        scene(say="À la connexion, le serveur écrit le premier : `socket.write(…)`.", set=[{"id": "echo", "label": "socket.write(…)"}]),
        wait(500),
        {"do": "output", "text": "bonjour node"},
        send(["nc", "echo"], tone="b", label="bonjour node"),
        send(["echo", "nc"], tone="b", label="BONJOUR NODE"),
        {"do": "output", "text": "BONJOUR NODE"},
        scene(say="Chaque ligne arrive **dans l'ordre** et sans perte : TCP renvoie ce qui se perd en route, et le programme n'en voit rien.", set=[{"id": "echo", "label": "data : toUpperCase()"}]),
        wait(900),
        scene(say="Ctrl+C dans `nc` ferme la connexion ; le serveur reçoit l'événement `end` et continue d'écouter.",
              unlink=[L("nc", "echo")], set=[{"id": "nc", "dim": True}], hud=[hud("connexion", "fermée", "n")]),
        wait(2000),
    ],
})

# ---------- 3. UDP
steps.append({
    "id": "udp", "label": "UDP", "title": "UDP : des messages isolés, sans connexion",
    "body": ["Un datagramme part seul ; s'il n'arrive pas, personne n'est prévenu."],
    "hud": [{"label": "connexion", "value": "aucune", "tone": "n"}, {"label": "reçus", "value": "0"}],
    "labels": "left",
    "show": [{"id": "recv", "label": "socket.bind(3040)"}, "sensor"],
    "links": [L("sensor", "recv")],
    "script": [
        wait(700),
        send(["sensor", "recv"], tone="y", label="température 21.5"),
        scene(say="L'émetteur envoie un **datagramme**, un message complet et isolé, sans ouvrir de connexion.",
              set=[{"id": "recv", "label": "reçu : température 21.5"}], hud=[hud("reçus", "1", "g")]),
        wait(900),
        scene(say="Le même envoi vers un port où **personne n'écoute** : en UDP, rien ne prévient l'émetteur.",
              show=["nowhere"], link=[L("sensor", "nowhere")]),
        send(["sensor", "nowhere"], tone="r", label="température 21.7"),
        scene(say="Le message est perdu et l'émetteur finit sans erreur. En TCP, le même envoi aurait échoué sur `ECONNREFUSED`.",
              set=[{"id": "sensor", "label": "terminé, sans erreur"}]),
        wait(2400),
    ],
})

# ---------- 4. HTTP au-dessus de TCP
steps.append({
    "id": "http", "label": "HTTP", "title": "HTTP : du texte sur une connexion TCP",
    "body": ["Une requête HTTP se tape à la main : une ligne de demande, des en-têtes, une ligne vide."],
    "hud": [{"label": "transport", "value": "TCP", "tone": "b"}, {"label": "statut", "value": "—"}],
    "labels": "left",
    "show": [{"id": "web", "label": "node http-bonjour.js"}],
    "widgets": [{"kind": "terminal", "title": "terminal 2", "prompt": "léa@pc", "cwd": "~"}],
    "script": [
        wait(600),
        {"do": "type", "text": "nc localhost 3041"},
        scene(say="Toujours `nc`, toujours une connexion TCP, mais vers un serveur écrit avec `node:http`.",
              show=["nc2"], link=[L("nc2", "web")]),
        {"do": "output", "text": "GET /livres HTTP/1.1"},
        {"do": "output", "text": "Host: localhost"},
        {"do": "output", "text": ""},
        send(["nc2", "web"], tone="g", label="GET /livres"),
        scene(say="La **requête** : une méthode (`GET`), un chemin (`/livres`), la version, des **en-têtes**, puis une ligne vide.", set=[{"id": "web", "label": "lit : GET /livres"}]),
        send(["web", "nc2"], tone="g", label="200 OK"),
        {"do": "output", "text": "HTTP/1.1 200 OK"},
        {"do": "output", "text": "Content-Type: text/plain; charset=utf-8"},
        {"do": "output", "text": "Content-Length: 20"},
        {"do": "output", "text": ""},
        {"do": "output", "text": "Bonjour depuis Node"},
        scene(say="La **réponse** : un statut (`200 OK`), des en-têtes, une ligne vide, puis le corps. Du texte, encore.",
              hud=[hud("statut", "200 OK", "g")]),
        wait(800),
        scene(say="`curl` et le navigateur écrivent ce texte pour toi : **HTTP est un protocole au-dessus de TCP**, rien de plus.", set=[{"id": "nc2", "title": "nc, curl, navigateur"}]),
        wait(2200),
    ],
})

lesson = {
    "format": "bl-scenes/0.3", "id": "node-network", "title": "Node.js et le réseau", "lang": "fr", "kit": "feuillete",
    "legend": [{"tone": "b", "label": "TCP"}, {"tone": "y", "label": "UDP"}, {"tone": "g", "label": "HTTP"}],
    "entities": ents, "steps": steps,
}
flat_hosts(lesson)
write(lesson, *outputs(HERE, "network.scene.json", "node-network"))
