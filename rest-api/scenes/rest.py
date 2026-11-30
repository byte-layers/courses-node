"""Scènes du bit « Une API REST : ressources, verbes et codes » (courses-node/rest-api), kit Feuilleté.

Dessin, une règle par sorte :
- le client (curl, une page, une autre application) = un bloc programme pervenche (v) à gauche ;
- l'API = un bloc neutre (n) au centre ;
- la collection /loans = un plateau neutre (n) à droite, chaque emprunt = un bloc fichier jaune (y) posé dessus.
Couleurs des réponses : succès vert (g), erreur du client jaune (y), erreur du serveur rouge (r).
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools" / "scenes"))
from paths import outputs
from scene_kit import G, L, scene, send, wait, write, hud

H = 0.55


def rel(sx, sy, z=H):
    x, y = G(sx, sy)
    return [x, y, z]


ents = [
    {"id": "client", "kind": "program", "at": G(-9, 0), "tone": "v", "title": "client",
     "detail": "Le **client** : `curl`, une page web, une application mobile ou un autre serveur."},
    {"id": "api", "kind": "node", "at": G(-1, 0), "tone": "n", "title": "API", "sub": "localhost:3050",
     "detail": "L'**API** reçoit des requêtes HTTP et répond en JSON."},
    {"id": "coll", "kind": "layer", "at": G(8, 0), "size": [5.2, 5.2, 0.55], "tone": "n", "title": "/loans",
     "detail": "La **collection** : tous les emprunts. Son adresse est `/loans`."},
    {"id": "l1", "kind": "file", "in": "coll", "at": rel(-1.6, -1.2), "size": [1.3, 1.3, 0.4], "tone": "y", "title": "/loans/1"},
    {"id": "l2", "kind": "file", "in": "coll", "at": rel(1.6, -1.2), "size": [1.3, 1.3, 0.4], "tone": "y", "title": "/loans/2"},
    {"id": "l3", "kind": "file", "in": "coll", "at": rel(0, 1.4), "size": [1.3, 1.3, 0.4], "tone": "y", "title": "/loans/3",
     "detail": "Un **élément** de la collection : l'emprunt n° 3, à l'adresse `/loans/3`."},
    {"id": "l4", "kind": "file", "in": "coll", "at": rel(1.9, 1.6), "size": [1.3, 1.3, 0.4], "tone": "g", "title": "/loans/4"},
]
steps = []
LINKS = [L("client", "api"), L("api", "coll")]

steps.append({
    "id": "resources", "label": "ressources", "title": "Une ressource, une adresse",
    "body": ["La collection a une adresse, chaque élément a la sienne : l'URL nomme la chose, pas l'action."],
    "labels": "left",
    "show": ["client", "api", "coll", "l1", "l2", "l3"],
    "links": LINKS,
    "script": [
        wait(700),
        scene(say="Une API REST range ses données en **ressources** : ici, des emprunts de livres.", set=[{"id": "coll", "label": "emprunts"}]),
        wait(900),
        scene(set=[{"id": "coll", "label": None}], ms=300),
        send(["client", "api", "coll"], label="GET /loans", reply="[3 emprunts]", tone="v"),
        scene(say="`/loans` désigne la **collection** entière : `GET /loans` la renvoie, sous forme de tableau JSON.",
              set=[{"id": "client", "label": "[…] 3 emprunts"}]),
        wait(1300),
        send(["client", "api", "l3"], label="GET /loans/3", reply="{ id: 3 }", tone="v"),
        scene(say="`/loans/3` désigne **un élément** : l'emprunt dont l'identifiant vaut 3.",
              set=[{"id": "client", "label": "{ id: 3, title: \"Dune\" }"}, {"id": "l3", "tone": "g"}]),
        wait(1500),
        scene(say="Le chemin ne contient que des noms : ce qu'on fait de la ressource, c'est le **verbe** HTTP qui le dit.",
              set=[{"id": "l3", "tone": "y"}, {"id": "client", "label": None}]),
        wait(2200),
    ],
})

V = "requête"
steps.append({
    "id": "verbs", "label": "verbes", "title": "Cinq verbes pour lire, créer, remplacer, modifier, supprimer",
    "body": ["La même adresse, `/loans/3`, change de sens selon le verbe."],
    "hud": [{"label": V, "value": "—"}, {"label": "CRUD", "value": "—"}],
    "labels": "left",
    "show": ["client", "api", "coll", "l1", "l2", "l3"],
    "links": LINKS,
    "script": [
        wait(700),
        send(["client", "api", "coll"], label="POST /loans", reply="201", tone="v"),
        scene(say="`POST /loans` avec un corps JSON **crée** un emprunt dans la collection ; l'API choisit son identifiant.",
              show=["l4"], hud=[hud(V, "POST /loans", "v"), hud("CRUD", "Create", "g")]),
        wait(1300),
        send(["client", "api", "l3"], label="GET /loans/3", reply="200", tone="v"),
        scene(say="`GET` **lit**, sans rien changer : on peut le rejouer autant de fois qu'on veut.",
              hud=[hud(V, "GET /loans/3", "v"), hud("CRUD", "Read", "g")]),
        wait(1100),
        send(["client", "api", "l3"], label="PUT /loans/3", reply="200", tone="v"),
        scene(say="`PUT` **remplace** l'emprunt entier par le corps envoyé ; `PATCH` n'en modifie que les champs envoyés.",
              set=[{"id": "l3", "label": "returned: true", "tone": "g"}],
              hud=[hud(V, "PUT /loans/3", "v"), hud("CRUD", "Update", "g")]),
        wait(1300),
        send(["client", "api", "l2"], label="DELETE /loans/2", reply="204", tone="v"),
        scene(say="`DELETE /loans/2` **supprime** l'emprunt n° 2. Rejouée, la même requête laisse le même état.",
              hide=["l2"], hud=[hud(V, "DELETE /loans/2", "v"), hud("CRUD", "Delete", "g")]),
        wait(2400),
    ],
})

S = "statut"
steps.append({
    "id": "codes", "label": "codes", "title": "Le code de statut dit comment ça s'est passé",
    "body": ["2xx : réussi ; 4xx : la requête du client est en cause ; 5xx : le serveur a échoué."],
    "hud": [{"label": S, "value": "—"}],
    "labels": "left",
    "show": ["client", "api", "coll", "l1", "l3"],
    "links": LINKS,
    "script": [
        wait(700),
        send(["client", "api", "coll"], label="POST /loans", reply="201 Created", tone="v"),
        scene(say="Une création réussie répond **201 Created**, avec l'emprunt créé et son adresse dans l'en-tête `Location`.",
              show=["l4"], hud=[hud(S, "201 Created", "g")]),
        wait(1300),
        send(["client", "api", "l4"], label="DELETE /loans/4", reply="204 No Content", tone="v"),
        scene(say="Une suppression réussie répond **204 No Content** : un succès, sans corps.",
              hide=["l4"], hud=[hud(S, "204 No Content", "g")]),
        wait(1300),
        send(["client", "api"], label="POST { title: \"\" }", reply="400", tone="v"),
        scene(say="Un titre vide : **400 Bad Request**. C'est la requête qui est fausse, le client doit la corriger.",
              set=[{"id": "client", "label": "400 : title vide"}], hud=[hud(S, "400 Bad Request", "y")]),
        wait(1300),
        send(["client", "api", "coll"], label="GET /loans/99", reply="404", tone="v"),
        scene(say="Un emprunt qui n'existe pas : **404 Not Found**.",
              set=[{"id": "client", "label": "404 : introuvable"}], hud=[hud(S, "404 Not Found", "y")]),
        wait(1300),
        scene(say="Le disque est plein au moment d'écrire : **500 Internal Server Error**. Le client n'y peut rien.",
              set=[{"id": "api", "tone": "r", "label": "écriture impossible"}, {"id": "client", "label": "500"}],
              hud=[hud(S, "500 Server Error", "r")]),
        wait(2400),
    ],
})

steps.append({
    "id": "pitfalls", "label": "pièges", "title": "Deux pièges : le verbe dans l'adresse, l'erreur en 200",
    "body": ["Une action cachée dans l'URL, ou une erreur répondue 200 : le client ne peut plus se fier au protocole."],
    "hud": [{"label": S, "value": "—"}],
    "labels": "left",
    "show": ["client", "api", "coll", "l1", "l3"],
    "links": LINKS,
    "script": [
        wait(700),
        send(["client", "api", "l3"], label="POST /supprimer?id=3", tone="n"),
        scene(say="`POST /supprimer?id=3` : le verbe est dans l'adresse. Un client, un cache ou un outil ne peut pas deviner ce que fait cette route.",
              set=[{"id": "api", "label": "/supprimer ?"}]),
        wait(1600),
        send(["client", "api", "l3"], label="DELETE /loans/3", reply="204", tone="v"),
        scene(say="La forme REST : `DELETE /loans/3`. N'importe quel client HTTP sait ce qu'elle fait.",
              hide=["l3"], set=[{"id": "api", "label": None}], hud=[hud(S, "204", "g")]),
        wait(1600),
        send(["client", "api", "coll"], label="GET /loans/99", reply="200 { error }", tone="n"),
        scene(say="Second piège : répondre **200** avec `{ \"error\": \"introuvable\" }`. Pour `fetch` ou `curl`, c'est un succès.",
              set=[{"id": "client", "label": "ok ? 200…"}], hud=[hud(S, "200 (faux succès)", "r")]),
        wait(1600),
        send(["client", "api", "coll"], label="GET /loans/99", reply="404 { error }", tone="v"),
        scene(say="Le bon code, **404**, plus un corps qui explique : le client teste le statut, l'humain lit le message.",
              set=[{"id": "client", "label": "404 : introuvable"}], hud=[hud(S, "404 Not Found", "y")]),
        wait(2400),
    ],
})

lesson = {
    "format": "bl-scenes/0.3", "id": "rest-api", "title": "Une API REST", "lang": "fr", "kit": "feuillete",
    "legend": [{"tone": "v", "label": "client"}, {"tone": "y", "label": "ressource"},
               {"tone": "g", "label": "succès"}, {"tone": "r", "label": "erreur serveur"}],
    "entities": ents, "steps": steps,
}
write(lesson, *outputs(HERE, "rest.scene.json", "rest-api"))
