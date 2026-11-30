"""Scènes du bit « Anatomie d'un outil en ligne de commande » (courses-node/cli-anatomy), kit Feuilleté.

L'exemple : un outil `import.mjs` qui fusionne des exports CSV d'emprunts en un JSON.
Dessin, une règle par sorte :
- le programme Node = un bloc programme pervenche (v) au centre ;
- ce qu'on lui donne (arguments, fichier lu) = des blocs fichier jaunes (y), à gauche ;
- la sortie standard et ce qu'elle remplit (loans.json) = vert (g) ; la sortie d'erreur et l'écran = rose (r) ;
- le terminal (le shell) = un bloc encre (i, >_), qui lance le programme et lit son code de sortie.
Les commandes et leurs sorties sont réelles (Node 24.18, macOS, 2026-11-30).
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools" / "scenes"))
from paths import outputs
from scene_kit import flat_hosts, G, L, scene, send, wait, write, hud

ents = [
    # étape 1 : process.argv
    {"id": "shell", "kind": "node", "at": G(-9, 0), "tone": "i", "title": "terminal", "icon": ">_",
     "detail": "Le **shell** découpe la ligne de commande en mots, puis lance `node` avec ces mots."},
    {"id": "prog", "kind": "program", "at": G(0, 0), "tone": "v", "title": "import.mjs",
     "detail": "Le programme reçoit les mots dans le tableau `process.argv`."},
    {"id": "a0", "kind": "file", "at": G(-6, 9), "size": [1.6, 1.6, 0.4], "tone": "n", "title": "argv[0]", "label": "node"},
    {"id": "a1", "kind": "file", "at": G(-2, 9), "size": [1.6, 1.6, 0.4], "tone": "n", "title": "argv[1]", "label": "import.mjs"},
    {"id": "a2", "kind": "file", "at": G(2, 9), "size": [1.6, 1.6, 0.4], "tone": "y", "title": "argv[2]", "label": "centre.csv"},
    {"id": "a3", "kind": "file", "at": G(6, 9), "size": [1.6, 1.6, 0.4], "tone": "b", "title": "argv[3]", "label": "--sort"},
    {"id": "a4", "kind": "file", "at": G(10, 9), "size": [1.6, 1.6, 0.4], "tone": "b", "title": "argv[4]", "label": "date"},
    # étape 2 : trois canaux
    {"id": "csv", "kind": "file", "at": G(-9, 0), "tone": "y", "title": "centre.csv",
     "detail": "Le fichier que le programme lit : il le reçoit par son nom, en argument."},
    {"id": "json", "kind": "file", "at": G(8, -7), "tone": "g", "title": "loans.json",
     "detail": "`> loans.json` envoie la **sortie standard** (*stdout*) dans ce fichier."},
    {"id": "screen", "kind": "node", "at": G(8, 7), "size": [2.2, 2.2, 1], "tone": "r", "title": "écran", "icon": ">_",
     "detail": "La **sortie d'erreur** (*stderr*) reste à l'écran, même quand stdout est redirigée."},
    # étape 3 : code de sortie
    {"id": "next", "kind": "program", "at": G(-3, -9), "tone": "n", "title": "commande suivante",
     "detail": "Après `&&`, le shell ne lance la commande suivante que si le code de sortie vaut **0**."},
    # étape 4 : bin
    {"id": "pkg", "kind": "file", "at": G(-1, -8), "tone": "y", "title": "package.json", "label": "\"bin\": compter",
     "detail": "Le champ **`bin`** de `package.json` associe un nom de commande à un fichier du paquet."},
    {"id": "link", "kind": "file", "at": G(-1, 8), "tone": "b", "title": "compter", "label": "lien dans le PATH",
     "detail": "À l'installation globale, npm crée un **lien** vers le fichier, dans un dossier où le shell cherche les commandes (le `PATH`)."},
]

terminal = lambda cwd="~/byte-layers/node/csv-import": {"kind": "terminal", "title": "vous@poste — bash", "prompt": "vous@poste", "cwd": cwd}

steps = []

steps.append({
    "id": "argv", "label": "process.argv", "title": "Le shell découpe la ligne, le programme reçoit des mots",
    "body": ["Chaque mot de la commande devient une case de `process.argv` ; les deux premières sont toujours `node` et le script."],
    "labels": "above",
    "show": ["shell", "prog"],
    "links": [L("shell", "prog")],
    "widgets": [terminal()],
    "script": [
        wait(600),
        {"do": "type", "text": "node import.mjs centre.csv --sort date"},
        send(["shell", "prog"], tone="i", label="5 mots"),
        scene(say="Le shell coupe la ligne aux espaces et lance `node` avec ces mots.", show=["a0", "a1"]),
        wait(600),
        scene(say="Le programme les reçoit dans `process.argv` : `node`, puis le chemin du script.", set=[{"id": "prog", "label": "process.argv"}], ms=600),
        wait(900),
        scene(say="Puis les **arguments** : `centre.csv` est un fichier à lire, un argument **positionnel**.", show=["a2"]),
        wait(1000),
        scene(say="`--sort date` est une **option** et sa valeur : deux mots de plus, que le programme doit reconnaître lui-même.",
              show=["a3", "a4"]),
        wait(2400),
    ],
})

steps.append({
    "id": "streams", "label": "stdout, stderr", "title": "Le résultat sur stdout, les messages sur stderr",
    "body": ["`console.log` écrit sur la sortie standard, `console.error` sur la sortie d'erreur : on peut les séparer."],
    "labels": "left",
    "show": ["csv", {"id": "prog", "label": None}],
    "links": [L("csv", "prog")],
    "widgets": [terminal()],
    "hud": [{"label": "stdout", "value": "—"}, {"label": "stderr", "value": "—"}],
    "script": [
        wait(600),
        {"do": "type", "text": "node import.mjs centre.csv > loans.json"},
        send(["csv", "prog"], tone="y", label="lit"),
        scene(say="Le programme lit le fichier dont il a reçu le nom.", show=["json", "screen"],
              link=[L("prog", "json", label="stdout"), L("prog", "screen", label="stderr")]),
        wait(600),
        send(["prog", "json"], tone="g", label="JSON"),
        scene(say="`console.log` écrit le JSON sur **stdout** ; `> loans.json` l'envoie dans le fichier, rien ne s'affiche.",
              hud=[hud("stdout", "loans.json", "g")], set=[{"id": "json", "label": "5 emprunts"}]),
        wait(700),
        send(["prog", "screen"], tone="r", label="rapport"),
        {"do": "output", "text": "  rejetée : centre.csv:4 : 5 champs au lieu de 4"},
        scene(say="`console.error` écrit le rapport sur **stderr** : il reste à l'écran, hors du JSON.",
              hud=[hud("stderr", "écran", "r")]),
        wait(2600),
    ],
})

steps.append({
    "id": "exit", "label": "code de sortie", "title": "Le code de sortie dit au shell si tout s'est bien passé",
    "body": ["0 veut dire « réussi », tout autre nombre « échoué » : c'est ce que lisent `&&` et les scripts qui enchaînent."],
    "labels": "above",
    "show": ["shell", {"id": "prog", "title": "compter.mjs", "label": None}, {"id": "next", "dim": True, "label": "echo suite"}],
    "links": [L("shell", "prog"), L("prog", "shell", dashed=True), L("shell", "next")],
    "widgets": [terminal("~/byte-layers/node")],
    "hud": [{"label": "code de sortie", "value": "—"}],
    "script": [
        wait(600),
        {"do": "type", "text": "node compter.mjs livres.txt && echo suite"},
        send(["shell", "prog"], tone="i", label="lance"),
        {"do": "output", "text": "3"},
        scene(say="Le fichier existe : le programme écrit `3` et se termine avec le code **0**.",
              hud=[hud("code de sortie", "0 : réussi", "g")]),
        send(["shell", "next"], tone="g", label="0"),
        {"do": "output", "text": "suite"},
        scene(say="Le shell lit 0 : `&&` lance la commande suivante.", set=[{"id": "next", "dim": False}]),
        wait(1200),
        scene(set=[{"id": "next", "dim": True}], hud=[hud("code de sortie", "—", None)], ms=400),
        {"do": "type", "text": "node compter.mjs absent.txt && echo suite"},
        send(["shell", "prog"], tone="i", label="lance"),
        {"do": "output", "text": "compter : impossible de lire absent.txt (ENOENT)", "as": "error"},
        scene(say="Le fichier manque : le message part sur stderr, et `process.exit(2)` rend le code **2**.",
              hud=[hud("code de sortie", "2 : échoué", "r")]),
        wait(800),
        scene(say="Le shell lit 2 : la commande suivante ne part pas. Un outil qui sort en 0 après une erreur ferait continuer la chaîne.",
              set=[{"id": "next", "label": "pas lancée"}]),
        wait(2600),
    ],
})

steps.append({
    "id": "bin", "label": "shebang, bin", "title": "Une commande à son nom : le shebang et le champ bin",
    "body": ["La première ligne `#!/usr/bin/env node` dit quel programme lance le fichier ; `bin` lui donne un nom de commande."],
    "labels": "left",
    "show": ["pkg", {"id": "prog", "title": "compter.mjs", "label": "#!/usr/bin/env node"}],
    "links": [L("pkg", "prog")],
    "widgets": [terminal("~/byte-layers/node/compter")],
    "script": [
        wait(600),
        {"do": "type", "text": "chmod +x compter.mjs && ./compter.mjs livres.txt"},
        {"do": "output", "text": "3"},
        scene(say="Rendu exécutable par `chmod +x`, le fichier se lance seul : le **shebang** dit au système de passer par `node`.", set=[{"id": "prog", "label": "lancé par ./compter.mjs"}]),
        wait(1200),
        {"do": "type", "text": "npm install -g ."},
        {"do": "output", "text": "added 1 package in 252ms"},
        scene(say="Installé en global, le paquet obtient sa commande : npm crée un **lien** `compter` vers le fichier.",
              show=["link"], link=[L("link", "prog")]),
        wait(800),
        {"do": "type", "text": "compter livres.txt"},
        {"do": "output", "text": "3"},
        scene(say="Le shell trouve `compter` dans le `PATH`, suit le lien, et le shebang lance Node.", set=[{"id": "prog", "label": "lancé par compter"}]),
        wait(2600),
    ],
})

lesson = {
    "format": "bl-scenes/0.3", "id": "cli-anatomy-cli", "title": "Anatomie d'un outil en ligne de commande", "lang": "fr",
    "kit": "feuillete",
    "legend": [{"tone": "v", "label": "programme"}, {"tone": "y", "label": "entrée"},
               {"tone": "g", "label": "stdout, réussi"}, {"tone": "r", "label": "stderr, échoué"}],
    "entities": ents, "steps": steps,
}
flat_hosts(lesson)
write(lesson, *outputs(HERE, "cli.scene.json", "cli-anatomy-cli"))
