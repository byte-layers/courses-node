"""Scènes du bit « Le moteur JavaScript et son hôte » (courses-node/js-engine-runtime), kit Feuilleté.

L'étape du navigateur est à plat, dans sa propre leçon : scenes/browser.py (kit plan, décision de Boris du 2026-12-02).

L'exemple : un même petit script (bonjour.js) passe d'un hôte à l'autre, le navigateur puis Node.js.

Dessin, une règle par sorte (la même dans toute la stack js-runtimes, et proche du stack JavaScript de courses-web-basics) :
- un fichier de code (HTML, script) = un bloc fichier jaune (y) ;
- un moteur JavaScript = un bloc node pervenche (v), icône JS ; son nom (V8, SpiderMonkey…) va dans son label ;
- un hôte (le navigateur, Node.js) = un plateau neutre (n) qui porte ce qu'il fournit : le moteur, et ses API ;
- une API de l'hôte = un bloc program : bleu (b) pour les API du navigateur (la page), encre (i) pour celles du système ;
- (étape navigateur : scenes/browser.py, kit plan)
- le disque = un store neutre (n) ; ce qui manque (pas de DOM dans Node) = un bloc estompé, relié en pointillé.
Lecture de bas en haut : ce qui commande devant (le script, le terminal), ce qui est commandé derrière.
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools" / "scenes"))
from paths import outputs
from scene_kit import flat_hosts, G, L, scene, send, wait, write, hud

H = 0.55  # hauteur d'un plateau


def on(sx, sy, z=H):
    """Position relative au centre d'un plateau, en coordonnées d'écran."""
    x, y = G(sx, sy)
    return [x, y, z]


ents = [
    # --- étape moteur
    {"id": "code", "kind": "file", "at": G(0, 8), "tone": "y", "title": "bonjour.js", "label": "2 + 3",
     "detail": "Un fichier de code JavaScript : du **texte**, que personne n'exécute tant qu'un moteur ne le lit pas."},
    {"id": "moteur", "kind": "node", "at": G(0, -2), "tone": "v", "title": "moteur JavaScript", "icon": "JS",
     "detail": "Le **moteur JavaScript** lit le code et l'exécute. Chaque navigateur a le sien : **V8** (Chrome, Edge), "
               "**SpiderMonkey** (Firefox), **JavaScriptCore** (Safari)."},
    {"id": "m-sm", "kind": "node", "at": G(-7.5, -2), "tone": "v", "icon": "JS", "label": "SpiderMonkey", "sub": "Firefox"},
    {"id": "m-jsc", "kind": "node", "at": G(7.5, -2), "tone": "v", "icon": "JS", "label": "JavaScriptCore", "sub": "Safari"},
    {"id": "ecma", "kind": "file", "at": G(0, -13), "size": [2.2, 2.2, 0.5], "tone": "n", "title": "ECMAScript",
     "detail": "**ECMAScript** : la norme qui décrit le langage. Tous les moteurs la suivent, d'où le même résultat partout."},

    # --- étape node
    {"id": "machine", "kind": "layer", "at": G(-1, -3), "size": [7.4, 7.4, H], "tone": "n", "title": "Node.js",
     "detail": "**Node.js** est un autre hôte pour le même langage : un programme qui tourne sur la machine, sans fenêtre."},
    {"id": "v8", "kind": "node", "in": "machine", "at": on(-3.4, 1.4), "tone": "v", "title": "moteur JavaScript", "icon": "JS",
     "label": "V8",
     "detail": "**V8**, le moteur de Chrome, sorti du navigateur."},
    {"id": "apinode", "kind": "program", "in": "machine", "at": on(0, -3.4), "tone": "i", "title": "API de Node.js",
     "label": "fs, http, process",
     "detail": "Les **API de Node.js**, des modules JavaScript qui s'appuient sur du C et du C++ : lire et écrire des fichiers (`fs`), parler au réseau (`http`), "
               "connaître le programme lancé (`process`)."},
    {"id": "dom", "kind": "program", "at": G(-9, -2), "tone": "n", "title": "API du navigateur", "label": "absentes", "dim": True,
     "detail": "Les API du navigateur (`document`, `window`, `alert`) n'existent pas dans Node.js : il n'y a pas de page."},
    {"id": "disque", "kind": "store", "at": G(9, -12), "tone": "n", "title": "fichiers", "sub": "disque"},
    {"id": "fichier", "kind": "file", "at": G(-1, 8), "tone": "y", "title": "script.js", "label": "fs, console",
     "detail": "`script.js` lit `notes.txt` avec `fs`, une API de Node.js, et affiche son contenu."},
    {"id": "domjs", "kind": "file", "at": G(-9, 8), "tone": "y", "title": "dom.js", "label": "document, alert",
     "detail": "`dom.js` manipule la page avec les fonctions classiques du navigateur : `document.querySelector(\"h1\")`, "
               "`window`, `alert(\"Bonjour\")`."},

    # --- étape partout
    {"id": "hnav", "kind": "layer", "at": G(-6.5, -3), "size": [5.2, 5.2, H], "tone": "n", "title": "navigateur"},
    {"id": "hnav-js", "kind": "node", "in": "hnav", "at": on(-1.8, 1.0), "tone": "v", "title": "moteur JavaScript", "icon": "JS"},
    {"id": "hnav-api", "kind": "program", "in": "hnav", "at": on(1.2, -1.8), "tone": "b", "title": "API du navigateur"},
    {"id": "hnode", "kind": "layer", "at": G(6.5, -3), "size": [5.2, 5.2, H], "tone": "n", "title": "Node.js"},
    {"id": "hnode-js", "kind": "node", "in": "hnode", "at": on(-1.8, 1.0), "tone": "v", "icon": "JS"},
    {"id": "hnode-api", "kind": "program", "in": "hnode", "at": on(1.2, -1.8), "tone": "i", "title": "API de Node.js"},
    {"id": "partout", "kind": "file", "at": G(0, 8), "tone": "y", "title": "bonjour.js",
     "label": "let, function, JSON…"},
]

steps = []

# ---------- 1. Le moteur seul : il calcule, il ne sait rien faire d'autre
steps.append({
    "id": "engine", "label": "Le moteur", "title": "Un moteur JavaScript lit le code et l'exécute",
    "body": ["Le moteur comprend le langage. Pour le reste, il dépend de celui qui l'héberge."],
    "hud": [{"label": "langage", "value": "—"}],
    "labels": "left",
    "show": ["code", "moteur"],
    "links": [L("code", "moteur")],
    "script": [
        wait(700),
        send(["code", "moteur"], tone="y", label="2 + 3"),
        scene(say="Le **moteur JavaScript** lit le code et l'exécute : `2 + 3` donne `5`.",
              set=[{"id": "moteur", "label": "5"}], hud=[hud("langage", "compris", "v")]),
        wait(1100),
        scene(say="Seul, il ne sait ni afficher une page, ni lire un fichier : il lui faut un **hôte** qui le lui offre.",
              set=[{"id": "moteur", "note": "pas d'écran, pas de disque"}]),
        wait(1300),
        scene(say="Chaque navigateur a son moteur : **V8** dans Chrome, **SpiderMonkey** dans Firefox, **JavaScriptCore** dans Safari.",
              set=[{"id": "moteur", "label": "V8", "sub": "Chrome, Edge", "note": None}],
              show=["m-sm", "m-jsc"], link=[L("code", "m-sm"), L("code", "m-jsc")], ms=900),
        send(["code", "m-sm"], tone="y", label="2 + 3"),
        scene(set=[{"id": "m-sm", "label": "5"}, {"id": "moteur", "label": "5"}, {"id": "m-jsc", "label": "5"}], ms=400),
        scene(say="Le même code donne le même résultat partout : tous suivent la norme du langage, **ECMAScript**.",
              show=["ecma"], link=[L("moteur", "ecma", dashed=True), L("m-sm", "ecma", dashed=True), L("m-jsc", "ecma", dashed=True)],
              hud=[hud("langage", "le même partout", "g")]),
        wait(2400),
    ],
})

# ---------- 3. Node.js : le même moteur, ses propres API ; celles du navigateur n'y sont pas
steps.append({
    "id": "node", "label": "Node.js", "title": "Node.js : le même moteur, d'autres API",
    "body": ["Node.js a ses propres API, que le navigateur n'a pas ; celles du navigateur n'y sont pas."],
    "hud": [{"label": "fs, process", "value": "—"}, {"label": "document, window", "value": "—"}],
    "labels": "left",
    "show": ["machine", "v8", "apinode", "disque", "fichier"],
    "links": [L("fichier", "v8"), L("v8", "apinode"), L("apinode", "disque")],
    "widgets": [{"kind": "terminal", "title": "terminal", "prompt": "$", "cwd": "~/byte-layers/node/runtimes"}],
    "script": [
        wait(600),
        {"do": "type", "text": "node script.js"},
        send(["fichier", "v8"], tone="y", label="script.js"),
        scene(say="`node script.js` lance **Node.js**, qui confie le script au moteur **V8** : le même que dans Chrome.",
              set=[{"id": "v8", "note": "exécute script.js"}]),
        wait(600),
        send(["v8", "apinode", "disque"], tone="i", label="fs", reply="notes.txt"),
        scene(say="Node.js a **ses propres API**, que le navigateur n'a pas : ici `fs` lit un fichier sur le disque.",
              hud=[hud("fs, process", "Node.js", "g")]),
        {"do": "output", "text": "Bonjour depuis le disque"},
        wait(1000),
        scene(say="Un autre script, `dom.js`, utilise les fonctions classiques du navigateur : `document.querySelector`, `window`, `alert`.",
              show=[{"id": "domjs", "note": "manipule la page"}], set=[{"id": "v8", "note": None}]),
        wait(1400),
        {"do": "type", "text": "node dom.js"},
        send(["domjs", "v8"], tone="y", label="dom.js"),
        scene(say="Node.js ne les fournit pas : il n'y a pas de page.",
              show=["dom"], link=[L("domjs", "v8"), L("v8", "dom", dashed=True)]),
        {"do": "output", "text": "ReferenceError: document is not defined"},
        scene(say="Le script s'arrête sur une erreur : `document is not defined`.",
              set=[{"id": "domjs", "note": "erreur"}, {"id": "dom", "label": "is not defined"}],
              hud=[hud("document, window", "absents", "r")]),
        {"do": "prompt"},
        wait(2400),
    ],
})

# ---------- 4. Ce qui suit le moteur partout, ce qui reste à l'hôte
steps.append({
    "id": "everywhere", "label": "Partout ?", "title": "Le langage suit le moteur, les API restent à l'hôte",
    "body": ["Un script qui n'utilise que le langage, `console` et `fetch` tourne dans les deux hôtes."],
    "hud": [{"label": "langage", "value": "—"}, {"label": "console, fetch", "value": "—"},
            {"label": "document, window", "value": "—"}, {"label": "fs, process", "value": "—"}],
    "labels": "left",
    "show": ["hnav", "hnav-js", "hnav-api", "hnode", "hnode-js", "hnode-api", "partout"],
    "links": [L("partout", "hnav-js"), L("partout", "hnode-js"), L("hnav-js", "hnav-api"), L("hnode-js", "hnode-api")],
    "script": [
        wait(700),
        send(["partout", "hnav-js"], tone="y", label="bonjour.js"),
        send(["partout", "hnode-js"], tone="y", label="bonjour.js"),
        scene(say="Variables, fonctions, tableaux, JSON : c'est **le langage**, compris par les deux moteurs.",
              hud=[hud("langage", "partout", "g")]),
        wait(800),
        scene(say="`console` et `fetch` existent des deux côtés : chaque hôte fournit les siens, **sous le même nom**.",
              set=[{"id": "hnav-api", "label": "console, fetch"}, {"id": "hnode-api", "label": "console, fetch"}],
              hud=[hud("console, fetch", "les deux hôtes", "g")]),
        wait(1100),
        scene(say="La page n'existe que dans le navigateur : `document`, `window`.",
              set=[{"id": "hnav-api", "note": "document, window"}],
              hud=[hud("document, window", "navigateur", "b")]),
        wait(900),
        scene(say="Les fichiers et le programme, seulement dans Node.js : `fs`, `process`.",
              set=[{"id": "hnode-api", "note": "fs, process"}],
              hud=[hud("fs, process", "Node.js", "i")]),
        wait(2600),
    ],
})

lesson = {
    "format": "bl-scenes/0.3", "id": "js-engine-runtime", "title": "Le moteur JavaScript et son hôte", "lang": "fr",
    "kit": "feuillete",
    "legend": [{"tone": "v", "label": "moteur JavaScript"}, {"tone": "b", "label": "la page, ses API"},
               {"tone": "i", "label": "API du système"}, {"tone": "y", "label": "fichier de code"}],
    "entities": ents, "steps": steps,
}
flat_hosts(lesson)
write(lesson, *outputs(HERE, "engine-host.scene.json", "js-engine-runtime"))
