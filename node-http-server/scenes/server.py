"""Scènes du bit « Un serveur HTTP avec l'API de Node » (courses-node/node-http-server), kit Feuilleté.

L'exemple : un petit serveur de bibliothèque, `server.js`, sur le port 3045, que `curl` et un navigateur interrogent.

Dessin, une règle par sorte :
- le client = un bloc program bleu (b) devant (en bas) : `curl` ou le navigateur ;
- le serveur Node.js = un bloc node pervenche (v) au milieu ;
- la fonction de rappel (le gestionnaire) = un bloc program pervenche (v) posé derrière le serveur ;
- une branche de route = un bloc program neutre (n), allumé en vert (g) quand la requête la prend ;
- le fichier de données = un bloc file jaune (y).
Couleurs des paquets : la requête est bleue (b), la réponse verte (g) ; ce qui reste bloqué ou part en erreur est rose (r).
Lecture : le client devant, le serveur derrière ; les flèches vont vers l'arrière.
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools" / "scenes"))
from paths import outputs
from scene_kit import flat_hosts, G, L, scene, send, wait, write, hud

ents = [
    {"id": "curl", "kind": "program", "at": G(-7, 6), "tone": "b", "title": "curl",
     "detail": "Le **client** : ici `curl`, dans un terminal. Un navigateur ferait la même requête."},
    {"id": "nav", "kind": "program", "at": G(1, 8), "tone": "b", "title": "navigateur"},
    {"id": "srv", "kind": "node", "at": G(-2, -2), "tone": "v", "title": "server.js", "sub": "port 3045", "icon": "JS",
     "detail": "Le serveur Node.js : `createServer` a créé l'objet serveur, `listen(3045)` l'a mis à l'écoute."},
    {"id": "fn", "kind": "program", "at": G(5, -9), "tone": "v", "title": "(req, res) => { … }",
     "detail": "La **fonction de rappel** donnée à `createServer` : Node l'appelle une fois **par requête**, avec `req` (ce qui arrive) "
               "et `res` (ce qu'on renvoie)."},
    # étape routes
    {"id": "r-home", "kind": "program", "at": G(-6, -11), "tone": "n", "title": "GET /"},
    {"id": "r-books", "kind": "program", "at": G(0, -13), "tone": "n", "title": "GET /livres"},
    {"id": "r-404", "kind": "program", "at": G(7, -11), "tone": "n", "title": "sinon : 404"},
    # étape corps
    {"id": "data", "kind": "file", "at": G(6, -10), "tone": "y", "title": "corps", "label": "\"\""},
]
steps = []

# ---------- 1. une fonction par requête
steps.append({
    "id": "handler", "label": "createServer", "title": "createServer : une fonction appelée à chaque requête",
    "body": ["Le serveur tourne sans s'arrêter ; la fonction, elle, est rappelée à chaque requête qui arrive."],
    "hud": [{"label": "requêtes", "value": "0"}],
    "labels": "left",
    "show": [{"id": "srv", "label": "listen(3045)"}, "fn", "curl", "nav"],
    "links": [L("curl", "srv"), L("nav", "srv"), L("srv", "fn")],
    "script": [
        wait(700),
        send(["curl", "srv", "fn"], tone="b", label="GET /"),
        scene(say="Une requête arrive : Node appelle la **fonction de rappel** avec `req` et `res`.",
              set=[{"id": "fn", "label": "appel n° 1"}], hud=[hud("requêtes", "1", "b")]),
        send(["fn", "srv", "curl"], tone="g", label="Bonjour"),
        scene(say="La fonction écrit la réponse avec `res.end(…)`, puis rend la main. Le serveur continue d'écouter.",
              set=[{"id": "srv", "label": "écoute toujours"}]),
        wait(600),
        send(["nav", "srv", "fn"], tone="b", label="GET /favicon.ico"),
        scene(say="Une autre requête, ici celle de l'icône que tout navigateur demande : la même fonction, **un appel de plus**.",
              set=[{"id": "fn", "label": "appel n° 2"}], hud=[hud("requêtes", "2", "b")]),
        send(["fn", "srv", "nav"], tone="g", label="Bonjour"),
        wait(2000),
    ],
})

# ---------- 2. la requête
steps.append({
    "id": "request", "label": "req", "title": "La requête : une méthode, une adresse, des en-têtes",
    "body": ["`req.url` n'est qu'un texte : `new URL` le découpe en chemin et en paramètres."],
    "hud": [{"label": "req.method", "value": "—"}, {"label": "pathname", "value": "—"}, {"label": "auteur", "value": "—"}],
    "labels": "left",
    "show": ["curl", {"id": "srv", "label": None}, {"id": "fn", "label": None}],
    "links": [L("curl", "srv"), L("srv", "fn")],
    "script": [
        wait(700),
        send(["curl", "srv", "fn"], tone="b", label="/livres?auteur=asimov"),
        scene(say="`req.method` vaut `GET` et `req.url` vaut `/livres?auteur=asimov` : le chemin et les paramètres, collés.",
              set=[{"id": "fn", "label": "req.url"}], hud=[hud("req.method", "GET", "b")]),
        wait(900),
        scene(say="`new URL(req.url, …)` sépare le **chemin** (`pathname`)…",
              set=[{"id": "fn", "label": "url.pathname"}], hud=[hud("pathname", "/livres", "b")]),
        wait(800),
        scene(say="…et les **paramètres** de la requête : `url.searchParams.get(\"auteur\")` rend `asimov`.",
              set=[{"id": "fn", "label": "url.searchParams"}], hud=[hud("auteur", "asimov", "b")]),
        wait(800),
        scene(say="Les **en-têtes** sont dans `req.headers`, en minuscules : `req.headers.accept` dit ce que le client veut recevoir.",
              set=[{"id": "fn", "label": "req.headers.accept"}]),
        wait(2000),
    ],
})

# ---------- 3. la réponse, et res.end
steps.append({
    "id": "response", "label": "res", "title": "La réponse : un statut, des en-têtes, un corps, puis res.end",
    "body": ["Sans `res.end`, la réponse n'est jamais terminée : le client attend."],
    "hud": [{"label": "statut", "value": "—"}, {"label": "Content-Type", "value": "—"}, {"label": "curl", "value": "—"}],
    "labels": "left",
    "show": ["curl", {"id": "srv", "label": None}, {"id": "fn", "label": None}],
    "links": [L("curl", "srv"), L("srv", "fn")],
    "script": [
        wait(700),
        send(["curl", "srv", "fn"], tone="b", label="GET /"),
        scene(say="`res.writeHead(200, {…})` fixe le **statut** et les **en-têtes**, dont `Content-Type`, qui dit au client comment lire le corps.",
              set=[{"id": "fn", "label": "writeHead(200, …)"}],
              hud=[hud("statut", "200", "g"), hud("Content-Type", "text/html", "g")]),
        wait(700),
        send(["fn", "srv", "curl"], tone="g", label="<h1>Bibliothèque</h1>"),
        scene(say="`res.end(corps)` envoie le dernier morceau et **termine** la réponse : `curl` affiche la page et rend la main.",
              set=[{"id": "fn", "label": "res.end(corps)"}], hud=[hud("curl", "terminé", "g")]),
        wait(1200),
        scene(say="Même requête, mais la fonction n'appelle que `res.write(\"Bonjour\")` et **oublie** `res.end`.",
              set=[{"id": "fn", "label": "res.write(…) seulement", "tone": "r"}], hud=[hud("curl", "—", None)]),
        send(["curl", "srv", "fn"], tone="b", label="GET /"),
        send(["fn", "srv", "curl"], tone="r", label="Bonjour…"),
        scene(say="`curl` reçoit `Bonjour` et attend la suite, qui ne vient jamais : au bout du délai, `Operation timed out`.",
              set=[{"id": "curl", "label": "attend…"}], hud=[hud("curl", "attend la fin", "r")]),
        wait(2200),
    ],
})

# ---------- 4. des routes à la main
steps.append({
    "id": "routes", "label": "Routes", "title": "Des routes à la main : une condition par méthode et par chemin",
    "body": ["Chaque requête descend les `if` jusqu'à la première branche qui lui correspond ; la dernière répond 404."],
    "hud": [{"label": "requête", "value": "—"}, {"label": "statut", "value": "—"}],
    "labels": "left",
    "show": ["curl", {"id": "srv", "label": None}, {"id": "fn", "label": "if… else if… else", "at": G(0, -6)},
             "r-home", "r-books", "r-404"],
    "links": [L("curl", "srv"), L("srv", "fn"), L("fn", "r-home"), L("fn", "r-books"), L("fn", "r-404")],
    "script": [
        wait(700),
        send(["curl", "srv", "fn", "r-books"], tone="b", label="GET /livres"),
        scene(say="`GET /livres` : la première condition échoue, la deuxième correspond. Sa branche écrit la réponse.",
              set=[{"id": "r-books", "tone": "g"}], hud=[hud("requête", "GET /livres", "b"), hud("statut", "200", "g")]),
        send(["r-books", "fn", "srv", "curl"], tone="g", label="200"),
        wait(500),
        scene(say="Puis une requête avec une faute de frappe : `GET /livre`, sans s.",
              set=[{"id": "r-books", "tone": "n"}], hud=[hud("requête", "GET /livre", "b"), hud("statut", "—", None)]),
        send(["curl", "srv", "fn", "r-404"], tone="b", label="GET /livre"),
        scene(say="Aucune condition ne correspond à `/livre` : la branche `else` répond **404**.",
              set=[{"id": "r-404", "tone": "r"}], hud=[hud("statut", "404", "r")]),
        send(["r-404", "fn", "srv", "curl"], tone="r", label="404"),
        wait(500),
        scene(say="Dernière requête : le bon chemin, `/livres`, mais avec la méthode `POST`.",
              set=[{"id": "r-404", "tone": "n"}], hud=[hud("requête", "POST /livres", "b"), hud("statut", "—", None)]),
        send(["curl", "srv", "fn", "r-404"], tone="b", label="POST /livres"),
        scene(say="Aucune branche ne teste `POST` sur ce chemin : `else` répond **404**. Chaque condition teste la **méthode** et le chemin.",
              set=[{"id": "r-404", "tone": "r"}], hud=[hud("statut", "404", "r")]),
        wait(2000),
    ],
})

# ---------- 5. le corps par morceaux
steps.append({
    "id": "body", "label": "Corps", "title": "Le corps d'une requête arrive par morceaux",
    "body": ["`data` à chaque morceau, `end` quand tout est arrivé : on ne lit le corps qu'à `end`."],
    "hud": [{"label": "reçu", "value": "0 octet"}, {"label": "événement", "value": "—"}],
    "labels": "left",
    "show": ["curl", {"id": "srv", "label": None}, {"id": "fn", "label": None}, "data"],
    "links": [L("curl", "srv"), L("srv", "fn"), L("fn", "data")],
    "script": [
        wait(700),
        scene(say="`curl` envoie un `POST` avec un corps de 200 000 caractères. La fonction est appelée **avant** que tout soit arrivé.",
              set=[{"id": "fn", "label": "req.on(\"data\", …)"}]),
        send(["curl", "srv", "fn"], tone="b", label="65 385 octets"),
        scene(say="Premier événement `data` : un morceau (*chunk*), qu'on ajoute au corps.",
              set=[{"id": "data", "label": "65 385 octets"}], hud=[hud("reçu", "65 385", "b"), hud("événement", "data", "b")]),
        send(["curl", "srv", "fn"], tone="b", label="65 536 octets"),
        send(["curl", "srv", "fn"], tone="b", label="65 536 octets"),
        send(["curl", "srv", "fn"], tone="b", label="3 543 octets"),
        scene(say="Trois autres morceaux suivent. Lire le corps maintenant, ce serait lire un texte incomplet.",
              set=[{"id": "data", "label": "200 000 octets"}], hud=[hud("reçu", "200 000", "b")]),
        wait(600),
        scene(say="L'événement `end` dit que tout est là : c'est seulement maintenant qu'on fait `JSON.parse(corps)` et qu'on répond.",
              set=[{"id": "fn", "label": "req.on(\"end\", …)"}, {"id": "data", "tone": "g"}], hud=[hud("événement", "end", "g")]),
        send(["fn", "srv", "curl"], tone="g", label="reçu"),
        wait(2000),
    ],
})

lesson = {
    "format": "bl-scenes/0.3", "id": "node-http-server", "title": "Un serveur HTTP avec l'API de Node", "lang": "fr",
    "kit": "feuillete",
    "legend": [{"tone": "b", "label": "requête"}, {"tone": "g", "label": "réponse"}, {"tone": "r", "label": "erreur, attente"}],
    "entities": ents, "steps": steps,
}
flat_hosts(lesson)
write(lesson, *outputs(HERE, "server.scene.json", "node-http-server"))
