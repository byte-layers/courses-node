"""Scènes du bit « La boucle d'événements » (courses-node/node-async), kit Feuilleté.

Exemple du bit : lire data/emprunts.csv sans bloquer, d'abord avec un callback, puis avec await ; un minuteur
retardé par une boucle de calcul ; une promesse affichée faute d'await.

Dessin, une règle par sorte (le même pour toute la stack « Node.js : premiers pas ») :
- V8 = un bloc pervenche (v, JS) : la pile d'exécution, là où le code tourne, une chose à la fois ;
- les API de Node = un bloc bleu (b) : elles confient le travail au système (disque, réseau, minuteurs) ;
- le disque = un cylindre neutre (n) au fond ;
- la file des callbacks = un plateau neutre (n) devant V8 : ce qui est prêt et attend son tour ; un callback qui
  attend = un petit bloc fichier jaune (y) posé dessus ;
- ce qui attend est estompé (dim) ; ce qui est en retard est rose (r).
Lecture : V8 à gauche, les API au milieu, le disque au fond à droite ; la file devant, entre les deux, pour
dessiner la boucle : V8 délègue, les API rangent le callback dans la file, la boucle le rend à V8.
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


def out(t):
    return {"do": "output", "text": t}


def line(n):
    return {"do": "line", "n": n}


ents = [
    {"id": "v8", "kind": "node", "at": G(-7, -1), "tone": "v", "title": "V8", "sub": "pile d'exécution", "icon": "JS",
     "detail": "**V8** exécute ton code, une instruction à la fois, sur **un seul fil** (*thread*). Tant qu'il est occupé, rien d'autre ne s'exécute."},
    {"id": "api", "kind": "node", "at": G(3, -1), "tone": "b", "title": "API de Node", "sub": "libuv",
     "detail": "Les **API de Node** confient le travail lent au système (lire le disque, attendre le réseau, compter le temps) grâce à la bibliothèque **libuv**, et préviennent quand c'est fini."},
    {"id": "disk", "kind": "store", "at": G(9, -10), "tone": "n", "title": "disque",
     "detail": "Le disque, ou le réseau : des opérations des milliers de fois plus lentes qu'un calcul."},
    {"id": "queue", "kind": "layer", "at": G(-2, 8), "size": [4.4, 4.4, 0.45], "tone": "n", "title": "file des callbacks",
     "detail": "La **file d'attente** : les fonctions prêtes à s'exécuter. La **boucle d'événements** en donne une à V8 chaque fois que la pile est vide."},
    {"id": "cb", "kind": "file", "in": "queue", "at": rel(0, 0, 0.45), "size": [1.4, 1.4, 0.4], "tone": "y",
     "title": "callback", "detail": "La fonction donnée à `readFile` : elle attend son tour."},
    {"id": "timer", "kind": "file", "in": "queue", "at": rel(0, 0, 0.45), "size": [1.4, 1.4, 0.4], "tone": "y",
     "title": "minuteur", "detail": "La fonction du `setTimeout`, prête à 100 ms."},
]
BASE = ["v8", "api", "disk", "queue"]
LINKS = [L("v8", "api"), L("api", "disk"), L("api", "queue"), L("queue", "v8")]
TERM = {"kind": "terminal", "title": "léa@pc — bash", "prompt": "léa@pc", "cwd": "~/biblio"}
steps = []

# ---------- 1. le callback
steps.append({
    "id": "callback", "label": "Callback", "title": "readFile délègue la lecture, et le code continue",
    "body": ["V8 ne lit pas le disque : il demande aux API de Node, passe à la ligne suivante, et le callback revient par la file."],
    "labels": "left", "show": BASE, "links": LINKS,
    "hud": [{"label": "pile", "value": "cb.js"}],
    "widgets": [{"kind": "editor", "title": "cb.js", "lang": "js",
                 "lines": ["import { readFile } from \"node:fs\";", "console.log(\"1. avant\");", "readFile(\"data/emprunts.csv\", \"utf8\",",
                           "  (err, texte) => {", "    console.log(\"3. lu :\", texte.length);", "  });",
                           "console.log(\"2. après\");"]}, TERM],
    "script": [
        wait(600), line(2), out("1. avant"),
        line(3),
        send(["v8", "api", "disk"], label="readFile",
             explain=["Ligne 3 : V8 appelle `readFile` et lui donne une fonction, le **callback**.",
                      "Les API de Node confient la lecture au système. V8 n'attend pas."]),
        line(7), out("2. après"),
        scene(say="V8 passe déjà à la ligne 7 : `2. après` s'écrit **avant** que le fichier soit lu.",
              set=[{"id": "disk", "label": "lecture en cours…"}]),
        scene(say="Le script est fini : la **pile est vide**. Node ne s'arrête pas, une lecture est en cours.",
              set=[{"id": "v8", "dim": True}], hud=[hud("pile", "vide", "n")]),
        send(["disk", "api"], tone="n", label="contenu",
             explain=["Le disque a fini : le contenu revient aux API de Node."]),
        scene(say="Les API rangent le callback dans la **file**, avec le texte lu.", show=["cb"],
              set=[{"id": "disk", "label": None}]),
        send(["queue", "v8"], tone="y", label="callback",
             explain=["La **boucle d'événements** voit la pile vide : elle donne le callback à V8."]),
        scene(say="V8 exécute le callback : `3. lu : 50`.", hide=["cb"], set=[{"id": "v8", "dim": False}],
              hud=[hud("pile", "callback", "y")]),
        line(5), out("3. lu : 50"), line(0), wait(2400),
    ],
})

# ---------- 2. async, await
steps.append({
    "id": "await", "label": "async, await", "title": "await met la fonction en pause, pas Node",
    "body": ["`await` attend une promesse : la fonction s'arrête là et reprendra au retour ; le reste du programme continue."],
    "labels": "left", "show": BASE, "links": LINKS,
    "hud": [{"label": "charger()", "value": "—"}],
    "widgets": [{"kind": "editor", "title": "await.js", "lang": "js",
                 "lines": ["import { readFile } from \"node:fs/promises\";", "",
                           "async function charger() {",
                           "  const texte = await readFile(\"data/emprunts.csv\", \"utf8\");",
                           "  console.log(\"lu :\", texte.length);", "}", "", "charger();",
                           "console.log(\"chargement lancé\");"]}, TERM],
    "script": [
        wait(600), line(8),
        send(["v8", "api", "disk"], label="readFile",
             explain=["`charger()` démarre ; `readFile` de `node:fs/promises` rend une **promesse** et délègue la lecture.",
                      "Les API de Node confient la lecture au système."]),
        line(4),
        scene(say="`await` met **la fonction** `charger` en pause, à cette ligne. Pas tout Node.",
              hud=[hud("charger()", "en pause", "y")]),
        line(9), out("chargement lancé"),
        scene(say="La ligne d'après l'appel s'exécute : `chargement lancé` s'écrit d'abord.",
              set=[{"id": "disk", "label": "lecture en cours…"}]),
        send(["disk", "api", "queue"], tone="n", label="contenu",
             explain=["Le fichier est lu.", "La promesse est **tenue** : la suite de `charger` va dans la file."]),
        send(["queue", "v8"], tone="y", label="reprise",
             explain=["Pile vide : la boucle rend la main à `charger`, juste après l'`await`."]),
        scene(say="La fonction **reprend** avec le texte : c'est le même mécanisme que le callback, écrit de haut en bas.",
              set=[{"id": "disk", "label": None}], hud=[hud("charger()", "reprend", "g")]),
        line(5), out("lu : 50"), line(0), wait(2400),
    ],
})

# ---------- 3. ce qui bloque
steps.append({
    "id": "bloque", "label": "Ce qui bloque", "title": "Une boucle de calcul bloque tout, même un minuteur",
    "body": ["Le minuteur est prêt à 100 ms, mais V8 est occupé deux secondes : le callback attend dans la file."],
    "labels": "left", "show": ["v8", "api", "queue"], "links": [L("v8", "api"), L("api", "queue"), L("queue", "v8")],
    "hud": [{"label": "temps", "value": "0 ms"}, {"label": "minuteur", "value": "prévu à 100 ms"}],
    "widgets": [{"kind": "editor", "title": "bloque.js", "lang": "js",
                 "lines": ["const debut = Date.now();", "setTimeout(() => console.log(\"appelé à\",",
                           "  Date.now() - debut, \"ms\"), 100);", "while (Date.now() - debut < 2000) {}",
                           "console.log(\"boucle finie à\", Date.now() - debut, \"ms\");"]}, TERM],
    "script": [
        wait(600), line(2),
        send(["v8", "api"], label="setTimeout 100 ms",
             explain=["`setTimeout` confie un minuteur de 100 ms aux API de Node."]),
        line(4),
        scene(say="Ligne 4 : une boucle `while` qui calcule pendant **2 secondes**. V8 est occupé.",
              set=[{"id": "v8", "label": "occupé : while", "tone": "r"}], hud=[hud("temps", "50 ms")]),
        scene(say="À 100 ms, le minuteur est prêt : son callback entre dans la file…", show=["timer"],
              hud=[hud("temps", "100 ms"), hud("minuteur", "prêt, attend", "y")]),
        scene(say="… et il **attend** : la boucle d'événements ne donne rien à V8 tant que la pile n'est pas vide.",
              set=[{"id": "timer", "tone": "r"}], hud=[hud("temps", "1 500 ms", "r")]),
        line(5), out("boucle finie à 2000 ms"),
        scene(set=[{"id": "v8", "label": None, "tone": "v"}], hud=[hud("temps", "2 000 ms", None)], ms=400),
        send(["queue", "v8"], tone="r", label="minuteur",
             explain=["La pile se vide enfin : le minuteur passe, avec presque deux secondes de retard."]),
        scene(say="`readFileSync` ou un gros calcul font pareil : **tant qu'ils tournent, rien d'autre ne répond**.",
              hide=["timer"], hud=[hud("minuteur", "appelé à 2002 ms", "r")]),
        out("appelé à 2002 ms"), line(0), wait(2600),
    ],
})

# ---------- 4. l'await oublié
steps.append({
    "id": "oubli", "label": "await oublié", "title": "Sans await, on obtient la promesse, pas la valeur",
    "body": ["Une fonction asynchrone rend une promesse tout de suite ; sans `await`, la variable contient cette promesse."],
    "labels": "left", "show": BASE, "links": LINKS,
    "hud": [{"label": "texte", "value": "?"}],
    "widgets": [{"kind": "editor", "title": "oubli.js", "lang": "js",
                 "lines": ["import { readFile } from \"node:fs/promises\";", "",
                           "const texte = readFile(\"data/emprunts.csv\", \"utf8\");",
                           "console.log(texte);"]}, TERM],
    "script": [
        wait(600), line(3),
        send(["v8", "api", "disk"], label="readFile",
             explain=["`readFile` délègue la lecture et rend **tout de suite** une promesse.",
                      "Le disque commence à lire."]),
        scene(say="Sans `await`, `texte` reçoit la promesse elle-même, pas encore le contenu.",
              hud=[hud("texte", "promesse", "r")]),
        line(4), out("Promise { <pending> }"),
        scene(say="`<pending>` : « en attente ». Le correctif : `const texte = await readFile(…)`, dans un module ES ou une fonction `async`.",
              set=[{"id": "v8", "label": "await manquant"}]),
        line(0), wait(2600),
    ],
})

lesson = {
    "format": "bl-scenes/0.3", "id": "node-async", "title": "La boucle d'événements", "lang": "fr", "kit": "feuillete",
    "legend": [{"tone": "v", "label": "V8, ton code"}, {"tone": "b", "label": "API de Node"},
               {"tone": "y", "label": "callback qui attend"}, {"tone": "r", "label": "bloqué, en retard"}],
    "entities": ents, "steps": steps,
}
flat_hosts(lesson)
write(lesson, *outputs(HERE, "event-loop.scene.json", "node-async"))
