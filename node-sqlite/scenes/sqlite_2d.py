"""Scènes 2D du bit « SQLite dans Node : node:sqlite » (courses-node/node-sqlite), kit plan.

Choix du kit, étape par étape (règle du skill byte-layers-scenes, Boris 2026-12-03) :
- file   : où vit la base (dans le processus et un fichier, ou un programme à part derrière le réseau) → plan ;
- memory : une base qui vit dans le processus et disparaît avec lui → plan ;
- git    : ce que contient le dépôt, ce qui reste dehors → plan ;
- exec et prepare restent en Feuilleté (sqlite.py) : du code et ses requêtes, avec l'éditeur à côté.
Une leçon n'a qu'un kit : ces trois étapes forment donc une seconde leçon du bit.

Dessin : le code = pervenche (v) ; une base = bleu (b) ; un fichier = jaune (y) ; un processus, un programme ou un dépôt
= une zone (layer, n) qui contient ce qui vit dedans ; ce qui est exclu ou perdu = rose (r).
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


N = (6, 2.2)
ents = [
    # 1. fichier ou serveur
    ent("proc", "layer", (-6, -2.5), (9, 7), "n", title="processus node",
        detail="Le **processus** de ton programme : SQLite y tourne, comme une bibliothèque, sans programme à part."),
    ent("app", "program", (0, -1.6), N, "v", parent="proc", title="ton script"),
    ent("lib", "node", (0, 1.6), N, "b", parent="proc", title="SQLite", sub="node:sqlite",
        detail="Le code de **SQLite** est une bibliothèque : il tourne dans ton processus, Node l'embarque."),
    ent("dbfile", "file", (-6, 5), N, "y", title="library.db",
        detail="Toute la base tient dans **un fichier** : tables, index, données."),
    ent("proc2", "layer", (6, -4), (9, 4), "n", title="processus node"),
    ent("app2", "program", (0, 0.3), N, "v", parent="proc2", title="ton script"),
    ent("net", "node", (6, 0.5), (4.4, 1.8), "n", title="réseau", sub="port 5432"),
    ent("srv", "layer", (6, 5), (9, 4), "n", title="un autre programme"),
    ent("pgsrv", "node", (0, 0.3), N, "b", parent="srv", title="serveur PostgreSQL",
        detail="Un **serveur** de base : un programme à installer, lancer, administrer, qui écoute sur le réseau."),
    # 2. :memory:
    ent("proc4", "layer", (0, 0), (10, 7.5), "n", title="processus node"),
    ent("app4", "program", (0, -1.7), N, "v", parent="proc4", title="test.js"),
    ent("mem", "store", (0, 1.8), N, "b", parent="proc4", title=":memory:", sub="aucun fichier",
        detail="Une base **en mémoire** : aucun fichier, elle vit dans le processus et disparaît avec lui."),
    # 3. git
    ent("remote", "node", (-3, -8.5), N, "n", title="dépôt distant", sub="GitHub, GitLab"),
    ent("repo", "layer", (-3, 0), (8.5, 10), "n", title="dépôt Git"),
    ent("src", "file", (0, -2.8), N, "v", parent="repo", title="app.js"),
    ent("schema", "file", (0, 0), N, "y", parent="repo", title="schema.sql"),
    ent("gi", "file", (0, 2.8), N, "y", parent="repo", title=".gitignore",
        detail="Une ligne `*.db` : Git ignore les fichiers de base."),
    ent("dbf5", "file", (7, 1), N, "b", title="library.db",
        detail="Le fichier de base : il change à chaque écriture, et contient des données, parfois personnelles."),
]

steps = [{
    "id": "file", "label": "fichier", "title": "SQLite : la base est un fichier, pas un serveur",
    "body": ["À droite, une base à serveur ; à gauche, SQLite, une bibliothèque qui lit un fichier."],
    "show": [{"id": "proc2", "dim": True}, {"id": "app2", "dim": True}, {"id": "net", "dim": True},
             {"id": "srv", "dim": True}, {"id": "pgsrv", "dim": True}, "proc", "app"],
    "links": [L("app2", "net"), L("net", "pgsrv")],
    "script": [
        wait(700),
        scene(set=[{"id": x, "dim": False} for x in ("proc2", "app2", "net", "srv", "pgsrv")], ms=500),
        send(["app2", "net", "pgsrv"], tone="v", label="SELECT", reply="lignes"),
        scene(say="Avec PostgreSQL ou MySQL, chaque requête part sur le **réseau** vers un **serveur**, un programme à part.",
              set=[{"id": "pgsrv", "label": "à installer, à lancer"}]),
        wait(800),
        scene(show=["lib", "dbfile"], link=[L("app", "lib"), L("lib", "dbfile")],
              set=[{"id": x, "dim": True} for x in ("proc2", "app2", "net", "srv", "pgsrv")], ms=700),
        send(["app", "lib", "dbfile"], tone="v", label="SELECT", reply="lignes"),
        scene(say="Avec **SQLite**, le code de la base tourne **dans ton processus** et lit directement un fichier.",
              set=[{"id": "dbfile", "label": "rien à installer"}]),
        wait(800),
        scene(say="`node:sqlite` embarque SQLite dans Node : **aucun paquet npm**, aucun serveur.",
              set=[{"id": "app", "label": "import \"node:sqlite\""}]),
        wait(2200),
    ],
}, {
    "id": "memory", "label": ":memory:", "title": "Une base en mémoire, qui disparaît avec le processus",
    "body": ["`new DatabaseSync(\":memory:\")` : une base neuve à chaque lancement, sans fichier."],
    "hud": [{"label": "fichier", "value": "aucun"}, {"label": "livres", "value": "0"}],
    "show": ["proc4", "app4"], "links": [],
    "script": [
        wait(700),
        scene(show=["mem"], link=[L("app4", "mem")],
              say="`\":memory:\"` à la place d'un nom de fichier : SQLite crée la base **en mémoire**, dans le processus.", ms=700),
        send(["app4", "mem"], tone="v", label="CREATE, INSERT"),
        scene(say="Le test crée ses tables et ses données de départ : il part toujours d'une base **propre**.",
              hud=[hud("livres", "3", "g")]),
        send(["app4", "mem"], tone="v", label="SELECT", reply="3 lignes"),
        scene(say="Il lance ses requêtes, vérifie les résultats…", set=[{"id": "app4", "label": "3 livres : ok"}]),
        wait(700),
        scene(hide=["mem"], set=[{"id": "proc4", "note": "terminé", "dim": True}], hud=[hud("livres", "—", "r")],
              say="…puis le processus se termine, et la base **disparaît** avec lui : rien à nettoyer.", ms=900),
        wait(2200),
    ],
}, {
    "id": "git", "label": "Git", "title": "Le fichier .db reste hors du dépôt",
    "body": ["On versionne le code et le schéma ; le fichier de base, lui, est ignoré."],
    "show": ["repo", "src", "schema", "remote", "dbf5"], "links": [L("repo", "remote")],
    "script": [
        wait(700),
        send(["repo", "remote"], tone="v", label="git push"),
        scene(say="Le dépôt contient le **code** et le **schéma** : de quoi recréer la base n'importe où.",
              set=[{"id": "schema", "label": "recrée la base"}]),
        wait(800),
        scene(show=["gi"], set=[{"id": "dbf5", "tone": "r", "label": "ignoré : *.db"}],
              say="Le fichier `library.db`, lui, change à chaque écriture et contient des données : une ligne `*.db` dans `.gitignore` l'exclut.", ms=700),
        wait(800),
        send(["repo", "remote"], tone="g", label="code + schéma"),
        scene(say="Chacun recrée sa base à partir du schéma ; les données restent sur la machine qui les a écrites.",
              set=[{"id": "remote", "label": "sans données"}]),
        wait(2200),
    ],
}]

lesson = {"format": "bl-scenes/0.3", "id": "node-sqlite-2d", "title": "SQLite dans Node", "lang": "fr", "kit": "plan",
          "legend": [{"tone": "v", "label": "code, requête"}, {"tone": "b", "label": "base de données"},
                     {"tone": "y", "label": "fichier"}, {"tone": "g", "label": "résultat"},
                     {"tone": "r", "label": "exclu, perdu"}],
          "entities": ents, "steps": steps}
flat_hosts(lesson)
write(lesson, *outputs(HERE, "sqlite-2d.scene.json", "node-sqlite-2d"))
