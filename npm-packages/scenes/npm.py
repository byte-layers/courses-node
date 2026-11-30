"""Scènes du bit « npm » (courses-node/npm-packages), kit Feuilleté.

Exemple du bit : un projet « biblio » ; on y installe picocolors (couleurs dans le terminal), puis typescript en
dépendance de développement, et on lance ses scripts.

Dessin, une règle par sorte (le même pour toute la stack « Node.js : premiers pas ») :
- vous = un acteur devant ; le terminal = un bloc encre (i, >_) devant ;
- le registre npm (npmjs.com) = un cylindre neutre (n) au fond : il stocke les paquets publiés ;
- votre projet = un socle jaune (y) qui porte ses fichiers (plateau devenu socle plat par flat_hosts : on vise ses fichiers, jamais le socle) ; package.json et package-lock.json = des blocs fichier
  neutres (n) ; node_modules = un bloc bleu (b), comme les modules qui ne sont pas à vous ;
- le dépôt Git = un socle neutre (n) : ce qui y est posé est versionné ; ce qui reste hors du socle ne l'est pas.
Lecture de bas en haut : vous et le terminal devant (sy 9), le projet au milieu (sy 0), le registre au fond (sy -11).
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools" / "scenes"))
from paths import outputs
from scene_kit import flat_hosts, G, L, scene, send, wait, write, hud

H = 0.55


def rel(sx, sy, z=H):
    x, y = G(sx, sy)
    return [x, y, z]


def typ(t):
    return {"do": "type", "text": t}


def out(t):
    return {"do": "output", "text": t}


PROMPT = {"do": "prompt"}

ents = [
    {"id": "vous", "kind": "actor", "at": G(-10, 10), "label": "vous"},
    {"id": "term", "kind": "node", "at": G(-5, 9), "tone": "i", "title": "terminal", "icon": ">_",
     "detail": "C'est là que tu tapes les commandes `npm`."},
    {"id": "proj", "kind": "layer", "at": G(3, 0), "size": [7.4, 7.4, 0.55], "tone": "y", "title": "biblio",
     "detail": "Le dossier du projet, celui où tu lances `npm`."},
    {"id": "pkg", "kind": "file", "in": "proj", "at": rel(-2.7, -2.7), "size": [1.6, 1.6, 0.45], "tone": "n",
     "title": "package.json",
     "detail": "La fiche du projet : son nom, sa version, ses **dépendances** et ses **scripts**. Écrite par toi et par npm."},
    {"id": "lock", "kind": "file", "in": "proj", "at": rel(0, -2.7), "size": [1.6, 1.6, 0.45], "tone": "n",
     "title": "package-lock.json",
     "detail": "Les versions **exactes** installées, dépendances des dépendances comprises. Écrit par npm, jamais à la main."},
    {"id": "nm", "kind": "file", "in": "proj", "at": rel(2.7, -2.7), "size": [1.6, 1.6, 0.6], "tone": "b",
     "title": "node_modules",
     "detail": "Le code des paquets installés. Il se reconstruit à tout moment avec `npm install`."},
    {"id": "reg", "kind": "store", "at": G(-3, -12), "tone": "n", "title": "registre npm", "sub": "npmjs.com",
     "detail": "Le **registre npm** stocke les paquets publiés : des millions, librement téléchargeables."},
    {"id": "git", "kind": "layer", "at": G(-8, -4), "size": [4.6, 4.6, 0.55], "tone": "n", "title": "dépôt Git",
     "detail": "Ce qui est posé sur ce plateau est **versionné** : envoyé avec le code et récupéré par les autres."},
    {"id": "gpkg", "kind": "file", "in": "git", "at": rel(-1.6, 1.0), "size": [1.5, 1.5, 0.4], "tone": "n",
     "title": "package.json"},
    {"id": "glock", "kind": "file", "in": "git", "at": rel(1.6, -1.0), "size": [1.5, 1.5, 0.4], "tone": "n",
     "title": "lock"},
    {"id": "coll", "kind": "actor", "at": G(-12, 6), "label": "un collègue"},
    {"id": "cache", "kind": "file", "at": G(10, -4), "tone": "b", "title": "cache de npx",
     "detail": "Ce que `npx` télécharge va dans un cache, hors de ton projet : `node_modules` et `package.json` ne changent pas."},
]

TERM = {"kind": "terminal", "title": "léa@pc — bash", "prompt": "léa@pc", "cwd": "~/biblio"}
steps = []

# ---------- 1. npm init
steps.append({
    "id": "init", "label": "npm init", "title": "npm init -y écrit package.json",
    "body": ["Un dossier devient un projet npm quand il a son `package.json`."],
    "labels": "left", "show": ["vous", "term", "proj", {"id": "pkg", "dim": True}],
    "links": [L("vous", "term"), L("term", "pkg")],
    "widgets": [TERM],
    "script": [
        wait(700), typ("npm init -y"),
        send(["term", "pkg"], label="npm init -y",
             explain=["`npm init` crée le projet ; `-y` accepte toutes les réponses par défaut, sans questions."]),
        out("Wrote to /Users/lea/biblio/package.json:"),
        scene(say="npm écrit **`package.json`** : le nom du dossier, la version `1.0.0`, un script `test`, et `\"type\": \"commonjs\"`.",
              set=[{"id": "pkg", "dim": False}]),
        PROMPT, wait(2400),
    ],
})

# ---------- 2. npm install
steps.append({
    "id": "install", "label": "npm install", "title": "npm install télécharge le paquet dans node_modules",
    "body": ["`npm install picocolors` demande le paquet au registre, le range dans `node_modules` et le note dans `package.json`."],
    "labels": "left", "show": ["vous", "term", "proj", "pkg", "reg"],
    "links": [L("vous", "term"), L("term", "reg")],
    "hud": [{"label": "dependencies", "value": "aucune"}],
    "widgets": [TERM],
    "script": [
        wait(700), typ("npm install picocolors"),
        send(["term", "reg"], label="picocolors",
             explain=["Tu demandes le paquet `picocolors` : npm le cherche dans le **registre**, sur npmjs.com."]),
        scene(show=[{"id": "nm", "dim": True}], link=[L("reg", "nm")], ms=500),
        send(["reg", "nm"], tone="b", label="picocolors 1.1.1",
             explain=["Le registre envoie la dernière version publiée."]),
        scene(say="Le code du paquet arrive dans **`node_modules`**, dans le dossier du projet.", set=[{"id": "nm", "dim": False}],
              link=[L("pkg", "nm", dashed=True)]),
        scene(say="`package.json` le note dans `dependencies` : `\"picocolors\": \"^1.1.1\"`, une version 1.1.1 ou plus récente, sans changer de 1.",
              set=[{"id": "pkg", "label": "picocolors ^1.1.1"}], hud=[hud("dependencies", "picocolors", "b")]),
        scene(say="Et **`package-lock.json`** fige la version exacte installée, pour que tout le monde ait la même.",
              show=["lock"]),
        out("added 1 package, and audited 2 packages in 652ms"), PROMPT, wait(2400),
    ],
})

# ---------- 3. ce qui se versionne
steps.append({
    "id": "versionner", "label": "Versionner", "title": "On versionne package.json et le lock, jamais node_modules",
    "body": ["`node_modules` se reconstruit à partir des deux fichiers : il reste hors du dépôt, grâce à `.gitignore`."],
    "labels": "left", "show": [{"id": "proj", "at": G(6, 1)}, {"id": "pkg", "label": "picocolors ^1.1.1"}, "lock", "nm", "coll", "term"],
    "links": [L("coll", "term")],
    "hud": [{"label": "node_modules", "value": "30 Mo"}],
    "script": [
        wait(700),
        scene(say="Dans le dépôt Git, on met **`package.json`** et **`package-lock.json`** : quelques kilo-octets.",
              show=["git", "gpkg", "glock"], link=[L("pkg", "gpkg"), L("lock", "glock")], ms=900),
        scene(say="`node_modules` n'y va pas : une ligne `node_modules/` dans **`.gitignore`** l'exclut. Il peut peser des dizaines de mégaoctets.",
              set=[{"id": "nm", "dim": True}], hud=[hud("node_modules", "ignoré", "r")]),
        wait(800),
        send(["coll", "term"], label="git clone",
             explain=["Un collègue récupère le dépôt : il a le code et les deux fichiers, sans `node_modules`."]),
        send(["glock", "term"], kind="read", tone="n", label="versions exactes",
             explain=["Il lance `npm install` : npm lit le lock…"]),
        scene(say="… et reconstruit le même `node_modules`, aux mêmes versions.", set=[{"id": "nm", "dim": False}],
              hud=[hud("node_modules", "reconstruit", "g")]),
        wait(2400),
    ],
})

# ---------- 4. les scripts
steps.append({
    "id": "scripts", "label": "npm run", "title": "npm run lance une commande rangée dans scripts",
    "body": ["Les commandes du projet se rangent dans `scripts`, sous un nom court : `npm run <nom>` les lance."],
    "labels": "left", "show": ["vous", "term", "proj", {"id": "pkg", "label": "scripts"}, "lock", "nm"],
    "links": [L("vous", "term"), L("term", "pkg")],
    "widgets": [{"kind": "editor", "title": "package.json (extrait)", "lang": "js",
                 "lines": ["\"scripts\": {", "  \"test\": \"node --test\",", "  \"convertir\": \"node convertir.js\"", "},"]},
                TERM],
    "script": [
        wait(700), typ("npm run convertir"), {"do": "line", "n": 3},
        send(["term", "pkg"], kind="read", label="convertir",
             explain=["npm cherche le nom `convertir` dans `scripts`, et lance la commande qu'il désigne."]),
        out("> biblio@1.0.0 convertir"), out("> node convertir.js"),
        scene(say="npm affiche la commande qu'il lance, puis la sortie du script. Le nom court suffit à toute l'équipe.",
              set=[{"id": "pkg", "label": "convertir : node convertir.js"}]),
        PROMPT, typ("npm run convertir -- data/autre.csv"),
        scene(say="Les mots qui suivent vont au script : `node convertir.js data/autre.csv`. Le `--` les sépare de npm, indispensable pour une option en tiret.",
              set=[{"id": "pkg", "label": "-- : arguments passés"}]),
        {"do": "line", "n": 2}, PROMPT, typ("npm test"),
        scene(say="`test` et `start` ont un raccourci sans `run` : `npm test`, `npm start`.",
              set=[{"id": "pkg", "label": "npm test, npm start"}]),
        {"do": "line", "n": 0}, wait(2200),
    ],
})

# ---------- 5. npx
steps.append({
    "id": "npx", "label": "npx", "title": "npx lance un outil sans l'ajouter au projet",
    "body": ["`npx` exécute la commande d'un paquet : celle de `node_modules` si elle y est, sinon une copie téléchargée dans un cache."],
    "labels": "left", "show": ["vous", "term", "proj", {"id": "pkg", "label": "inchangé"}, "lock", "nm", "reg"],
    "links": [L("vous", "term"), L("term", "reg")],
    "widgets": [TERM],
    "script": [
        wait(700), typ("npx -y cowsay bonjour"),
        send(["term", "reg"], label="cowsay",
             explain=["`npx` ne trouve pas `cowsay` dans le projet : il le demande au registre (`-y` accepte sans question)."]),
        scene(say="Le paquet va dans le **cache de npx**, pas dans ton projet : `package.json` ne bouge pas.",
              show=["cache"], link=[L("reg", "cache")]),
        out(" _________"), out("< bonjour >"), out(" ---------"),
        scene(say="Pratique pour un outil qu'on lance une fois (un générateur de projet). Pour un outil du projet, `npx tsc` prend celui de `node_modules`.",
              set=[{"id": "cache", "label": "cowsay"}]),
        PROMPT, wait(2400),
    ],
})

lesson = {
    "format": "bl-scenes/0.3", "id": "npm-packages", "title": "npm", "lang": "fr", "kit": "feuillete",
    "legend": [{"tone": "y", "label": "ton projet"}, {"tone": "b", "label": "code des paquets"},
               {"tone": "n", "label": "npm, registre"}],
    "entities": ents, "steps": steps,
}
flat_hosts(lesson)
write(lesson, *outputs(HERE, "npm.scene.json", "npm-packages"))
