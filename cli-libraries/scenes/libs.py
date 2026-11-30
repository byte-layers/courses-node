"""Scènes du bit « Les bibliothèques d'un outil en ligne de commande » (courses-node/cli-libraries), kit Feuilleté.

L'exemple : un outil qui fusionne des exports CSV d'emprunts en un JSON.
Dessin, une règle par sorte :
- le programme = un bloc programme pervenche (v) ; une bibliothèque npm = un bloc programme bleu (b) posé à côté ;
- une ligne de CSV ou ses champs = des blocs fichier jaunes (y) ; un champ coupé à tort = rose (r) ;
- un humain au clavier = un acteur ; un autre programme ou un fichier qui reçoit la sortie = neutre (n).
Chiffres mesurés le 2026-11-30 (npm 11.16, macOS) : taille de node_modules et nombre de paquets installés.
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools" / "scenes"))
from paths import outputs
from scene_kit import flat_hosts, G, L, scene, send, wait, write, hud

ents = [
    {"id": "prog", "kind": "program", "at": G(-4, 0), "tone": "v", "title": "import.mjs",
     "detail": "L'outil : il lit des arguments, des fichiers CSV, et écrit un JSON."},
    {"id": "native", "kind": "program", "at": G(-4, -8), "tone": "n", "title": "util.parseArgs", "label": "livré avec Node",
     "detail": "`util.parseArgs` est dans Node : rien à installer, mais l'aide et les messages d'erreur sont à écrire."},
    {"id": "cmd", "kind": "program", "at": G(5, -8), "tone": "b", "title": "commander", "label": "1 paquet",
     "detail": "**commander** décrit arguments et options, et en déduit `--help`, les valeurs permises et les messages d'erreur."},
    # étape 2 : csv
    {"id": "line", "kind": "file", "at": G(-9, 0), "size": [2.6, 2.6, 0.5], "tone": "y", "title": "ligne 4",
     "label": "\"Le Seigneur des anneaux, tome 1\",…",
     "detail": "Un titre qui contient une virgule est entouré de **guillemets**, comme le prévoit le format CSV."},
    {"id": "f1", "kind": "file", "at": G(-3, 9), "size": [1.5, 1.5, 0.4], "tone": "r", "title": "\"Le Seigneur des anneaux"},
    {"id": "f2", "kind": "file", "at": G(1, 9), "size": [1.5, 1.5, 0.4], "tone": "r", "title": "tome 1\""},
    {"id": "f3", "kind": "file", "at": G(5, 9), "size": [1.5, 1.5, 0.4], "tone": "y", "title": "J. R. R. Tolkien"},
    {"id": "f4", "kind": "file", "at": G(9, 9), "size": [1.5, 1.5, 0.4], "tone": "y", "title": "2026-11-04"},
    {"id": "f5", "kind": "file", "at": G(13, 9), "size": [1.5, 1.5, 0.4], "tone": "y", "title": "C-1042"},
    {"id": "csvp", "kind": "program", "at": G(5, -8), "tone": "b", "title": "csv-parse", "label": "1 paquet",
     "detail": "**csv-parse** suit le format CSV : guillemets, BOM, fins de ligne Windows, plusieurs séparateurs."},
    # étape 3 : terminal ou pas
    {"id": "human", "kind": "actor", "at": G(-10, -6), "label": "toi, au clavier"},
    {"id": "pipe", "kind": "node", "at": G(6, 6), "tone": "n", "title": "fichier, autre script", "icon": ">_",
     "detail": "Quand la sortie part dans un fichier ou un autre programme, `process.stdout.isTTY` ne vaut pas `true`."},
    {"id": "colors", "kind": "program", "at": G(6, -7), "tone": "b", "title": "picocolors",
     "detail": "**picocolors** colore le texte seulement quand la sortie est un terminal."},
    # étape 4 : coût
    {"id": "nm", "kind": "store", "at": G(5, 4), "tone": "n", "title": "node_modules",
     "detail": "Chaque dépendance, et les dépendances de ses dépendances, s'installe ici."},
]

steps = []

steps.append({
    "id": "args", "label": "arguments", "title": "Lire les arguments : à la main ou décrits à une bibliothèque",
    "body": ["`util.parseArgs` découpe les options ; commander ajoute l'aide, les valeurs permises et les messages."],
    "labels": "left",
    "show": ["prog", "native"],
    "links": [L("native", "prog")],
    "hud": [{"label": "--help", "value": "à écrire"}, {"label": "--sort auteur", "value": "à vérifier"}],
    "script": [
        wait(800),
        send(["native", "prog"], tone="n", label="options"),
        scene(say="Avec `util.parseArgs`, Node découpe `--sort date` : le texte de l'aide et la liste des valeurs permises restent à écrire.",
              set=[{"id": "prog", "label": "USAGE écrit à la main"}]),
        wait(1200),
        scene(say="Avec **commander**, on décrit l'argument et l'option une fois…", show=["cmd"], link=[L("cmd", "prog")],
              set=[{"id": "native", "dim": True}], unlink=[L("native", "prog")]),
        send(["cmd", "prog"], tone="b", label="opts()"),
        scene(say="…et il en déduit `--help`, refuse `--sort auteur`, et sort en code 1 avec un message.",
              hud=[hud("--help", "généré", "g"), hud("--sort auteur", "refusé : code 1", "g")],
              set=[{"id": "prog", "label": "program.opts()"}]),
        wait(2600),
    ],
})

steps.append({
    "id": "csv", "label": "CSV", "title": "Un CSV ne se coupe pas aux virgules",
    "body": ["Une virgule entre guillemets fait partie du champ : `split(\",\")` coupe le titre en deux, csv-parse le garde."],
    "labels": "above",
    "show": ["line", {"id": "prog", "label": "split(\",\")"}],
    "links": [L("line", "prog")],
    "hud": [{"label": "champs", "value": "—"}],
    "script": [
        wait(800),
        send(["line", "prog"], tone="y", label="ligne 4"),
        scene(say="`split(\",\")` coupe à **chaque** virgule, même celle du titre.",
              show=["f1", "f2", "f3", "f4", "f5"], hud=[hud("champs", "5 au lieu de 4", "r")]),
        wait(1600),
        scene(say="**csv-parse** lit le format : la virgule entre guillemets reste dans le titre.",
              hide=["f2"], show=["csvp"], link=[L("csvp", "prog")],
              set=[{"id": "f1", "title": "Le Seigneur des anneaux, tome 1", "tone": "y"}, {"id": "prog", "label": "parse()"}],
              hud=[hud("champs", "4", "g")], ms=900),
        wait(2600),
    ],
})

steps.append({
    "id": "tty", "label": "terminal ou pas", "title": "Des couleurs et des questions, seulement pour un humain",
    "body": ["Un outil qui colore ou qui pose des questions doit savoir si un humain le lit : `process.stdout.isTTY`."],
    "labels": "left",
    "show": ["human", {"id": "prog", "label": None}, "colors", "pipe"],
    "links": [L("human", "prog"), L("colors", "prog"), L("prog", "pipe")],
    "hud": [{"label": "isTTY", "value": "—"}],
    "script": [
        wait(700),
        send(["prog", "human"], tone="r", label="3 rejetées"),
        scene(say="Lancé dans un terminal, `isTTY` vaut `true` : picocolors envoie le rouge, l'humain le voit.",
              hud=[hud("isTTY", "true : couleurs", "g")], set=[{"id": "human", "label": "lit en rouge"}]),
        wait(1300),
        send(["prog", "pipe"], tone="n", label="texte brut"),
        scene(say="Sortie redirigée vers un fichier, `isTTY` vaut `undefined` : pas de codes de couleur dans le fichier, et pas de question à laquelle personne ne répondrait.",
              hud=[hud("isTTY", "undefined : texte brut", "n")], set=[{"id": "pipe", "label": "rien à répondre"}]),
        wait(2600),
    ],
})

steps.append({
    "id": "cost", "label": "le coût", "title": "Une dépendance s'installe avec les siennes",
    "body": ["Mesuré pour une seule bibliothèque : commander, 1 paquet ; yargs, 15 ; @clack/prompts, 6."],
    "labels": "left",
    "show": [{"id": "prog", "label": None}, "nm"],
    "links": [L("nm", "prog")],
    "hud": [{"label": "paquets", "value": "0"}, {"label": "node_modules", "value": "0"}],
    "script": [
        wait(700),
        scene(say="`npm install commander` : un seul paquet, 236 Ko.", show=["cmd"], link=[L("cmd", "nm")],
              hud=[hud("paquets", "1"), hud("node_modules", "236 Ko")]),
        wait(1200),
        scene(say="`npm install yargs` à la place : yargs et 14 autres paquets, 924 Ko, à mettre à jour et à surveiller.",
              set=[{"id": "cmd", "title": "yargs", "label": "15 paquets"}],
              hud=[hud("paquets", "15", "r"), hud("node_modules", "924 Ko", "r")]),
        wait(1400),
        scene(say="Ce n'est pas un défaut : c'est un prix. Il se paie quand la bibliothèque fait ce qu'on écrirait mal soi-même.",
              set=[{"id": "prog", "label": "vaut le coup ?"}]),
        wait(2600),
    ],
})

lesson = {
    "format": "bl-scenes/0.3", "id": "cli-libraries-libs", "title": "Les bibliothèques d'un outil en ligne de commande",
    "lang": "fr", "kit": "feuillete",
    "legend": [{"tone": "v", "label": "ton outil"}, {"tone": "b", "label": "bibliothèque npm"},
               {"tone": "y", "label": "donnée"}, {"tone": "r", "label": "problème"}],
    "entities": ents, "steps": steps,
}
flat_hosts(lesson)
write(lesson, *outputs(HERE, "libs.scene.json", "cli-libraries-libs"))
