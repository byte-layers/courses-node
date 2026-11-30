"""Scènes du bit « Query builder et ORM » (courses-node/query-builder-orm), kit Feuilleté.

Exemple : les livres et les emprunts, lus avec Knex puis avec TypeORM.
Dessin (le même pour toute la stack node-databases) :
- le code = un bloc programme pervenche (v) ; un outil (query builder, ORM) = un nœud neutre (n) ;
- la base ou une table = un cylindre bleu (b) ; un objet JavaScript = un plateau neutre qui porte une case par champ (y) ;
- une requête = un paquet pervenche (v) ; une valeur à part = jaune (y) ; ce qui revient = vert (g) ; le coût caché = rose (r).
Lecture de bas en haut : le code devant, la base au fond.
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools" / "scenes"))
from paths import outputs
from scene_kit import flat_hosts, G, L, scene, send, wait, write, hud

ents = [
    {"id": "code", "kind": "program", "at": G(-6, 7), "tone": "v", "title": "repository"},
    {"id": "knex", "kind": "node", "at": G(-6, -1), "tone": "n", "title": "Knex",
     "detail": "Le **query builder** : chaque appel ajoute un morceau de requête ; à la fin, il produit le texte SQL et la liste des valeurs."},
    {"id": "sqlite", "kind": "store", "at": G(-10, -9), "tone": "b", "title": "SQLite"},
    {"id": "pg", "kind": "store", "at": G(-2, -9), "tone": "b", "title": "PostgreSQL"},
    # ORM
    {"id": "obj", "kind": "layer", "at": G(-6, 6), "size": [4.4, 4.4, 0.5], "tone": "n", "title": "objet Book",
     "detail": "Un objet JavaScript, avec un champ par colonne."},
    {"id": "f-title", "kind": "file", "in": "obj", "at": [-1.1, 1.1, 0.5], "size": [1.3, 1.3, 0.35], "tone": "y", "title": "title"},
    {"id": "f-author", "kind": "file", "in": "obj", "at": [1.1, -1.1, 0.5], "size": [1.3, 1.3, 0.35], "tone": "y", "title": "author"},
    {"id": "orm", "kind": "node", "at": G(2, 0), "tone": "n", "title": "TypeORM",
     "detail": "L'**ORM** connaît la correspondance entité Book = table books, champ loanedAt = colonne loaned_at."},
    {"id": "books", "kind": "store", "at": G(8, -8), "tone": "b", "title": "table books"},
    # N+1
    {"id": "loop", "kind": "program", "at": G(0, 7), "tone": "v", "title": "liste des emprunts"},
    {"id": "orm3", "kind": "node", "at": G(0, 0), "tone": "n", "title": "ORM"},
    {"id": "db3", "kind": "store", "at": G(0, -8), "tone": "b", "title": "base"},
    # 5. choisir
    {"id": "p-schema", "kind": "file", "at": G(-9, 6), "size": [2, 2, 0.45], "tone": "y", "title": "schema.prisma"},
    {"id": "p-tool", "kind": "node", "at": G(-9, -3), "tone": "n", "title": "Prisma"},
    {"id": "d-schema", "kind": "file", "at": G(0, 6), "size": [2, 2, 0.45], "tone": "y", "title": "schema.ts"},
    {"id": "d-tool", "kind": "node", "at": G(0, -3), "tone": "n", "title": "Drizzle"},
    {"id": "t-schema", "kind": "file", "at": G(9, 6), "size": [2, 2, 0.45], "tone": "y", "title": "entités"},
    {"id": "t-tool", "kind": "node", "at": G(9, -3), "tone": "n", "title": "TypeORM"},
]
KNEX = ['knex("books")', '  .select("id", "title")', '  .whereLike("title", `%${text}%`)', '  .orderBy("title");']
steps = []

steps.append({
    "id": "builder", "label": "query builder", "title": "Le query builder écrit le SQL, la valeur reste à part",
    "body": ["Des appels de fonctions enchaînés ; Knex en tire le texte SQL du dialecte de la base, et ses valeurs."],
    "widgets": [{"kind": "editor", "title": "book-repository.js", "lang": "js", "lines": KNEX}],
    "hud": [{"label": "SQL", "value": "—"}, {"label": "valeurs", "value": "—"}],
    "show": ["code", "knex", "sqlite", {"id": "pg", "dim": True}],
    "links": [L("code", "knex"), L("knex", "sqlite"), L("knex", "pg")],
    "script": [
        wait(700),
        {"do": "line", "n": 1},
        send(["code", "knex"], tone="v", label="knex(\"books\")…"),
        scene(say="Le repository **enchaîne** des appels : la table, les colonnes, le filtre, le tri.",
              set=[{"id": "knex", "label": "assemble"}]),
        {"do": "line", "n": 0},
        scene(say="Knex en tire le **texte SQL**, et garde la saisie **à part**, en paramètre.",
              hud=[hud("SQL", "select … like ?", "v"), hud("valeurs", "['%dune%']", "y")]),
        send(["knex", "sqlite"], tone="v", label="select … like ?", reply="lignes"),
        scene(say="Envoyé à SQLite, le texte prend les guillemets de SQLite.", set=[{"id": "sqlite", "label": "`books`"}]),
        scene(set=[{"id": "pg", "dim": False}, {"id": "sqlite", "dim": True}], ms=500),
        send(["knex", "pg"], tone="v", label="select … like $1", reply="lignes"),
        scene(say="Avec PostgreSQL, **le même code** donne `\"books\"` et `$1` : Knex écrit le dialecte de chaque base.",
              set=[{"id": "pg", "label": "\"books\", $1"}], hud=[hud("SQL", "select … like $1", "v")]),
        wait(2200),
    ],
})

steps.append({
    "id": "orm", "label": "ORM", "title": "L'ORM : des objets à la place des lignes",
    "body": ["On sauve un objet, l'ORM écrit l'INSERT ; on demande des objets, il écrit le SELECT."],
    "show": ["obj", "f-title", "f-author", "orm", "books"],
    "links": [L("obj", "orm"), L("orm", "books")],
    "script": [
        wait(700),
        send(["obj", "orm"], tone="y", label="save(book)"),
        scene(say="Le code donne un **objet** `{ title, author }` à `save` : aucune ligne de SQL.",
              set=[{"id": "orm", "label": "Book = books"}]),
        send(["orm", "books"], tone="v", label="INSERT INTO \"books\" …"),
        scene(say="L'ORM sait que l'entité `Book` vit dans la table `books` : il écrit l'**INSERT**, avec les valeurs en paramètres.",
              set=[{"id": "books", "label": "1 ligne de plus"}]),
        wait(800),
        send(["obj", "orm", "books"], tone="v", label="findOneBy({ id: 1 })", reply="ligne"),
        scene(say="Dans l'autre sens, `findOneBy` rend un **objet**, déjà rempli à partir de la ligne.",
              set=[{"id": "obj", "label": "rempli par l'ORM"}]),
        wait(2200),
    ],
})

N = "requêtes"
steps.append({
    "id": "n-plus-one", "label": "N+1", "title": "Le N+1 : une requête par ligne, sans la voir",
    "body": ["Une boucle qui charge le livre de chaque emprunt envoie une requête par emprunt."],
    "hud": [{"label": N, "value": "0"}, {"label": "emprunts", "value": "5"}],
    "show": ["loop", "orm3", "db3"], "links": [L("loop", "orm3"), L("orm3", "db3")],
    "script": [
        wait(700),
        send(["loop", "orm3", "db3"], tone="v", label="find() : emprunts", reply="5 lignes"),
        scene(say="Une requête rend les **5 emprunts**, avec l'id de leur livre.", hud=[hud(N, "1", "v")]),
    ] + [x for i in range(5) for x in (
        send(["loop", "orm3", "db3"], tone="r", label=f"findOneBy livre {i + 1}", reply="1 ligne"),
        scene(hud=[hud(N, str(i + 2), "r")],
              say=("Puis la boucle demande le livre du premier emprunt…" if i == 0 else
                   "…et refait la même demande **pour chaque emprunt**." if i == 1 else None),
              ms=300),
    )] + [
        scene(say="**1 + N** requêtes : 6 ici, 1 001 pour mille emprunts. Le code, lui, n'a qu'une boucle de trois lignes.",
              set=[{"id": "loop", "label": "1 + N requêtes", "tone": "r"}]),
        wait(900),
        scene(hud=[hud(N, "0", None)], set=[{"id": "loop", "label": "relations: { book: true }", "tone": "v"}], ms=500),
        send(["loop", "orm3", "db3"], tone="g", label="SELECT … JOIN books", reply="5 lignes"),
        scene(say="Demander la relation d'avance donne **une seule requête**, avec une jointure.", hud=[hud(N, "1", "g")]),
        wait(2200),
    ],
})

LOG = ['$ SQL_LOG=1 node list-loans.js',
       'query: SELECT "Loan"."id" AS "Loan_id", "Loan"."borrower"',
       '  AS "Loan_borrower", … "Loan__Loan_book"."title" AS',
       '  "Loan__Loan_book_title" FROM "loans" "Loan" INNER JOIN',
       '  "books" "Loan__Loan_book" ON …']
steps.append({
    "id": "unread", "label": "le journal", "title": "Une requête qu'on ne lit plus : allumer le journal",
    "body": ["L'ORM écrit des requêtes que personne ne relit ; son journal les montre."],
    "widgets": [{"kind": "terminal", "title": "orm-lab — bash", "prompt": "orm-lab", "cwd": "~/byte-layers/node/orm-lab"}],
    "show": ["loop", "orm3", "db3"], "links": [L("loop", "orm3"), L("orm3", "db3")],
    "script": [
        wait(700),
        {"do": "type", "text": "SQL_LOG=1 node list-loans.js"},
        send(["loop", "orm3", "db3"], tone="v", label="find({ relations })", reply="lignes"),
        {"do": "output", "text": LOG[1]},
        {"do": "output", "text": LOG[2]},
        {"do": "output", "text": LOG[3]},
        {"do": "output", "text": LOG[4]},
        scene(say="Avec le **journal des requêtes** (`logging`), chaque SQL envoyé s'affiche : ici, des alias que tu n'aurais pas écrits.",
              set=[{"id": "orm3", "label": "logging : query"}]),
        wait(900),
        scene(say="On le lit **avant** de mettre en production : nombre de requêtes, jointures, colonnes lues. C'est là que se voient les N+1.",
              set=[{"id": "loop", "label": "relu"}]),
        wait(2200),
    ],
})

steps.append({
    "id": "choose", "label": "choisir", "title": "Prisma, Drizzle, TypeORM : où vit le schéma",
    "body": ["Trois outils, trois façons de décrire les tables dans le code."],
    "labels": "left",
    "show": ["p-schema", "p-tool", "d-schema", "d-tool", "t-schema", "t-tool"],
    "links": [L("p-schema", "p-tool"), L("d-schema", "d-tool"), L("t-schema", "t-tool")],
    "script": [
        wait(700),
        scene(set=[{"id": "p-tool", "label": "génère un client typé"}],
              say="**Prisma** : le schéma s'écrit dans son propre langage, `schema.prisma` ; une commande en **génère** un client typé et les migrations.", ms=500),
        wait(1100),
        scene(set=[{"id": "d-tool", "label": "API proche du SQL"}],
              say="**Drizzle** : le schéma est du TypeScript, et les requêtes **ressemblent au SQL** (`select().from(books).where(…)`).", ms=500),
        wait(1100),
        scene(set=[{"id": "t-tool", "label": "repositories, Nest"}],
              say="**TypeORM** : des entités (classes à décorateurs, ou `EntitySchema` en JavaScript) et des repositories ; NestJS l'intègre.", ms=500),
        wait(2200),
    ],
})

lesson = {
    "format": "bl-scenes/0.3", "id": "node-query-builder-orm", "title": "Query builder et ORM", "lang": "fr", "kit": "feuillete",
    "legend": [{"tone": "v", "label": "code, requête"}, {"tone": "n", "label": "outil"}, {"tone": "b", "label": "base"},
               {"tone": "y", "label": "valeur, objet"}, {"tone": "r", "label": "coût caché"}],
    "entities": ents, "steps": steps,
}
flat_hosts(lesson)
write(lesson, *outputs(HERE, "orm.scene.json", "query-builder-orm-orm"))
