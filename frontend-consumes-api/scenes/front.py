"""Scènes du bit « Appeler une API depuis une page » (courses-node/frontend-consumes-api), kit Feuilleté.

Dessin, une règle par sorte :
- la page = un plateau bleu (b) qui porte le tableau (bloc fichier jaune, y), le formulaire (bloc fichier jaune, y)
  et la ligne d'état (bloc encre, i) ; le script vise la ligne d'état, pas la page : la page, jamais visée, devient un
  socle plat (`flat_hosts`, règle 6) ;
- le script de la page = un bloc programme pervenche (v) devant le plateau ;
- l'API = un bloc neutre (n) à droite.
Couleurs : réponse réussie verte (g), erreur du client jaune (y), échec réseau rouge (r).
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
    {"id": "page", "kind": "layer", "at": G(-7, 0), "size": [6.4, 6.4, 0.4], "tone": "b", "title": "page",
     "detail": "La page, servie sur `http://localhost:3053`."},
    {"id": "table", "kind": "file", "in": "page", "at": rel(-1.6, -1.4), "size": [1.6, 1.6, 0.4], "tone": "y", "title": "tableau"},
    {"id": "form", "kind": "file", "in": "page", "at": rel(1.8, -1.2), "size": [1.4, 1.4, 0.4], "tone": "y", "title": "formulaire"},
    {"id": "state", "kind": "node", "in": "page", "at": rel(0, 1.8), "size": [1.4, 1.4, 0.6], "tone": "i", "title": "état", "icon": ">_",
     "detail": "Une ligne d'état dans la page : chargement, confirmation, erreur."},
    {"id": "js", "kind": "program", "at": G(1, 8), "tone": "v", "title": "app.js",
     "detail": "Le script de la page : il appelle l'API avec `fetch` et met la page à jour."},
    {"id": "api", "kind": "node", "at": G(8, 0), "tone": "n", "title": "API", "sub": "localhost:3052"},
]
R = "réponse"
LINKS = [L("js", "api"), L("js", "state")]
steps = []

steps.append({
    "id": "read", "label": "lire", "title": "Lire : GET, tester response.ok, puis lire le JSON",
    "body": ["Deux attentes : la réponse, puis son corps ; entre les deux, le test du statut."],
    "hud": [{"label": R, "value": "—"}],
    "labels": "left",
    "show": ["page", "table", "state", "js", "api"],
    "links": LINKS,
    "script": [
        wait(700),
        scene(say="Au chargement, le script affiche « Chargement… », puis appelle `fetch(API + \"/loans\")`.",
              set=[{"id": "state", "label": "Chargement…"}]),
        send(["js", "api"], label="GET /loans", tone="v"),
        send(["api", "js"], label="200", tone="g"),
        scene(say="`await fetch(…)` rend la réponse dès que le statut et les en-têtes arrivent : `response.ok` vaut `true` pour un 2xx.",
              hud=[hud(R, "200 : ok vaut true", "g")]),
        wait(900),
        scene(say="`await response.json()` lit le corps ; le tableau se remplit, la ligne d'état s'efface.",
              set=[{"id": "table", "label": "4 lignes", "tone": "g"}, {"id": "state", "label": None}]),
        wait(2400),
    ],
})

steps.append({
    "id": "create", "label": "créer", "title": "Créer : POST, un en-tête et un corps en JSON",
    "body": ["`method`, `headers` et `body` : trois options de fetch, et le corps est un texte JSON."],
    "hud": [{"label": R, "value": "—"}],
    "labels": "left",
    "show": ["page", "table", "form", "state", "js", "api"],
    "links": LINKS + [L("form", "js")],
    "script": [
        wait(700),
        send(["form", "js"], label="submit", tone="y"),
        scene(say="À l'envoi du formulaire, `preventDefault()` empêche le rechargement ; le script lit les champs.",
              set=[{"id": "form", "label": "Dune, Karim…"}]),
        send(["js", "api"], label="POST /loans + JSON", tone="v"),
        send(["api", "js"], label="201", tone="g"),
        scene(say="`method: \"POST\"`, l'en-tête `Content-Type: application/json` et `body: JSON.stringify(data)` : l'API répond **201** avec l'emprunt créé.",
              hud=[hud(R, "201 Created", "g")], set=[{"id": "table", "label": "5 lignes", "tone": "g"}]),
        wait(1400),
        scene(say="Même envoi, mais sans l'en-tête `Content-Type`.",
              hud=[hud(R, "—", None)]),
        send(["js", "api"], label="POST sans Content-Type", tone="n"),
        send(["api", "js"], label="400", tone="y"),
        scene(say="Sans l'en-tête, l'API ne lit pas le corps : **400**. La requête est partie, la réponse est arrivée : `fetch` n'a pas échoué.",
              hud=[hud(R, "400 : ok vaut false", "y")], set=[{"id": "state", "label": "Emprunt refusé"}]),
        wait(2400),
    ],
})

steps.append({
    "id": "update", "label": "modifier, supprimer", "title": "Modifier et supprimer : PUT, DELETE et le 204 sans corps",
    "body": ["PUT envoie l'emprunt complet ; DELETE répond 204, sans corps à lire."],
    "hud": [{"label": R, "value": "—"}],
    "labels": "left",
    "show": ["page", "table", "state", "js", "api"],
    "links": LINKS,
    "script": [
        wait(700),
        scene(say="On coche « Rendu » sur une ligne : le script envoie l'emprunt **complet**, avec `returned: true`.",
              set=[{"id": "table", "label": "case cochée"}]),
        send(["js", "api"], label="PUT /loans/3", tone="v"),
        send(["api", "js"], label="200 + emprunt", tone="g"),
        scene(say="L'API répond 200 avec l'emprunt enregistré : le script remplace la ligne par **ce que l'API a renvoyé**.",
              hud=[hud(R, "200 OK", "g")], set=[{"id": "table", "label": "ligne à jour", "tone": "g"}]),
        wait(1200),
        send(["js", "api"], label="DELETE /loans/3", tone="v"),
        send(["api", "js"], label="204", tone="g"),
        scene(say="Après `DELETE`, la réponse **204** n'a pas de corps : appeler `response.json()` lèverait une erreur.",
              hud=[hud(R, "204 : pas de corps", "g")], set=[{"id": "table", "label": "4 lignes"}]),
        wait(2400),
    ],
})

steps.append({
    "id": "states", "label": "chargement, erreurs", "title": "Chargement, erreur de l'API, API injoignable",
    "body": ["Trois cas à afficher dans la page : ça charge, l'API refuse, l'API ne répond pas."],
    "hud": [{"label": R, "value": "—"}],
    "labels": "left",
    "show": ["page", "table", "form", "state", "js", "api"],
    "links": LINKS,
    "script": [
        wait(700),
        scene(say="L'API met deux secondes à répondre : la page affiche « Chargement… » et désactive le bouton, pour éviter un double envoi.",
              set=[{"id": "state", "label": "Chargement…"}, {"id": "form", "label": "bouton désactivé"}]),
        send(["js", "api"], label="GET /loans", tone="v"),
        send(["api", "js"], label="200", tone="g"),
        scene(set=[{"id": "state", "label": None}, {"id": "form", "label": None}], hud=[hud(R, "200", "g")]),
        wait(900),
        send(["js", "api"], label="POST titre vide", tone="v"),
        send(["api", "js"], label="400 + issues", tone="y"),
        scene(say="L'API refuse (**400**) : `response.ok` vaut `false`. Le script lit le corps d'erreur et affiche le message de l'API.",
              hud=[hud(R, "400 : le titre…", "y")], set=[{"id": "state", "label": "le titre est obligatoire"}]),
        wait(1300),
        scene(say="L'API est arrêtée : aucune réponse n'arrive.",
              set=[{"id": "api", "tone": "r", "label": "arrêtée"}], hud=[hud(R, "aucune", "r")]),
        send(["js", "api"], label="GET /loans", tone="v"),
        scene(say="Cette fois, `fetch` **rejette** : `TypeError: Failed to fetch`. Le `catch` affiche « Impossible de charger les emprunts ».",
              set=[{"id": "state", "label": "Impossible de charger…"}]),
        wait(2400),
    ],
})

lesson = {
    "format": "bl-scenes/0.3", "id": "frontend-consumes-api", "title": "Appeler une API", "lang": "fr", "kit": "feuillete",
    "legend": [{"tone": "v", "label": "script"}, {"tone": "b", "label": "page"},
               {"tone": "g", "label": "succès"}, {"tone": "r", "label": "échec réseau"}],
    "entities": ents, "steps": steps,
}
flat_hosts(lesson)
write(lesson, *outputs(HERE, "front.scene.json", "frontend-consumes-api"))
