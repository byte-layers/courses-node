"""Scènes du bit « Les frameworks web de Node » (courses-node/node-frameworks), kit Feuilleté.

Dessin, une règle par sorte :
- le client (curl, navigateur) = un bloc program bleu (b) devant ;
- node:http, l'API livrée avec Node = un bloc node neutre (n) au fond : tous les frameworks sont posés dessus ;
- une tâche qu'il faut écrire (routes, corps, fichiers statiques, vues, validation) = un bloc program rose (r) quand
  c'est à vous de l'écrire, vert (g) quand un framework la prend en charge ;
- un framework = un bloc node pervenche (v) posé entre le client et node:http ;
- un middleware = un bloc program jaune (y), dans l'ordre où la requête les traverse.
Lecture : le client devant, node:http derrière ; les flèches vont vers l'arrière.
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools" / "scenes"))
from paths import outputs
from scene_kit import flat_hosts, G, L, scene, send, wait, write, hud

TASKS = [("t-routes", "routes", G(-8, -4)), ("t-body", "lire le corps", G(-4, -6)), ("t-static", "fichiers statiques", G(0, -8)),
         ("t-views", "pages HTML", G(4, -10)), ("t-valid", "validation", G(8, -12))]
ents = [
    {"id": "client", "kind": "program", "at": G(-6, 8), "tone": "b", "title": "curl / navigateur"},
    {"id": "http", "kind": "node", "at": G(2, -2), "tone": "n", "title": "node:http", "sub": "livré avec Node",
     "detail": "L'API de Node : `createServer`, `req`, `res`. Tous les frameworks de ce bit sont écrits au-dessus."},
    {"id": "fw", "kind": "node", "at": G(-2, 3), "tone": "v", "title": "framework"},
    {"id": "nest", "kind": "node", "at": G(-4, 5), "tone": "v", "title": "Nest", "sub": "2017"},
    {"id": "m1", "kind": "program", "at": G(-7, -2), "tone": "y", "title": "journal"},
    {"id": "m2", "kind": "program", "at": G(-2, -5), "tone": "y", "title": "lire le corps"},
    {"id": "m3", "kind": "program", "at": G(3, -8), "tone": "y", "title": "route POST /livres"},
] + [{"id": i, "kind": "program", "at": at, "tone": "r", "title": t} for i, t, at in TASKS]
steps = []
tasks_show = [i for i, _, _ in TASKS]

steps.append({
    "id": "native", "label": "À la main", "title": "Avec node:http seul, tout est à écrire",
    "body": ["Chaque tâche rose, c'est du code à écrire, et à réécrire dans le projet suivant."],
    "hud": [{"label": "à écrire", "value": "0"}],
    "labels": "left",
    "show": ["client", "http"] + tasks_show,
    "links": [L("client", "http")] + [L("http", i) for i in tasks_show],
    "script": [
        wait(700),
        send(["client", "http"], tone="b", label="POST /livres"),
        scene(say="`node:http` donne la requête et la réponse. Choisir la branche selon la méthode et le chemin : à écrire.",
              set=[{"id": "t-routes", "label": "if… else if…"}], hud=[hud("à écrire", "1", "r")]),
        wait(700),
        scene(say="Lire le corps par morceaux, puis le `JSON.parse` : à écrire.",
              set=[{"id": "t-body", "label": "data, end"}], hud=[hud("à écrire", "2", "r")]),
        wait(700),
        scene(say="Servir le CSS et les images, avec le bon `Content-Type` : à écrire. Des pages HTML, une validation : à écrire aussi.",
              set=[{"id": "t-static", "label": "readFile"}, {"id": "t-views", "label": "gabarits"}, {"id": "t-valid", "label": "if"}],
              hud=[hud("à écrire", "5", "r")]),
        wait(2200),
    ],
})

steps.append({
    "id": "middleware", "label": "Connect, Express", "title": "Connect puis Express : une chaîne de middlewares",
    "body": ["Un middleware reçoit `req`, `res` et `next` : il fait sa part, puis passe la main au suivant."],
    "hud": [{"label": "middleware", "value": "—"}],
    "labels": "left",
    "show": ["client", {"id": "fw", "title": "Express", "sub": "2009"}, "http", "m1", "m2", "m3"],
    "links": [L("client", "fw"), L("fw", "http"), L("fw", "m1"), L("m1", "m2"), L("m2", "m3")],
    "script": [
        wait(700),
        send(["client", "fw", "m1"], tone="b", label="POST /livres"),
        scene(say="La requête entre dans le premier middleware : il écrit une ligne de journal, puis appelle `next()`.",
              set=[{"id": "m1", "tone": "g"}], hud=[hud("middleware", "1 : journal", "y")]),
        send(["m1", "m2"], tone="b", label="next()"),
        scene(say="Le deuxième lit le corps et le range dans `req.body`. Tu ne l'écris plus : il est fourni.",
              set=[{"id": "m2", "tone": "g"}], hud=[hud("middleware", "2 : corps", "y")]),
        send(["m2", "m3"], tone="b", label="next()"),
        scene(say="La route répond avec `res.json(…)`, qui pose le `Content-Type` et termine la réponse.",
              set=[{"id": "m3", "tone": "g"}], hud=[hud("middleware", "3 : route", "g")]),
        send(["m3", "m2", "m1", "fw", "client"], tone="g", label="201"),
        wait(2000),
    ],
})

steps.append({
    "id": "families", "label": "Familles", "title": "Micro-frameworks ou frameworks complets",
    "body": ["Un micro-framework prend en charge les routes et les middlewares ; un framework complet, presque tout le projet."],
    "hud": [{"label": "pris en charge", "value": "0 / 5"}],
    "labels": "left",
    "show": ["client", {"id": "fw", "title": "Express, Koa, Fastify", "sub": "micro"}, "http"] + tasks_show,
    "links": [L("client", "fw"), L("fw", "http")] + [L("fw", i) for i in tasks_show],
    "script": [
        wait(700),
        scene(say="Express, Koa, Fastify : des **micro-frameworks**. Les routes et la lecture du corps sont prises en charge.",
              set=[{"id": "t-routes", "tone": "g", "label": "app.get(…)"}, {"id": "t-body", "tone": "g", "label": "req.body"}],
              hud=[hud("pris en charge", "2 / 5", "g")]),
        wait(800),
        scene(say="Les fichiers statiques et les vues s'ajoutent par un middleware ou un module. La validation reste souvent à choisir.",
              set=[{"id": "t-static", "tone": "g", "label": "un middleware"}, {"id": "t-views", "tone": "y", "label": "un moteur à brancher"}],
              hud=[hud("pris en charge", "3 / 5", "g")]),
        wait(1200),
        scene(say="LoopBack, AdonisJS : des frameworks **complets**. Base de données, validation, authentification sont dans la boîte, avec leurs conventions.",
              set=[{"id": "fw", "title": "LoopBack, AdonisJS", "sub": "complets"},
                   {"id": "t-views", "tone": "g", "label": "inclus"}, {"id": "t-valid", "tone": "g", "label": "inclus"}],
              hud=[hud("pris en charge", "5 / 5", "g")]),
        wait(2200),
    ],
})

steps.append({
    "id": "nest", "label": "Nest", "title": "Nest : une structure posée sur Express ou Fastify",
    "body": ["Nest ne remplace pas Express : il s'en sert, et ajoute modules, contrôleurs et injection de dépendances."],
    "hud": [{"label": "sous Nest", "value": "Express"}],
    "labels": "left",
    "show": ["client", "nest", {"id": "fw", "title": "Express", "sub": "par défaut"}, "http"],
    "links": [L("client", "nest"), L("nest", "fw"), L("fw", "http")],
    "script": [
        wait(700),
        send(["client", "nest", "fw", "http"], tone="b", label="GET /livres"),
        scene(say="La requête traverse Nest, puis Express, puis `node:http`. Nest range ton code en **modules** et **contrôleurs**.",
              set=[{"id": "nest", "label": "contrôleur"}]),
        send(["http", "fw", "nest", "client"], tone="g", label="200"),
        wait(800),
        scene(say="On peut changer la couche du dessous pour Fastify, sans réécrire les contrôleurs.",
              set=[{"id": "fw", "title": "Fastify", "sub": "au choix"}], hud=[hud("sous Nest", "Fastify", "v")]),
        send(["client", "nest", "fw", "http"], tone="b", label="GET /livres"),
        send(["http", "fw", "nest", "client"], tone="g", label="200"),
        wait(2000),
    ],
})

lesson = {
    "format": "bl-scenes/0.3", "id": "node-frameworks", "title": "Les frameworks web de Node", "lang": "fr",
    "kit": "feuillete",
    "legend": [{"tone": "r", "label": "à écrire"}, {"tone": "g", "label": "pris en charge"}, {"tone": "y", "label": "middleware"}],
    "entities": ents, "steps": steps,
}
flat_hosts(lesson)
write(lesson, *outputs(HERE, "frameworks.scene.json", "node-frameworks"))
