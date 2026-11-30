"""Scènes du bit « CORS : une page qui appelle une API d'une autre origine » (courses-node/cors), kit Feuilleté.

Dessin, une règle par sorte :
- le navigateur = un plateau bleu (b) qui porte la page (bloc fichier jaune, y) et la console (bloc encre, i) ; jamais
  visé, il devient un socle plat (`flat_hosts`, règle 6) : la page demande elle-même index.html, et la réponse retenue
  arrive en rouge sur la page, qui n'en reçoit qu'une erreur ;
- le serveur du front et l'API = deux blocs neutres (n) au fond, chacun avec son origine en sous-titre ;
- curl = un bloc programme pervenche (v), hors du navigateur.
Couleurs : réponse livrée à la page verte (g), réponse retenue par le navigateur rouge (r).
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools" / "scenes"))
from paths import outputs
from scene_kit import flat_hosts, G, L, scene, send, wait, write, hud

H = 0.4


def rel(sx, sy, z=H):
    x, y = G(sx, sy)
    return [x, y, z]


ents = [
    {"id": "nav", "kind": "layer", "at": G(-6, 2), "size": [6.4, 6.4, 0.4], "tone": "b", "title": "navigateur",
     "detail": "Le **navigateur** applique la règle de même origine : c'est lui qui bloque, pas l'API."},
    {"id": "page", "kind": "file", "in": "nav", "at": rel(1.6, -1.2), "size": [1.6, 1.6, 0.4], "tone": "y", "title": "page",
     "detail": "La page a été chargée depuis `http://localhost:3053` : c'est son **origine**."},
    {"id": "cons", "kind": "node", "in": "nav", "at": rel(-1.8, 1.4), "size": [1.4, 1.4, 0.7], "tone": "i", "title": "console", "icon": ">_"},
    {"id": "front", "kind": "node", "at": G(4, -8), "tone": "n", "title": "serveur du front", "sub": "localhost:3053"},
    {"id": "api", "kind": "node", "at": G(8, 2), "tone": "n", "title": "API", "sub": "localhost:3052"},
    {"id": "curl", "kind": "program", "at": G(4, 11), "tone": "v", "title": "curl",
     "detail": "`curl` n'est pas un navigateur : il n'applique pas CORS."},
]
O = "origine"
steps = []

steps.append({
    "id": "origin", "label": "origine", "title": "Une origine : schéma, hôte et port",
    "body": ["`http://localhost:3053` et `http://localhost:3052` sont deux origines : seul le port change, et c'est assez."],
    "hud": [{"label": O, "value": "—"}],
    "labels": "left",
    "show": ["nav", "front", "api"],
    "script": [
        wait(500),
        scene(show=["page"], link=[L("page", "front")], ms=400),
        send(["page", "front"], label="GET /", reply="index.html", tone="b"),
        scene(say="Le navigateur charge la page depuis `http://localhost:3053` : schéma `http`, hôte `localhost`, port `3053`.",
              hud=[hud(O, "http://localhost:3053", "b")]),
        wait(1400),
        scene(say="L'API écoute sur le port `3052`. Même schéma, même hôte, autre port : c'est une **autre origine**.",
              set=[{"id": "api", "label": "autre origine"}], link=[L("page", "api", dashed=True)]),
        wait(2200),
    ],
})

steps.append({
    "id": "blocked", "label": "bloqué", "title": "La requête part, la réponse est retenue",
    "body": ["Sans autorisation de l'API, le navigateur cache la réponse à la page ; curl, lui, la reçoit."],
    "hud": [{"label": "Allow-Origin", "value": "—"}],
    "labels": "left",
    "show": ["nav", "page", "cons", "front", "api", "curl"],
    "links": [L("page", "api"), L("page", "cons"), L("curl", "api")],
    "script": [
        wait(700),
        send(["page", "api"], label="GET /loans", tone="y"),
        scene(say="`fetch(\"http://localhost:3052/loans\")` : la requête **part**, l'API la reçoit, la traite et répond 200.",
              set=[{"id": "api", "label": "200 [4 emprunts]"}]),
        wait(900),
        send(["api", "page"], label="200, retenue", tone="r"),
        scene(say="La réponse ne porte pas l'en-tête `Access-Control-Allow-Origin` : le navigateur la **retient**.",
              hud=[hud("Allow-Origin", "absent", "r")], set=[{"id": "page", "label": "TypeError"}]),
        send(["page", "cons"], label="erreur CORS", tone="r"),
        scene(say="La page ne voit qu'un `TypeError: Failed to fetch` ; la console dit la vraie raison : « blocked by CORS policy ».",
              set=[{"id": "cons", "label": "blocked by CORS policy"}]),
        wait(1300),
        send(["curl", "api"], label="GET /loans", reply="200 [4 emprunts]", tone="v"),
        scene(say="La même requête avec `curl` répond normalement : CORS est une règle **du navigateur**, pas du serveur.",
              set=[{"id": "curl", "label": "200 [4 emprunts]"}]),
        wait(2400),
    ],
})

steps.append({
    "id": "allowed", "label": "autorisé", "title": "L'API autorise l'origine du front",
    "body": ["Un en-tête dans la réponse, et le navigateur livre les données à la page."],
    "hud": [{"label": "Allow-Origin", "value": "—"}],
    "labels": "left",
    "show": ["nav", "page", "cons", "front", "api"],
    "links": [L("page", "api"), L("page", "cons")],
    "script": [
        wait(700),
        scene(say="Côté API, on ajoute à chaque réponse `Access-Control-Allow-Origin: http://localhost:3053`.",
              set=[{"id": "api", "label": "cors({ origin: …3053 })"}], hud=[hud("Allow-Origin", "localhost:3053", "g")]),
        wait(1100),
        send(["page", "api"], label="GET /loans", reply="200 + Allow-Origin", tone="y"),
        scene(say="Le navigateur compare : l'origine autorisée est celle de la page. Il **livre** la réponse.",
              set=[{"id": "page", "label": "4 emprunts", "tone": "g"}]),
        wait(1300),
        scene(say="Une autre page, chargée depuis `http://localhost:4000`, resterait bloquée : l'autorisation vise **une** origine.",
              set=[{"id": "cons", "label": "aucune erreur"}]),
        wait(2400),
    ],
})

steps.append({
    "id": "preflight", "label": "préalable", "title": "PUT, DELETE ou JSON : une requête préalable",
    "body": ["Avant une requête qui n'est pas « simple », le navigateur demande la permission avec OPTIONS."],
    "hud": [{"label": "requête", "value": "—"}],
    "labels": "left",
    "show": ["nav", "page", "cons", "front", "api"],
    "links": [L("page", "api")],
    "script": [
        wait(700),
        send(["page", "api"], label="OPTIONS /loans/3", reply="204", tone="n"),
        scene(say="Pour `PUT /loans/3` avec un corps JSON, le navigateur envoie d'abord **`OPTIONS`** : « cette origine peut-elle faire un PUT avec `Content-Type` ? »",
              hud=[hud("requête", "OPTIONS (préalable)", "v")]),
        wait(1300),
        scene(say="L'API répond `204` avec `Access-Control-Allow-Methods` et `Access-Control-Allow-Headers` : la permission est donnée.",
              set=[{"id": "api", "label": "Allow-Methods: …PUT…"}]),
        wait(1000),
        send(["page", "api"], label="PUT /loans/3", reply="200", tone="y"),
        scene(say="Alors seulement, la vraie requête part. Dans l'onglet Réseau, on voit les **deux** lignes.",
              hud=[hud("requête", "PUT", "g")], set=[{"id": "page", "label": "rendu ✓", "tone": "g"}]),
        wait(2400),
    ],
})

lesson = {
    "format": "bl-scenes/0.3", "id": "cors", "title": "CORS", "lang": "fr", "kit": "feuillete",
    "legend": [{"tone": "b", "label": "navigateur"}, {"tone": "y", "label": "page"},
               {"tone": "g", "label": "réponse livrée"}, {"tone": "r", "label": "réponse retenue"}],
    "entities": ents, "steps": steps,
}
flat_hosts(lesson)
write(lesson, *outputs(HERE, "cors.scene.json", "cors"))
