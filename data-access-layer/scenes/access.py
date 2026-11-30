"""Scènes du bit « Organiser l'accès aux données » (courses-node/data-access-layer), kit Feuilleté.

Exemple : une petite application de livres et d'emprunts, qui lit et écrit dans une base.
Dessin, une règle par sorte (le même pour toute la stack node-databases) :
- le code de l'application (une fonction, un module, une route) = un bloc programme pervenche (v) ;
- le pool = un socle plat (flat_hosts) qui porte ses connexions ; chaque connexion ouverte est reliée au serveur ;
- un module partagé (db.js) ou un fichier = un bloc fichier jaune (y) ;
- la base de données = un cylindre bleu (b) ; une connexion = un lien vers la base, comptée dans un encart ;
- le repository = un nœud rose (r) ; une couche d'outil (ORM, query builder, driver) = un nœud neutre (n) ;
- une requête = un paquet pervenche (v) ; ce qui revient = vert (g) ; ce qui attend est estompé (dim).
Lecture de bas en haut : le code qui appelle devant, la base au fond.
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools" / "scenes"))
from paths import outputs
from scene_kit import flat_hosts, G, L, scene, send, wait, write, hud

ents = [
    # 1. une connexion par requête
    {"id": "db", "kind": "store", "at": G(0, -8), "tone": "b", "title": "base", "sub": "library.db",
     "detail": "La **base de données** : ici un fichier SQLite, ailleurs un serveur PostgreSQL ou MySQL."},
    {"id": "f1", "kind": "program", "at": G(-7, 6), "tone": "v", "title": "listBooks()",
     "detail": "Chaque fonction ouvre **sa** connexion, lance sa requête, puis la ferme."},
    {"id": "f2", "kind": "program", "at": G(0, 6), "tone": "v", "title": "findBook(2)"},
    {"id": "f3", "kind": "program", "at": G(7, 6), "tone": "v", "title": "lendBook(2)"},
    # 2. le module de connexion
    {"id": "dbjs", "kind": "file", "at": G(0, -1), "tone": "y", "title": "db.js",
     "detail": "Le module qui ouvre la connexion. Node l'évalue **une seule fois**, au premier `import`, puis rend le même module à chaque `import` suivant."},
    {"id": "books", "kind": "program", "at": G(-6, 7), "tone": "v", "title": "books.js"},
    {"id": "loans", "kind": "program", "at": G(6, 7), "tone": "v", "title": "loans.js"},
    # 3. le pool
    {"id": "pg", "kind": "store", "at": G(0, -10), "tone": "b", "title": "serveur PostgreSQL",
     "detail": "Un **serveur** de base : chaque connexion est une connexion réseau authentifiée, et un processus côté serveur."},
    {"id": "pool", "kind": "layer", "at": G(0, -1), "size": [6.4, 3.2, 0.5], "tone": "n", "title": "pool",
     "sub": "jusqu'à 3 connexions, gardées ouvertes",
     "detail": "Le **pool** ouvre ses connexions à la demande, les garde ouvertes après usage et les prête aux requêtes, une à la fois."},
    {"id": "c1", "kind": "file", "in": "pool", "at": [-1.9, 0, 0.5], "size": [1.2, 1.2, 0.35], "tone": "n"},
    {"id": "c2", "kind": "file", "in": "pool", "at": [0, 0, 0.5], "size": [1.2, 1.2, 0.35], "tone": "n"},
    {"id": "c3", "kind": "file", "in": "pool", "at": [1.9, 0, 0.5], "size": [1.2, 1.2, 0.35], "tone": "n"},
    {"id": "r1", "kind": "program", "at": G(-8, 12), "tone": "v", "title": "requête",
     "detail": "Cinq requêtes arrivent en même temps, par exemple cinq visiteurs d'un site."},
    {"id": "r2", "kind": "program", "at": G(-4, 12), "tone": "v"},
    {"id": "r3", "kind": "program", "at": G(0, 12), "tone": "v"},
    {"id": "r4", "kind": "program", "at": G(4, 12), "tone": "v"},
    {"id": "r5", "kind": "program", "at": G(8, 12), "tone": "v"},
    # 4. le repository
    {"id": "route", "kind": "program", "at": G(-6, 8), "tone": "v", "title": "route GET /books"},
    {"id": "import", "kind": "program", "at": G(6, 8), "tone": "v", "title": "import d'un CSV"},
    {"id": "repo", "kind": "node", "at": G(0, 0), "tone": "r", "title": "bookRepository",
     "sub": "findAll, findById, create",
     "detail": "Le **repository** : un objet qui offre des opérations sur les livres, et le seul endroit où s'écrit leur SQL."},
    {"id": "db4", "kind": "store", "at": G(0, -9), "tone": "b", "title": "base"},
    # 5. les étages
    {"id": "app5", "kind": "program", "at": G(-12, 7), "tone": "v", "title": "ton code"},
    {"id": "repo5", "kind": "node", "at": G(-7, 4), "size": [2.2, 2.2, 0.9], "tone": "r", "title": "repository"},
    {"id": "orm", "kind": "node", "at": G(-2, 1), "size": [2.2, 2.2, 0.9], "tone": "n", "title": "ORM", "sub": "TypeORM",
     "detail": "L'**ORM** fait correspondre des objets JavaScript et des lignes de tables : il écrit le SQL à ta place."},
    {"id": "qb", "kind": "node", "at": G(3, -2), "size": [2.2, 2.2, 0.9], "tone": "n", "title": "query builder",
     "detail": "Le **query builder** fabrique le texte SQL à partir d'appels de fonctions. Knex en est un ; TypeORM a le sien, dessous."},
    {"id": "drv", "kind": "node", "at": G(8, -5), "size": [2.2, 2.2, 0.9], "tone": "n", "title": "driver",
     "sub": "node:sqlite, better-sqlite3, pg",
     "detail": "Le **driver** envoie le SQL à la base et rend les lignes. C'est l'étage le plus bas que tu écris toi-même."},
    {"id": "db5", "kind": "store", "at": G(13, -8), "tone": "b", "title": "base"},
]
steps = []

C = "connexions"
steps.append({
    "id": "per-call", "label": "par requête", "title": "Chaque fonction ouvre sa connexion",
    "body": ["Trois fonctions, trois connexions : la même ouverture répétée à chaque appel."],
    "hud": [{"label": C, "value": "0"}, {"label": "ouvertures", "value": "0"}],
    "show": ["db", "f1", "f2", "f3"], "links": [],
    "script": [wait(700)] + [x for i, (f, q) in enumerate((("f1", "SELECT …"), ("f2", "SELECT … WHERE id = 2"), ("f3", "INSERT INTO loans …"))) for x in (
        scene(link=[L(f, "db")], hud=[hud(C, "1", "y"), hud("ouvertures", str(i + 1))],
              say=("`listBooks()` **ouvre une connexion** à la base." if i == 0 else None), ms=500),
        send([f, "db"], tone="v", label=q, reply="lignes"),
        scene(unlink=[L(f, "db")], hud=[hud(C, "0", None)],
              say=("Sa requête faite, elle **ferme** la connexion." if i == 0 else
                   "`findBook(2)` refait les mêmes gestes : ouvrir, demander, fermer." if i == 1 else
                   "Trois appels, **trois ouvertures**. Le code se répète, et chaque ouverture a un coût."), ms=500),
    )] + [wait(2200)],
})

E = "db.js évalué"
steps.append({
    "id": "single", "label": "module unique", "title": "Un module évalué une fois : une connexion pour tous",
    "body": ["Le premier `import` évalue `db.js` et ouvre la connexion ; les suivants reçoivent le même module."],
    "hud": [{"label": E, "value": "0"}, {"label": C, "value": "0"}],
    "show": ["db", "books", "loans"], "links": [],
    "script": [
        wait(700),
        scene(show=["dbjs"], link=[L("books", "dbjs")], ms=600),
        send(["books", "dbjs"], tone="y", label="import { db }"),
        scene(say="`books.js` importe `db.js` : Node **évalue** le module, qui ouvre la connexion.",
              link=[L("dbjs", "db")], hud=[hud(E, "1", "y"), hud(C, "1", "y")]),
        wait(900),
        scene(link=[L("loans", "dbjs")], ms=500),
        send(["loans", "dbjs"], tone="y", label="import { db }"),
        scene(say="`loans.js` l'importe aussi : le module est **déjà évalué**, Node rend le même objet `db`.",
              hud=[hud(E, "1", "g"), hud(C, "1", "g")]),
        wait(900),
        send(["books", "dbjs", "db"], tone="v", label="SELECT …", reply="lignes"),
        send(["loans", "dbjs", "db"], tone="v", label="INSERT …", reply="ok"),
        scene(say="Les deux modules passent par **la même connexion** : un singleton, sans classe ni mot-clé.",
              set=[{"id": "dbjs", "label": "un seul objet db"}]),
        wait(2200),
    ],
})

O = "occupées"
W = "en attente"
steps.append({
    "id": "pool", "label": "pool", "title": "Un pool garde les connexions ouvertes, et les réutilise",
    "body": ["Avec un serveur de base, l'application ouvre ses connexions à la demande, puis les garde ouvertes et les prête."],
    "hud": [{"label": O, "value": "0 / 3"}, {"label": W, "value": "0"}],
    "show": ["pg", "pool", "c1", "c2", "c3", "r1", "r2", "r3", "r4", "r5"],
    "links": [],
    "script": [
        wait(800),
        scene(say="Le **pool** démarre vide : il n'ouvre une connexion qu'à la première demande, jusqu'à trois.",
              set=[{"id": "pool", "note": "0 ouverte"}] + [{"id": c, "dim": True} for c in ("c1", "c2", "c3")], ms=300),
        wait(700),
        scene(link=[L("r1", "c1"), L("r2", "c2"), L("r3", "c3"), L("c1", "pg"), L("c2", "pg"), L("c3", "pg")],
              set=[{"id": c, "tone": "g", "dim": False} for c in ("c1", "c2", "c3")] + [{"id": "pool", "note": "3 ouvertes, prêtées"}],
              hud=[hud(O, "3 / 3", "y")], ms=600),
        send(["r1", "c1", "pg"], tone="v", label="SELECT"),
        scene(say="Trois requêtes arrivent ensemble : le pool ouvre trois connexions et en **prête** une à chacune ; les suivantes attendent.",
              set=[{"id": "r4", "dim": True, "label": "attend"}, {"id": "r5", "dim": True, "label": "attend"}],
              hud=[hud(W, "2", "r")]),
        wait(900),
        send(["c1", "r1"], tone="g", label="lignes"),
        scene(say="Une requête a fini : elle **rend** sa connexion, que le pool **garde ouverte** et prête à la suivante, sans la rouvrir.",
              unlink=[L("r1", "c1")], link=[L("r4", "c1")], hide=["r1"],
              set=[{"id": "r4", "dim": False, "label": None, "at": G(-8, 12)}], hud=[hud(W, "1", "r")]),
        send(["r4", "c1", "pg"], tone="v", label="SELECT"),
        scene(say="Le nombre de connexions reste **borné** : le serveur n'en voit jamais plus de trois venues de cette application.",
              set=[{"id": "pool", "note": "jamais plus de 3"}]),
        wait(2200),
    ],
})

S = "fichiers à SQL"
steps.append({
    "id": "repository", "label": "repository", "title": "Le repository : le SQL des livres à un seul endroit",
    "body": ["La route et l'import n'écrivent plus de SQL : ils appellent des opérations nommées."],
    "hud": [{"label": S, "value": "2"}],
    "show": ["route", "import", "db4"], "links": [L("route", "db4"), L("import", "db4")],
    "script": [
        wait(700),
        send(["route", "db4"], tone="v", label="SELECT … FROM books"),
        send(["import", "db4"], tone="v", label="INSERT INTO books …"),
        scene(say="Sans repository, chaque partie du code écrit **son propre SQL** : la même table, deux façons de la lire.",
              set=[{"id": "route", "label": "son SQL"}, {"id": "import", "label": "son SQL"}]),
        wait(900),
        scene(show=["repo"], unlink=[L("route", "db4"), L("import", "db4")],
              link=[L("route", "repo"), L("import", "repo"), L("repo", "db4")], hud=[hud(S, "1", "g")], ms=900),
        send(["route", "repo"], tone="v", label="findAll()"),
        send(["repo", "db4"], tone="v", label="SELECT …", reply="lignes"),
        scene(say="Le **repository** offre `findAll()`, `create()`… : le SQL des livres n'est plus écrit que là.",
              set=[{"id": "route", "label": "findAll()"}, {"id": "import", "label": "create()"}]),
        send(["import", "repo", "db4"], tone="v", label="create(livre)"),
        scene(say="Changer de base ou de requête ne touche plus qu'**un fichier**, et le reste du code se lit en mots du métier.",
              set=[{"id": "repo", "label": "seul à écrire du SQL"}]),
        wait(2200),
    ],
})

steps.append({
    "id": "layers", "label": "étages", "title": "Query builder et ORM : chacun cache un étage de plus",
    "body": ["Le même appel descend les étages ; chacun traduit pour celui du dessous."],
    "labels": "left",
    "show": ["app5", "repo5", "db5", {"id": "drv", "dim": True}, {"id": "qb", "dim": True}, {"id": "orm", "dim": True}],
    "links": [L("app5", "repo5"), L("repo5", "orm"), L("orm", "qb"), L("qb", "drv"), L("drv", "db5")],
    "script": [
        wait(700),
        send(["app5", "repo5"], tone="v", label="findById(2)"),
        scene(say="Ton code appelle le repository : **aucun SQL** à cet étage.", set=[{"id": "app5", "label": "aucun SQL"}], ms=300),
        scene(set=[{"id": "orm", "dim": False}], ms=500),
        send(["repo5", "orm"], tone="v", label="findOneBy({ id: 2 })"),
        scene(say="Avec un **ORM**, le repository demande un objet `Book` ; l'ORM sait quelle table et quelles colonnes.",
              set=[{"id": "orm", "label": "Book = table books"}]),
        scene(set=[{"id": "qb", "dim": False}], ms=500),
        send(["orm", "qb"], tone="v", label="where id = :id"),
        scene(say="Le **query builder** assemble le texte SQL et met la valeur à part, en paramètre.",
              set=[{"id": "qb", "label": "SQL + [2]"}]),
        scene(set=[{"id": "drv", "dim": False}], ms=500),
        send(["qb", "drv", "db5"], tone="v", label="SELECT … WHERE id = ?", reply="une ligne"),
        scene(say="Le **driver** envoie ce SQL à la base. Plus on monte, moins on écrit, et **moins on voit** la requête.",
              set=[{"id": "drv", "label": "envoie le SQL"}]),
        wait(2400),
    ],
})

lesson = {
    "format": "bl-scenes/0.3", "id": "node-data-access", "title": "Organiser l'accès aux données", "lang": "fr",
    "kit": "feuillete",
    "legend": [{"tone": "v", "label": "code, requête"}, {"tone": "y", "label": "module partagé"},
               {"tone": "b", "label": "base de données"}, {"tone": "r", "label": "repository"},
               {"tone": "g", "label": "résultat, prêtée"}],
    "entities": ents, "steps": steps,
}
flat_hosts(lesson)
write(lesson, *outputs(HERE, "access.scene.json", "data-access-layer-access"))
