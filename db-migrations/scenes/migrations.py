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
     "detail": "La nouvelle version du code lit la colonne `returned_at`."},
    {"id": "dev", "kind": "store", "at": G(-8, -4), "tone": "b", "title": "base", "sub": "ton poste"},
    {"id": "test", "kind": "store", "at": G(0, -4), "tone": "b", "sub": "recette"},
    {"id": "prod", "kind": "store", "at": G(8, -4), "tone": "b", "sub": "production"},
    # 2 et 3. le principe
    {"id": "m1", "kind": "file", "at": G(-13, 9), "size": [1.8, 1.8, 0.45], "tone": "y", "title": "001-create.sql",
     "detail": "Une **migration** : un fichier SQL numéroté, qui fait passer le schéma d'un état au suivant."},
    {"id": "m2", "kind": "file", "at": G(-6, 9), "size": [1.8, 1.8, 0.45], "tone": "y", "title": "002-add-isbn.sql"},
    {"id": "m3", "kind": "file", "at": G(1, 9), "size": [1.8, 1.8, 0.45], "tone": "y", "title": "003-add-returned-at.sql"},
    {"id": "m4", "kind": "file", "at": G(8, 9), "size": [1.8, 1.8, 0.45], "tone": "y", "title": "004-index-title.sql"},
    {"id": "runner", "kind": "node", "at": G(-3, 0), "tone": "v", "title": "migrate.js",
     "detail": "Le programme qui lit le dossier, compare avec la table de suivi, et applique ce qui manque, dans l'ordre."},
    {"id": "db", "kind": "store", "at": G(-3, -10), "tone": "b", "title": "base", "sub": "table migrations",
     "detail": "La table `migrations` note chaque fichier appliqué : son nom, la date, et une empreinte de son contenu."},
]
steps = []

V = "schéma attendu"
steps.append({
    "id": "drift", "label": "dérive", "title": "Le code change, les bases ne suivent pas toutes",
    "body": ["Trois bases, trois états du schéma : la nouvelle version ne marche que sur l'une d'elles."],
    "hud": [{"label": V, "value": "v3"}, {"label": "ton poste", "value": "?"}, {"label": "recette", "value": "?"},
            {"label": "production", "value": "?"}],
    "show": ["code", "dev", "test", "prod"],
    "links": [L("code", "dev"), L("code", "test"), L("code", "prod")],
    "script": [
        wait(700),
        send(["code", "dev"], tone="v", label="SELECT returned_at", reply="ok"),
        scene(say="Sur ton poste, tu as ajouté la colonne `returned_at` **à la main** : le code marche.",
              set=[{"id": "dev", "tone": "g"}], hud=[hud("ton poste", "v3", "g")]),
        send(["code", "prod"], tone="v", label="SELECT returned_at", reply="erreur"),
        scene(say="En production, personne ne l'a ajoutée : `no such column: returned_at`.",
              set=[{"id": "prod", "tone": "r"}], hud=[hud("production", "v1 ou v2", "r")]),
        wait(800),
        scene(say="Et la recette ? Qui a lancé quoi, sur quelle base ? Sans trace, **personne ne sait** dans quel état est chaque schéma.",
              set=[{"id": "test", "tone": "y"}], hud=[hud("recette", "inconnu", "y")]),
        wait(2200),
    ],
})

A = "appliquées"
P = "en attente"
MOD = "modifiées"
ERR = "en erreur"
ADD = "ajoutées"
steps.append({
    "id": "principle", "label": "le principe", "title": "Des scripts numérotés, et une table qui note ce qui est fait",
    "body": ["Le programme de migration applique, dans l'ordre, les fichiers que la base n'a pas encore vus."],
    "hud": [{"label": A, "value": "001, 002"}, {"label": P, "value": "—"}],
    "show": [{"id": "m1", "tone": "g"}, {"id": "m2", "tone": "g"}, {"id": "m3", "dim": True}, "runner", "db"],
    "links": [L("m1", "runner"), L("m2", "runner"), L("runner", "db")],
    "script": [
        wait(700),
        scene(set=[{"id": "m3", "dim": False}], link=[L("m3", "runner")],
              say="Une nouvelle migration arrive dans le dossier : `003-add-returned-at.sql`.", ms=600),
        send(["runner", "db"], tone="v", label="SELECT … migrations", reply="001, 002"),
        scene(say="`migrate.js` demande à la base ce qui est **déjà appliqué** : 001 et 002.",
              hud=[hud(P, "003", "y")]),
        send(["m3", "runner", "db"], tone="y", label="ALTER TABLE loans …"),
        scene(say="Il applique **seulement 003**, dans une transaction : tout le fichier passe, ou rien.",
              set=[{"id": "m3", "tone": "g"}]),
        send(["runner", "db"], tone="v", label="INSERT INTO migrations"),
        scene(say="Puis il le **note** dans la table. Relancé, il n'a plus rien à faire ; sur une base vide, il rejoue tout, dans l'ordre.",
              hud=[hud(A, "001, 002, 003", "g"), hud(P, "—", None)]),
        wait(2200),
    ],
})

steps.append({
    "id": "never-edit", "label": "jamais modifier", "title": "Une migration passée ne se modifie pas : on en écrit une nouvelle",
    "body": ["La table garde l'empreinte de chaque fichier ; un fichier qui a changé est refusé."],
    "hud": [{"label": A, "value": "001, 002, 003"}, {"label": MOD, "value": "aucune"}, {"label": ERR, "value": "aucune"},
            {"label": ADD, "value": "aucune"}],
    "show": [{"id": "m1", "tone": "g"}, {"id": "m2", "tone": "g"}, {"id": "m3", "tone": "g"}, "runner", "db"],
    "links": [L("m1", "runner"), L("m2", "runner"), L("m3", "runner"), L("runner", "db")],
    "script": [
        wait(700),
        scene(set=[{"id": "m2", "tone": "r"}], hud=[hud(MOD, "002", "r")],
              say="On ajoute un index en **modifiant** `002`, déjà appliqué sur toutes les bases.", ms=600),
        send(["runner", "db"], tone="v", label="empreintes ?", reply="002 : a3f9…"),
        scene(say="`migrate.js` compare l'**empreinte** du fichier à celle notée : elles diffèrent. Il refuse, et sort en erreur.",
              set=[{"id": "runner", "tone": "r"}], hud=[hud(ERR, "empreinte différente", "r")]),
        wait(800),
        scene(set=[{"id": "m2", "tone": "g"}, {"id": "runner", "tone": "v"}],
              hud=[hud(MOD, "aucune", None), hud(ERR, "aucune", None), hud(ADD, "004", "y")],
              show=["m4"], link=[L("m4", "runner")],
              say="Le bon geste : remettre 002 tel quel, et écrire la modification dans **004**.", ms=700),
        send(["m4", "runner", "db"], tone="y", label="CREATE INDEX …"),
        scene(say="004 s'applique partout de la même façon : toutes les bases arrivent au **même schéma**.",
              set=[{"id": "m4", "tone": "g"}], hud=[hud(A, "001 à 004", "g"), hud(ADD, "004", None)]),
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
