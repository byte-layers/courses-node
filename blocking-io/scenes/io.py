"""Scènes du bit « Entrées-sorties bloquantes et non bloquantes » (courses-node/blocking-io), kit Feuilleté.

D'après le schéma req1 / req2 des tableaux Excalidraw de Boris (sessions Node 2409 et 2502, « blocking IO » contre
« NIO, async, mise à l'échelle ») : deux requêtes arrivent sur un serveur qui doit lire un fichier pour chacune.

Dessin, une règle par sorte :
- un client = un acteur, devant (en bas) ; il envoie la requête vers l'arrière ;
- le serveur = un bloc node pervenche (v), au milieu : c'est lui qui exécute le JavaScript ;
- libuv (la bibliothèque à qui Node confie les attentes) = un bloc program encre (i), derrière le serveur ;
- le disque = un store neutre (n), au fond ;
- un script = un bloc fichier jaune (y).
Couleurs : tout ce qui sert req1 est bleu (b), tout ce qui sert req2 est vert (g), paquets compris ; une attente subie
(le serveur bloqué) est rose (r) dans les encarts. Les durées sont des exemples : 100 ms pour lire un fichier.
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools" / "scenes"))
from paths import outputs
from scene_kit import flat_hosts, G, L, scene, send, wait, write, hud

ents = [
    {"id": "c1", "kind": "actor", "at": G(-9, 9), "label": "client de req1"},
    {"id": "c2", "kind": "actor", "at": G(1, 9), "label": "client de req2"},
    {"id": "srv", "kind": "node", "at": G(-4, 1), "tone": "v", "title": "serveur", "icon": "JS",
     "detail": "Le **serveur** : un programme qui reçoit des requêtes et y répond. Ici, pour répondre, il doit lire un fichier."},
    {"id": "uv", "kind": "program", "at": G(3, -4), "tone": "i", "title": "libuv",
     "detail": "**libuv** : une bibliothèque écrite en C, livrée avec Node.js. Node lui confie les attentes (fichiers, réseau) ; "
               "elle prévient quand le résultat est là."},
    {"id": "disk", "kind": "store", "at": G(8, -11), "tone": "n", "title": "fichiers", "sub": "disque",
     "detail": "Le **disque** : lire un fichier y prend des millisecondes, une éternité pour un processeur."},
    # étape « une E/S »
    {"id": "calc", "kind": "program", "at": G(-10, -6), "tone": "v", "title": "calcul", "label": "2 + 3"},
    # étape « code »
    {"id": "script", "kind": "file", "at": G(-3, 8), "tone": "y", "title": "lire.js"},
    {"id": "v8", "kind": "node", "at": G(-3, 0), "tone": "v", "title": "Node.js", "icon": "JS"},
    {"id": "txt", "kind": "store", "at": G(-3, -9), "tone": "n", "title": "livres.txt"},
]

steps = []

# ---------- 0. Une entrée-sortie : attendre quelqu'un d'autre
steps.append({
    "id": "io", "label": "Une E/S", "title": "Une entrée-sortie : le programme attend un autre que lui",
    "body": ["Calculer se compte en milliardièmes de seconde ; lire un fichier, de quelques microsecondes à des millisecondes ; le réseau, bien plus."],
    "hud": [{"label": "calcul", "value": "—"}, {"label": "lire un fichier", "value": "—"}, {"label": "appel réseau", "value": "—"}],
    "labels": "left",
    "show": ["srv", "calc", "disk"],
    "links": [L("srv", "calc"), L("srv", "disk")],
    "script": [
        wait(700),
        send(["srv", "calc"], tone="v", label="2 + 3", reply="5"),
        scene(say="Un **calcul** se fait dans le processeur : quelques milliardièmes de seconde.",
              hud=[hud("calcul", "≈ 0,000 001 ms", "g")]),
        wait(800),
        send(["srv", "disk"], tone="b", kind="read", label="lire", reply="contenu"),
        scene(say="Lire un fichier, interroger une base, appeler une API : c'est une **entrée-sortie** (E/S, en anglais *I/O*). "
                  "Le programme attend le disque ou le réseau.",
              hud=[hud("lire un fichier", "µs à ms", "r")]),
        wait(700),
        scene(say="Quelques microsecondes si le fichier est déjà en mémoire (le *cache*), des millisecondes sinon ; "
                  "sur le réseau, souvent des dizaines ou des centaines de millisecondes.",
              hud=[hud("appel réseau", "10 à 100+ ms", "r")]),
        wait(900),
        scene(say="Pendant cette attente, le processeur pourrait faire des millions de calculs. Que fait le serveur ?",
              set=[{"id": "srv", "label": "attend…"}]),
        wait(2200),
    ],
})

# ---------- 1. Bloquant
steps.append({
    "id": "blocking", "label": "Bloquant", "title": "Un serveur bloquant : req2 attend que req1 ait fini",
    "body": ["Le serveur lance la lecture et attend sans rien faire d'autre. Durées d'exemple : 100 ms par lecture."],
    "hud": [{"label": "serveur", "value": "libre"}, {"label": "req1", "value": "—"}, {"label": "req2", "value": "—"}],
    "labels": "left",
    "show": ["c1", "c2", "srv", "disk"],
    "links": [L("c1", "srv"), L("c2", "srv"), L("srv", "disk")],
    "script": [
        wait(700),
        send(["c1", "srv"], tone="b", label="req1"),
        scene(say="**req1** arrive : pour répondre, le serveur doit lire un fichier.",
              set=[{"id": "srv", "label": "traite req1"}]),
        send(["srv", "disk"], tone="b", kind="read", label="lire"),
        scene(say="Il lance la lecture, puis **attend** le disque, sans rien faire d'autre : il est **bloqué**.",
              set=[{"id": "srv", "label": "attend le disque…", "dim": True}], hud=[hud("serveur", "bloqué", "r")]),
        wait(500),
        send(["c2", "srv"], tone="g", label="req2"),
        scene(say="**req2** arrive pendant l'attente. Personne ne la prend : elle patiente.",
              set=[{"id": "c2", "label": "req2 patiente…"}]),
        wait(900),
        send(["disk", "srv", "c1"], tone="b", label="réponse"),
        scene(say="Le fichier est lu : req1 reçoit sa réponse, **100 ms** après son arrivée.",
              set=[{"id": "srv", "label": "traite req2", "dim": False}, {"id": "c1", "label": "servi"}],
              hud=[hud("req1", "100 ms", "b"), hud("serveur", "occupé", None)]),
        send(["srv", "disk"], tone="g", kind="read", label="lire"),
        scene(say="Alors seulement, req2 commence, et attend le disque à son tour.",
              set=[{"id": "srv", "label": "attend le disque…", "dim": True}], hud=[hud("serveur", "bloqué", "r")]),
        wait(900),
        send(["disk", "srv", "c2"], tone="g", label="réponse"),
        scene(say="req2 est servie après **200 ms** : 100 ms à patienter, puis sa propre lecture.",
              set=[{"id": "srv", "label": None, "dim": False}, {"id": "c2", "label": "servi"}],
              hud=[hud("req2", "200 ms", "r"), hud("serveur", "libre", None)]),
        wait(2400),
    ],
})

# ---------- 2. Non bloquant
steps.append({
    "id": "nonblocking", "label": "Non bloquant", "title": "Un serveur non bloquant : il passe à la requête suivante",
    "body": ["Node.js confie la lecture à libuv, avec une fonction à rappeler, et reste libre pour la suite."],
    "hud": [{"label": "serveur", "value": "libre"}, {"label": "req1", "value": "—"}, {"label": "req2", "value": "—"}],
    "labels": "left",
    "show": ["c1", "c2", "srv", "uv", "disk"],
    "links": [L("c1", "srv"), L("c2", "srv"), L("srv", "uv"), L("uv", "disk")],
    "script": [
        wait(700),
        send(["c1", "srv"], tone="b", label="req1"),
        send(["srv", "uv"], tone="b", label="lire + rappel"),
        scene(say="req1 arrive. Le serveur confie la lecture à **libuv**, avec une **fonction de rappel** (*callback*) : "
                  "« préviens-moi quand c'est lu ».",
              set=[{"id": "uv", "label": "lit pour req1"}], hud=[hud("serveur", "libre", "g")]),
        send(["uv", "disk"], tone="b", kind="read", label="lire"),
        send(["c2", "srv"], tone="g", label="req2"),
        scene(say="req2 arrive : le serveur est **libre**, il la prend tout de suite.",
              set=[{"id": "srv", "label": "prend req2"}]),
        send(["srv", "uv"], tone="g", label="lire + rappel"),
        send(["uv", "disk"], tone="g", kind="read", label="lire"),
        scene(say="Sa lecture part aussi : les deux attentes ont lieu **en même temps**, pendant que le serveur reste disponible.",
              set=[{"id": "srv", "label": None}, {"id": "uv", "label": "lit pour req1 et req2"}]),
        wait(700),
        send(["disk", "uv", "srv", "c1"], tone="b", label="réponse"),
        scene(say="Le premier fichier est lu : libuv prévient, le rappel de req1 s'exécute, réponse à **100 ms**.",
              set=[{"id": "c1", "label": "servi"}, {"id": "uv", "label": "lit pour req2"}], hud=[hud("req1", "100 ms", "b")]),
        send(["disk", "uv", "srv", "c2"], tone="g", label="réponse"),
        scene(say="Le second suit de près : req2 est servie vers **100 ms** elle aussi, au lieu de 200.",
              set=[{"id": "c2", "label": "servi"}, {"id": "uv", "label": None}], hud=[hud("req2", "≈ 100 ms", "g")]),
        wait(2600),
    ],
})

# ---------- 3. Dans le code : readFileSync, puis readFile
SYNC = ['import { readFileSync } from "node:fs";', "",
        'const texte = readFileSync("livres.txt", "utf8");',
        'console.log("Fichier lu :", texte.length);', "",
        'console.log("Fin du script");']
steps.append({
    "id": "code", "label": "Dans le code", "title": "readFileSync attend, readFile n'attend pas",
    "body": ["Le même fichier lu de deux façons : l'ordre des messages change."],
    "hud": [{"label": "lecture", "value": "—"}],
    "labels": "left",
    "show": ["script", "v8", "txt"],
    "links": [L("script", "v8"), L("v8", "txt")],
    "widgets": [{"kind": "editor", "title": "lire.js", "lang": "js", "lines": SYNC},
                {"kind": "terminal", "title": "terminal", "prompt": "$", "cwd": "~/byte-layers/node"}],
    "script": [
        wait(600),
        {"do": "type", "text": "node lire.js"},
        {"do": "line", "n": 3},
        send(["v8", "txt"], tone="b", kind="read", label="lire"),
        scene(say="`readFileSync` : le programme s'arrête sur cette ligne tant que le fichier n'est pas lu. **Sync** : synchrone.",
              set=[{"id": "v8", "label": "attend le fichier", "dim": True}], hud=[hud("lecture", "bloquante", "r")]),
        wait(700),
        send(["txt", "v8"], tone="b", label="contenu"),
        scene(set=[{"id": "v8", "label": None, "dim": False}], ms=300),
        {"do": "line", "n": 4},
        {"do": "output", "text": "Fichier lu : 24"},
        {"do": "line", "n": 6},
        {"do": "output", "text": "Fin du script"},
        wait(1100),
        {"do": "prompt"},
        {"do": "edit", "n": 1, "text": 'import { readFile } from "node:fs";'},
        {"do": "edit", "n": 3, "text": 'readFile("livres.txt", "utf8", (erreur, texte) => {'},
        {"do": "edit", "n": 4, "text": '  console.log("Fichier lu :", texte.length);'},
        {"do": "edit", "n": 5, "text": "});"},
        scene(say="`readFile` reçoit en plus une **fonction de rappel** : elle sera appelée quand le fichier sera lu.",
              hud=[hud("lecture", "non bloquante", "g")]),
        wait(900),
        {"do": "type", "text": "node lire.js"},
        {"do": "line", "n": 3},
        send(["v8", "txt"], tone="b", kind="read", label="lire"),
        scene(say="La lecture part, et le script **continue** sans attendre : `Fin du script` s'affiche d'abord.",
              set=[{"id": "v8", "label": "continue"}]),
        {"do": "line", "n": 6},
        {"do": "output", "text": "Fin du script"},
        wait(500),
        send(["txt", "v8"], tone="b", label="contenu"),
        {"do": "line", "n": 4},
        {"do": "output", "text": "Fichier lu : 24"},
        scene(say="Puis le fichier arrive, et le rappel s'exécute : son message vient **après**, alors que sa ligne est avant.",
              set=[{"id": "v8", "label": "exécute le rappel"}]),
        {"do": "prompt"},
        wait(2400),
    ],
})

# ---------- 4. Ce qui bloque quand même : un long calcul
steps.append({
    "id": "cpu", "label": "Le calcul", "title": "Ce qui bloque quand même : un long calcul",
    "body": ["Node.js exécute votre JavaScript sur un seul fil : il sait confier une attente, pas un calcul."],
    "hud": [{"label": "serveur", "value": "libre"}, {"label": "req1", "value": "—"}, {"label": "req2", "value": "—"}],
    "labels": "left",
    "show": ["c1", "c2", "srv", "uv", "disk"],
    "links": [L("c1", "srv"), L("c2", "srv"), L("srv", "uv"), L("uv", "disk")],
    "script": [
        wait(700),
        send(["c1", "srv"], tone="b", label="req1"),
        scene(say="req1 ne lit rien : elle demande un **long calcul**, deux secondes de processeur.",
              set=[{"id": "srv", "label": "calcule pour req1…"}], hud=[hud("serveur", "occupé à calculer", "r")]),
        wait(500),
        send(["c2", "srv"], tone="g", label="req2"),
        scene(say="req2 arrive. Le calcul tourne dans le serveur lui-même, sur son **unique fil** (*thread*) : req2 patiente.",
              set=[{"id": "c2", "label": "req2 patiente…"}]),
        wait(1000),
        send(["srv", "c1"], tone="b", label="résultat"),
        scene(say="req1 a son résultat après 2 s ; libuv n'y pouvait rien : il n'y avait rien à attendre, seulement à calculer.",
              set=[{"id": "c1", "label": "servi"}, {"id": "srv", "label": "prend req2"}],
              hud=[hud("req1", "2 s", "b"), hud("serveur", "libre", None)]),
        send(["srv", "uv", "disk"], tone="g", kind="read", label="lire", reply="contenu"),
        send(["srv", "c2"], tone="g", label="réponse"),
        scene(say="req2, une simple lecture, arrive après **2,1 s**. Un calcul lourd se confie à un autre fil ou à un autre programme.",
              set=[{"id": "c2", "label": "servi"}, {"id": "srv", "label": None}], hud=[hud("req2", "2,1 s", "r")]),
        wait(2600),
    ],
})

lesson = {
    "format": "bl-scenes/0.3", "id": "blocking-io", "title": "Entrées-sorties bloquantes et non bloquantes", "lang": "fr",
    "kit": "feuillete",
    "legend": [{"tone": "b", "label": "req1"}, {"tone": "g", "label": "req2"}, {"tone": "v", "label": "serveur (JavaScript)"},
               {"tone": "i", "label": "libuv"}],
    "entities": ents, "steps": steps,
}
flat_hosts(lesson)
write(lesson, *outputs(HERE, "io.scene.json", "blocking-io"))
