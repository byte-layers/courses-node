"""Scènes du bit « TypeScript lancé par Node » (courses-node/node-typescript), kit Feuilleté.

Exemple du bit : emprunt.ts, un type Emprunt et une fonction annotée ; lancé par node, puis vérifié par tsc.

Dessin, une règle par sorte (le même pour toute la stack « Node.js : premiers pas ») :
- le terminal = un bloc encre (i, >_) devant ;
- un fichier de code = un bloc fichier jaune (y) ;
- Node.js = un socle vert (g, plateau aplati par flat_hosts) qui porte ce qui tourne dedans : l'effaceur de types (b, comme les API de Node) et V8
  (v, JS) ;
- tsc, le vérificateur de TypeScript, = un bloc programme neutre (n) à part : il ne fait pas partie de Node ;
- une erreur de type = rose (r) ; ce qui passe = vert (g).
Lecture de bas en haut : le terminal et le fichier devant (sy 8), Node au milieu (sy -2), tsc à droite.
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


def line(n):
    return {"do": "line", "n": n}


def edit(n, t):
    return {"do": "edit", "n": n, "text": t}


PROMPT = {"do": "prompt"}

ents = [
    {"id": "term", "kind": "node", "at": G(-8, 9), "tone": "i", "title": "terminal", "icon": ">_",
     "detail": "On y lance `node` et `tsc`."},
    {"id": "ts", "kind": "file", "at": G(-2, 8), "tone": "y", "title": "emprunt.ts",
     "detail": "Un fichier **TypeScript** : du JavaScript avec des annotations de types (`: string`, `type Emprunt = …`)."},
    {"id": "node", "kind": "layer", "at": G(2, -3), "size": [5.6, 5.6, 0.55], "tone": "g", "title": "Node.js 24",
     "detail": "Depuis Node 22.18 et 23.6, Node lance un fichier `.ts` simple sans réglage."},
    {"id": "strip", "kind": "node", "in": "node", "at": rel(-2.4, 1.2), "tone": "b", "title": "effaceur de types",
     "detail": "Node **efface** les annotations de types (il les remplace par des espaces) : il ne les **vérifie** pas."},
    {"id": "v8", "kind": "node", "in": "node", "at": rel(2.4, -1.2), "tone": "v", "title": "V8", "icon": "JS",
     "detail": "V8 reçoit du JavaScript ordinaire, comme pour un fichier `.js`."},
    {"id": "tsc", "kind": "program", "at": G(12, 8), "tone": "n", "title": "tsc", "note": "paquet typescript",
     "detail": "**`tsc`**, le compilateur de TypeScript, installé avec `npm install --save-dev typescript`. Avec `--noEmit`, il vérifie les types sans rien écrire."},
]
BASE = ["term", "ts", "node", "strip", "v8"]
TERM = {"kind": "terminal", "title": "léa@pc — bash", "prompt": "léa@pc", "cwd": "~/biblio"}
CODE = ["type Emprunt = { livre: string; jours: number };", "",
        "function statut(e: Emprunt): string {", "  return e.jours < 0 ? \"en retard\" : \"en cours\";", "}", "",
        "const dune: Emprunt = { livre: \"Dune\", jours: 21 };", "console.log(dune.livre, statut(dune));"]
steps = []

# ---------- 1. node lance le .ts
steps.append({
    "id": "lancer", "label": "node fichier.ts", "title": "Node 24 lance un fichier .ts directement",
    "body": ["Pas de compilation à part : `node emprunt.ts` efface les types et exécute le JavaScript qui reste."],
    "labels": "left", "show": BASE, "links": [L("term", "ts"), L("ts", "strip"), L("strip", "v8")],
    "widgets": [{"kind": "editor", "title": "emprunt.ts", "lang": "js", "lines": CODE}, TERM],
    "script": [
        wait(700), typ("node emprunt.ts"),
        send(["term", "ts"], label="node emprunt.ts", explain=["Tu lances le fichier `.ts` avec `node`, comme un `.js`."]),
        line(1),
        send(["ts", "strip"], kind="read", tone="y", label="TypeScript",
             explain=["Node voit l'extension `.ts` : il passe le fichier à son **effaceur de types**."]),
        scene(say="Le `type Emprunt` et les annotations `: string`, `: Emprunt` sont remplacés par des espaces.",
              set=[{"id": "strip", "label": "efface : type, : string…"}]),
        line(0),
        send(["strip", "v8"], tone="v", label="JavaScript",
             explain=["Il reste du JavaScript ordinaire, que V8 exécute."]),
        out("Dune en cours"),
        scene(say="Le résultat est celui du même code écrit en `.js` : les types n'ont rien changé à l'exécution.",
              set=[{"id": "v8", "label": "Dune en cours"}]),
        PROMPT, wait(2400),
    ],
})

# ---------- 2. effacés, pas vérifiés
steps.append({
    "id": "efface", "label": "Pas vérifiés", "title": "Effacés, pas vérifiés : une erreur de type passe",
    "body": ["Node ne lit pas les types : une valeur du mauvais type s'exécute sans un mot."],
    "labels": "left", "show": BASE, "links": [L("term", "ts"), L("ts", "strip"), L("strip", "v8")],
    "hud": [{"label": "erreur de type", "value": "non signalée"}],
    "widgets": [{"kind": "editor", "title": "emprunt.ts", "lang": "js", "lines": CODE}, TERM],
    "script": [
        wait(700), line(7),
        edit(7, "const dune: Emprunt = { livre: \"Dune\", jours: \"21\" };"),
        scene(say="Tu écris `jours: \"21\"`, un texte, alors que le type `Emprunt` demande un nombre.",
              set=[{"id": "ts", "tone": "r", "label": "jours : un texte"}], hud=[hud("erreur de type", "non signalée", "r")]),
        typ("node emprunt.ts"),
        send(["ts", "strip", "v8"], kind="read", tone="r", label="efface, exécute",
             explain=["Node efface les types…", "… et exécute : il n'a jamais comparé `\"21\"` au type `number`."]),
        out("Dune en cours"),
        scene(say="Aucune erreur : `\"21\" < 0` vaut `false` en JavaScript. Le bug passe, et sortira plus tard, ailleurs.",
              set=[{"id": "v8", "label": "aucune erreur"}]),
        line(0), PROMPT, wait(2600),
    ],
})

# ---------- 3. tsc vérifie
steps.append({
    "id": "tsc", "label": "tsc --noEmit", "title": "tsc --noEmit vérifie les types, sans rien exécuter",
    "body": ["La vérification est le travail de `tsc`, l'outil du paquet `typescript` : il lit les types et signale chaque incohérence."],
    "labels": "left", "show": ["term", {"id": "ts", "tone": "r", "label": "jours : un texte"}, "node", "strip", "v8", "tsc"],
    "links": [L("term", "ts"), L("ts", "strip"), L("strip", "v8"), L("ts", "tsc")],
    "hud": [{"label": "erreur de type", "value": "?"}],
    "widgets": [TERM],
    "script": [
        wait(700), typ("npx tsc --noEmit --types node emprunt.ts"),
        send(["ts", "tsc"], kind="read", tone="y", label="types",
             explain=["`tsc` lit le fichier et compare chaque valeur à son type ; `--noEmit` : il n'écrit aucun fichier."]),
        out("emprunt.ts(7,40): error TS2322:"), out("Type 'string' is not assignable to type 'number'."),
        scene(say="Ligne 7 : `tsc` signale le texte rangé dans un nombre, et rend un code de sortie **non nul**.",
              set=[{"id": "tsc", "label": "1 erreur", "tone": "r"}], hud=[hud("erreur de type", "TS2322", "r")]),
        scene(say="Tu remets le nombre `21`, et tu relances la même commande.", set=[{"id": "ts", "tone": "y", "label": None}]),
        send(["ts", "tsc"], kind="read", tone="g", label="types"),
        scene(say="Plus rien à signaler : `tsc` se tait et rend `0`. On le lance avant de livrer, ou dans un script npm.",
              set=[{"id": "tsc", "label": "0 erreur", "tone": "g"}], hud=[hud("erreur de type", "aucune", "g")]),
        PROMPT, wait(2400),
    ],
})

# ---------- 4. ce que Node refuse
steps.append({
    "id": "refus", "label": "Ce que Node refuse", "title": "enum, paramètres de constructeur : Node refuse",
    "body": ["Node sait seulement **effacer**. Ce qui demande de **générer** du JavaScript (un `enum`) est refusé au lancement."],
    "labels": "left", "show": BASE, "links": [L("term", "ts"), L("ts", "strip"), L("strip", "v8")],
    "widgets": [{"kind": "editor", "title": "statut.ts", "lang": "js",
                 "lines": ["enum Statut { EnCours, EnRetard }", "console.log(Statut.EnRetard);"]}, TERM],
    "script": [
        wait(700), line(1), typ("node statut.ts"),
        send(["ts", "strip"], kind="read", tone="y", label="enum",
             explain=["Un `enum` n'est pas qu'une annotation : il devient un vrai objet en JavaScript."]),
        scene(say="L'effaceur ne peut pas le remplacer par des espaces : il faudrait écrire du code à la place.",
              set=[{"id": "strip", "label": "ne sait pas générer", "tone": "r"}]),
        out("SyntaxError [ERR_UNSUPPORTED_TYPESCRIPT_SYNTAX]:"),
        out("TypeScript enum is not supported in strip-only mode"),
        scene(say="Même refus pour `constructor(public titre: string)` et pour `namespace`. À la place : une union de textes, des champs écrits.",
              set=[{"id": "ts", "label": "\"en-cours\" | \"en-retard\""}]),
        line(0), PROMPT, wait(2600),
    ],
})

lesson = {
    "format": "bl-scenes/0.3", "id": "node-typescript", "title": "TypeScript lancé par Node", "lang": "fr",
    "kit": "feuillete",
    "legend": [{"tone": "y", "label": "ton code"}, {"tone": "g", "label": "Node.js, passe"},
               {"tone": "n", "label": "tsc, hors de Node"}, {"tone": "r", "label": "erreur"}],
    "entities": ents, "steps": steps,
}
flat_hosts(lesson)
write(lesson, *outputs(HERE, "typescript.scene.json", "node-typescript"))
