"""Scènes du bit « Surveiller un dossier et lire un gros fichier » (courses-node/fs-watch-streams), kit Feuilleté.

L'exemple : un dossier inbox/ où arrivent des exports CSV d'emprunts, et un export de 78 Mo (2 millions de lignes).
Dessin, une règle par sorte :
- un dossier = un socle plat (n, flat_hosts) ; un fichier qui arrive = un bloc fichier jaune (y) posé dessus, d'où part l'événement ;
- le programme Node = un bloc programme pervenche (v) ; un événement reçu = un paquet jaune (y), un doublon = rose (r) ;
- la mémoire du programme = un encart ; un morceau du flux = un petit bloc bleu (b), une ligne = vert (g).
Mesures réelles : macOS, Node 24.18, 2026-11-30 (événements de fs.watch, mémoire rss).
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


ents = [
    {"id": "inbox", "kind": "layer", "at": G(-6, 0), "size": [5, 5, 0.55], "tone": "n", "title": "inbox/",
     "detail": "Le dossier surveillé : d'autres programmes y déposent des fichiers."},
    {"id": "fa", "kind": "file", "in": "inbox", "at": rel(-1.6, 1.4), "size": [1.4, 1.4, 0.4], "tone": "y", "title": "c.csv"},
    {"id": "fb", "kind": "file", "in": "inbox", "at": rel(1.6, -1.4), "size": [1.4, 1.4, 0.4], "tone": "y", "title": "d.csv"},
    {"id": "prog", "kind": "program", "at": G(6, 0), "tone": "v", "title": "watcher.mjs",
     "detail": "`fs.watch(\"inbox\", (event, name) => …)` : la fonction est appelée à chaque changement dans le dossier."},
    # étapes 3 et 4
    {"id": "big", "kind": "file", "at": G(-11, 0), "size": [2.6, 2.6, 0.9], "tone": "y", "title": "emprunts.csv", "label": "78 Mo",
     "detail": "Un export de 2 millions de lignes, 78 Mo sur le disque."},
    {"id": "mem", "kind": "layer", "at": G(8, 0), "size": [4.4, 4.4, 0.4], "tone": "n", "title": "mémoire du programme"},
    {"id": "m1", "kind": "file", "in": "mem", "at": rel(-1.2, -1.2, 0.4), "size": [1.6, 1.6, 0.9], "tone": "r", "title": "le texte entier"},
    {"id": "m2", "kind": "file", "in": "mem", "at": rel(1.2, 1.2, 0.4), "size": [1.6, 1.6, 0.9], "tone": "r", "title": "2 millions de lignes"},
    {"id": "chunk", "kind": "file", "in": "mem", "at": rel(-1.5, -0.9, 0.4), "size": [1.1, 1.1, 0.3], "tone": "b", "title": "64 Ko"},
    {"id": "one", "kind": "file", "in": "mem", "at": rel(1.5, -0.9, 0.4), "size": [1.1, 1.1, 0.3], "tone": "g", "title": "une ligne"},
]

steps = []

steps.append({
    "id": "watch", "label": "fs.watch", "title": "fs.watch : le système prévient quand le dossier change",
    "body": ["La fonction donnée à `fs.watch` reçoit le type d'événement et le nom du fichier concerné."],
    "labels": "left",
    "show": ["inbox", "prog"],
    "links": [],
    "widgets": [{"kind": "terminal", "title": "node watcher.mjs", "prompt": "vous@poste", "cwd": "~/byte-layers/node/watch"}],
    "script": [
        wait(700),
        scene(say="Un autre programme copie `c.csv` dans `inbox/`.", show=["fa"], link=[L("fa", "prog")]),
        send(["fa", "prog"], tone="y", label="rename c.csv"),
        {"do": "output", "text": "rename c.csv"},
        scene(say="Le système d'exploitation prévient Node, qui appelle la fonction : événement `rename`, fichier `c.csv`.",
              set=[{"id": "prog", "label": "event, name"}]),
        wait(1200),
        scene(say="Sur macOS, une simple modification arrive aussi comme `rename` : le type d'événement ne dit pas grand-chose.",
              set=[{"id": "fa", "label": "+1 ligne"}]),
        send(["fa", "prog"], tone="y", label="rename c.csv"),
        {"do": "output", "text": "rename c.csv"},
        wait(2400),
    ],
})

steps.append({
    "id": "twice", "label": "deux fois", "title": "Un fichier, deux événements",
    "body": ["`fs.watch` peut prévenir plusieurs fois pour un seul fichier : on attend que le dossier se calme avant de lire."],
    "labels": "left",
    "show": ["inbox", {"id": "prog", "label": None}],
    "links": [],
    "widgets": [{"kind": "terminal", "title": "node watcher.mjs", "prompt": "vous@poste", "cwd": "~/byte-layers/node/watch"}],
    "hud": [{"label": "fichiers copiés", "value": "0"}, {"label": "événements", "value": "0"}],
    "script": [
        wait(700),
        scene(say="Deux fichiers copiés l'un après l'autre, `c.csv` puis `d.csv`…", show=["fa", "fb"],
              link=[L("fa", "prog"), L("fb", "prog")], hud=[hud("fichiers copiés", "2")]),
        send(["fa", "prog"], tone="y", label="c.csv"),
        {"do": "output", "text": "2322 ms rename c.csv"},
        send(["fb", "prog"], tone="y", label="d.csv"),
        {"do": "output", "text": "2322 ms rename d.csv"},
        send(["fb", "prog"], tone="r", label="d.csv"),
        {"do": "output", "text": "2373 ms rename d.csv"},
        scene(say="…et trois événements : `d.csv` est annoncé deux fois, à 51 ms d'écart. Lu à chaque appel, il serait traité deux fois.",
              hud=[hud("événements", "3", "r")]),
        wait(1300),
        scene(say="Le remède : à chaque événement, relancer une courte minuterie par nom de fichier ; on ne lit que lorsqu'elle va au bout.",
              set=[{"id": "prog", "label": "attend 200 ms de calme"}], hud=[hud("événements", "3 : 2 traités", "g")]),
        wait(2600),
    ],
})

steps.append({
    "id": "memory", "label": "tout en mémoire", "title": "readFileSync charge tout le fichier en mémoire",
    "body": ["Le texte entier, puis le tableau de toutes ses lignes : pour 78 Mo, le programme monte à 574 Mo."],
    "labels": "left",
    "show": ["big", {"id": "prog", "at": G(-2, 0), "title": "compter.mjs"}, "mem"],
    "links": [L("big", "prog")],
    "hud": [{"label": "mémoire", "value": "44 Mo"}],
    "script": [
        wait(700),
        send(["big", "prog"], tone="y", label="78 Mo d'un coup"),
        scene(say="`readFileSync` lit les 78 Mo et en fait **une seule chaîne** en mémoire.", show=["m1"], link=[L("prog", "m1")],
              set=[{"id": "prog", "label": "readFileSync"}], hud=[hud("mémoire", "en hausse", "r")]),
        wait(900),
        scene(say="`split(\"\\n\")` fabrique en plus un tableau de 2 millions de chaînes : mesuré, **574 Mo**.", show=["m2"], link=[L("m1", "m2")],
              hud=[hud("mémoire", "574 Mo", "r")]),
        wait(1300),
        scene(say="Limitée à 64 Mo de tas (`--max-old-space-size=64`), la même lecture s'arrête : `JavaScript heap out of memory`.",
              set=[{"id": "prog", "label": "heap out of memory"}]),
        wait(2600),
    ],
})

steps.append({
    "id": "lines", "label": "ligne à ligne", "title": "Un flux et readline : une ligne à la fois",
    "body": ["`createReadStream` lit le fichier par morceaux ; `readline` les découpe en lignes, qu'on traite une par une."],
    "labels": "left",
    "show": ["big", {"id": "prog", "at": G(-2, 0), "title": "compter.mjs", "label": "for await"}, "mem"],
    "links": [L("big", "prog")],
    "hud": [{"label": "mémoire", "value": "44 Mo"}, {"label": "lignes lues", "value": "0"}],
    "script": [
        wait(700),
        send(["big", "prog"], tone="b", label="morceau"),
        scene(say="Le **flux** (*stream*) apporte le fichier par **morceaux** de 64 Ko, l'un après l'autre.", show=["chunk"], link=[L("prog", "chunk")]),
        wait(600),
        scene(say="`readline` y découpe des lignes ; la boucle `for await` en reçoit **une** à la fois, la compte et l'oublie.",
              show=["one"], link=[L("chunk", "one")], hud=[hud("lignes lues", "1", "g")]),
        send(["big", "prog"], tone="b", label="morceau"),
        scene(hud=[hud("lignes lues", "1 000 000", "g")], ms=500),
        send(["big", "prog"], tone="b", label="morceau"),
        scene(say="Deux millions de lignes plus tard : le même résultat, et **73 Mo** de mémoire, quelle que soit la taille du fichier.",
              hud=[hud("lignes lues", "2 000 000", "g"), hud("mémoire", "73 Mo", "g")]),
        wait(2600),
    ],
})

lesson = {
    "format": "bl-scenes/0.3", "id": "fs-watch-streams-watch", "title": "Surveiller un dossier, lire un gros fichier",
    "lang": "fr", "kit": "feuillete",
    "legend": [{"tone": "y", "label": "fichier, événement"}, {"tone": "r", "label": "en trop"},
               {"tone": "b", "label": "morceau du flux"}, {"tone": "g", "label": "ligne traitée"}],
    "entities": ents, "steps": steps,
}
flat_hosts(lesson)
write(lesson, *outputs(HERE, "watch.scene.json", "fs-watch-streams-watch"))
