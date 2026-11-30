"""Scènes du bit « Lire et écrire des fichiers avec Node » (courses-node/node-fs-paths), kit Feuilleté.

Exemple du bit : un projet biblio, avec lire.js et un fichier de données data/emprunts.csv ; on le lit, on le relance
depuis un autre dossier, on corrige le chemin, puis on écrit data/emprunts.json.

Dessin, une règle par sorte (le même pour toute la stack « Node.js : premiers pas ») :
- le terminal = un bloc encre (i, >_) devant ;
- le dossier du projet = un socle jaune (y) qui porte ses fichiers (plateau aplati par flat_hosts) ;
- un fichier de code = un bloc fichier jaune (y) ; un fichier de données (CSV, JSON) = un bloc fichier neutre (n) ;
- le module node:fs = un bloc programme bleu (b), comme les API de Node dans toute la stack ;
- ce que Node cherche et ne trouve pas = un bloc rose (r), estompé.
Lecture de bas en haut : le terminal devant (sy 9), le projet au milieu (sy -1), node:fs à droite.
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
    {"id": "term", "kind": "node", "at": G(-7, 9), "tone": "i", "title": "terminal", "icon": ">_",
     "detail": "Le terminal est ouvert dans un **dossier courant** : c'est de là que partent les chemins relatifs."},
    {"id": "proj", "kind": "layer", "at": G(1, -1), "size": [5.2, 5.2, 0.5], "tone": "y",
     "title": "biblio", "detail": "Le dossier du projet."},
    {"id": "script", "kind": "file", "in": "proj", "at": rel(-1.6, 0.9, 0.5), "size": [1.6, 1.6, 0.45], "tone": "y",
     "title": "lire.js", "detail": "Le script qui lit le fichier de données."},
    {"id": "csv", "kind": "file", "in": "proj", "at": rel(1.6, -0.9, 0.5), "size": [1.6, 1.6, 0.45], "tone": "n",
     "title": "data/emprunts.csv", "detail": "Le fichier de données, dans le sous-dossier `data` du projet."},
    {"id": "ghost", "kind": "file", "at": G(9, -10), "size": [1.6, 1.6, 0.45], "tone": "r",
     "title": "~/data/emprunts.csv", "label": "n'existe pas",
     "detail": "Là où Node cherche quand le terminal est dans `~` : ce fichier n'existe pas."},
    {"id": "fs", "kind": "program", "at": G(10, 3), "tone": "b", "title": "node:fs",
     "detail": "Le module des fichiers de Node : `readFileSync`, `writeFileSync`, `existsSync`, `mkdirSync`…"},
    {"id": "json", "kind": "file", "in": "proj", "at": rel(1.6, 1.9, 0.5), "size": [1.6, 1.6, 0.45], "tone": "n",
     "title": "data/emprunts.json", "detail": "Le fichier écrit par le script : du texte JSON."},
]

TERM = {"kind": "terminal", "title": "léa@pc — bash", "prompt": "léa@pc", "cwd": "~/biblio"}
steps = []

# ---------- 1. lire
steps.append({
    "id": "lire", "label": "Lire", "title": "readFileSync rend des octets, ou du texte avec \"utf8\"",
    "body": ["`readFileSync(chemin)` lit tout le fichier. Sans encodage, Node rend les octets bruts, un `Buffer`."],
    "labels": "left", "show": ["term", "proj", "script", "csv", "fs"],
    "links": [L("term", "script"), L("script", "fs"), L("fs", "csv")],
    "widgets": [{"kind": "editor", "title": "lire.js", "lang": "js",
                 "lines": ["import { readFileSync } from \"node:fs\";", "",
                           "console.log(readFileSync(\"data/emprunts.csv\"));",
                           "console.log(readFileSync(\"data/emprunts.csv\", \"utf8\"));"]}, TERM],
    "script": [
        wait(700), typ("node lire.js"), {"do": "line", "n": 3},
        send(["script", "fs", "csv"], kind="read", reply="octets", tone="n",
             explain=["`lire.js` appelle `readFileSync` du module `node:fs`.", "Node lit le fichier sur le disque…",
                      "… et rend son contenu brut : des **octets**."]),
        out("<Buffer 6c 69 76 72 65 2c 6c 65 63 74 65 75 72 ... >"),
        scene(say="Sans encodage, on obtient un **`Buffer`** : les octets du fichier, en hexadécimal. Illisible.",
              set=[{"id": "csv", "label": "<Buffer …>"}]),
        {"do": "line", "n": 4},
        send(["script", "fs", "csv"], kind="read", reply="texte", tone="g",
             explain=["Même appel, avec `\"utf8\"` en second argument.", "Node lit le même fichier…",
                      "… et décode les octets en **texte**, accents compris."]),
        out("livre,lecteur,jours"), out("Dune,Karim,21"),
        scene(say="Avec `\"utf8\"`, une chaîne de caractères qu'on peut découper avec `split`.",
              set=[{"id": "csv", "label": "texte"}]),
        {"do": "line", "n": 0}, PROMPT, wait(2400),
    ],
})

# ---------- 2. le dossier courant
steps.append({
    "id": "cwd", "label": "Dossier courant", "title": "Un chemin relatif part du dossier courant, pas du script",
    "body": ["`\"data/emprunts.csv\"` se lit depuis le dossier où se trouve le terminal. Lancé d'ailleurs, le même script ne trouve plus son fichier."],
    "labels": "left", "show": ["term", "proj", "script", "csv", "fs"],
    "links": [L("term", "script"), L("script", "fs"), L("fs", "csv")],
    "hud": [{"label": "dossier courant", "value": "~/biblio"}],
    "widgets": [TERM],
    "script": [
        wait(700), typ("node lire.js"),
        send(["script", "fs", "csv"], kind="read", reply="texte", tone="g",
             explain=["Depuis `~/biblio`, tout va bien.", "`data/emprunts.csv` + dossier courant = `~/biblio/data/emprunts.csv`.",
                      "Le fichier est trouvé."]),
        out("livre,lecteur,jours"), PROMPT,
        typ("cd ~"), {"do": "cwd", "path": "~"},
        scene(say="Tu changes de dossier : le terminal est maintenant dans `~`, ton dossier personnel.",
              hud=[hud("dossier courant", "~", "y")]),
        PROMPT, typ("node biblio/lire.js"),
        scene(show=[{"id": "ghost", "dim": True}], unlink=[L("fs", "csv")], link=[L("fs", "ghost")], ms=700),
        send(["script", "fs", "ghost"], kind="read", reply="ENOENT", tone="r",
             explain=["Le même script, lancé depuis `~`.", "Node colle le chemin au dossier courant : `~/data/emprunts.csv`.",
                      "Ce fichier n'existe pas : erreur **`ENOENT`** (*no such file*)."]),
        out("Error: ENOENT: no such file or directory, open 'data/emprunts.csv'"),
        scene(say="Le script n'a pas changé ; seul le dossier courant a changé. Le chemin dépendait de **d'où on lance**.",
              set=[{"id": "ghost", "dim": False}]),
        PROMPT, wait(2400),
    ],
})

# ---------- 3. import.meta.dirname
steps.append({
    "id": "dirname", "label": "import.meta.dirname", "title": "import.meta.dirname : partir du dossier du script",
    "body": ["`import.meta.dirname` vaut le dossier du fichier qui s'exécute ; `path.join` y colle la suite du chemin."],
    "labels": "left", "show": ["term", "proj", "script", "csv", "fs"],
    "links": [L("term", "script"), L("script", "fs"), L("fs", "csv")],
    "hud": [{"label": "dossier courant", "value": "~"}, {"label": "chemin lu", "value": "?"}],
    "widgets": [{"kind": "editor", "title": "lire.js", "lang": "js",
                 "lines": ["import { readFileSync } from \"node:fs\";", "import path from \"node:path\";", "",
                           "const chemin = path.join(import.meta.dirname,", "  \"data\", \"emprunts.csv\");",
                           "console.log(readFileSync(chemin, \"utf8\"));"]},
                {"kind": "terminal", "title": "léa@pc — bash", "prompt": "léa@pc", "cwd": "~"}],
    "script": [
        wait(700), {"do": "line", "n": 4},
        scene(say="`import.meta.dirname` vaut `/Users/lea/biblio`, le dossier de `lire.js`, d'où qu'on le lance.",
              set=[{"id": "script", "label": "dirname : ~/biblio"}]),
        scene(say="`path.join` assemble les morceaux avec le bon séparateur, `/` ou `\\` sous Windows.",
              hud=[hud("chemin lu", "~/biblio/data/…", "g")]),
        typ("node biblio/lire.js"), {"do": "line", "n": 6},
        send(["script", "fs", "csv"], kind="read", reply="texte", tone="g",
             explain=["Toujours depuis `~`.", "Le chemin est **absolu** : il ne dépend plus du dossier courant.",
                      "Le fichier est trouvé."]),
        out("livre,lecteur,jours"), out("Dune,Karim,21"),
        {"do": "line", "n": 0}, PROMPT, wait(2400),
    ],
})

# ---------- 4. écrire du JSON
steps.append({
    "id": "ecrire", "label": "Écrire", "title": "JSON.stringify, puis writeFileSync",
    "body": ["`writeFileSync` écrit du texte : on transforme d'abord le tableau en texte JSON avec `JSON.stringify`."],
    "labels": "left", "show": ["term", "proj", "script", "csv", "fs"],
    "links": [L("term", "script"), L("script", "fs")],
    "hud": [{"label": "emprunts", "value": "tableau"}],
    "widgets": [{"kind": "editor", "title": "ecrire.js (extrait)", "lang": "js",
                 "lines": ["const texte = JSON.stringify(emprunts, null, 2);", "writeFileSync(cible, texte);", "",
                           "const relu = JSON.parse(readFileSync(cible, \"utf8\"));", "console.log(relu[0].livre);"]},
                TERM],
    "script": [
        wait(700), {"do": "line", "n": 1},
        scene(say="`JSON.stringify(emprunts, null, 2)` fait du tableau un **texte**, indenté de deux espaces pour être lisible.",
              hud=[hud("emprunts", "texte JSON", "y")]),
        {"do": "line", "n": 2},
        scene(say="`writeFileSync(cible, texte)` crée le fichier, ou le **remplace** entièrement s'il existe.",
              show=["json"], link=[L("fs", "json")]),
        send(["script", "fs", "json"], tone="n", label="texte JSON",
             explain=["Le script passe le texte à `node:fs`…", "… qui l'écrit sur le disque."]),
        {"do": "line", "n": 4},
        send(["script", "fs", "json"], kind="read", reply="objets", tone="g",
             explain=["Pour relire, le chemin inverse : `readFileSync` rend le texte…", "… et `JSON.parse` en refait un tableau d'objets.",
                      "On retrouve `relu[0].livre`."]),
        typ("node ecrire.js"), out("Dune"),
        {"do": "line", "n": 0}, PROMPT, wait(2400),
    ],
})

lesson = {
    "format": "bl-scenes/0.3", "id": "node-fs-paths", "title": "Fichiers et chemins", "lang": "fr", "kit": "feuillete",
    "legend": [{"tone": "y", "label": "projet, code"}, {"tone": "n", "label": "données"},
               {"tone": "b", "label": "module de Node"}, {"tone": "r", "label": "introuvable"}],
    "entities": ents, "steps": steps,
}
flat_hosts(lesson)
write(lesson, *outputs(HERE, "fs-paths.scene.json", "node-fs-paths"))
