"""Scène « Le navigateur » du bit « Le moteur JavaScript et son hôte » (courses-node/js-engine-runtime), kit plan (2D).

Décision de Boris du 2026-12-02 : cette étape passe à plat (essai dans feedbacks/2026-11-30-node-bun-deno/essai-2d).
Le navigateur reçoit index.html ; <link> fait charger style.css, <script> fait charger script.js. Le moteur de rendu
dessine la page, le moteur JavaScript passe par les API du navigateur (document) pour la changer.
Une leçon n'a qu'un kit : cette étape vit dans sa propre leçon (assets/browser.scene.json), les autres restent en
Feuilleté (engine_host.py).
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

F = (5.6, 1.8)
ents = [
    ent("nav", "layer", (0, -2.5), (22, 21), "n", title="navigateur",
        detail="Le **navigateur** est l'hôte du moteur JavaScript : il reçoit les fichiers de la page, les donne à ses moteurs, et prête des outils au script."),
    ent("html", "node", (-7, -8.5), F, "y", parent="nav", title="index.html", sub="la page"),
    ent("css", "node", (0, -8.5), F, "y", parent="nav", title="style.css", sub="la mise en forme"),
    ent("js", "node", (7, -8.5), F, "y", parent="nav", title="script.js", sub="le comportement"),
    ent("rendu", "program", (-5, -2), (7, 2.2), "b", parent="nav", title="moteur de rendu", label="HTML + CSS",
        detail="Le **moteur de rendu** lit le HTML et le CSS, et dessine la page."),
    ent("jsnav", "program", (5, -2), (7, 2.2), "v", parent="nav", title="moteur JavaScript",
        detail="Le **moteur JavaScript** exécute les scripts. Il ne dessine rien lui-même."),
    ent("api", "program", (5, 2.5), (7, 1.8), "b", parent="nav", title="API du navigateur", label="document, window, fetch",
        detail="Les **API du navigateur** : des objets que le navigateur prête au script. `document` est la page vue par le script, le **DOM**."),
    ent("page", "node", (-4, 7), (11, 3), "b", parent="nav", title="page affichée", sub="Bonjour"),
]
steps = [{
    "id": "browser", "label": "Le navigateur", "title": "Le navigateur : un moteur de rendu, un moteur JavaScript, des API",
    "body": ["La page arrive en plusieurs fichiers : le HTML, puis ceux qu'il annonce. Chaque moteur prend sa part."],
    "hud": [{"label": "page", "value": "—"}],
    "show": ["nav", "rendu", "jsnav", "api", "html"],
    "links": [L("html", "rendu")],
    "script": [
        wait(700),
        send(["html", "rendu"], tone="y", label="index.html"),
        scene(say="Tu ouvres une page : le navigateur reçoit **index.html**, et le **moteur de rendu** le lit de haut en bas.",
              hud=[hud("page", "en lecture", "y")]),
        wait(900),
        scene(say="Une balise `<link>` annonce **style.css** : le navigateur va le chercher.",
              show=["css"], link=[L("css", "rendu")], ms=500),
        send(["css", "rendu"], tone="y", label="style.css"),
        scene(say="Avec le HTML et le CSS, le moteur de rendu **dessine la page**.",
              show=["page"], link=[L("rendu", "page")], hud=[hud("page", "« Bonjour »", "b")]),
        wait(1000),
        scene(say="Une balise `<script>` annonce **script.js** : il part au **moteur JavaScript**.",
              show=["js"], link=[L("js", "jsnav")], ms=500),
        send(["js", "jsnav"], tone="y", label="script.js"),
        wait(500),
        scene(say="Le script veut changer le titre. Il ne dessine rien : il passe par les **API du navigateur**, `document`.",
              link=[L("jsnav", "api")]),
        send(["jsnav", "api"], tone="v", label="document"),
        scene(link=[L("api", "rendu")], ms=300),
        send(["api", "rendu"], tone="b", label="nouveau titre"),
        send(["rendu", "page"], tone="b", label="redessine"),
        scene(say="Le moteur de rendu **redessine** la page.",
              set=[{"id": "page", "sub": "Bonjour, Ada"}], hud=[hud("page", "« Bonjour, Ada »", "g")]),
        wait(2400),
    ],
}]
lesson = {"format": "bl-scenes/0.3", "id": "js-browser", "title": "Le navigateur, hôte du JavaScript", "lang": "fr", "kit": "plan",
          "legend": [{"tone": "y", "label": "fichier"}, {"tone": "b", "label": "rendu, page"}, {"tone": "v", "label": "moteur JavaScript"}],
          "entities": ents, "steps": steps}
flat_hosts(lesson)
write(lesson, *outputs(HERE, "browser.scene.json", "js-browser"))
