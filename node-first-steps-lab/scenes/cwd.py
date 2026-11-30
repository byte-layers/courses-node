"""Scène du lab « Premiers scripts avec Node.js » (courses-node/node-first-steps-lab), kit Feuilleté.

Reprise, pour le lab, de l'étape « Dossier courant » du bit node-fs-paths (copiée ici : un contenu ne dépend pas des
fichiers d'un autre). Exemple du lab : first-steps/convertir.js, écrit avec un chemin relatif, lit data/emprunts.csv ;
lancé depuis le dossier personnel, il ne trouve plus son fichier.

Dessin (le même que toute la stack « Node.js : premiers pas ») :
- le terminal = un bloc encre (i, >_) devant ;
- le dossier du projet = un plateau jaune (y) qui porte ses fichiers ;
- un fichier de code = un bloc fichier jaune (y) ; un fichier de données = un bloc fichier neutre (n) ;
- le module node:fs = un bloc programme bleu (b) ;
- ce que Node cherche et ne trouve pas = un bloc rose (r), estompé.
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools" / "scenes"))
from paths import outputs
from scene_kit import G, L, scene, send, wait, write, hud, flat_hosts

H = 0.55


def rel(sx, sy, z=H):
    x, y = G(sx, sy)
    return [x, y, z]


def typ(t):
    return {"do": "type", "text": t}


def out(t):
    return {"do": "output", "text": t}


PROMPT = {"do": "prompt"}

ents = [
    {"id": "term", "kind": "node", "at": G(-7, 9), "tone": "i", "title": "terminal", "icon": ">_",
     "detail": "Le terminal est ouvert dans un **dossier courant** : c'est de là que partent les chemins relatifs."},
    {"id": "proj", "kind": "layer", "at": G(1, -1), "size": [6.4, 5.2, 0.5], "tone": "y",
     "title": "first-steps", "detail": "Le dossier du projet, `~/byte-layers/node/first-steps`."},
    {"id": "script", "kind": "file", "in": "proj", "at": rel(-2.2, 0.9, 0.5), "size": [1.6, 1.6, 0.45], "tone": "y",
     "title": "convertir.js", "detail": "Le convertisseur, écrit ici avec le chemin relatif `\"data/emprunts.csv\"`."},
    {"id": "csv", "kind": "file", "in": "proj", "at": rel(2.0, -0.9, 0.5), "size": [1.6, 1.6, 0.45], "tone": "n",
     "title": "data/emprunts.csv", "detail": "Le fichier d'emprunts, dans le sous-dossier `data` du projet."},
    {"id": "ghost", "kind": "file", "at": G(-9, -3), "size": [1.6, 1.6, 0.45], "tone": "r",
     "title": "~/data/emprunts.csv", "label": "n'existe pas",
     "detail": "Là où Node cherche quand le terminal est dans `~` : ce fichier n'existe pas."},
    {"id": "fs", "kind": "program", "at": G(11, 1), "tone": "b", "title": "node:fs",
     "detail": "Le module des fichiers de Node : `readFileSync`, `writeFileSync`…"},
]

TERM = {"kind": "terminal", "title": "léa@pc — bash", "prompt": "léa@pc", "cwd": "~/…/first-steps"}

steps = [{
    "id": "cwd", "label": "Dossier courant", "title": "Un chemin relatif part du dossier courant, pas du script",
    "body": ["`\"data/emprunts.csv\"` se lit depuis le dossier où se trouve le terminal. Lancé d'ailleurs, le même script ne trouve plus son fichier."],
    "labels": "left", "show": ["term", "proj", "script", "csv", "fs"],
    "links": [L("term", "script"), L("script", "fs"), L("fs", "csv")],
    "hud": [{"label": "dossier courant", "value": "first-steps"}],
    "widgets": [TERM],
    "script": [
        wait(700), typ("node convertir.js"),
        send(["script", "fs", "csv"], kind="read", reply="texte", tone="g",
             explain=["Depuis le dossier du projet, tout va bien.",
                      "`data/emprunts.csv` + dossier courant = `first-steps/data/emprunts.csv`.",
                      "Le fichier est trouvé."]),
        out("5 emprunts écrits dans data/emprunts.json"), PROMPT,
        typ("cd ~"), {"do": "cwd", "path": "~"},
        scene(say="Tu changes de dossier : le terminal est maintenant dans `~`, ton dossier personnel.",
              hud=[hud("dossier courant", "~", "y")]),
        PROMPT, typ("node byte-layers/node/first-steps/convertir.js"),
        scene(show=[{"id": "ghost", "dim": True}], unlink=[L("fs", "csv")], link=[L("fs", "ghost")], ms=700),
        send(["script", "fs", "ghost"], kind="read", reply="ENOENT", tone="r",
             explain=["Le même script, lancé depuis `~`.",
                      "Node colle le chemin au dossier courant : `~/data/emprunts.csv`.",
                      "Ce fichier n'existe pas : erreur **`ENOENT`** (*no such file*)."]),
        out("Error: ENOENT: no such file or directory, open 'data/emprunts.csv'"),
        scene(say="Le script n'a pas changé ; seul le dossier courant a changé. Avec `import.meta.dirname`, le chemin partirait du script.",
              set=[{"id": "ghost", "dim": False}]),
        PROMPT, wait(2400),
    ],
}]

lesson = {
    "format": "bl-scenes/0.3", "id": "node-first-steps-lab-cwd", "title": "Le dossier courant", "lang": "fr",
    "kit": "feuillete",
    "legend": [{"tone": "y", "label": "projet, code"}, {"tone": "n", "label": "données"},
               {"tone": "b", "label": "module de Node"}, {"tone": "r", "label": "introuvable"}],
    "entities": ents, "steps": steps,
}
flat_hosts(lesson)
write(lesson, *outputs(HERE, "cwd.scene.json", "node-first-steps-lab-cwd"))
