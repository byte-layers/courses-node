"""Scènes du bit « Tester une API sans interface » (courses-node/api-clients), kit Feuilleté.

Dessin, une règle par sorte :
- un outil client (curl, Bruno, un fichier .http) = un bloc programme pervenche (v) à gauche ;
- l'API = un bloc neutre (n) à droite ;
- un fichier qu'on garde (requête enregistrée, collection) = un bloc fichier jaune (y) ;
- le dépôt Git du projet = un plateau neutre (n) qui porte des fichiers, aplati en socle par `flat_hosts` (règle 6).
Couleurs : réponse réussie verte (g), erreur du client jaune (y).
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools" / "scenes"))
from paths import outputs
from scene_kit import flat_hosts, G, L, scene, send, wait, write, hud

H = 0.55


def rel(sx, sy, z=H):
    x, y = G(sx, sy)
    return [x, y, z]


ents = [
    {"id": "curl", "kind": "program", "at": G(-8, -4), "tone": "v", "title": "curl",
     "detail": "`curl` : un client HTTP en ligne de commande, présent sur macOS, Linux et Windows 10+."},
    {"id": "bruno", "kind": "program", "at": G(-8, 4), "tone": "v", "title": "Bruno",
     "detail": "Un client HTTP graphique : on y enregistre ses requêtes dans une **collection**."},
    {"id": "api", "kind": "node", "at": G(3, 0), "tone": "n", "title": "API", "sub": "localhost:3050"},
    {"id": "repo", "kind": "layer", "at": G(-6, 11), "size": [5.6, 5.6, 0.5], "tone": "n", "title": "dépôt du projet"},
    {"id": "src", "kind": "file", "in": "repo", "at": rel(-1.8, -1.2), "size": [1.3, 1.3, 0.4], "tone": "n", "title": "src/"},
    {"id": "httpf", "kind": "file", "in": "repo", "at": rel(1.8, -1.2), "size": [1.3, 1.3, 0.4], "tone": "y", "title": "loans.http",
     "detail": "Un fichier `.http` : des requêtes écrites en texte, à côté du code, versionnées avec lui."},
    {"id": "bru", "kind": "file", "in": "repo", "at": rel(0, 1.6), "size": [1.3, 1.3, 0.4], "tone": "y", "title": "bruno/",
     "detail": "La collection Bruno : un fichier texte `.bru` par requête, qu'on versionne aussi."},
]
S = "statut"
steps = []

steps.append({
    "id": "curl", "label": "curl", "title": "curl : la requête écrite à la main",
    "body": ["Méthode, en-têtes, corps : tout s'écrit dans la commande, et `-i` montre la réponse complète."],
    "hud": [{"label": S, "value": "—"}],
    "labels": "left",
    "show": ["curl", "api"],
    "links": [L("curl", "api")],
    "script": [
        wait(700),
        send(["curl", "api"], label="GET /loans", reply="200 [ ]", tone="v"),
        scene(say="`curl http://localhost:3050/loans` envoie un `GET` et affiche le corps de la réponse.",
              set=[{"id": "curl", "label": "[ ]"}], hud=[hud(S, "200 OK", "g")]),
        wait(1300),
        send(["curl", "api"], label="POST + JSON", reply="201", tone="v"),
        scene(say="`-X POST` change la méthode, `-H` ajoute l'en-tête `Content-Type`, `-d` porte le corps JSON.",
              set=[{"id": "curl", "label": "{ id: 1, … }"}], hud=[hud(S, "201 Created", "g")]),
        wait(1300),
        send(["curl", "api"], label="POST sans Content-Type", reply="400", tone="n"),
        scene(say="Sans `Content-Type: application/json`, l'API ne lit pas le corps : elle répond **400**.",
              set=[{"id": "curl", "label": "400 : corps absent"}], hud=[hud(S, "400 Bad Request", "y")]),
        wait(2400),
    ],
})

steps.append({
    "id": "gui", "label": "client graphique", "title": "Bruno ou Postman : des requêtes qu'on garde",
    "body": ["Une collection range les requêtes ; une variable d'environnement change l'adresse de l'API d'un coup."],
    "hud": [{"label": "baseUrl", "value": "—"}],
    "labels": "left",
    "show": ["bruno", "api"],
    "links": [L("bruno", "api")],
    "script": [
        wait(700),
        scene(say="Dans Bruno, chaque requête est enregistrée, avec un nom : « Créer un emprunt », « Lister les emprunts ».",
              set=[{"id": "bruno", "label": "collection : 5 requêtes"}], hud=[hud("baseUrl", "localhost:3050", "v")]),
        wait(1100),
        send(["bruno", "api"], label="Créer un emprunt", reply="201", tone="v"),
        scene(say="Un clic rejoue la requête ; la réponse s'affiche mise en forme, avec son statut, sa durée et ses en-têtes.",
              set=[{"id": "bruno", "label": "201 · 22 ms"}]),
        wait(1300),
        scene(say="L'adresse vient d'une **variable** `baseUrl` : la changer pointe toute la collection vers une autre API.",
              set=[{"id": "api", "sub": "localhost:3051"}], hud=[hud("baseUrl", "localhost:3051", "g")]),
        send(["bruno", "api"], label="Lister les emprunts", reply="200", tone="v"),
        scene(say="Une **assertion** (`res.status: eq 201`) transforme la requête en petit test, rejouable en ligne de commande.",
              set=[{"id": "bruno", "label": "assertions : 2/2"}]),
        wait(2400),
    ],
})

steps.append({
    "id": "httpfile", "label": "fichier .http", "title": "Un fichier .http, versionné avec le code",
    "body": ["Les requêtes de test vivent dans le dépôt : un collègue qui clone le projet les a aussi."],
    "labels": "left",
    "show": ["curl", "bruno", "api", "repo", "src"],
    "links": [L("curl", "api"), L("bruno", "api")],
    "script": [
        wait(700),
        scene(say="Un fichier `loans.http` décrit des requêtes en texte : la méthode, l'adresse, les en-têtes, le corps.",
              show=["httpf"]),
        wait(1100),
        scene(say="Dans VS Code, l'extension REST Client ajoute au-dessus de chaque requête un lien **Send Request**.",
              link=[L("httpf", "api")]),
        send(["httpf", "api"], label="Send Request", reply="200", tone="y"),
        wait(1100),
        scene(say="La collection Bruno est faite, elle aussi, de fichiers texte : elle se range dans le même dépôt.",
              show=["bru"], link=[L("bruno", "bru")]),
        wait(1300),
        scene(say="Versionnées avec le code, les requêtes changent avec lui : la relecture d'une route nouvelle montre aussi la requête qui la teste.",
              set=[{"id": "repo", "note": "git commit"}]),
        wait(2400),
    ],
})

lesson = {
    "format": "bl-scenes/0.3", "id": "api-clients", "title": "Tester une API", "lang": "fr", "kit": "feuillete",
    "legend": [{"tone": "v", "label": "client HTTP"}, {"tone": "y", "label": "requêtes gardées"},
               {"tone": "g", "label": "succès"}],
    "entities": ents, "steps": steps,
}
flat_hosts(lesson)
write(lesson, *outputs(HERE, "clients.scene.json", "api-clients"))
