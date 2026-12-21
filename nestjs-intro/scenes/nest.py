"""Scènes du bit « NestJS : modules, contrôleurs, services, injection » (courses-node/nestjs-intro), kit Feuilleté.

Dessin, une règle par sorte :
- le client = un bloc programme pervenche (v) à gauche ;
- l'application Nest = un grand plateau neutre (n) ; un module = un plateau bleu (b) posé dessus ;
  le module, jamais visé, devient un socle plat (`flat_hosts`, règle 6) ;
- une classe écrite par vous (contrôleur, service) = un bloc fichier jaune (y) ;
- ce que Nest fournit (pipe, filtre d'exceptions, injecteur) = un bloc programme (v) dans l'application.
Couleurs : réponse réussie verte (g), refus jaune (y).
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
    {"id": "client", "kind": "program", "at": G(-11, 0), "tone": "v", "title": "client"},
    {"id": "pipe", "kind": "program", "at": G(-5, -1), "tone": "v", "title": "pipe",
     "detail": "Un **pipe** valide ou transforme un paramètre avant l'appel de la méthode."},
    {"id": "mod", "kind": "layer", "at": G(4, 0), "size": [6.2, 6.2, 0.55], "tone": "b", "title": "LoansModule",
     "detail": "Un **module** regroupe ce qui va ensemble : ici, tout ce qui concerne les emprunts. Le module racine, `AppModule`, l'importe."},
    {"id": "ctrl", "kind": "file", "in": "mod", "at": rel(-1.8, -1), "size": [1.5, 1.5, 0.4], "tone": "y", "title": "LoansController",
     "detail": "Le **contrôleur** reçoit les requêtes HTTP : une méthode par route."},
    {"id": "svc", "kind": "file", "in": "mod", "at": rel(1.8, 1), "size": [1.5, 1.5, 0.4], "tone": "y", "title": "LoansService",
     "detail": "Le **service** porte le métier et l'accès aux données ; il ne connaît pas HTTP."},
    {"id": "inj", "kind": "program", "at": G(-3, 9), "tone": "v", "title": "injecteur",
     "detail": "L'**injecteur** de Nest crée les services et les passe à ceux qui les demandent."},
]
R = "réponse"
steps = []

steps.append({
    "id": "structure", "label": "structure", "title": "Une structure imposée : modules, contrôleurs, services",
    "body": ["Chaque chose a sa place, et la même place dans tous les projets Nest."],
    "labels": "left",
    "show": ["client"],
    "links": [],
    "script": [
        wait(700),
        scene(say="Une application Nest est faite de **modules** : un module racine, et un module par partie du métier.",
              show=["mod"]),
        wait(1100),
        scene(say="Dans le module des emprunts, un **contrôleur** reçoit les requêtes HTTP…", show=["ctrl"],
              link=[L("client", "ctrl")]),
        wait(1100),
        scene(say="… et un **service** fait le travail : lire, créer, modifier les emprunts.", show=["svc"],
              link=[L("ctrl", "svc")]),
        wait(1100),
        send(["client", "ctrl", "svc"], label="GET /loans", reply="200 [ … ]", tone="v"),
        scene(say="Dessous, Nest utilise Express (ou Fastify, au choix) : le serveur HTTP est le même, l'organisation est imposée.",
              set=[{"id": "client", "label": "servi par Express"}]),
        wait(2400),
    ],
})

steps.append({
    "id": "controller", "label": "contrôleur", "title": "Le contrôleur : des routes écrites en décorateurs",
    "body": ["`@Controller('loans')` donne le préfixe, `@Get(':id')` la route, `@Param` et `@Body` les données."],
    "hud": [{"label": "route", "value": "—"}],
    "labels": "left",
    "show": ["client", "mod", "ctrl", "svc"],
    "links": [L("client", "ctrl"), L("ctrl", "svc")],
    "script": [
        wait(700),
        send(["client", "ctrl"], label="GET /loans/3", tone="v"),
        scene(say="La requête `GET /loans/3` arrive : Nest cherche le contrôleur dont le préfixe est `loans`…",
              hud=[hud("route", "@Controller('loans')", "v")]),
        wait(900),
        scene(say="… puis la méthode décorée par `@Get(':id')`. `@Param('id')` lui passe `\"3\"`, une chaîne.",
              set=[{"id": "ctrl", "label": "findOne(\"3\")"}], hud=[hud("route", "@Get(':id')", "v")]),
        wait(1100),
        send(["ctrl", "svc"], label="findOne(3)", reply="{ id: 3 }", tone="y"),
        scene(say="La méthode **renvoie** l'objet ; Nest l'écrit en JSON, avec le statut 200 (201 pour un `@Post`).",
              set=[{"id": "ctrl", "label": "return loan"}]),
        send(["ctrl", "client"], label="200 { id: 3 }", tone="g"),
        wait(2200),
    ],
})

steps.append({
    "id": "injection", "label": "injection", "title": "Le service et l'injection de dépendances",
    "body": ["Le contrôleur demande un `LoansService` dans son constructeur ; Nest en crée un et le lui donne."],
    "labels": "left",
    "show": ["client", "mod", "ctrl", "svc"],
    "links": [L("client", "ctrl")],
    "script": [
        wait(700),
        scene(say="`@Injectable()` sur `LoansService`, et `providers: [LoansService]` dans le module : Nest sait le créer.",
              show=["inj"], set=[{"id": "svc", "label": "@Injectable()"}]),
        wait(1200),
        scene(say="Le contrôleur écrit `constructor(private readonly loansService: LoansService)` : il **demande**, il ne crée pas.",
              set=[{"id": "ctrl", "label": "constructor(loansService)"}], link=[L("inj", "svc"), L("inj", "ctrl", dashed=True)]),
        wait(1000),
        send(["inj", "ctrl"], label="une instance", tone="v"),
        scene(say="Au démarrage, l'injecteur crée **une seule** instance du service et la passe au contrôleur : c'est l'**injection de dépendances**.",
              link=[L("ctrl", "svc")]),
        wait(1300),
        scene(say="Dans un test, on peut lui passer un faux service à la place : le contrôleur ne voit pas la différence.",
              set=[{"id": "svc", "label": "faux service (test)"}]),
        wait(2400),
    ],
})

steps.append({
    "id": "pipes", "label": "pipes", "title": "Les pipes valident avant, les exceptions répondent après",
    "body": ["Un paramètre invalide n'atteint jamais votre méthode ; une exception lancée devient une réponse HTTP."],
    "hud": [{"label": R, "value": "—"}],
    "labels": "left",
    "show": ["client", "mod", "ctrl", "svc", "pipe"],
    "links": [L("client", "pipe"), L("pipe", "ctrl"), L("ctrl", "svc")],
    "script": [
        wait(700),
        send(["client", "pipe"], label="GET /loans/abc", tone="v"),
        scene(say="`@Param('id', ParseIntPipe)` : le **pipe** convertit `\"abc\"` en nombre, échoue, et répond 400 tout seul.",
              set=[{"id": "pipe", "label": "ParseIntPipe : refus"}], hud=[hud(R, "400 Bad Request", "y")]),
        send(["pipe", "client"], label="400", tone="y"),
        wait(1200),
        scene(say="Le client envoie maintenant une création avec un titre **vide**.",
              set=[{"id": "pipe", "label": None}], hud=[hud(R, "—", None)]),
        send(["client", "pipe"], label="POST { title: \"\" }", tone="v"),
        scene(say="Le `ValidationPipe` lit les décorateurs de la classe `CreateLoanDto` (`@IsNotEmpty()`…) et refuse le corps : 400, avec la liste des erreurs.",
              set=[{"id": "pipe", "label": "ValidationPipe : refus"}], hud=[hud(R, "400 Bad Request", "y")]),
        send(["pipe", "client"], label="400 + messages", tone="y"),
        wait(1200),
        scene(say="Cette fois l'id est bien un nombre : `ParseIntPipe` laisse passer `GET /loans/99` jusqu'au service.",
              set=[{"id": "pipe", "label": None}], hud=[hud(R, "—", None)]),
        send(["client", "pipe", "ctrl", "svc"], label="GET /loans/99", tone="v"),
        scene(say="Le service ne trouve pas l'emprunt et lance `new NotFoundException()` : Nest la transforme en réponse **404**.",
              set=[{"id": "svc", "label": "NotFoundException"}], hud=[hud(R, "404 Not Found", "y")]),
        send(["ctrl", "client"], label="404", tone="y"),
        wait(2400),
    ],
})

lesson = {
    "format": "bl-scenes/0.3", "id": "nestjs-intro", "title": "NestJS", "lang": "fr", "kit": "feuillete",
    "legend": [{"tone": "y", "label": "votre classe"}, {"tone": "v", "label": "fourni par Nest"},
               {"tone": "b", "label": "module"}, {"tone": "g", "label": "succès"}],
    "entities": ents, "steps": steps,
}
flat_hosts(lesson)
write(lesson, *outputs(HERE, "nest.scene.json", "nestjs-intro"))
