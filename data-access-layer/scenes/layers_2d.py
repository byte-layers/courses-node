"""Scène 2D « étages » du bit « Organiser l'accès aux données » (courses-node/data-access-layer), kit plan.

Retour de Boris du 2026-12-02 (feedbacks/2026-11-30-node-bun-deno, message 30) : montrer deux chaînes pour le même
findById(2). En haut, sans ORM : le repository appelle un query builder (Knex). En bas, avec un ORM (TypeORM), qui a son
propre query builder dessous. Les deux query builders sont dans la même colonne ; le driver et la base sont communs.
Les autres étapes du bit restent en Feuilleté (access.py) : une leçon n'a qu'un kit.

Dessin : repository = rose (r), outils qui écrivent le SQL = neutre (n), driver = neutre, base = bleu (b).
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


N = (5.4, 2.2)
ents = [
    ent("za", "layer", (-5, -3), (19, 4.6), "n", title="sans ORM",
        detail="On peut s'arrêter au **query builder** : le repository l'appelle directement."),
    ent("ra", "node", (-6, 0), N, "r", parent="za", title="repository", sub="findById(2)"),
    ent("qa", "node", (6, 0), N, "n", parent="za", title="query builder", sub="Knex",
        detail="**Knex** fabrique le texte SQL à partir d'appels de fonctions."),
    ent("zb", "layer", (-5, 3), (19, 4.6), "n", title="avec un ORM",
        detail="Un **ORM** fait correspondre des objets et des tables ; dessous, il a **son propre query builder**."),
    ent("rb", "node", (-6, 0), N, "r", parent="zb", title="repository", sub="findById(2)"),
    ent("orm", "node", (0, 0), N, "n", parent="zb", title="ORM", sub="TypeORM",
        detail="L'**ORM** sait quelle table et quelles colonnes correspondent à l'objet `Book`."),
    ent("qb", "node", (6, 0), N, "n", parent="zb", title="son query builder", sub="createQueryBuilder()",
        detail="TypeORM fabrique son SQL avec **son propre query builder**, qu'on peut aussi appeler directement."),
    ent("drv", "node", (9.5, 0), N, "n", title="driver", sub="pg, better-sqlite3",
        detail="Le **driver** envoie le SQL à la base et rend les lignes."),
    ent("db", "node", (15.5, 0), (4.4, 2.4), "b", title="base", sub="books"),
]

steps = [{
    "id": "layers", "label": "étages", "title": "Query builder seul, ou ORM avec son query builder",
    "body": ["Le même `findById(2)`, par deux chemins : le SQL est écrit par Knex, ou par l'ORM et son query builder."],
    "hud": [{"label": "sans ORM", "value": "—"}, {"label": "avec un ORM", "value": "—"}],
    "show": ["za", "ra", "qa", "zb", "rb", "orm", "qb", "drv", "db"],
    "links": [L("ra", "qa"), L("qa", "drv"), L("rb", "orm"), L("orm", "qb"), L("qb", "drv"), L("drv", "db")],
    "script": [
        wait(700),
        send(["ra", "qa"], tone="v", label="knex(\"books\").where(…)"),
        scene(say="Sans ORM : le repository appelle un **query builder**, Knex, qui fabrique le SQL.",
              hud=[hud("sans ORM", "SQL par Knex", "n")]),
        send(["qa", "drv", "db"], tone="v", label="SELECT … WHERE id …", reply="une ligne"),
        wait(900),
        send(["rb", "orm"], tone="v", label="findOneBy({ id: 2 })"),
        scene(say="Avec un **ORM** : le repository demande un objet `Book`, l'ORM sait quelle table et quelles colonnes.",
              hud=[hud("avec un ORM", "objet Book", "n")]),
        send(["orm", "qb"], tone="v", label="where id = :id"),
        scene(say="Dessous, l'ORM a **son propre query builder** : c'est lui qui fabrique le SQL.",
              hud=[hud("avec un ORM", "SQL par TypeORM", "n")]),
        send(["qb", "drv", "db"], tone="v", label="SELECT … LIMIT 1", reply="une ligne"),
        scene(say="Dans les deux cas, le **driver** envoie le SQL, pas tout à fait le même. Plus on monte, moins on écrit, et **moins on voit** la requête.",
              set=[{"id": "drv", "sub": "le SQL reçu"}]),
        wait(2400),
    ],
}]

lesson = {"format": "bl-scenes/0.3", "id": "data-access-layers", "title": "Query builder et ORM", "lang": "fr",
          "kit": "plan",
          "legend": [{"tone": "r", "label": "repository"}, {"tone": "n", "label": "outil, driver"},
                     {"tone": "b", "label": "base de données"}],
          "entities": ents, "steps": steps}
flat_hosts(lesson)
write(lesson, *outputs(HERE, "layers-2d.scene.json", "data-access-layers"))
