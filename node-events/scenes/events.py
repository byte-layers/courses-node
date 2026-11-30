"""Scènes du bit « Les événements de Node : faire communiquer des modules » (courses-node/node-events), kit Feuilleté.

L'exemple : un module qui lit des emprunts (reader), un journal (logger) et des statistiques (stats).
Dessin, une règle par sorte :
- un module = un bloc programme ; reader pervenche (v), les modules qui écoutent bleus (b) ;
- le bus d'événements (un EventEmitter) = un plateau neutre (n) au centre, entre les modules ;
- un événement qui circule = un paquet jaune (y) ; une erreur = rose (r) ; ce qui a bien été reçu = vert (g).
Sorties réelles : Node 24.18, 2026-11-30.
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools" / "scenes"))
from paths import outputs
from scene_kit import flat_hosts, G, L, scene, send, wait, write, hud

ents = [
    {"id": "reader", "kind": "program", "at": G(-9, 0), "tone": "v", "title": "reader.mjs",
     "detail": "Lit un fichier d'emprunts et annonce chaque emprunt lu."},
    {"id": "logger", "kind": "program", "at": G(8, -6), "tone": "b", "title": "logger.mjs",
     "detail": "Écrit chaque emprunt dans un journal."},
    {"id": "stats", "kind": "program", "at": G(8, 6), "tone": "b", "title": "stats.mjs",
     "detail": "Compte les emprunts par titre."},
    {"id": "bus", "kind": "layer", "at": G(0, 0), "size": [3.4, 3.4, 0.45], "tone": "n", "title": "bus", "sub": "EventEmitter",
     "detail": "Un **EventEmitter** : on y **émet** un événement par son nom, il appelle chaque fonction qui **écoute** ce nom."},
]

steps = []

steps.append({
    "id": "coupling", "label": "couplage", "title": "Un module qui appelle les autres doit tous les connaître",
    "body": ["`reader` importe `logger`, puis `stats` : chaque nouveau besoin oblige à le modifier."],
    "labels": "left",
    "show": ["reader", "logger"],
    "links": [L("reader", "logger", label="import")],
    "hud": [{"label": "imports (reader)", "value": "1"}],
    "script": [
        wait(700),
        send(["reader", "logger"], tone="y", label="log(emprunt)"),
        scene(say="`reader` appelle directement `log()` : il importe `logger.mjs`.", set=[{"id": "logger", "label": "appelé"}]),
        wait(1100),
        scene(say="On veut aussi des statistiques : il faut rouvrir `reader` et y ajouter un import et un appel.",
              show=["stats"], link=[L("reader", "stats", label="import")], hud=[hud("imports (reader)", "2", "r")]),
        send(["reader", "stats"], tone="y", label="count(emprunt)"),
        scene(say="`reader` lit des fichiers, mais il connaît aussi tous ceux qui s'en servent : c'est un **couplage** fort.",
              set=[{"id": "reader", "label": "connaît tout le monde"}]),
        wait(2600),
    ],
})

steps.append({
    "id": "emit", "label": "émettre, écouter", "title": "Le bus : on émet un nom, ceux qui écoutent sont appelés",
    "body": ["`bus.on(\"loan\", f)` inscrit une fonction ; `bus.emit(\"loan\", données)` l'appelle, tout de suite."],
    "labels": "left",
    "show": ["reader", "bus", "logger", "stats"],
    "links": [L("reader", "bus"), L("bus", "logger"), L("bus", "stats")],
    "hud": [{"label": "écoute « loan »", "value": "0"}, {"label": "imports (reader)", "value": "0"}],
    "script": [
        wait(700),
        scene(say="`logger` et `stats` s'inscrivent sur le bus avec `bus.on(\"loan\", …)` ; `reader` ne les connaît pas.",
              set=[{"id": "logger", "label": "on(\"loan\")"}, {"id": "stats", "label": "on(\"loan\")"}],
              hud=[hud("écoute « loan »", "2", "g"), hud("imports (reader)", "0", "g")]),
        wait(900),
        send(["reader", "bus"], tone="y", label="emit(\"loan\")"),
        scene(say="`reader` émet `\"loan\"` avec l'emprunt : le bus appelle les deux écouteurs, dans l'ordre d'inscription.",
              set=[{"id": "bus", "label": "appelle 2 fonctions"}]),
        send(["bus", "logger"], tone="g", label="Dune"),
        send(["bus", "stats"], tone="g", label="Dune"),
        scene(say="L'appel est **synchrone** : les deux écouteurs ont fini avant la ligne qui suit `emit`.",
              set=[{"id": "logger", "label": "journal : Dune"}, {"id": "stats", "label": "+1 pour Dune"}]),
        wait(2600),
    ],
})

steps.append({
    "id": "late", "label": "trop tard", "title": "Un écouteur inscrit après l'émission ne reçoit rien",
    "body": ["Un événement n'est pas gardé : s'il n'y a personne à l'écoute au moment de `emit`, il est perdu."],
    "labels": "left",
    "show": ["reader", "bus", {"id": "logger", "dim": True, "label": "pas encore inscrit"}],
    "links": [L("reader", "bus"), L("bus", "logger", dashed=True)],
    "hud": [{"label": "écoute « loan »", "value": "0"}, {"label": "reçu", "value": "—"}],
    "script": [
        wait(700),
        send(["reader", "bus"], tone="y", label="emit(\"loan\")"),
        scene(say="`emit` arrive sur un bus sans écouteur : il rend `false`, et rien ne se passe.",
              set=[{"id": "bus", "label": "personne : perdu"}], hud=[hud("reçu", "rien", "r")]),
        wait(1200),
        scene(say="La ligne suivante inscrit l'écouteur : trop tard, l'emprunt est passé. Le programme affiche seulement `fin`.",
              set=[{"id": "logger", "dim": False, "label": "inscrit trop tard"}], hud=[hud("écoute « loan »", "1")]),
        wait(1200),
        scene(say="D'où la règle : on branche les écouteurs **avant** de démarrer ce qui émet.",
              set=[{"id": "reader", "label": "démarré en dernier"}]),
        wait(2400),
    ],
})

steps.append({
    "id": "error", "label": "error", "title": "L'événement error sans écouteur arrête le programme",
    "body": ["`emit(\"error\", e)` sans écouteur lève l'erreur : le programme s'arrête avec le code 1."],
    "labels": "left",
    "show": ["reader", "bus"],
    "links": [L("reader", "bus")],
    "hud": [{"label": "écoute « error »", "value": "0"}, {"label": "programme", "value": "en marche"}],
    "script": [
        wait(700),
        send(["reader", "bus"], tone="r", label="emit(\"error\")"),
        scene(say="Le nom `\"error\"` est spécial : sans écouteur, le bus **lève** l'erreur, comme un `throw`.",
              set=[{"id": "bus", "label": "Error: fichier illisible"}],
              hud=[hud("programme", "arrêté, code 1", "r")]),
        wait(1500),
        scene(say="Avec un écouteur, `bus.on(\"error\", …)`, l'erreur devient un message, et le programme continue.",
              show=[{"id": "logger", "label": "on(\"error\")"}], link=[L("bus", "logger")],
              set=[{"id": "bus", "label": None}],
              hud=[hud("écoute « error »", "1", "g"), hud("programme", "en marche", "g")]),
        send(["reader", "bus", "logger"], tone="r", label="erreur"),
        scene(say="Le message part sur la sortie d'erreur, et le fichier suivant sera lu.",
              set=[{"id": "logger", "label": "erreur : fichier illisible"}]),
        wait(2600),
    ],
})

lesson = {
    "format": "bl-scenes/0.3", "id": "node-events-events", "title": "Les événements de Node", "lang": "fr", "kit": "feuillete",
    "legend": [{"tone": "v", "label": "émet"}, {"tone": "b", "label": "écoute"},
               {"tone": "y", "label": "événement"}, {"tone": "r", "label": "erreur"}],
    "entities": ents, "steps": steps,
}
flat_hosts(lesson)
write(lesson, *outputs(HERE, "events.scene.json", "node-events-events"))
