"""Scènes du bit « Requêtes paramétrées et injection SQL » (courses-node/sql-parameters), kit Feuilleté.

Exemple : une recherche de livres par titre, puis l'ajout d'un livre, saisis par un visiteur.
Dessin (le même pour toute la stack node-databases) :
- le visiteur = un acteur ; ce qu'il tape = un bloc fichier jaune (y) ;
- le code = un bloc programme pervenche (v) ; une table = un cylindre bleu (b) ;
- une requête = un paquet pervenche (v) ; une valeur envoyée à part = un paquet jaune (y) ; ce qui revient = vert (g) ;
- ce qui casse, fuit ou disparaît = rose (r).
Lecture de bas en haut : le visiteur devant, les tables au fond.
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools" / "scenes"))
from paths import outputs
from scene_kit import flat_hosts, G, L, scene, send, wait, write, hud

ents = [
    {"id": "user", "kind": "actor", "at": G(-9, 9), "label": "visiteur"},
    {"id": "input", "kind": "file", "at": G(-9, 1), "size": [2.4, 2.4, 0.5], "tone": "y", "title": "saisie",
     "detail": "Ce que le visiteur tape dans le champ de recherche : du texte, qui peut contenir n'importe quoi."},
    {"id": "code", "kind": "program", "at": G(0, 4), "tone": "v", "title": "search.js",
     "detail": "Le code qui construit la requête et l'envoie à la base."},
    {"id": "books", "kind": "store", "at": G(-3, -7), "tone": "b", "title": "table books"},
    {"id": "loans", "kind": "store", "at": G(4, -7), "tone": "b", "title": "table loans",
     "detail": "Les emprunts : qui a emprunté quoi. Des données personnelles, que la recherche ne devrait jamais montrer."},
    {"id": "out", "kind": "file", "at": G(8, 3), "size": [2.4, 2.4, 0.5], "tone": "g", "title": "résultat"},
    {"id": "wl", "kind": "file", "at": G(0, -3), "size": [2.2, 2.2, 0.45], "tone": "v", "title": "liste permise",
     "detail": "Les seules colonnes de tri acceptées : `title` et `author`. Tout le reste est refusé avant la requête."},
]
CONCAT = ["const sql = `SELECT id, title, author FROM books", "  WHERE title LIKE '%${text}%'`;", "db.prepare(sql).all();"]
PARAM = ["const search = db.prepare(", "  \"SELECT id, title, author FROM books\" +", "  \" WHERE title LIKE '%' || ? || '%'\",", ");",
         "search.all(text);"]
Q = "requête reçue"
steps = []

steps.append({
    "id": "concat", "label": "concaténation", "title": "La saisie est collée dans le texte de la requête",
    "body": ["Le code construit le SQL avec un gabarit, et y colle ce que tape le visiteur."],
    "widgets": [{"kind": "editor", "title": "search.js", "lang": "js", "lines": CONCAT}],
    "hud": [{"label": Q, "value": "—"}],
    "show": ["user", {"id": "input", "label": "dune"}, "code", "books"],
    "links": [L("user", "input"), L("input", "code"), L("code", "books")],
    "script": [
        wait(700),
        send(["user", "input"], tone="y", label="dune"),
        scene(say="Le visiteur cherche `dune`.", set=[{"id": "user", "label": "cherche « dune »"}]),
        {"do": "line", "n": 2},
        send(["input", "code"], tone="y", label="text"),
        scene(say="Le code **colle** ce texte dans la requête, entre les guillemets du `LIKE`.",
              hud=[hud(Q, "… LIKE '%dune%'", "y")]),
        send(["code", "books"], tone="v", label="SELECT …", reply="1 ligne"),
        scene(say="La base reçoit un texte SQL complet, et répond : ça marche… tant que la saisie est sage.",
              show=[{"id": "out", "label": "Dune"}]),
        wait(2200),
    ],
})

steps.append({
    "id": "quote", "label": "apostrophe", "title": "Une apostrophe, et la requête ne se lit plus",
    "body": ["Un titre ordinaire suffit à casser le SQL : `L'Étranger`."],
    "widgets": [{"kind": "editor", "title": "search.js", "lang": "js", "lines": CONCAT}],
    "hud": [{"label": Q, "value": "—"}],
    "show": ["user", {"id": "input", "label": "L'Étranger"}, "code", "books"],
    "links": [L("user", "input"), L("input", "code"), L("code", "books")],
    "script": [
        wait(700),
        {"do": "line", "n": 2},
        send(["input", "code"], tone="y", label="L'Étranger"),
        scene(say="L'apostrophe de `L'Étranger` **ferme** la chaîne SQL ouverte par le code.",
              hud=[hud(Q, "LIKE '%L'Étranger%'", "r")]),
        send(["code", "books"], tone="v", label="SELECT …", reply="erreur"),
        scene(say="La base lit `'%L'`, puis un mot qu'elle ne comprend pas : `syntax error`.",
              set=[{"id": "code", "label": "syntax error", "tone": "r"}]),
        wait(800),
        scene(say="Ce n'est encore qu'un bug. Mais il dit l'essentiel : la saisie **change la forme** de la requête.",
              set=[{"id": "input", "tone": "r"}]),
        wait(2200),
    ],
})

steps.append({
    "id": "inject", "label": "injection", "title": "L'injection SQL : la saisie devient du code",
    "body": ["Une saisie écrite exprès ajoute sa propre requête à celle du code."],
    "hud": [{"label": Q, "value": "—"}],
    "show": ["user", "input", "code", "books", "loans"],
    "links": [L("user", "input"), L("input", "code"), L("code", "books"), L("code", "loans", dashed=True)],
    "script": [
        wait(700),
        scene(set=[{"id": "input", "label": "' UNION SELECT … FROM loans --"}], ms=500),
        send(["input", "code"], tone="y", label="saisie"),
        scene(say="Le visiteur tape `' UNION SELECT id, borrower, loaned_at FROM loans --`.",
              hud=[hud(Q, "… UNION … loans --", "r")]),
        scene(unlink=[L("code", "loans", dashed=True)], link=[L("code", "loans")], ms=400),
        send(["code", "loans"], tone="r", label="UNION SELECT", reply="emprunteurs"),
        scene(say="L'apostrophe ferme le `LIKE`, `UNION` ajoute une **seconde requête**, `--` met le reste en commentaire.",
              show=[{"id": "out", "label": "Ada Lovelace, Alan Turing…", "tone": "r"}]),
        wait(900),
        scene(say="La recherche de livres affiche les **noms des emprunteurs** : une fuite de données personnelles.",
              set=[{"id": "loans", "label": "lue par la recherche", "tone": "r"}]),
        wait(800),
        scene(say="Si le code passe la saisie à `exec`, qui lance plusieurs instructions, `'); DROP TABLE loans; --` **efface** la table.",
              hide=["loans"], hud=[hud(Q, "…; DROP TABLE loans", "r")], ms=900),
        wait(2200),
    ],
})

steps.append({
    "id": "params", "label": "paramètres", "title": "Une requête paramétrée : le SQL et les valeurs voyagent à part",
    "body": ["Le SQL est compilé avec un `?`, la valeur arrive ensuite, et reste une valeur."],
    "widgets": [{"kind": "editor", "title": "search.js", "lang": "js", "lines": PARAM}],
    "hud": [{"label": Q, "value": "—"}],
    "show": ["user", {"id": "input", "label": "' UNION SELECT … FROM loans --"}, "code", "books", "loans"],
    "links": [L("user", "input"), L("input", "code"), L("code", "books")],
    "script": [
        wait(700),
        {"do": "line", "n": 1},
        send(["code", "books"], tone="v", label="… LIKE '%' || ? || '%'"),
        scene(say="D'abord, `prepare` envoie le **texte SQL seul**, avec un `?` : la base le compile, sa forme est fixée.",
              hud=[hud(Q, "LIKE '%' || ? || '%'", "g")]),
        {"do": "line", "n": 5},
        send(["input", "code", "books"], tone="y", label="valeur", reply="0 ligne"),
        scene(say="Puis `all(text)` envoie la saisie **à part**, comme une valeur : la base cherche un titre qui contient ce texte.",
              show=[{"id": "out", "label": "0 livre", "tone": "g"}]),
        wait(900),
        scene(say="Apostrophe, `UNION`, `--` : ce ne sont plus que des caractères. `L'Étranger` marche aussi, sans rien échapper.",
              set=[{"id": "loans", "label": "intacte", "tone": "g"}]),
        wait(2200),
    ],
})

steps.append({
    "id": "limits", "label": "limites", "title": "Un nom de colonne ne se paramètre pas : une liste permise",
    "body": ["Un `?` remplace une valeur, jamais un nom de colonne ou un mot SQL."],
    "hud": [{"label": "tri demandé", "value": "—"}],
    "show": ["user", "input", "code", "books"],
    "links": [L("user", "input"), L("input", "code"), L("code", "books")],
    "script": [
        wait(700),
        scene(set=[{"id": "input", "label": "?sort=author"}], hud=[hud("tri demandé", "author", "y")],
              say="Le visiteur choisit le **tri** : `ORDER BY ?` ne marche pas, un `?` ne remplace qu'une valeur.", ms=600),
        scene(show=["wl"], unlink=[L("code", "books")], link=[L("code", "wl"), L("wl", "books")], ms=700),
        send(["input", "code", "wl", "books"], tone="y", label="author", reply="trié"),
        scene(say="On vérifie le nom dans une **liste permise** (`title`, `author`) avant de l'écrire dans le SQL.",
              set=[{"id": "wl", "label": "author : permis", "tone": "g"}]),
        wait(800),
        scene(set=[{"id": "input", "label": "?sort=title; DROP…"}], hud=[hud("tri demandé", "title; DROP…", "r")], ms=500),
        send(["input", "code", "wl"], tone="r", label="title; DROP…"),
        scene(say="Tout le reste est **refusé** avant d'atteindre la base.",
              set=[{"id": "wl", "label": "refusé", "tone": "r"}]),
        wait(2200),
    ],
})

lesson = {
    "format": "bl-scenes/0.3", "id": "node-sql-injection", "title": "Requêtes paramétrées et injection SQL", "lang": "fr",
    "kit": "feuillete",
    "legend": [{"tone": "y", "label": "saisie, valeur"}, {"tone": "v", "label": "code, requête"},
               {"tone": "b", "label": "table"}, {"tone": "g", "label": "résultat sûr"}, {"tone": "r", "label": "cassé, fuite"}],
    "entities": ents, "steps": steps,
}
flat_hosts(lesson)
write(lesson, *outputs(HERE, "injection.scene.json", "sql-parameters-injection"))
