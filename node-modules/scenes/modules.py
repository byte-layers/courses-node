"""Scènes du bit « Les modules » (courses-node/node-modules), kit Feuilleté.

Exemple du bit : une fonction ajouter rangée dans calc.js, utilisée par index.js ; puis le même découpage en CommonJS.

Dessin, une règle par sorte (le même pour toute la stack « Node.js : premiers pas ») :
- un fichier de code = un bloc fichier jaune (y) ; le fichier qui importe devant, le module importé derrière ;
- package.json = un bloc fichier neutre (n) à côté ; son réglage « type » prend la couleur de ce qu'il permet :
  vert (g) quand le code s'exécute, rose (r) quand il casse ;
- un module de Node (node:os, node:fs) = un bloc programme bleu (b), comme les API de Node dans toute la stack ;
- Node.js = un nœud vert (g) au fond, qui lit les fichiers.
Lecture de bas en haut : index.js devant (sy 8), les modules qu'il importe au milieu (sy -1), Node au fond (sy -10).
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools" / "scenes"))
from paths import outputs
from scene_kit import flat_hosts, G, L, scene, send, wait, write, hud


def typ(t):
    return {"do": "type", "text": t}


def out(t):
    return {"do": "output", "text": t}


PROMPT = {"do": "prompt"}

ents = [
    {"id": "index", "kind": "file", "at": G(-3, 8), "tone": "y", "title": "index.js",
     "detail": "Le fichier qu'on lance : il **importe** ce dont il a besoin."},
    {"id": "calc", "kind": "file", "at": G(-6, -1), "tone": "y", "title": "calc.js", "label": "export function ajouter",
     "detail": "Un **module** : un fichier qui **exporte** une fonction pour d'autres fichiers."},
    {"id": "pkg", "kind": "file", "at": G(6, 6), "tone": "n", "title": "package.json",
     "detail": "Le fichier de description du projet. Son champ `\"type\"` dit à Node comment lire les fichiers `.js`."},
    {"id": "node", "kind": "node", "at": G(2, -10), "tone": "g", "title": "Node.js",
     "detail": "Node lit le fichier lancé, puis chaque module qu'il importe, une seule fois chacun."},
    {"id": "os", "kind": "program", "at": G(2, -1), "tone": "b", "title": "node:os",
     "detail": "Un **module intégré** à Node : rien à installer, le préfixe `node:` le désigne."},
    {"id": "fs", "kind": "program", "at": G(6, -1), "tone": "b", "title": "node:fs",
     "detail": "Le module des fichiers : lire, écrire, lister."},
    {"id": "icjs", "kind": "file", "at": G(-3, 8), "tone": "y", "title": "index.cjs",
     "detail": "L'extension `.cjs` force le **CommonJS**, quel que soit `\"type\"`."},
    {"id": "ccjs", "kind": "file", "at": G(-6, -1), "tone": "y", "title": "calc.cjs", "label": "module.exports",
     "detail": "En CommonJS, on exporte en remplissant l'objet `module.exports`."},
]

IDE = {"kind": "ide", "title": "projet", "files": ["index.js", "calc.js", "package.json"], "lang": "js",
       "lines": ["import { ajouter } from \"./calc.js\";", "", "console.log(ajouter(2, 3));"],
       "prompt": "léa@pc", "cwd": "~/projet"}
steps = []

# ---------- 1. export, import
steps.append({
    "id": "import", "label": "import, export", "title": "calc.js exporte, index.js importe",
    "body": ["Un module exporte ce qu'il veut partager ; un autre fichier l'importe par son chemin."],
    "labels": "left", "show": ["index", "calc", "node"],
    "links": [L("index", "calc"), L("node", "index", dashed=True)],
    "widgets": [IDE],
    "script": [
        wait(700), {"do": "line", "n": 1},
        send(["index", "calc"], label="import { ajouter }", reply="ajouter", tone="y",
             explain=["`index.js` demande la fonction `ajouter` au fichier `./calc.js`.",
                      "`calc.js` l'avait marquée `export` : elle arrive dans `index.js`."]),
        {"do": "line", "n": 3}, typ("node index.js"),
        scene(say="Tu lances `index.js` : Node lit d'abord ses imports, puis exécute le fichier.",
              set=[{"id": "node", "label": "lit index.js et calc.js"}]),
        out("5"),
        scene(say="Le chemin commence par `./` et garde son extension `.js` : sans elles, Node ne trouve pas le fichier.",
              set=[{"id": "calc", "label": "./calc.js"}]),
        {"do": "line", "n": 0}, PROMPT, wait(2400),
    ],
})

# ---------- 2. le champ type
steps.append({
    "id": "type", "label": "\"type\"", "title": "Cannot use import statement outside a module",
    "body": ["`npm init` écrit `\"type\": \"commonjs\"` : Node lit alors les `.js` en CommonJS, et `import` casse."],
    "labels": "left", "show": ["index", "calc", "node", {"id": "pkg", "label": "\"type\": \"commonjs\"", "tone": "r"}],
    "links": [L("index", "calc"), L("pkg", "node")],
    "hud": [{"label": "index.js", "value": "?"}],
    "widgets": [{"kind": "editor", "title": "package.json", "lang": "js",
                 "lines": ["{", "  \"name\": \"projet\",", "  \"version\": \"1.0.0\",", "  \"type\": \"commonjs\"", "}"]},
                {"kind": "terminal", "title": "léa@pc — bash", "prompt": "léa@pc", "cwd": "~/projet"}],
    "script": [
        wait(700), typ("node index.js"),
        send(["pkg", "node"], kind="read", tone="n", label="\"type\"",
             explain=["Avant de lire `index.js`, Node regarde le `package.json` le plus proche."]),
        {"do": "line", "n": 4},
        out("SyntaxError: Cannot use import statement outside a module"),
        scene(say="`\"type\": \"commonjs\"` : Node lit les `.js` en CommonJS, où le mot `import` n'existe pas.",
              hud=[hud("index.js", "erreur", "r")]),
        PROMPT,
        {"do": "edit", "n": 4, "text": "  \"type\": \"module\""},
        scene(say="Tu changes le champ en `\"module\"` : les `.js` du projet sont maintenant des **modules ES**.",
              set=[{"id": "pkg", "label": "\"type\": \"module\"", "tone": "g"}], hud=[hud("index.js", "?", None)]),
        typ("node index.js"),
        send(["pkg", "node"], kind="read", tone="g", label="\"type\""),
        out("5"),
        scene(say="Le même fichier s'exécute. Autre solution : l'extension `.mjs`, qui force le module ES pour un seul fichier.",
              hud=[hud("index.js", "5", "g")]),
        {"do": "line", "n": 0}, PROMPT, wait(2400),
    ],
})

# ---------- 3. CommonJS
steps.append({
    "id": "commonjs", "label": "CommonJS", "title": "require et module.exports : le CommonJS qu'on croise encore",
    "body": ["Le système d'origine de Node : `require(…)` pour importer, `module.exports` pour exporter."],
    "labels": "left", "show": ["icjs", "ccjs", "node"],
    "links": [L("icjs", "ccjs"), L("node", "icjs", dashed=True)],
    "hud": [{"label": "système", "value": "CommonJS"}],
    "widgets": [{"kind": "ide", "title": "projet", "files": ["index.cjs", "calc.cjs", "r.js"], "lang": "js",
                 "lines": ["const { ajouter } = require(\"./calc.cjs\");", "", "console.log(ajouter(1, 1));"],
                 "prompt": "léa@pc", "cwd": "~/projet"}],
    "script": [
        wait(700), {"do": "line", "n": 1},
        send(["icjs", "ccjs"], label="require(\"./calc.cjs\")", reply="module.exports", tone="y",
             explain=["`require` charge le fichier au moment où la ligne s'exécute…",
                      "… et rend ce que `calc.cjs` a rangé dans `module.exports`."]),
        typ("node index.cjs"), out("2"),
        scene(say="Beaucoup de projets et d'exemples en ligne sont encore écrits ainsi : il faut savoir les lire.",
              set=[{"id": "node", "label": "lit index.cjs"}]),
        {"do": "line", "n": 0},
        {"do": "edit", "n": 1, "text": "// r.js : un .js, dans un projet \"type\": \"module\""},
        {"do": "edit", "n": 2, "text": "const os = require(\"node:os\");"},
        {"do": "edit", "n": 3, "text": "console.log(os.type());"},
        scene(say="Voici `r.js` : un fichier `.js` qui appelle `require`, dans un projet en modules ES.",
              set=[{"id": "node", "label": "lit r.js"}]),
        PROMPT, typ("node r.js"),
        out("ReferenceError: require is not defined in ES module scope"),
        scene(say="Dans un module ES, `require` n'existe pas : chaque fichier suit un seul des deux systèmes.",
              hud=[hud("système", "les deux, jamais mêlés", "r")]),
        PROMPT, wait(2400),
    ],
})

# ---------- 4. les modules intégrés
steps.append({
    "id": "integres", "label": "node:", "title": "Les modules de Node s'importent avec le préfixe node:",
    "body": ["`node:os`, `node:fs`, `node:path` : livrés avec Node, rien à installer."],
    "labels": "left", "show": ["index", "os", "fs", "node"],
    "links": [L("index", "os"), L("index", "fs"), L("node", "index", dashed=True)],
    "widgets": [{"kind": "ide", "title": "projet", "files": ["calc.js", "index.js", "package.json"], "lang": "js",
                 "lines": ["import os from \"node:os\";", "import { readdirSync } from \"node:fs\";", "",
                           "console.log(os.type());", "console.log(readdirSync(\".\"));"],
                 "prompt": "léa@pc", "cwd": "~/projet"}],
    "script": [
        wait(700), {"do": "line", "n": 1},
        send(["index", "os"], label="import os", reply="os", tone="b",
             explain=["`import os from \"node:os\"` : l'export **par défaut** du module, rangé sous le nom de ton choix.",
                      "Le module arrive tel quel : il fait partie de Node."]),
        {"do": "line", "n": 2},
        send(["index", "fs"], label="{ readdirSync }", reply="readdirSync", tone="b",
             explain=["Entre accolades, un export **nommé** : on prend une seule fonction du module.",
                      "Le nom doit être exactement celui que le module exporte."]),
        typ("node index.js"), out("Darwin"), out("[ 'calc.js', 'index.js', 'package.json' ]"),
        scene(say="`os.type()` donne le système (Darwin pour macOS), `readdirSync(\".\")` liste le dossier courant.",
              set=[{"id": "os", "label": "Darwin"}, {"id": "fs", "label": "3 fichiers"}]),
        {"do": "line", "n": 0}, PROMPT, wait(2400),
    ],
})

lesson = {
    "format": "bl-scenes/0.3", "id": "node-modules", "title": "Les modules", "lang": "fr", "kit": "feuillete",
    "legend": [{"tone": "y", "label": "ton code"}, {"tone": "b", "label": "module de Node"},
               {"tone": "g", "label": "Node.js, ça marche"}, {"tone": "r", "label": "ça casse"}],
    "entities": ents, "steps": steps,
}
flat_hosts(lesson)
write(lesson, *outputs(HERE, "modules.scene.json", "node-modules"))
