"""Scènes du bit « Polling et long polling » (courses-node/http-polling), kit Feuilleté.

L'exemple du bit : un guichet dont le numéro appelé avance toutes les trois secondes, affiché par une page.
Dessin, une règle par sorte (le même pour les trois bits de la stack node-realtime) :
- la page (le navigateur) = un bloc bleu (b), devant (en bas) : c'est elle qui demande ;
- le serveur Node.js = un bloc neutre (n), derrière (en haut) ; sa carte dit le numéro appelé ;
- une requête = un paquet pervenche (v) de la page vers le serveur ; une réponse qui apporte un numéro nouveau est verte (g),
  une réponse qui répète l'ancien est neutre (n) ;
- ce qui attend est estompé (dim).
Lecture : de bas en haut, la page commande, le serveur répond.
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools" / "scenes"))
from paths import outputs
from scene_kit import flat_hosts, G, L, scene, send, wait, write, hud

ents = [
    {"id": "srv", "kind": "node", "at": G(0, -6), "tone": "n", "title": "serveur Node.js", "icon": "⚙",
     "detail": "Le **serveur** connaît le numéro appelé. Il ne peut que **répondre** à une requête : il n'a aucun moyen de joindre la page de lui-même."},
    {"id": "page", "kind": "node", "at": G(0, 6), "tone": "b", "title": "page", "icon": "▣",
     "detail": "La **page**, dans le navigateur, affiche le numéro. C'est toujours elle qui ouvre la requête."},
    {"id": "page-a", "kind": "node", "at": G(-6, 6), "tone": "b", "title": "page en polling", "icon": "▣"},
    {"id": "page-b", "kind": "node", "at": G(6, 6), "tone": "b", "title": "page en long polling", "icon": "▣"},
]
steps = []
R, N = "requêtes", "numéros nouveaux"

# ---------- 1. HTTP : la page demande, le serveur répond, et c'est tout
steps.append({
    "id": "ask", "label": "demander", "title": "En HTTP, le serveur ne parle que si on lui demande",
    "body": ["La page demande, le serveur répond. Quand le numéro change ensuite, personne ne prévient la page."],
    "labels": "left",
    "show": [{"id": "srv", "label": "numéro 7"}, {"id": "page", "label": "affiche …"}],
    "links": [L("page", "srv")],
    "script": [
        wait(700),
        send(["page", "srv"], label="GET /number", tone="v"),
        send(["srv", "page"], label="7", tone="g"),
        scene(say="La page demande le numéro avec `GET /number` ; le serveur répond **7**.",
              set=[{"id": "page", "label": "affiche 7"}]),
        wait(1200),
        scene(say="Trois secondes plus tard, le guichet appelle le **8**, sur le serveur.",
              set=[{"id": "srv", "label": "numéro 8"}]),
        wait(1200),
        scene(say="La page affiche toujours 7 : en HTTP, le serveur ne peut pas lui envoyer quoi que ce soit **sans requête**.",
              set=[{"id": "page", "label": "affiche 7, en retard", "tone": "r"}]),
        wait(2400),
    ],
})

# ---------- 2. polling : une requête par seconde
poll = [wait(600)]
numbers = [7, 7, 8, 8, 8, 9]
shown, fresh = 7, 0
for i, n in enumerate(numbers, start=1):
    if i in (3, 6):
        poll.append(scene(set=[{"id": "srv", "label": f"numéro {n}"}], ms=400))
    new = n != shown
    fresh += new
    shown = n
    poll.append(send(["page", "srv"], label="GET /number", reply=str(n), tone="g" if new else "n"))
    say = None
    if i == 1:
        say = "Le **polling** : la page redemande le numéro **toutes les secondes**, avec `setInterval`."
    elif i == 2:
        say = "Le numéro n'a pas changé : la réponse répète **7**. Une requête pour rien."
    elif i == 3:
        say = "Le serveur est passé à 8 : la page l'apprend à la requête suivante, avec au plus une seconde de retard."
    elif i == 5:
        say = "Puis encore deux réponses identiques, en attendant le 9."
    poll.append(scene(say=say, set=[{"id": "page", "label": f"affiche {n}"}],
                      hud=[hud(R, str(i)), hud(N, str(fresh), "g" if fresh else None)], ms=300))
    poll.append(wait(250))
poll += [scene(say="Six requêtes, deux numéros nouveaux : **deux réponses sur trois** ne servaient à rien.", hud=[hud(R, "6 (dont 4 pour rien)", "r")]), wait(2400)]
steps.append({
    "id": "polling", "label": "polling", "title": "Le polling : redemander toutes les secondes",
    "body": ["La page redemande à intervalle fixe ; la plupart des réponses répètent la précédente."],
    "labels": "left",
    "hud": [{"label": R, "value": "0"}, {"label": N, "value": "0"}],
    "show": [{"id": "srv", "label": "numéro 7"}, {"id": "page", "label": "affiche 7"}],
    "links": [L("page", "srv")],
    "script": poll,
})

# ---------- 3. long polling : la requête reste ouverte
steps.append({
    "id": "long-polling", "label": "long polling", "title": "Le long polling : le serveur garde la requête ouverte",
    "body": ["La page demande le numéro suivant ; le serveur ne répond qu'au changement, puis la page redemande aussitôt."],
    "labels": "left",
    "hud": [{"label": R, "value": "0"}, {"label": N, "value": "0"}],
    "show": [{"id": "srv", "label": "numéro 7"}, {"id": "page", "label": "affiche 7"}],
    "links": [L("page", "srv")],
    "script": [
        wait(600),
        send(["page", "srv"], label="next?since=7", tone="v"),
        scene(say="La page demande `GET /number/next?since=7` : « réponds-moi quand le numéro aura changé ».",
              set=[{"id": "srv", "label": "garde la requête…", "dim": True}], hud=[hud(R, "1")]),
        wait(1300),
        scene(say="Le serveur **ne répond pas** : il range la réponse et attend. La requête reste **ouverte**.",
              set=[{"id": "page", "label": "attend la réponse"}]),
        wait(1300),
        scene(set=[{"id": "srv", "label": "numéro 8", "dim": False}], ms=400),
        send(["srv", "page"], label="8", tone="g"),
        scene(say="Le numéro passe à 8 : le serveur envoie **enfin** la réponse, avec un numéro nouveau.",
              set=[{"id": "page", "label": "affiche 8"}], hud=[hud(N, "1", "g")]),
        wait(600),
        send(["page", "srv"], label="next?since=8", tone="v"),
        scene(say="La page relance **aussitôt** la question suivante, et le serveur la garde à son tour.",
              set=[{"id": "srv", "label": "garde la requête…", "dim": True}, {"id": "page", "label": "attend la réponse"}],
              hud=[hud(R, "2")]),
        wait(1800),
        scene(set=[{"id": "srv", "label": "numéro 9", "dim": False}], ms=400),
        send(["srv", "page"], label="9", tone="g"),
        scene(say="Une requête par numéro nouveau, et plus aucune réponse pour rien.",
              set=[{"id": "page", "label": "affiche 9"}], hud=[hud(N, "2", "g")]),
        wait(2400),
    ],
})

# ---------- 4. le coût, côte à côte
C1, C2 = "polling", "long polling"
cost = [wait(600)]
lp_sent = 0
for sec in range(1, 7):
    if sec == 1:
        cost.append(send(["page-b", "srv"], label="next?since=7", tone="v"))
        lp_sent = 1
        cost.append(scene(set=[{"id": "page-b", "label": "attend…", "dim": True}], hud=[hud(C2, "1 requête")], ms=300))
    if sec in (3, 6):
        n = 8 if sec == 3 else 9
        cost.append(scene(set=[{"id": "srv", "label": f"numéro {n}"}], ms=300))
        cost.append(send(["srv", "page-b"], label=str(n), tone="g"))
        if sec == 3:
            cost.append(send(["page-b", "srv"], label=f"next?since={n}", tone="v"))
            lp_sent += 1
        cost.append(scene(set=[{"id": "page-b", "label": f"affiche {n}", "dim": sec == 3}],
                          hud=[hud(C2, f"{lp_sent} requêtes")], ms=300))
    n = 7 if sec < 3 else (8 if sec < 6 else 9)
    cost.append(send(["page-a", "srv"], label="GET /number", reply=str(n), tone="g" if sec in (3, 6) else "n"))
    say = None
    if sec == 2:
        say = "À gauche, le polling envoie une requête **chaque seconde** ; à droite, le long polling en garde **une** ouverte."
    elif sec == 6:
        say = "En six secondes : **six** requêtes à gauche, **deux** à droite, pour les mêmes deux numéros nouveaux."
    cost.append(scene(say=say, set=[{"id": "page-a", "label": f"affiche {n}"}], hud=[hud(C1, f"{sec} requête" + ("s" if sec > 1 else ""))], ms=250))
    cost.append(wait(200))
cost += [wait(2600)]
steps.append({
    "id": "cost", "label": "côte à côte", "title": "Six secondes, deux pages : combien de requêtes ?",
    "body": ["Le même guichet, la même durée : le polling paie chaque seconde, le long polling chaque nouveau numéro."],
    "labels": "left",
    "hud": [{"label": C1, "value": "0 requête"}, {"label": C2, "value": "0 requête"}],
    "show": [{"id": "srv", "label": "numéro 7"}, {"id": "page-a", "label": "affiche 7"}, {"id": "page-b", "label": "affiche 7"}],
    "links": [L("page-a", "srv"), L("page-b", "srv")],
    "script": cost,
})

lesson = {
    "format": "bl-scenes/0.3", "id": "http-polling", "title": "Polling et long polling", "lang": "fr", "kit": "feuillete",
    "legend": [{"tone": "b", "label": "page"}, {"tone": "v", "label": "requête"},
               {"tone": "g", "label": "numéro nouveau"}, {"tone": "n", "label": "rien de neuf"}],
    "entities": ents, "steps": steps,
}
flat_hosts(lesson)
write(lesson, *outputs(HERE, "polling.scene.json", "http-polling"))
