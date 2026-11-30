"""Scènes du bit « L'environnement Node.js » (courses-node/node-environment), kit Feuilleté.

Exemple du bit : un premier script, bonjour.js, puis salut.js qui lit un prénom et un nom sur la ligne de commande.

Dessin, une règle par sorte (le même pour toute la stack « Node.js : premiers pas ») :
- vous = un acteur devant ; le terminal = un bloc encre (i, >_) devant, là où l'on tape ;
- Node.js = un socle vert (g, plateau aplati par flat_hosts : on vise V8, jamais le socle) qui porte ce qui tourne dedans : le moteur JavaScript V8 (v, JS) et les API de Node
  (b) ; comme dans les schémas habituels : la machine = moteur JS + API de Node, sans DOM ;
- un fichier de code = un bloc fichier jaune (y) ; une valeur reçue (un argument) = un bloc fichier bleu (b) ;
- ce qui n'existe pas dans Node (window, document) = rose (r), estompé.
Lecture de bas en haut : vous et le terminal devant (sy 8), Node derrière (sy -2).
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


def out(t, as_=None):
    d = {"do": "output", "text": t}
    if as_:
        d["as"] = as_
    return d


PROMPT = {"do": "prompt"}

ents = [
    {"id": "vous", "kind": "actor", "at": G(-9, 9), "label": "vous"},
    {"id": "term", "kind": "node", "at": G(-4, 8), "tone": "i", "title": "terminal", "icon": ">_",
     "detail": "Le **terminal** : on y tape des commandes, comme `node`, et on y lit ce qu'elles affichent."},
    {"id": "node", "kind": "layer", "at": G(4, -2), "size": [5.4, 5.4, 0.55], "tone": "g", "title": "Node.js",
     "detail": "**Node.js** est un programme : il contient un moteur JavaScript et des API pour parler au système."},
    {"id": "v8", "kind": "node", "in": "node", "at": rel(-2.4, 1.2), "tone": "v", "title": "V8", "icon": "JS",
     "detail": "**V8**, le moteur JavaScript de Chrome : il exécute le langage (variables, fonctions, tableaux)."},
    {"id": "api", "kind": "node", "in": "node", "at": rel(2.4, -1.2), "tone": "b", "title": "API de Node",
     "sub": "process, fs, fetch…",
     "detail": "Les **API de Node** : lire les arguments (`process`), les fichiers (`fs`), le réseau (`fetch`). Pas de page, donc pas de `document`."},
    {"id": "file", "kind": "file", "at": G(9, 8), "tone": "y", "title": "bonjour.js",
     "detail": "Un **script** : un fichier de texte qui contient du JavaScript."},
    {"id": "dom", "kind": "program", "at": G(13, 9), "tone": "r", "title": "window, document",
     "detail": "`window` et `document` viennent du **navigateur** : ils représentent l'onglet et la page. Node n'a ni onglet ni page."},
    # argv
    {"id": "a0", "kind": "file", "at": G(-7, -15), "size": [1.8, 1.8, 0.45], "tone": "n", "title": "argv[0]",
     "label": "…/bin/node", "detail": "Le premier élément : le chemin du programme `node` lui-même."},
    {"id": "a1", "kind": "file", "at": G(-2.4, -15), "size": [1.8, 1.8, 0.45], "tone": "n", "title": "argv[1]",
     "label": "…/salut.js", "detail": "Le deuxième : le chemin complet du script lancé."},
    {"id": "a2", "kind": "file", "at": G(2.2, -15), "size": [1.8, 1.8, 0.45], "tone": "b", "title": "argv[2]",
     "label": "\"Léa\"", "detail": "Les suivants : ce que tu as tapé après le nom du script, toujours sous forme de **texte**."},
    {"id": "a3", "kind": "file", "at": G(6.8, -15), "size": [1.8, 1.8, 0.45], "tone": "b", "title": "argv[3]",
     "label": "\"Martin\""},
]

BASE = ["vous", "term", "node", "v8", "api"]
TERM = {"kind": "terminal", "title": "léa@pc — bash", "prompt": "léa@pc", "cwd": "~/projet"}
steps = []

# ---------- 1. le REPL
steps.append({
    "id": "repl", "label": "Le REPL", "title": "node sans fichier : le REPL lit, évalue, affiche",
    "body": ["`node` tapé seul ouvre le **REPL** : chaque ligne est exécutée tout de suite par V8."],
    "labels": "left", "show": BASE, "links": [L("vous", "term"), L("term", "v8")],
    "widgets": [{"kind": "console", "title": "node (REPL)"}],
    "script": [
        wait(700),
        scene(say="Tu tapes `node`, sans nom de fichier : Node démarre et affiche son invite `>`.",
              set=[{"id": "term", "label": "Welcome to Node.js v24"}]),
        typ("2 + 3"),
        send(["term", "v8"], label="2 + 3", reply="5", tone="b",
             explain=["La ligne part vers **V8**, le moteur JavaScript de Node.",
                      "V8 l'évalue et renvoie le résultat : `5`."]),
        out("5", "result"),
        typ("\"Node \" + process.version"),
        send(["term", "v8", "api"], label="process.version", reply="'Node v24.18.0'", tone="y",
             explain=["Une nouvelle ligne, qui demande `process.version`.",
                      "`process` vient des **API de Node** : il décrit le programme en cours.",
                      "La réponse revient : la version de Node."]),
        out("'Node v24.18.0'", "result"),
        scene(say="Lire, évaluer, afficher, recommencer : *Read, Eval, Print, Loop*. `.exit` ou Ctrl+D pour quitter.",
              set=[{"id": "term", "label": ".exit pour quitter"}]),
        wait(2400),
    ],
})

# ---------- 2. un fichier
steps.append({
    "id": "fichier", "label": "Un fichier", "title": "node bonjour.js : le fichier est lu, exécuté, puis Node s'arrête",
    "body": ["Avec un nom de fichier, Node exécute le script de la première à la dernière ligne, puis rend la main."],
    "labels": "left", "show": BASE + ["file"],
    "links": [L("vous", "term"), L("term", "v8"), L("file", "v8", dashed=True)],
    "widgets": [{"kind": "editor", "title": "bonjour.js", "lang": "js",
                 "lines": ["console.log(\"Bonjour depuis Node.js !\");",
                           "console.log(\"Version :\", process.version);"]}, TERM],
    "script": [
        wait(600), typ("node bonjour.js"),
        send(["term", "v8"], label="node bonjour.js",
             explain=["Tu tapes `node bonjour.js` : le terminal lance le programme `node` avec ce fichier."]),
        {"do": "line", "n": 1},
        send(["file", "v8"], kind="read", tone="y", label="ligne 1",
             explain=["Node lit le fichier, et V8 exécute la ligne 1."]),
        out("Bonjour depuis Node.js !"),
        {"do": "line", "n": 2},
        send(["file", "v8", "api"], kind="read", tone="y", label="ligne 2",
             explain=["Puis la ligne 2…", "… qui lit `process.version` dans les API de Node."]),
        out("Version : v24.18.0"),
        {"do": "line", "n": 0},
        scene(say="Plus rien à exécuter : **Node s'arrête**, et le terminal affiche de nouveau son invite.",
              set=[{"id": "node", "dim": True}, {"id": "v8", "dim": True}, {"id": "api", "dim": True}]),
        PROMPT, wait(2400),
    ],
})

# ---------- 3. pas de window
steps.append({
    "id": "globales", "label": "Les globales", "title": "Pas de window ni de document : process à la place",
    "body": ["Node a les globales du langage (`console`, `setTimeout`, `fetch`) et les siennes, comme `process`. Pas celles de la page."],
    "labels": "left", "show": BASE + [{"id": "dom", "dim": True}],
    "links": [L("vous", "term"), L("term", "v8"), L("v8", "api")],
    "hud": [{"label": "window", "value": "?"}, {"label": "process", "value": "?"}],
    "widgets": [{"kind": "console", "title": "node (REPL)"}],
    "script": [
        wait(700), typ("typeof window"),
        send(["term", "v8"], label="typeof window", reply="'undefined'", tone="n",
             explain=["Tu demandes le type de `window`.", "V8 ne le trouve nulle part : `'undefined'`."]),
        out("'undefined'", "result"),
        scene(say="`window` n'existe pas : il n'y a pas d'onglet à représenter.", hud=[hud("window", "absent", "r")]),
        typ("typeof process"),
        send(["term", "v8", "api"], label="typeof process", reply="'object'", tone="b",
             explain=["Puis le type de `process`.", "Il vient des API de Node.", "C'est un objet : `'object'`."]),
        out("'object'", "result"),
        scene(say="`process` décrit le programme en cours : sa version, son dossier, ses arguments.",
              hud=[hud("process", "objet", "g")]),
        typ("document.title"),
        out("Uncaught ReferenceError: document is not defined", "error"),
        scene(say="Le code qui touche à la page (`document`) échoue dans Node : il se teste dans un navigateur.",
              set=[{"id": "dom", "dim": False}]),
        wait(2600),
    ],
})

# ---------- 4. process.argv
steps.append({
    "id": "argv", "label": "process.argv", "title": "process.argv : les mots tapés après le nom du script",
    "body": ["`process.argv` est un tableau de textes : le chemin de `node`, celui du script, puis tes arguments."],
    "labels": "left", "show": ["vous", "term", "node", "v8", "api"],
    "links": [L("vous", "term"), L("term", "v8")],
    "widgets": [TERM],
    "script": [
        wait(600), typ("node salut.js Léa Martin"),
        send(["term", "v8"], label="node salut.js Léa Martin",
             explain=["Tu lances `salut.js` en tapant deux mots de plus : `Léa` et `Martin`."]),
        scene(say="Node range toute la ligne dans **`process.argv`** : d'abord le chemin de `node`, puis celui du script.",
              show=["a0", "a1"], link=[L("api", "a0"), L("api", "a1")], ms=800),
        scene(say="Ensuite tes arguments, dans l'ordre, **toujours en texte** : `\"Léa\"`, `\"Martin\"`.",
              show=["a2", "a3"], link=[L("api", "a2"), L("api", "a3")], ms=800),
        wait(900),
        scene(say="`process.argv.slice(2)` garde ce qui t'intéresse : à partir de l'indice 2.",
              set=[{"id": "a0", "dim": True}, {"id": "a1", "dim": True},
                   {"id": "a2", "tone": "g"}, {"id": "a3", "tone": "g"}]),
        out("Bonjour Léa Martin !"), PROMPT, wait(2400),
    ],
})

# ---------- 5. process.exit et le code de sortie
steps.append({
    "id": "exit", "label": "Code de sortie", "title": "process.exit(1) : le script s'arrête et dit qu'il a échoué",
    "body": ["Un programme qui se termine rend un **code de sortie** : 0 si tout va bien, un autre nombre en cas d'erreur."],
    "labels": "left", "show": BASE, "links": [L("vous", "term"), L("term", "v8")],
    "hud": [{"label": "code de sortie", "value": "—"}],
    "widgets": [TERM],
    "script": [
        wait(600), typ("node salut.js"),
        send(["term", "v8"], label="node salut.js", explain=["Tu lances `salut.js` sans arguments."]),
        out("Usage : node salut.js <prénom> <nom>"),
        scene(say="Le script voit qu'il manque deux mots : il affiche l'usage, puis appelle **`process.exit(1)`**.",
              set=[{"id": "node", "dim": True}, {"id": "v8", "dim": True}, {"id": "api", "dim": True}],
              hud=[hud("code de sortie", "1 : échec", "r")]),
        PROMPT, typ("echo $?"), out("1"),
        scene(say="`echo $?` affiche le code du dernier programme : `1`. Un script qui enchaîne les commandes le lit pour s'arrêter.",
              set=[{"id": "term", "label": "$? vaut 1"}]),
        PROMPT, typ("node salut.js Léa Martin"),
        scene(set=[{"id": "node", "dim": False}, {"id": "v8", "dim": False}, {"id": "api", "dim": False}],
              hud=[hud("code de sortie", "—", None)], ms=400),
        send(["term", "v8"], label="node salut.js Léa Martin", explain=["Avec ses deux arguments, cette fois."]),
        out("Bonjour Léa Martin !"),
        scene(say="Le script va jusqu'au bout : Node s'arrête avec le code `0`, le succès.",
              hud=[hud("code de sortie", "0 : succès", "g")]),
        PROMPT, typ("echo $?"), out("0"), wait(2400),
    ],
})

lesson = {
    "format": "bl-scenes/0.3", "id": "node-environment", "title": "L'environnement Node.js", "lang": "fr",
    "kit": "feuillete",
    "legend": [{"tone": "g", "label": "Node.js"}, {"tone": "v", "label": "moteur JavaScript"},
               {"tone": "b", "label": "API de Node, valeurs"}, {"tone": "r", "label": "absent de Node"}],
    "entities": ents, "steps": steps,
}
flat_hosts(lesson)
write(lesson, *outputs(HERE, "environment.scene.json", "node-environment"))
