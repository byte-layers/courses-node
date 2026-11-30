"""Scènes du bit « Node.js, Deno et Bun : trois runtimes JavaScript » (courses-node/node-bun-deno), kit Feuilleté.

L'exemple : un même petit script, bonjour.js, et trois programmes capables de l'exécuter.

Dessin, une règle par sorte (la même que dans le bit js-engine-runtime) :
- un runtime = un plateau neutre (n) qui porte ce qui le compose ;
- un moteur JavaScript = un bloc node pervenche (v), icône JS ; son nom dans le label (V8, JavaScriptCore) ;
- une pièce écrite dans un autre langage (libuv en C, le cœur Rust de Deno, le cœur Rust de Bun) = un bloc program encre (i) ;
- les API pour le système = un bloc program encre (i) ;
- un service ou un outil autour (le registre npm, les outils de Bun) = un bloc jaune (y) pour ce qui est partagé
  (paquets, fichiers), vert (g) pour ce qui est autorisé, rose (r) pour ce qui est refusé ;
- le script = un bloc fichier jaune (y), devant.
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools" / "scenes"))
from paths import outputs
from scene_kit import flat_hosts, G, L, scene, send, wait, write, hud

H = 0.55


def on(sx, sy, z=H):
    x, y = G(sx, sy)
    return [x, y, z]


ents = [
    # --- Node.js
    {"id": "node", "kind": "layer", "at": G(-2, -2), "size": [7.4, 7.4, H], "tone": "n", "title": "Node.js",
     "detail": "**Node.js**, présenté en 2009 par Ryan Dahl : le moteur V8 sorti du navigateur, et des API pour le système."},
    {"id": "n-v8", "kind": "node", "in": "node", "at": on(-3.8, 0), "tone": "v", "title": "moteur JavaScript", "icon": "JS",
     "label": "V8"},
    {"id": "n-uv", "kind": "program", "in": "node", "at": on(3.8, -1.4), "tone": "i", "title": "libuv",
     "detail": "**libuv**, une bibliothèque écrite en C : elle transmet les demandes au système et gère l'attente "
               "(un fichier à lire, une réponse du réseau) pendant que le JavaScript continue."},
    {"id": "n-api", "kind": "program", "in": "node", "at": on(0, -4.4), "tone": "i", "title": "API de Node.js",
     "label": "fichiers, réseau…",
     "detail": "Les **API de Node.js** font le pont entre ton code JavaScript et le système (fichiers, réseau…). "
               "Elles reposent sur du code écrit en C++."},
    {"id": "n-os", "kind": "store", "at": G(11, -3), "tone": "n", "title": "système", "sub": "fichiers, réseau",
     "detail": "Le **système d'exploitation** : lui seul touche au disque, au réseau, aux processus."},
    {"id": "npm", "kind": "store", "at": G(-12, 5), "tone": "y", "title": "npm", "sub": "registre de paquets",
     "detail": "**npm** (2010) : un registre en ligne où l'on publie des **paquets** (du code réutilisable), et l'outil "
               "`npm` qui les installe dans un projet."},
    {"id": "script", "kind": "file", "at": G(-2, 12), "tone": "y", "title": "bonjour.js"},

    # --- Deno
    {"id": "deno", "kind": "layer", "at": G(-2, -2), "size": [7.4, 7.4, H], "tone": "n", "title": "Deno",
     "detail": "**Deno**, annoncé en 2018 par Ryan Dahl, l'auteur de Node.js ; version 1.0 en 2020."},
    {"id": "d-v8", "kind": "node", "in": "deno", "at": on(-3.8, 0), "tone": "v", "title": "moteur JavaScript", "icon": "JS",
     "label": "V8"},
    {"id": "d-rust", "kind": "program", "in": "deno", "at": on(0, -4.4), "tone": "i", "title": "cœur en Rust"},
    {"id": "d-ts", "kind": "file", "at": G(-9, 7), "tone": "y", "title": "bonjour.ts",
     "detail": "Un fichier **TypeScript** : du JavaScript avec des types. Deno le lance tel quel."},
    {"id": "d-guard", "kind": "program", "in": "deno", "at": on(3.8, -1.4), "tone": "r", "title": "permissions",
     "detail": "Par défaut, un script lancé par Deno n'a **aucun accès** au disque, au réseau ni aux variables "
               "d'environnement. Dans un terminal, Deno demande l'autorisation ; sans terminal, ou avec `--no-prompt`, "
               "il refuse. On peut aussi l'accorder au lancement (`--allow-read`)."},
    {"id": "d-disk", "kind": "store", "at": G(11, -3), "tone": "n", "title": "fichiers", "sub": "disque"},

    # --- Bun
    {"id": "bun", "kind": "layer", "at": G(-2, -2), "size": [7.4, 7.4, H], "tone": "n", "title": "Bun",
     "detail": "**Bun**, de Jarred Sumner ; version 1.0 en 2023."},
    {"id": "b-jsc", "kind": "node", "in": "bun", "at": on(-3.8, 0), "tone": "v", "title": "moteur JavaScript", "icon": "JS",
     "label": "JavaScriptCore",
     "detail": "**JavaScriptCore**, le moteur de Safari, et non V8."},
    {"id": "b-core", "kind": "program", "in": "bun", "at": on(0, -4.4), "tone": "i", "title": "cœur en Rust"},
    {"id": "b-tools", "kind": "program", "in": "bun", "at": on(3.8, -1.4), "tone": "y", "title": "outils intégrés",
     "detail": "Bun regroupe dans **un seul programme** ce qui demande plusieurs outils avec Node.js : installer des "
               "paquets, lancer des tests, assembler le code pour le livrer."},

    # --- comparaison
    {"id": "cn", "kind": "layer", "at": G(-11, -3), "size": [4, 4, H], "tone": "n", "title": "Node.js", "sub": "V8"},
    {"id": "cn-e", "kind": "node", "in": "cn", "at": on(0, 0), "tone": "v", "icon": "JS"},
    {"id": "cd", "kind": "layer", "at": G(0, -3), "size": [4, 4, H], "tone": "n", "title": "Deno", "sub": "V8"},
    {"id": "cd-e", "kind": "node", "in": "cd", "at": on(0, 0), "tone": "v", "icon": "JS"},
    {"id": "cb", "kind": "layer", "at": G(11, -3), "size": [4, 4, H], "tone": "n", "title": "Bun", "sub": "JavaScriptCore"},
    {"id": "cb-e", "kind": "node", "in": "cb", "at": on(0, 0), "tone": "v", "icon": "JS"},
    {"id": "same", "kind": "file", "at": G(-5, 9), "tone": "y", "title": "bonjour.js", "label": "console, fetch"},
    {"id": "pkgs", "kind": "store", "at": G(6, 9), "tone": "y", "title": "npm", "sub": "paquets"},
]

steps = []

# ---------- 1. Node.js
steps.append({
    "id": "node", "label": "Node.js", "title": "Node.js : du JavaScript qui parle à la machine",
    "body": ["V8 exécute le JavaScript ; les API de Node.js et libuv le relient au système."],
    "hud": [{"label": "moteur", "value": "—"}, {"label": "système", "value": "—"}, {"label": "paquets", "value": "—"}],
    "labels": "left",
    "show": ["node", "n-v8", "script"],
    "links": [L("script", "n-v8")],
    "script": [
        wait(700),
        send(["script", "n-v8"], tone="y", label="bonjour.js"),
        scene(say="**Node.js** exécute ton script hors du navigateur. Pour les instructions, il embarque **V8**, le moteur de Chrome.",
              hud=[hud("moteur", "V8", "v")]),
        wait(800),
        scene(say="Mais le langage JavaScript seul ne sait pas parler à la machine.",
              show=["n-os"], hud=[hud("système", "hors d'atteinte", "r")]),
        wait(900),
        scene(say="Les **API de Node.js** font le pont entre ton code et le système : fichiers, réseau…",
              show=["n-api"], link=[L("n-v8", "n-api")]),
        wait(800),
        scene(say="Derrière elles, **libuv**, écrite en **C**, transmet la demande au système et gère l'attente.",
              show=["n-uv"], link=[L("n-api", "n-uv"), L("n-uv", "n-os")]),
        send(["n-uv", "n-os"], tone="y", kind="read", label="lire", reply="contenu"),
        scene(say="Pendant que le disque répond, le JavaScript continue : la simplicité du langage, la vitesse du code natif.",
              hud=[hud("système", "par libuv", "g")]),
        wait(900),
        scene(say="En 2010 arrive **npm** : un registre de paquets, du code que d'autres ont écrit et qu'on installe en une commande.",
              show=["npm"], link=[L("npm", "script")], hud=[hud("paquets", "npm", "y")]),
        send(["npm", "script"], tone="y", label="paquet"),
        wait(2200),
    ],
})

# ---------- 2. Deno
steps.append({
    "id": "deno", "label": "Deno", "title": "Deno : TypeScript sans réglage, et rien sans permission",
    "body": ["Annoncé en 2018 par l'auteur de Node.js, avec ce qu'il a appris de son premier runtime."],
    "hud": [{"label": "année", "value": "2018"}, {"label": "moteur", "value": "V8"}, {"label": "disque", "value": "—"}],
    "labels": "left",
    "show": ["deno", "d-v8", "d-rust", "d-ts"],
    "links": [L("d-ts", "d-v8"), L("d-v8", "d-rust")],
    "script": [
        wait(700),
        scene(say="**Deno** garde **V8**, mais son cœur est écrit en **Rust**.", set=[{"id": "d-rust", "label": "Rust"}]),
        wait(700),
        send(["d-ts", "d-v8"], tone="y", label="bonjour.ts"),
        scene(say="Il lance un fichier **TypeScript** tel quel, sans outil à installer ni réglage.",
              set=[{"id": "d-ts", "label": "lancé tel quel"}]),
        wait(800),
        scene(show=["d-guard", "d-disk"], link=[L("d-ts", "d-guard"), L("d-guard", "d-disk")], ms=600),
        send(["d-ts", "d-guard"], tone="r", label="lire un fichier ?"),
        scene(say="Par défaut, un script n'a **aucun accès** : ni disque, ni réseau. Deno le met en pause et te demande : `Allow? [y/n/A]`.",
              set=[{"id": "d-guard", "label": "en pause"}], hud=[hud("disque", "demandé", "y")]),
        wait(1000),
        scene(say="Sans terminal pour répondre, ou avec `--no-prompt`, la lecture est **refusée**.",
              set=[{"id": "d-guard", "label": "refusé"}], hud=[hud("disque", "refusé", "r")]),
        wait(1000),
        scene(say="Tu réponds oui, ou tu l'**autorises** d'avance avec `--allow-read` : tu sais ce que le script a le droit de toucher.",
              set=[{"id": "d-guard", "tone": "g", "label": "autorisé"}], hud=[hud("disque", "autorisé", "g")]),
        send(["d-guard", "d-disk"], tone="g", kind="read", label="lire", reply="contenu"),
        wait(2200),
    ],
})

# ---------- 3. Bun
steps.append({
    "id": "bun", "label": "Bun", "title": "Bun : un autre moteur, et les outils dans le même programme",
    "body": ["Version 1.0 en 2023 : la vitesse et la simplicité sont ses arguments."],
    "hud": [{"label": "année", "value": "2023"}, {"label": "moteur", "value": "—"}],
    "labels": "left",
    "show": ["bun", "b-jsc", "b-core", "script"],
    "links": [L("script", "b-jsc"), L("b-jsc", "b-core")],
    "script": [
        wait(700),
        send(["script", "b-jsc"], tone="y", label="bonjour.js"),
        scene(say="**Bun** ne prend pas V8 : il utilise **JavaScriptCore**, le moteur de Safari.",
              hud=[hud("moteur", "JavaScriptCore", "v")]),
        wait(700),
        scene(say="Son cœur est écrit en **Rust**, comme celui de Deno.", set=[{"id": "b-core", "label": "Rust"}]),
        wait(700),
        scene(say="Il regroupe dans **un seul programme** ce qui demande plusieurs outils avec Node.js.",
              show=["b-tools"], link=[L("b-core", "b-tools")]),
        scene(say="Installer des paquets, lancer des tests, assembler le code : tout passe par la commande `bun`.",
              set=[{"id": "b-tools", "label": "paquets, tests, assemblage"}]),
        wait(2400),
    ],
})

# ---------- 4. Le même langage, des choix différents
steps.append({
    "id": "compare", "label": "Côte à côte", "title": "Le même langage, des API proches, des choix différents",
    "body": ["Le script qui n'utilise que le langage et les API communes tourne sur les trois."],
    "hud": [{"label": "langage", "value": "—"}, {"label": "paquets npm", "value": "—"}],
    "labels": "left",
    "show": ["cn", "cn-e", "cd", "cd-e", "cb", "cb-e", "same"],
    "links": [L("same", "cn-e"), L("same", "cd-e"), L("same", "cb-e")],
    "script": [
        wait(700),
        send(["same", "cn-e"], tone="y", label="bonjour.js"),
        send(["same", "cd-e"], tone="y", label="bonjour.js"),
        send(["same", "cb-e"], tone="y", label="bonjour.js"),
        scene(say="Le même `bonjour.js`, avec `console` et `fetch`, tourne sur les trois : **le langage est le même**.",
              hud=[hud("langage", "le même", "g")]),
        wait(900),
        scene(say="Deno et Bun savent aussi installer des **paquets npm** et imiter une grande partie des **API de Node.js**.",
              show=["pkgs"], link=[L("pkgs", "cn-e"), L("pkgs", "cd-e"), L("pkgs", "cb-e")],
              hud=[hud("paquets npm", "les trois", "y")]),
        wait(800),
        scene(say="Ce qui change, ce sont les choix : l'ancienneté, la sécurité par défaut, les outils fournis.",
              set=[{"id": "cn", "note": "le plus ancien"}, {"id": "cd", "note": "permissions"},
                   {"id": "cb", "note": "tout-en-un"}]),
        wait(2600),
    ],
})

lesson = {
    "format": "bl-scenes/0.3", "id": "node-bun-deno", "title": "Node.js, Deno et Bun", "lang": "fr", "kit": "feuillete",
    "legend": [{"tone": "v", "label": "moteur JavaScript"}, {"tone": "i", "label": "système, cœur natif"},
               {"tone": "y", "label": "code, paquets"}],
    "entities": ents, "steps": steps,
}
flat_hosts(lesson)
write(lesson, *outputs(HERE, "runtimes.scene.json", "node-bun-deno"))
