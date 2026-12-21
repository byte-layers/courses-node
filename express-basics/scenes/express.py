"""Scènes du bit « Express : routes, middlewares, vues et formulaires » (courses-node/express-basics), kit Feuilleté.

L'exemple : `app.js`, une petite application Express 5 de livres sur le port 3048.

Dessin, une règle par sorte :
- le navigateur = un bloc program bleu (b) devant ;
- l'application Express = un bloc node pervenche (v) au milieu ;
- un middleware ou une route = un bloc program neutre (n), allumé en vert (g) quand la requête le traverse,
  rose (r) quand il répond à la place de celui qu'on attendait ;
- une vue EJS = un bloc file jaune (y) ; les données = un bloc file neutre (n).
Couleurs des paquets : requête bleue (b), réponse verte (g), redirection jaune (y), double envoi rose (r).
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools" / "scenes"))
from paths import outputs
from scene_kit import flat_hosts, G, L, scene, send, wait, write, hud

ents = [
    {"id": "nav", "kind": "program", "at": G(-7, 7), "tone": "b", "title": "navigateur"},
    {"id": "app", "kind": "node", "at": G(-3, 1), "tone": "v", "title": "app.js", "sub": "Express 5", "icon": "JS"},
    {"id": "r1", "kind": "program", "at": G(-4, -6), "tone": "n", "title": "GET /livres/:id"},
    {"id": "r2", "kind": "program", "at": G(3, -8), "tone": "n", "title": "GET /livres/nouveau"},
    {"id": "m-log", "kind": "program", "at": G(-6, -6), "tone": "n", "title": "journal"},
    {"id": "m-static", "kind": "program", "at": G(0, -8), "tone": "n", "title": "express.static"},
    {"id": "m-route", "kind": "program", "at": G(6, -10), "tone": "n", "title": "GET /livres"},
    {"id": "view", "kind": "file", "at": G(2, -8), "tone": "y", "title": "livres.ejs"},
    {"id": "data", "kind": "file", "at": G(-4, -8), "tone": "n", "title": "livres", "label": "2 livres"},
    {"id": "post", "kind": "program", "at": G(-4, -6), "tone": "n", "title": "POST /livres"},
    {"id": "list", "kind": "program", "at": G(4, -8), "tone": "n", "title": "GET /livres"},
]
steps = []

steps.append({
    "id": "routes", "label": "Routes", "title": "Les routes, dans l'ordre où elles sont déclarées",
    "body": ["Express essaie les routes de haut en bas : la première qui correspond répond."],
    "hud": [{"label": "requête", "value": "—"}, {"label": "req.params.id", "value": "—"}],
    "labels": "left",
    "show": ["nav", "app", {"id": "r1", "label": "1re déclarée"}, {"id": "r2", "label": "2e déclarée"}],
    "links": [L("nav", "app"), L("app", "r1"), L("app", "r2")],
    "script": [
        wait(700),
        send(["nav", "app", "r1"], tone="b", label="GET /livres/2"),
        scene(say="`/livres/2` correspond à `/livres/:id` : Express range `2` dans `req.params.id`, **un texte**.",
              set=[{"id": "r1", "tone": "g"}], hud=[hud("requête", "/livres/2", "b"), hud("req.params.id", "\"2\"", "b")]),
        send(["r1", "app", "nav"], tone="g", label="Fondation"),
        wait(600),
        scene(say="Le navigateur demande ensuite `/livres/nouveau`, la page du formulaire.",
              set=[{"id": "r1", "tone": "n"}], hud=[hud("requête", "/livres/nouveau", "b"), hud("req.params.id", "—", None)]),
        send(["nav", "app", "r1"], tone="b", label="GET /livres/nouveau"),
        scene(say="Mais `/livres/nouveau` correspond **aussi** à `/livres/:id`, déclarée avant : `id` vaut `nouveau`, aucun livre, 404.",
              set=[{"id": "r1", "tone": "r"}], hud=[hud("req.params.id", "\"nouveau\"", "r")]),
        send(["r1", "app", "nav"], tone="r", label="404"),
        scene(say="La route précise doit venir **avant** la route à paramètre. Une fois déplacée, elle répond.",
              set=[{"id": "r1", "tone": "n", "label": "2e déclarée"}, {"id": "r2", "tone": "g", "label": "1re déclarée"}]),
        send(["nav", "app", "r2"], tone="b", label="GET /livres/nouveau"),
        send(["r2", "app", "nav"], tone="g", label="le formulaire"),
        wait(1800),
    ],
})

steps.append({
    "id": "middlewares", "label": "Middlewares", "title": "Les middlewares : une chaîne que chaque requête traverse",
    "body": ["`app.use` ajoute un middleware ; il répond, ou appelle `next()` pour passer au suivant."],
    "hud": [{"label": "requête", "value": "—"}, {"label": "répond", "value": "—"}],
    "labels": "left",
    "show": ["nav", "app", "m-log", "m-static", "m-route"],
    "links": [L("nav", "app"), L("app", "m-log"), L("m-log", "m-static"), L("m-static", "m-route")],
    "script": [
        wait(700),
        send(["nav", "app", "m-log"], tone="b", label="GET /style.css"),
        scene(say="Le journal écrit `GET /style.css` dans le terminal, puis appelle `next()`.",
              set=[{"id": "m-log", "tone": "g"}], hud=[hud("requête", "/style.css", "b")]),
        send(["m-log", "m-static"], tone="b", label="next()"),
        scene(say="`express.static` trouve `public/style.css` : il **répond** avec le fichier et le bon `Content-Type`. La chaîne s'arrête là.",
              set=[{"id": "m-static", "tone": "g"}], hud=[hud("répond", "express.static", "g")]),
        send(["m-static", "m-log", "app", "nav"], tone="g", label="text/css"),
        wait(700),
        scene(say="Une deuxième requête traverse la même chaîne : `GET /livres`.",
              set=[{"id": "m-static", "tone": "n"}], hud=[hud("requête", "/livres", "b"), hud("répond", "—", None)]),
        send(["nav", "app", "m-log", "m-static", "m-route"], tone="b", label="GET /livres"),
        scene(say="Pour `/livres`, aucun fichier ne correspond : `express.static` passe la main, et c'est la route qui répond.",
              set=[{"id": "m-route", "tone": "g"}], hud=[hud("répond", "la route", "g")]),
        send(["m-route", "m-static", "m-log", "app", "nav"], tone="g", label="200"),
        wait(1800),
    ],
})

steps.append({
    "id": "views", "label": "Vues", "title": "Les vues EJS : une page HTML remplie avec des données",
    "body": ["`res.render(\"livres\", { livres })` remplit `views/livres.ejs` ; `<%= %>` échappe le HTML."],
    "hud": [{"label": "titre reçu", "value": "—"}, {"label": "affiché", "value": "—"}],
    "labels": "left",
    "show": ["nav", "app", "data", "view"],
    "links": [L("nav", "app"), L("app", "data"), L("app", "view")],
    "script": [
        wait(700),
        send(["nav", "app"], tone="b", label="GET /livres"),
        scene(say="La route appelle `res.render` avec le nom de la vue et un objet de données.",
              set=[{"id": "view", "label": "res.render"}]),
        send(["data", "view"], tone="n", label="{ livres }"),
        scene(say="EJS exécute la boucle `<% for … %>` et remplace chaque `<%= livre.titre %>` par sa valeur. La page part en `text/html`.",
              set=[{"id": "view", "label": "<li>Dune</li> …"}]),
        send(["view", "app", "nav"], tone="g", label="page HTML"),
        wait(800),
        scene(say="Un lecteur a saisi le titre `<b>Kindred</b>`. Avec `<%= %>`, EJS l'**échappe** : le navigateur affiche les chevrons, il ne les interprète pas.",
              set=[{"id": "data", "label": "3 livres"}, {"id": "view", "label": "&lt;b&gt;Kindred…"}],
              hud=[hud("titre reçu", "<b>Kindred</b>", "y"), hud("affiché", "tel quel", "g")]),
        wait(900),
        scene(say="Avec `<%- %>`, rien n'est échappé : le texte saisi devient du HTML de la page. À réserver à du HTML que tu as écrit toi-même.",
              set=[{"id": "view", "label": "<%- … %> : brut", "tone": "r"}], hud=[hud("affiché", "en gras", "r")]),
        wait(2000),
    ],
})

steps.append({
    "id": "forms", "label": "Formulaires", "title": "Un formulaire, puis une redirection après le POST",
    "body": ["Répondre au `POST` par une page, c'est laisser F5 renvoyer le formulaire ; répondre par une redirection, non."],
    "hud": [{"label": "livres", "value": "2"}, {"label": "F5 renvoie", "value": "—"}],
    "labels": "left",
    "show": ["nav", "app", "post", "list"],
    "links": [L("nav", "app"), L("app", "post"), L("app", "list")],
    "script": [
        wait(700),
        send(["nav", "app", "post"], tone="b", label="POST titre=Kindred"),
        scene(say="`express.urlencoded()` a rangé les champs du formulaire dans `req.body`. La route ajoute le livre et **répond par la page** de la liste.",
              set=[{"id": "post", "tone": "g", "label": "res.render(…)"}], hud=[hud("livres", "3", "b")]),
        send(["post", "app", "nav"], tone="g", label="page 200"),
        scene(say="Le lecteur appuie sur F5 : le navigateur demande de **renvoyer le formulaire**, et le livre est ajouté deux fois.",
              set=[{"id": "post", "tone": "r"}], hud=[hud("F5 renvoie", "le POST", "r")]),
        send(["nav", "app", "post"], tone="r", label="POST titre=Kindred"),
        scene(say="La liste affiche maintenant deux Kindred.", set=[{"id": "post", "label": "ajouté 2 fois"}], hud=[hud("livres", "4", "r")]),
        wait(900),
        scene(say="La correction : répondre au `POST` par **`res.redirect(\"/livres\")`**. Le navigateur suit la redirection avec un `GET`.",
              set=[{"id": "post", "tone": "g", "label": "res.redirect(…)"}], hud=[hud("livres", "3", "b"), hud("F5 renvoie", "—", None)]),
        send(["nav", "app", "post"], tone="b", label="POST titre=Kindred"),
        send(["post", "app", "nav"], tone="y", label="302 Location /livres"),
        send(["nav", "app", "list"], tone="b", label="GET /livres"),
        send(["list", "app", "nav"], tone="g", label="page 200"),
        scene(say="La dernière requête de l'onglet est maintenant un `GET` : F5 recharge la liste, sans rien ajouter.",
              set=[{"id": "list", "tone": "g"}], hud=[hud("F5 renvoie", "le GET", "g")]),
        wait(2000),
    ],
})

lesson = {
    "format": "bl-scenes/0.3", "id": "express-basics", "title": "Express : routes, middlewares, vues", "lang": "fr",
    "kit": "feuillete",
    "legend": [{"tone": "b", "label": "requête"}, {"tone": "g", "label": "réponse"}, {"tone": "y", "label": "redirection"}, {"tone": "r", "label": "piège"}],
    "entities": ents, "steps": steps,
}
flat_hosts(lesson)
write(lesson, *outputs(HERE, "express.scene.json", "express-basics"))
