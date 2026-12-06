"""Scènes 2D du bit « Les modules » (courses-node/node-modules), kit plan.

Plan validé par Boris le 2026-12-02 (feedbacks/2026-11-30-node-bun-deno, messages 20-21) :
- « why » : dans le navigateur, le HTML charge les scripts par ses balises ; hors navigateur, un fichier en importe un
  autre. Un fichier = un module : ce qu'il exporte est public (son API), le reste privé ;
- « systems » : les deux systèmes côte à côte, le même découpage (calc exporte, index importe) en modules ES et en CommonJS.
Tout le bit est en 2D depuis le 2026-12-02 (messages 25-27) : l'ancienne leçon Feuilleté (modules.py) est retirée.

Dessin : un fichier de code = jaune (y) ; la page HTML = bleu (b) ; Node.js = vert (g) ; ce qui est privé = neutre (n).
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools" / "scenes"))
from paths import outputs
from scene_kit import flat_hosts, L, scene, send, wait, write, hud


def ent(id, kind, at, size=None, tone=None, parent=None, **kw):
    d = {"id": id, "kind": kind, "at": list(at)}
    if tone: d["tone"] = tone
    if size: d["size"] = list(size) + [1]
    if parent: d["in"] = parent
    d.update({k: v for k, v in kw.items() if v is not None})
    return d


ents = [
    # ---- why : navigateur à gauche, Node à droite
    ent("nav", "layer", (-8.5, 0), (15, 12.5), "n", title="dans le navigateur",
        detail="Dans le navigateur, c'est la **page HTML** qui dit quels scripts charger, avec ses balises `<script>`."),
    ent("html", "node", (0, -3.2), (7, 2.2), "b", parent="nav", title="index.html", sub="<script> × 2"),
    ent("calcw", "node", (-3.6, 2.8), (6.4, 2.2), "y", parent="nav", title="calc.js", sub="ajouter"),
    ent("appw", "node", (3.6, 2.8), (6.4, 2.2), "y", parent="nav", title="app.js", sub="utilise ajouter"),
    ent("srv", "layer", (8.5, 0), (15, 12.5), "g", title="avec Node.js",
        detail="Hors du navigateur, pas de page HTML : c'est le **fichier JavaScript** qui dit ce qu'il charge, avec `import`."),
    ent("idx", "node", (0, -3.8), (8, 2.2), "y", parent="srv", title="index.js", sub="import { ajouter }"),
    ent("calc", "node", (0, 1), (9, 2.2), "y", parent="srv", title="calc.js", sub="export function ajouter",
        detail="Un **module** : ce qu'il **exporte** est public, c'est son **API** ; le reste reste privé."),
    ent("priv", "node", (0, 4.2), (9, 2), "n", parent="srv", title="function arrondir", sub="privée : pas d'export",
        detail="Sans `export`, la fonction reste **privée** : seul `calc.js` peut l'appeler."),
    # ---- systems : modules ES à gauche, CommonJS à droite
    ent("esm", "layer", (-8.5, 0), (15, 12.5), "v", title="modules ES",
        detail="Le standard du langage, le même que dans le navigateur : `export` et `import`."),
    ent("esi", "node", (0, -3), (12.5, 2.2), "y", parent="esm", title="index.js", sub="import { ajouter } from \"./calc.js\""),
    ent("esc", "node", (0, 3), (12.5, 2.2), "y", parent="esm", title="calc.js", sub="export function ajouter"),
    ent("cjs", "layer", (8.5, 0), (15, 12.5), "n", title="CommonJS",
        detail="Le système que Node avait avant les modules ES : `module.exports` et `require`. On le croise encore."),
    ent("cji", "node", (0, -3), (12.5, 2.2), "y", parent="cjs", title="index.cjs", sub="require(\"./calc.cjs\")"),
    ent("cjc", "node", (0, 3), (12.5, 2.2), "y", parent="cjs", title="calc.cjs", sub="module.exports = { ajouter }"),
    # ---- type : deux projets, chacun avec un fichier écrit dans l'autre système
    ent("pa", "layer", (-8.5, 0), (15, 13), "n", title="projet A : npm init -y",
        detail="`npm init -y` écrit `\"type\": \"commonjs\"` : Node lit les `.js` du projet en CommonJS."),
    ent("pkga", "node", (0, -4.2), (12.5, 2.2), "n", parent="pa", title="package.json", sub="\"type\": \"commonjs\""),
    ent("fa", "node", (0, 0), (12.5, 2.2), "y", parent="pa", title="index.js", sub="import { ajouter } from \"./calc.js\""),
    ent("ea", "node", (0, 4.2), (12.5, 2.2), "r", parent="pa", title="SyntaxError", sub="Cannot use import statement outside a module"),
    ent("pb", "layer", (8.5, 0), (15, 13), "n", title="projet B : \"type\": \"module\"",
        detail="Avec `\"type\": \"module\"`, Node lit les `.js` du projet comme des modules ES."),
    ent("pkgb", "node", (0, -4.2), (12.5, 2.2), "n", parent="pb", title="package.json", sub="\"type\": \"module\""),
    ent("fb", "node", (0, 0), (12.5, 2.2), "y", parent="pb", title="index.js", sub="const { ajouter } = require(\"./calc.cjs\")"),
    ent("eb", "node", (0, 4.2), (12.5, 2.2), "r", parent="pb", title="ReferenceError", sub="require is not defined in ES module scope"),
    # ---- integres : un fichier à vous (chemin) et les modules livrés avec Node (préfixe node:)
    ent("zp", "layer", (-7, 0), (12, 11), "y", title="vos fichiers",
        detail="Un de **vos** fichiers se désigne par son chemin : `./calc.js`."),
    ent("ii", "node", (0, -2.6), (9.5, 2.4), "y", parent="zp", title="index.js", sub="importe calc.js, node:os, node:fs"),
    ent("ic", "node", (0, 2.6), (7, 2.2), "y", parent="zp", title="calc.js", sub="\"./calc.js\""),
    ent("zn", "layer", (7.5, 0), (10, 11), "g", title="livrés avec Node.js",
        detail="Les **modules intégrés** sont livrés avec Node : rien à installer, le préfixe `node:` les désigne."),
    ent("ios", "node", (0, -3.4), (7, 2.2), "b", parent="zn", title="node:os", sub="le système"),
    ent("ifs", "node", (0, 0), (7, 2.2), "b", parent="zn", title="node:fs", sub="les fichiers"),
    ent("ipa", "node", (0, 3.4), (7, 2.2), "b", parent="zn", title="node:path", sub="les chemins"),
]

steps = [
    {
        "id": "why", "label": "Pourquoi", "title": "Charger un autre fichier : la page HTML, ou le fichier lui-même",
        "body": ["Dans le navigateur, le HTML charge les scripts. Avec Node, il n'y a pas de page : un fichier importe l'autre."],
        "hud": [{"label": "ajouter", "value": "—"}],
        "show": ["nav", "html", "srv", "idx"],
        "script": [
            wait(700),
            scene(say="Dans le navigateur, la page **index.html** charge les scripts avec ses balises `<script>`.",
                  show=["calcw", "appw"], link=[L("html", "calcw"), L("html", "appw")], ms=500),
            send(["html", "calcw"], tone="b", label="<script>"),
            send(["html", "appw"], tone="b", label="<script>"),
            wait(900),
            scene(say="Avec Node, pas de page HTML. C'est **index.js** qui demande `calc.js`, avec `import`.",
                  show=["calc"], link=[L("idx", "calc")], ms=500),
            send(["idx", "calc"], tone="y", label="import { ajouter }", reply="ajouter"),
            scene(say="`calc.js` est un **module** : `ajouter` est **exportée**, donc publique. C'est son **API**.",
                  hud=[hud("ajouter", "exportée", "g")]),
            wait(900),
            scene(say="`arrondir` n'a pas d'`export` : elle reste **privée**, `index.js` ne peut pas l'importer.",
                  show=["priv"], link=[L("calc", "priv", dashed=True)]),
            wait(2400),
        ],
    },
    {
        "id": "systems", "label": "ES et CommonJS", "title": "Le même découpage, en modules ES et en CommonJS",
        "body": ["Deux systèmes : à gauche le standard du langage, à droite l'ancien système de Node."],
        "hud": [{"label": "modules ES", "value": "—"}, {"label": "CommonJS", "value": "—"}],
        "show": ["esm", "esi", "esc", "cjs", "cji", "cjc"],
        "links": [L("esi", "esc"), L("cji", "cjc")],
        "script": [
            wait(700),
            scene(say="Modules ES : `calc.js` **exporte** avec `export`, `index.js` **importe** avec `import … from`.",
                  hud=[hud("modules ES", "import / export", "y")]),
            send(["esi", "esc"], tone="y", label="import", reply="ajouter"),
            wait(800),
            scene(say="CommonJS : `calc.cjs` **exporte** en remplissant `module.exports`, `index.cjs` **importe** avec `require`.",
                  hud=[hud("CommonJS", "require / module.exports", "y")]),
            send(["cji", "cjc"], tone="y", label="require", reply="ajouter"),
            scene(say="Dans les deux cas, `index` reçoit la même fonction `ajouter`. Seule la syntaxe change.",
                  hud=[hud("modules ES", "ajouter", "g"), hud("CommonJS", "ajouter", "g")]),
            wait(2400),
        ],
    },
    {
        "id": "type", "label": "\"type\"", "title": "Le champ \"type\" décide du système de chaque .js",
        "body": ["Deux projets, chacun avec un fichier écrit dans l'autre système : Node refuse les deux."],
        "hud": [{"label": "projet A", "value": "?"}, {"label": "projet B", "value": "?"}],
        "show": ["pa", "pkga", "fa", "pb", "pkgb", "fb"],
        "links": [L("pkga", "fa"), L("pkgb", "fb")],
        "script": [
            wait(700),
            scene(say="Projet A, créé avec `npm init -y` : `\"type\": \"commonjs\"`. Son `index.js` utilise `import`.",
                  show=["ea"], link=[L("fa", "ea")], ms=500, hud=[hud("projet A", "erreur", "r")]),
            send(["pkga", "fa", "ea"], tone="r", label="lu en CommonJS"),
            wait(900),
            scene(say="Projet B, en `\"type\": \"module\"` : son `index.js` utilise `require`.",
                  show=["eb"], link=[L("fb", "eb")], ms=500, hud=[hud("projet B", "erreur", "r")]),
            send(["pkgb", "fb", "eb"], tone="r", label="lu en module ES"),
            wait(1200),
            scene(say="Projet A : tu passes `\"type\"` à `\"module\"`. `import` marche, `node index.js` affiche 5.",
                  hide=["ea"], set=[{"id": "pkga", "sub": "\"type\": \"module\"", "tone": "g"}],
                  hud=[hud("projet A", "5", "g")]),
            wait(1000),
            scene(say="Projet B : tu renommes `index.js` en `index.cjs`. L'extension `.cjs` force le CommonJS pour ce seul fichier : il affiche 5.",
                  hide=["eb"], set=[{"id": "fb", "title": "index.cjs", "tone": "g"}],
                  hud=[hud("projet B", "5", "g")]),
            wait(2400),
        ],
    },
    {
        "id": "integres", "label": "node:", "title": "Vos fichiers par un chemin, ceux de Node par node:",
        "body": ["`node:os`, `node:fs`, `node:path` : livrés avec Node, rien à installer."],
        "hud": [{"label": "\"./calc.js\"", "value": "—"}, {"label": "import os", "value": "—"}, {"label": "{ readdirSync }", "value": "—"}],
        "show": ["ii", "zp", "ic", "zn", "ios", "ifs", "ipa"],
        "links": [L("ii", "ic"), L("ii", "ios"), L("ii", "ifs")],
        "script": [
            wait(700),
            send(["ii", "ic"], tone="y", label="\"./calc.js\"", reply="ajouter"),
            scene(say="Un de tes fichiers : Node le trouve par son **chemin**, et `calc.js` rend la fonction `ajouter`.",
                  hud=[hud("\"./calc.js\"", "un chemin", "y")]),
            wait(500),
            send(["ii", "ios"], tone="b", label="\"node:os\"", reply="os"),
            scene(say="Un module de Node : `node:` remplace le chemin. `import os`, sans accolades, prend l'**export par défaut**, sous le nom de ton choix.",
                  hud=[hud("import os", "export par défaut", "b")]),
            wait(700),
            send(["ii", "ifs"], tone="b", label="{ readdirSync }", reply="readdirSync"),
            scene(say="`import { readdirSync } from \"node:fs\"`, entre accolades : un **export nommé**, sous son nom exact.",
                  hud=[hud("{ readdirSync }", "export nommé", "b")]),
            wait(2400),
        ],
    },
]

lesson = {"format": "bl-scenes/0.3", "id": "node-modules-2d", "title": "Les modules",
          "lang": "fr", "kit": "plan",
          "legend": [{"tone": "y", "label": "fichier JavaScript"}, {"tone": "b", "label": "HTML, module Node"},
                     {"tone": "n", "label": "privé"}, {"tone": "r", "label": "erreur"}],
          "entities": ents, "steps": steps}
flat_hosts(lesson)
write(lesson, *outputs(HERE, "modules-2d.scene.json", "node-modules-2d"))
