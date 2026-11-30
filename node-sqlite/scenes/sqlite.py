"""Scènes du bit « SQLite dans Node : node:sqlite » (courses-node/node-sqlite), kit Feuilleté.

Exemple : une table de livres, ouverte depuis un script Node.
Dessin (le même pour toute la stack node-databases) :
- le code = un bloc programme pervenche (v) ; un processus = un socle plat (n, flat_hosts) qui porte ce qui vit dedans ;
- la base = un cylindre bleu (b) ; un fichier sur le disque = un bloc fichier jaune (y) ; un serveur de base = un nœud bleu (b) ;
- une requête = un paquet pervenche (v) ; ce qui revient = vert (g) ; ce qui est exclu ou perdu = rose (r).
Lecture de bas en haut : le code devant, ce qu'il appelle au fond.
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools" / "scenes"))
from paths import outputs
from scene_kit import flat_hosts, G, L, scene, send, wait, write, hud

ents = [
    # 1. fichier ou serveur
    {"id": "proc", "kind": "layer", "at": G(-6, 4), "size": [5, 5, 0.5], "tone": "n", "title": "processus node",
     "detail": "Le **processus** de ton programme : SQLite y tourne, comme une bibliothèque, sans programme à part."},
    {"id": "app", "kind": "program", "in": "proc", "at": [0, 0, 0.5], "tone": "v", "title": "ton script"},
    {"id": "dbfile", "kind": "file", "at": G(-6, -6), "tone": "y", "title": "library.db",
     "detail": "Toute la base tient dans **un fichier** : tables, index, données."},
    {"id": "app2", "kind": "program", "at": G(7, 6), "tone": "v", "title": "ton script"},
    {"id": "net", "kind": "node", "at": G(7, -1), "size": [1.8, 1.8, 0.8], "tone": "n", "title": "réseau", "sub": "port 5432"},
    {"id": "pgsrv", "kind": "node", "at": G(7, -8), "tone": "b", "title": "serveur PostgreSQL",
     "detail": "Un **serveur** de base : un programme à installer, lancer, administrer, qui écoute sur le réseau."},
    # 2 et 3. l'API
    {"id": "code", "kind": "program", "at": G(0, 6), "tone": "v", "title": "script.js"},
    {"id": "db", "kind": "store", "at": G(0, -5), "tone": "b", "title": "base", "sub": "library.db"},
    {"id": "stmt", "kind": "file", "at": G(6, 0), "size": [1.6, 1.6, 0.4], "tone": "v", "title": "requête préparée",
     "detail": "Un `StatementSync` : la requête compilée une fois par SQLite, qu'on peut lancer plusieurs fois avec des valeurs différentes."},
    # 4. :memory:
    {"id": "proc4", "kind": "layer", "at": G(0, 0), "size": [6, 6, 0.5], "tone": "n", "title": "processus node"},
    {"id": "app4", "kind": "program", "in": "proc4", "at": [-1.4, 1.4, 0.5], "tone": "v", "title": "test.js"},
    {"id": "mem", "kind": "store", "in": "proc4", "at": [1.4, -1.4, 0.5], "size": [1.7, 1.7, 1.1], "tone": "b", "title": ":memory:",
     "detail": "Une base **en mémoire** : aucun fichier, elle vit dans le processus et disparaît avec lui."},
    # 5. git
    {"id": "repo", "kind": "layer", "at": G(0, 0), "size": [7, 5, 0.5], "tone": "n", "title": "dépôt Git"},
    {"id": "src", "kind": "file", "in": "repo", "at": [-2.2, -1, 0.5], "size": [1.4, 1.4, 0.4], "tone": "v", "title": "app.js"},
    {"id": "schema", "kind": "file", "in": "repo", "at": [0, -1, 0.5], "size": [1.4, 1.4, 0.4], "tone": "y", "title": "schema.sql"},
    {"id": "gi", "kind": "file", "in": "repo", "at": [2.2, -1, 0.5], "size": [1.4, 1.4, 0.4], "tone": "y", "title": ".gitignore",
     "detail": "Une ligne `*.db` : Git ignore les fichiers de base."},
    {"id": "dbf5", "kind": "file", "at": G(0, 9), "size": [1.6, 1.6, 0.45], "tone": "b", "title": "library.db",
     "detail": "Le fichier de base : il change à chaque écriture, et contient des données, parfois personnelles."},
    {"id": "remote", "kind": "node", "at": G(0, -9), "tone": "n", "title": "dépôt distant", "sub": "GitHub, GitLab"},
]
steps = []

steps.append({
    "id": "file", "label": "fichier", "title": "SQLite : la base est un fichier, pas un serveur",
    "body": ["À droite, une base à serveur ; à gauche, SQLite, une bibliothèque qui lit un fichier."],
    "labels": "left",
    "show": [{"id": "app2", "dim": True}, {"id": "net", "dim": True}, {"id": "pgsrv", "dim": True}, "proc", "app"],
    "links": [L("app2", "net"), L("net", "pgsrv")],
    "script": [
        wait(700),
        scene(set=[{"id": x, "dim": False} for x in ("app2", "net", "pgsrv")], ms=500),
        send(["app2", "net", "pgsrv"], tone="v", label="SELECT", reply="lignes"),
        scene(say="Avec PostgreSQL ou MySQL, chaque requête part sur le **réseau** vers un **serveur**, un programme à part.",
              set=[{"id": "pgsrv", "label": "à installer, à lancer"}]),
        wait(800),
        scene(show=["dbfile"], link=[L("app", "dbfile")], set=[{"id": x, "dim": True} for x in ("app2", "net", "pgsrv")], ms=700),
        send(["app", "dbfile"], tone="v", label="SELECT", reply="lignes"),
        scene(say="Avec **SQLite**, le code de la base tourne **dans ton processus** et lit directement un fichier.",
              set=[{"id": "dbfile", "label": "rien à installer"}]),
        wait(800),
        scene(say="`node:sqlite` embarque SQLite dans Node : **aucun paquet npm**, aucun serveur.",
              set=[{"id": "app", "label": "import \"node:sqlite\""}]),
        wait(2200),
    ],
})

EXEC_LINES = [
    'import { DatabaseSync } from "node:sqlite";',
    '',
    'const db = new DatabaseSync("library.db");',
    'db.exec(`CREATE TABLE IF NOT EXISTS books (',
    '  id INTEGER PRIMARY KEY,',
    '  title TEXT NOT NULL,',
    '  author TEXT NOT NULL',
    ')`);',
]
steps.append({
    "id": "exec", "label": "exec", "title": "Ouvrir la base, puis exécuter du SQL avec exec",
    "body": ["`new DatabaseSync` ouvre le fichier ; `exec` lance du SQL qui ne rend pas de ligne."],
    "widgets": [{"kind": "editor", "title": "setup.js", "lang": "js", "lines": EXEC_LINES}],
    "show": ["code"], "links": [],
    "script": [
        wait(700),
        {"do": "line", "n": 3},
        scene(show=["db"], link=[L("code", "db")],
              say="`new DatabaseSync(\"library.db\")` **ouvre** le fichier, et le crée s'il n'existe pas.", ms=700),
        wait(700),
        {"do": "line", "n": 4},
        send(["code", "db"], tone="v", label="CREATE TABLE …"),
        scene(say="`exec` envoie du SQL tel quel, une ou plusieurs instructions, et **ne rend rien**.",
              set=[{"id": "db", "label": "table books"}]),
        wait(800),
        {"do": "line", "n": 0},
        scene(say="C'est l'outil du schéma : créer des tables, lancer un fichier `.sql`. Pas des valeurs saisies par un utilisateur.",
              set=[{"id": "code", "label": "exec : le schéma"}]),
        wait(2200),
    ],
})

PREP_LINES = [
    'const insert = db.prepare(',
    '  "INSERT INTO books (title, author) VALUES (?, ?)",',
    ');',
    'insert.run("Dune", "Frank Herbert");',
    'insert.run("Fondation", "Isaac Asimov");',
    '',
    'const byId = db.prepare(',
    '  "SELECT * FROM books WHERE id = ?",',
    ');',
    'byId.get(1); // un objet',
    'db.prepare("SELECT * FROM books").all();',
]
R = "rend"
steps.append({
    "id": "prepare", "label": "prepare", "title": "Préparer une requête, puis la lancer : run, get, all",
    "body": ["`prepare` compile la requête une fois ; `run`, `get` et `all` la lancent avec des valeurs."],
    "widgets": [{"kind": "editor", "title": "books.js", "lang": "js", "lines": PREP_LINES}],
    "hud": [{"label": R, "value": "—"}],
    "show": ["code", {"id": "db", "label": "table books"}], "links": [L("code", "db")],
    "script": [
        wait(700),
        {"do": "line", "n": 1},
        scene(show=["stmt"], link=[L("code", "stmt"), L("stmt", "db")],
              say="`prepare` fait compiler la requête par SQLite et rend une **requête préparée**, avec des `?` à la place des valeurs.", ms=700),
        {"do": "line", "n": 4},
        send(["code", "stmt", "db"], tone="v", label="run(\"Dune\", …)"),
        scene(say="`run` la lance avec des valeurs, pour un `INSERT`, `UPDATE` ou `DELETE` : il rend le nombre de lignes touchées et le dernier id.",
              hud=[hud(R, "changes 1, id 1", "g")]),
        {"do": "line", "n": 5},
        send(["code", "stmt", "db"], tone="v", label="run(\"Fondation\", …)"),
        scene(say="La même requête préparée resert, avec d'**autres valeurs** : SQLite ne la recompile pas.",
              hud=[hud(R, "changes 1, id 2", "g")]),
        {"do": "line", "n": 10},
        send(["code", "db"], tone="v", label="get(1)", reply="une ligne"),
        scene(say="`get` rend **la première ligne** en objet, ou `undefined` s'il n'y en a pas.",
              hud=[hud(R, "{ id: 1, title: 'Dune' }", "g")]),
        {"do": "line", "n": 11},
        send(["code", "db"], tone="v", label="all()", reply="2 lignes"),
        scene(say="`all` rend **toutes les lignes**, dans un tableau d'objets.",
              hud=[hud(R, "[ {…}, {…} ]", "g")]),
        wait(2200),
    ],
})

steps.append({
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
})

steps.append({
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
        scene(say="Chacun recrée sa base à partir du schéma ; les données de **production** ne quittent pas le serveur.",
              set=[{"id": "remote", "label": "sans données"}]),
        wait(2200),
    ],
})

lesson = {
    "format": "bl-scenes/0.3", "id": "node-sqlite", "title": "SQLite dans Node", "lang": "fr", "kit": "feuillete",
    "legend": [{"tone": "v", "label": "code, requête"}, {"tone": "b", "label": "base de données"},
               {"tone": "y", "label": "fichier"}, {"tone": "g", "label": "résultat"}, {"tone": "r", "label": "exclu, perdu"}],
    "entities": ents, "steps": steps,
}
flat_hosts(lesson)
write(lesson, *outputs(HERE, "sqlite.scene.json", "node-sqlite-sqlite"))
