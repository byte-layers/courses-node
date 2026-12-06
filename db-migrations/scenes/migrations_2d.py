"""Scène 2D « les outils » du bit « Faire évoluer un schéma : les migrations » (courses-node/db-migrations), kit plan.

Choix du kit (règle du skill byte-layers-scenes) : l'étape compare côte à côte ce que contient chaque outil (ses fichiers,
sa table de suivi) et ce qu'il fait d'un fichier modifié → plan. Les étapes drift, principle et never-edit restent en
Feuilleté (migrations.py) : elles montrent des bases et des scripts qui avancent dans le temps.

Retour de Boris du 2026-12-03 (feedbacks/2026-11-30-node-bun-deno, message 33) : 2D, quelques outils côte à côte et un
« etc. », Prisma et Laravel cités, liste non exhaustive. Trois colonnes, une par famille : Flyway (tout langage), Knex
(Node, query builder), Prisma (Node, ORM) ; Laravel, Liquibase, TypeORM… dans la case « etc. ».
Comportements vérifiés : Flyway refuse (doc), Knex ne note que le nom (doc), Prisma 6.19.3 essayé le 2026-12-03, rejoué avec Prisma 7.10.1 le 2026-12-07 :
`_prisma_migrations` a une colonne checksum, `migrate dev` signale le fichier modifié (« was modified after it was applied ») et demande un reset ;
`migrate deploy` répond « No pending migrations », code 0, et `migrate status` « up to date ».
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


F = (6.6, 1.5)
COLS = [
    ("fw", "Flyway", -8, ["V1__create.sql", "V2__add_isbn.sql", "V3__returned_at.sql"],
     "flyway_schema_history", "nom + checksum"),
    ("kx", "Knex", 0, ["…_create_books.mjs", "…_add_isbn.mjs", "…_returned_at.mjs"],
     "knex_migrations", "nom, sans checksum"),
    ("pr", "Prisma", 8, ["…_init/migration.sql", "…_add_isbn/…sql", "…_returned_at/…sql"],
     "_prisma_migrations", "nom + checksum"),
]
ents, links = [], []
for k, title, x, files, table, sub in COLS:
    ents.append(ent(k, "layer", (x, 0), (7.6, 11.5), "n", title=title))
    ents.append(ent(k + "d", "layer", (0, -1.3), (7.0, 7.0), "n", parent=k, title="migrations"))
    for i, f in enumerate(files):
        ents.append(ent(f"{k}{i + 1}", "file", (0, -0.9 + i * 1.8), F, "y", parent=k + "d", title=f))
    ents.append(ent(k + "t", "store", (0, 4.1), (6.6, 2.2), "b", parent=k, title=table, sub=sub))
    links.append(L(k + "d", k + "t"))
ents[0]["detail"] = "**Flyway** : un outil à part, pour un projet en n'importe quel langage ; des fichiers SQL `V1__…`, une table d'historique qui garde le **checksum** de chacun."
ents[6]["detail"] = "**Knex** : le query builder d'un projet Node ; des migrations en JavaScript."
ents[12]["detail"] = "**Prisma** : l'ORM d'un projet Node ; il écrit lui-même ses migrations SQL."
ents.append(ent("etc", "node", (0, 7.9), (23.6, 2.0), "n", title="etc. : liste non exhaustive",
                sub="Liquibase, TypeORM, Laravel, Django, Rails…",
                detail="Même mécanisme partout : des fichiers dans l'ordre, une table qui note ce qui est fait."))

steps = [{
    "id": "tools", "label": "les outils", "title": "Flyway, Knex, Prisma… : le même mécanisme",
    "body": ["Chaque outil a ses fichiers et sa table de suivi ; ils diffèrent sur un fichier modifié après coup."],
    "hud": [{"label": "modifiée", "value": "aucune"}, {"label": "Flyway", "value": "—"}, {"label": "Knex", "value": "—"},
            {"label": "Prisma", "value": "—"}],
    "show": [x for c in COLS for x in (c[0], c[0] + "d", c[0] + "1", c[0] + "2", c[0] + "3", c[0] + "t")],
    "links": links,
    "script": [
        wait(700),
        send(["fwd", "fwt"], tone="g", label="V1, V2, V3"),
        scene(say="**Flyway** applique ses fichiers `V1__…sql` dans l'ordre et note chacun, avec son **checksum**.",
              set=[{"id": f"fw{i}", "tone": "g"} for i in (1, 2, 3)]),
        send(["kxd", "kxt"], tone="g", label="up(), dans l'ordre"),
        scene(say="**Knex** lance la fonction `up` de chaque migration JavaScript, et note son nom, **sans checksum**.",
              set=[{"id": f"kx{i}", "tone": "g"} for i in (1, 2, 3)]),
        send(["prd", "prt"], tone="g", label="migration.sql"),
        scene(say="**Prisma** écrit ses fichiers SQL lui-même, depuis `schema.prisma`, et garde leur **checksum**.",
              set=[{"id": f"pr{i}", "tone": "g"} for i in (1, 2, 3)]),
        wait(900),
        scene(say="Quelqu'un **modifie la migration 2**, déjà appliquée. Que voit chaque outil ?",
              set=[{"id": f"{k}2", "tone": "r"} for k in ("fw", "kx", "pr")],
              hud=[hud("modifiée", "add_isbn", "r")], ms=700),
        scene(say="Flyway compare les checksums et **refuse** de continuer.",
              set=[{"id": "fwt", "tone": "r"}], hud=[hud("Flyway", "refuse", "r")]),
        scene(say="Knex n'a pas de checksum : il ne **voit rien**.",
              hud=[hud("Knex", "ne voit rien", "y")]),
        scene(say="Prisma le **signale** avec `migrate dev`, sur ta base de développement ; `migrate deploy` ne bloque pas.",
              hud=[hud("Prisma", "signale (dev)", "y")]),
        wait(900),
        scene(show=["etc"], say="Et bien d'autres, dans tous les langages : **le même mécanisme**, des fichiers et une table."),
        wait(2400),
    ],
}]
# Retour de Boris du 2026-12-07 : l'animation va trop vite ; une pause après chaque temps.
steps[0]["script"] = [x for item in steps[0]["script"]
                      for x in ([item, wait(1400)] if "say" in item else [item])]

lesson = {"format": "bl-scenes/0.3", "id": "node-db-migrations-2d", "title": "Les outils de migration", "lang": "fr",
          "kit": "plan",
          "legend": [{"tone": "y", "label": "migration"}, {"tone": "b", "label": "table de suivi"},
                     {"tone": "g", "label": "appliquée"}, {"tone": "r", "label": "modifiée"}],
          "entities": ents, "steps": steps}
flat_hosts(lesson)
write(lesson, *outputs(HERE, "migrations-2d.scene.json", "node-db-migrations-2d"))
