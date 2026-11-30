"""Scènes du bit « Faire évoluer un schéma : les migrations » (courses-node/db-migrations), kit Feuilleté.

Exemple : la base des livres et des emprunts, qui gagne une colonne isbn puis une colonne returned_at.
Dessin (le même pour toute la stack node-databases) :
- un fichier de migration = un bloc fichier jaune (y) ; le programme qui les applique = un nœud pervenche (v) ;
- une base = un cylindre bleu (b), qui porte dans sa carte la table de suivi ;
- ce qui est appliqué = vert (g) ; ce qui manque ou a changé = rose (r) ; ce qui attend = estompé (dim).
Lecture de bas en haut : les fichiers devant, la base au fond.
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools" / "scenes"))
from paths import outputs
from scene_kit import flat_hosts, G, L, scene, send, wait, write, hud

ents = [
    # 1. les bases qui divergent
    {"id": "code", "kind": "program", "at": G(0, 8), "tone": "v", "title": "application v3",
     "detail": "La nouvelle version du code lit la colonne `isbn`."},
    {"id": "dev", "kind": "store", "at": G(-8, -4), "tone": "b", "title": "base", "sub": "ton poste"},
    {"id": "test", "kind": "store", "at": G(0, -4), "tone": "b", "sub": "recette"},
    {"id": "prod", "kind": "store", "at": G(8, -4), "tone": "b", "sub": "production"},
    # 2 et 3. le principe
    {"id": "m1", "kind": "file", "at": G(-8, 8), "size": [1.8, 1.8, 0.45], "tone": "y", "title": "001-create.sql",
     "detail": "Une **migration** : un fichier SQL numéroté, qui fait passer le schéma d'un état au suivant."},
    {"id": "m2", "kind": "file", "at": G(-4, 8), "size": [1.8, 1.8, 0.45], "tone": "y", "title": "002-add-isbn.sql"},
    {"id": "m3", "kind": "file", "at": G(0, 8), "size": [1.8, 1.8, 0.45], "tone": "y", "title": "003-add-returned-at.sql"},
    {"id": "m4", "kind": "file", "at": G(4, 8), "size": [1.8, 1.8, 0.45], "tone": "y", "title": "004-index-title.sql"},
    {"id": "runner", "kind": "node", "at": G(-2, 0), "tone": "v", "title": "migrate.js",
     "detail": "Le programme qui lit le dossier, compare avec la table de suivi, et applique ce qui manque, dans l'ordre."},
    {"id": "db", "kind": "store", "at": G(-2, -9), "tone": "b", "title": "base", "sub": "table migrations",
     "detail": "La table `migrations` note chaque fichier appliqué : son nom, la date, et une empreinte de son contenu."},
]
steps = []

V = "schéma attendu"
steps.append({
    "id": "drift", "label": "dérive", "title": "Le code change, les bases ne suivent pas toutes",
    "body": ["Trois bases, trois états du schéma : la nouvelle version ne marche que sur l'une d'elles."],
    "hud": [{"label": V, "value": "v3 : avec isbn"}],
    "show": ["code", {"id": "dev", "label": "v3"}, {"id": "test", "label": "v2"}, {"id": "prod", "label": "v1"}],
    "links": [L("code", "dev"), L("code", "test"), L("code", "prod")],
    "script": [
        wait(700),
        send(["code", "dev"], tone="v", label="SELECT isbn", reply="ok"),
        scene(say="Sur ton poste, tu as ajouté la colonne `isbn` **à la main** : le code marche.",
              set=[{"id": "dev", "tone": "g"}]),
        send(["code", "prod"], tone="v", label="SELECT isbn", reply="erreur"),
        scene(say="En production, personne ne l'a ajoutée : `no such column: isbn`.",
              set=[{"id": "prod", "tone": "r", "label": "v1 : pas d'isbn"}]),
        wait(800),
        scene(say="Qui a lancé quoi, sur quelle base ? Sans trace, **personne ne sait** dans quel état est chaque schéma.",
              set=[{"id": "test", "label": "v2 ? v3 ?"}]),
        wait(2200),
    ],
})

A = "appliquées"
steps.append({
    "id": "principle", "label": "le principe", "title": "Des scripts numérotés, et une table qui note ce qui est fait",
    "body": ["Le programme de migration applique, dans l'ordre, les fichiers que la base n'a pas encore vus."],
    "hud": [{"label": A, "value": "001, 002"}],
    "show": [{"id": "m1", "tone": "g"}, {"id": "m2", "tone": "g"}, {"id": "m3", "dim": True}, "runner", "db"],
    "links": [L("m1", "runner"), L("m2", "runner"), L("runner", "db")],
    "script": [
        wait(700),
        scene(set=[{"id": "m3", "dim": False}], link=[L("m3", "runner")],
              say="Une nouvelle migration arrive dans le dossier : `003-add-returned-at.sql`.", ms=600),
        send(["runner", "db"], tone="v", label="SELECT … migrations", reply="001, 002"),
        scene(say="`migrate.js` demande à la base ce qui est **déjà appliqué** : 001 et 002.",
              set=[{"id": "runner", "label": "manque : 003"}]),
        send(["m3", "runner", "db"], tone="y", label="ALTER TABLE loans …"),
        scene(say="Il applique **seulement 003**, dans une transaction : tout le fichier passe, ou rien.",
              set=[{"id": "m3", "tone": "g"}]),
        send(["runner", "db"], tone="v", label="INSERT INTO migrations"),
        scene(say="Puis il le **note** dans la table. Relancé, il n'a plus rien à faire ; sur une base vide, il rejoue tout, dans l'ordre.",
              hud=[hud(A, "001, 002, 003", "g")]),
        wait(2200),
    ],
})

steps.append({
    "id": "never-edit", "label": "jamais modifier", "title": "Une migration passée ne se modifie pas : on en écrit une nouvelle",
    "body": ["La table garde l'empreinte de chaque fichier ; un fichier qui a changé est refusé."],
    "hud": [{"label": A, "value": "001, 002, 003"}],
    "show": [{"id": "m1", "tone": "g"}, {"id": "m2", "tone": "g"}, {"id": "m3", "tone": "g"}, "runner", "db"],
    "links": [L("m1", "runner"), L("m2", "runner"), L("m3", "runner"), L("runner", "db")],
    "script": [
        wait(700),
        scene(set=[{"id": "m2", "tone": "r", "label": "modifié"}],
              say="On ajoute un index en **modifiant** `002`, déjà appliqué sur toutes les bases.", ms=600),
        send(["runner", "db"], tone="v", label="empreintes ?", reply="002 : a3f9…"),
        scene(say="`migrate.js` compare l'**empreinte** du fichier à celle notée : elles diffèrent. Il refuse, et sort en erreur.",
              set=[{"id": "runner", "label": "002 a changé : stop", "tone": "r"}]),
        wait(800),
        scene(say="Sans ce contrôle, rien ne se passerait : 002 est noté appliqué. Les bases existantes n'auraient **jamais** l'index, les nouvelles si.",
              set=[{"id": "db", "label": "sans l'index"}]),
        wait(800),
        scene(set=[{"id": "m2", "tone": "g", "label": None}, {"id": "runner", "label": None, "tone": "v"}],
              show=["m4"], link=[L("m4", "runner")],
              say="Le bon geste : remettre 002 tel quel, et écrire la modification dans **004**.", ms=700),
        send(["m4", "runner", "db"], tone="y", label="CREATE INDEX …"),
        scene(say="004 s'applique partout de la même façon : toutes les bases arrivent au **même schéma**.",
              set=[{"id": "m4", "tone": "g"}, {"id": "db", "label": "avec l'index"}], hud=[hud(A, "001 à 004", "g")]),
        wait(2200),
    ],
})

T = "table de suivi"
steps.append({
    "id": "tools", "label": "les outils", "title": "Flyway, Liquibase, Knex, TypeORM : le même mécanisme",
    "body": ["Chaque outil a ses fichiers et sa table de suivi ; le principe ne change pas."],
    "hud": [{"label": "outil", "value": "à la main"}, {"label": T, "value": "migrations"}],
    "show": [{"id": "m1", "tone": "g"}, {"id": "m2", "tone": "g"}, {"id": "m3", "tone": "g"}, "runner", "db"],
    "links": [L("m1", "runner"), L("m2", "runner"), L("m3", "runner"), L("runner", "db")],
    "script": [
        wait(700),
        scene(set=[{"id": "runner", "title": "Flyway"}, {"id": "m1", "title": "V1__create.sql"},
                   {"id": "m2", "title": "V2__add_isbn.sql"}, {"id": "m3", "title": "V3__add_returned_at.sql"},
                   {"id": "db", "sub": "flyway_schema_history"}],
              hud=[hud("outil", "Flyway", "v"), hud(T, "flyway_schema_history", "v")],
              say="**Flyway** (Java, mais pour toute appli) : des fichiers `V1__…sql`, une table d'historique avec un checksum.", ms=800),
        wait(1200),
        scene(set=[{"id": "runner", "title": "Liquibase"}, {"id": "m1", "title": "changelog.xml"},
                   {"id": "m2", "title": "changeset 2"}, {"id": "m3", "title": "changeset 3"},
                   {"id": "db", "sub": "DATABASECHANGELOG"}],
              hud=[hud("outil", "Liquibase", "v"), hud(T, "DATABASECHANGELOG", "v")],
              say="**Liquibase** : des *changesets* en SQL, XML ou YAML, une table `DATABASECHANGELOG` avec une empreinte.", ms=800),
        wait(1200),
        scene(set=[{"id": "runner", "title": "knex migrate"}, {"id": "m1", "title": "…_create_books.mjs"},
                   {"id": "m2", "title": "…_add_isbn.mjs"}, {"id": "m3", "title": "…_add_returned_at.mjs"},
                   {"id": "db", "sub": "knex_migrations"}],
              hud=[hud("outil", "Knex", "v"), hud(T, "knex_migrations", "v")],
              say="**Knex** : des migrations en JavaScript (`up`, `down`), une table `knex_migrations`, sans empreinte.", ms=800),
        wait(1200),
        scene(set=[{"id": "runner", "title": "typeorm migration"}, {"id": "m1", "title": "…-CreateBooks.js"},
                   {"id": "m2", "title": "…-AddIsbn.js"}, {"id": "m3", "title": "…-AddReturnedAt.js"},
                   {"id": "db", "sub": "migrations"}],
              hud=[hud("outil", "TypeORM", "v"), hud(T, "migrations", "v")],
              say="**TypeORM** : des classes `up` / `down`, qu'il sait **générer** en comparant tes entités à la base.", ms=800),
        wait(2200),
    ],
})

lesson = {
    "format": "bl-scenes/0.3", "id": "node-db-migrations", "title": "Les migrations", "lang": "fr", "kit": "feuillete",
    "legend": [{"tone": "y", "label": "migration"}, {"tone": "v", "label": "outil de migration"},
               {"tone": "b", "label": "base de données"}, {"tone": "g", "label": "appliquée"}, {"tone": "r", "label": "manque, a changé"}],
    "entities": ents, "steps": steps,
}
flat_hosts(lesson)
write(lesson, *outputs(HERE, "migrations.scene.json", "db-migrations-migrations"))
