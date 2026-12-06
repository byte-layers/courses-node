"""Scènes du bit « SQLite dans Node : node:sqlite » (courses-node/node-sqlite), kit Feuilleté : les étapes exec et prepare (du code, ses requêtes, l'éditeur à côté).
Les étapes file, memory et git (où vit quoi, ce que contient quoi) sont en 2D dans sqlite_2d.py.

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
    # 2 et 3. l'API
    {"id": "code", "kind": "program", "at": G(0, 6), "tone": "v", "title": "script.js"},
    {"id": "db", "kind": "store", "at": G(0, -5), "tone": "b", "title": "base", "sub": "library.db"},
    {"id": "stmt", "kind": "file", "at": G(6, 0), "size": [1.6, 1.6, 0.4], "tone": "v", "title": "requête préparée",
     "detail": "Un `StatementSync` : la requête compilée une fois par SQLite, qu'on peut lancer plusieurs fois avec des valeurs différentes."},
]
steps = []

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

lesson = {
    "format": "bl-scenes/0.3", "id": "node-sqlite", "title": "SQLite dans Node", "lang": "fr", "kit": "feuillete",
    "legend": [{"tone": "v", "label": "code, requête"}, {"tone": "b", "label": "base de données"},
               {"tone": "y", "label": "fichier"}, {"tone": "g", "label": "résultat"}, {"tone": "r", "label": "exclu, perdu"}],
    "entities": ents, "steps": steps,
}
flat_hosts(lesson)
write(lesson, *outputs(HERE, "sqlite.scene.json", "node-sqlite-sqlite"))
