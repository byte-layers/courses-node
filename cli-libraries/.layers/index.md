---
title: "Les bibliothèques d'un outil en ligne de commande"
description: "Ce que Node fait seul pour un outil en ligne de commande (util.parseArgs), et ce que l'écosystème npm ajoute : commander et yargs pour les arguments, csv-parse et papaparse pour les fichiers CSV, picocolors pour les couleurs, @clack/prompts pour les questions. Et comment décider qu'une dépendance vaut ce qu'elle coûte."
tags:
  - bit
  - nodejs
  - cli
  - npm
difficulty: beginner
duration: 15
requires: "0.9.0"
contract:
  goal: "Savoir quelles bibliothèques aident à écrire un outil en ligne de commande, et quand une dépendance vaut le coup."
  level: beginner
  profile: [learner]
  knows: ["lancer un script avec node", "npm install et package.json", "process.argv", "stdout et stderr"]
  subject: ["util.parseArgs", "commander", "yargs", "csv-parse", "papaparse", "picocolors", "@clack/prompts", "process.stdout.isTTY", "dépendance transitive"]
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

Un outil en ligne de commande refait souvent les mêmes gestes : lire des options, afficher une aide, lire un fichier CSV, colorer un message, poser une question. Node en fait une partie seul ; pour le reste, des bibliothèques npm existent. Vous saurez ce que fait chacune des plus courantes, ce qu'elle coûte, et sur quoi décider de l'ajouter ou non.

**Prérequis** : [npm et les paquets](https://byte-layers.com/fr/bits/npm-packages), pour `npm install`, et [Anatomie d'un outil en ligne de commande](https://byte-layers.com/fr/bits/cli-anatomy), pour les options, stdout et stderr.

# Les bibliothèques d'un outil en ligne de commande

L'exemple est le même partout : un outil qui fusionne des exports CSV d'emprunts de bibliothèques en un JSON, lancé avec `node import.mjs centre.csv tanneurs.csv --sort date`. Les chiffres de taille ont été mesurés le 30 novembre 2026, avec npm 11, pour chaque bibliothèque installée seule dans un projet vide.

## Lire les arguments : `util.parseArgs`, commander, yargs

Un outil doit reconnaître ses options et leurs valeurs, et refuser une option qu'il ne connaît pas. Node sait le faire seul, avec **`util.parseArgs`**. On lui décrit les options : `--sort` attend un texte, `--help` est un drapeau. Il rend leurs valeurs et la liste des arguments positionnels, et lève une erreur sur une option inconnue. Le texte de l'aide, la liste des valeurs permises et les messages d'erreur restent à écrire.

```scene
lesson: assets/libs.scene.json
step: args
```

**commander** (1 paquet, 236 Ko) part d'une description de l'outil et en déduit tout cela. Voici l'aide qu'il produit pour `import.mjs`, sans une ligne écrite à la main :

```text
$ node import.mjs --help
Usage: import [options] <fichiers...>

Fusionne des exports CSV d'emprunts en un JSON, écrit sur la sortie standard.

Arguments:
  fichiers        les exports CSV à fusionner

Options:
  --sort <champ>  tri des emprunts (choices: "date", "title", default: "date")
  -h, --help      display help for command
```

Les mots de commander restent en anglais (`Usage`, `display help for command`), sauf à les remplacer un par un. **yargs** fait le même travail, avec une autre façon de décrire les options, et s'installe avec 14 autres paquets (924 Ko).

## Lire un CSV : une virgule n'est pas toujours un séparateur

Un CSV semble se lire avec `split(",")`. Mais le format prévoit les **guillemets** : un champ qui contient une virgule s'écrit entre guillemets, comme ce titre exporté par une bibliothèque :

```text
"Le Seigneur des anneaux, tome 1",J. R. R. Tolkien,2026-11-04,C-1042
```

Cette ligne se lit de deux façons : coupée à chaque virgule, ou en suivant le format.

```scene
lesson: assets/libs.scene.json
step: csv
```

`split(",")` en tire cinq champs au lieu de quatre. **csv-parse** (1 paquet, 1,6 Mo) suit le format : guillemets, guillemets doublés à l'intérieur d'un champ, retours à la ligne dans un champ, fins de ligne Windows, et **BOM**. Le BOM, ce sont trois octets invisibles qu'Excel place au début d'un fichier UTF-8 ; lus sans précaution, ils collent au premier nom de colonne. **papaparse** (1 paquet, 336 Ko) fait le même travail, et tourne aussi dans le navigateur.

## Des couleurs et des questions, seulement pour un humain

Un message rouge se repère mieux, et une question évite de retenir dix options. **picocolors** (1 paquet, 32 Ko) colore un texte ; **@clack/prompts** (6 paquets, 280 Ko) pose des questions au clavier : un choix dans une liste, une confirmation, un texte.

```scene
lesson: assets/libs.scene.json
step: tty
```

Les deux n'ont de sens que si un humain lit la sortie. Quand la sortie standard part dans un fichier ou dans un autre programme, **`process.stdout.isTTY`** ne vaut pas `true`. Sous macOS et Linux, picocolors le teste et n'écrit alors pas ses codes de couleur, qui pollueraient le fichier. Deux exceptions, lues dans son code source : il colore toujours sous Windows, et quand la variable d'environnement `CI` est définie, comme dans une intégration continue. À l'inverse, la variable `NO_COLOR` coupe les couleurs partout. Il ne regarde que la sortie standard : un message coloré écrit sur stderr suit la même règle. Une question, elle, bloquerait un script que personne ne surveille. Un outil qui pose des questions accepte donc aussi les réponses en options, et ne demande que si elles manquent et qu'un terminal est là.

## Quand une dépendance vaut le coup

Chaque dépendance s'installe avec les siennes, les **dépendances transitives** : yargs en apporte 14. Chacune est du code d'un autre, à mettre à jour, à surveiller (`npm audit`), et qui peut disparaître ou changer de comportement.

```scene
lesson: assets/libs.scene.json
step: cost
```

Trois questions aident à décider :

| Question | Si oui |
|---|---|
| Écrit à la main, ce code serait-il **faux** dans des cas que je ne vois pas ? | la bibliothèque vaut le coup : un CSV avec guillemets et BOM, des dates de tous les pays |
| Le natif fait-il **presque** tout ? | rester sur le natif : `util.parseArgs` pour trois options, `fetch` pour une API |
| La bibliothèque apporte-t-elle **beaucoup** de paquets pour peu de service ? | chercher plus petit : picocolors plutôt qu'une bibliothèque de couleurs à dix dépendances |

> 📖 [Le code source de picocolors : quand il colore](https://github.com/alexeyraspopov/picocolors/blob/main/picocolors.js) · [`util.parseArgs` (Node)](https://nodejs.org/api/util.html#utilparseargsconfig) · [commander](https://github.com/tj/commander.js#readme) · [yargs](https://yargs.js.org/) · [csv-parse](https://csv.js.org/parse/) · [papaparse](https://www.papaparse.com/) · [picocolors](https://github.com/alexeyraspopov/picocolors#readme) · [@clack/prompts](https://github.com/bombshell-dev/clack/tree/main/packages/prompts#readme) · [`process.stdout.isTTY` (Node)](https://nodejs.org/api/tty.html#writestreamistty)

## Trois questions pour vérifier ce que vous avez retenu

```quiz
title: "Les bibliothèques d'un outil en ligne de commande"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Un outil a trois options et une aide de cinq lignes. Que choisir pour lire ses arguments ?"
    answers:
      - "yargs, parce que c'est la bibliothèque la plus complète"
      - "util.parseArgs, livré avec Node : il découpe les options, l'aide se tient en quelques lignes"
      - "csv-parse, qui lit aussi les arguments"
    correct: 2
    explanation: "Pour trois options, le natif suffit. commander ou yargs valent le coup quand l'aide, les valeurs permises et les messages deviennent longs à tenir à la main."
  - prompt: "Pourquoi `split(\",\")` ne suffit-il pas à lire un export CSV ?"
    answers:
      - "Parce qu'un champ entre guillemets peut contenir une virgule, et que le fichier peut commencer par un BOM"
      - "Parce que split ne fonctionne pas sur les gros fichiers"
      - "Parce que les fichiers CSV n'utilisent jamais la virgule"
    correct: 1
    explanation: "Le format CSV prévoit les guillemets autour d'un champ qui contient le séparateur ; Excel ajoute souvent un BOM. Une bibliothèque comme csv-parse ou papaparse gère ces cas."
  - prompt: "Sous macOS, hors intégration continue, votre outil écrit son résultat avec console.log, coloré par picocolors. Vous lancez `node outil.mjs > sortie.txt`. Que contient sortie.txt ?"
    answers:
      - "Le texte avec des codes de couleur illisibles"
      - "Le texte sans codes de couleur : la sortie standard n'est pas un terminal, picocolors le détecte"
      - "Rien : picocolors refuse d'écrire dans un fichier"
    correct: 2
    explanation: "Redirigée vers un fichier, la sortie standard n'est pas un terminal : process.stdout.isTTY ne vaut pas true, et picocolors n'écrit pas ses codes. Sous Windows, ou avec la variable CI, il colorerait quand même."
```

## Récap

- **`util.parseArgs`** lit les options sans dépendance ; **commander** ou **yargs** déduisent en plus l'aide, les valeurs permises et les messages d'erreur, en anglais par défaut.
- Un CSV ne se coupe pas aux virgules : **csv-parse** ou **papaparse** gèrent les guillemets, le BOM et les fins de ligne Windows.
- **picocolors** et **@clack/prompts** servent un humain devant un terminal ; `process.stdout.isTTY` dit s'il est là, et un outil qui pose des questions accepte aussi les réponses en options.
- Une dépendance s'installe avec ses **dépendances transitives** : elle vaut le coup quand elle fait correctement ce qu'on écrirait mal soi-même.

Pour comparer sur un vrai cas, la même fusion de CSV écrite à la main puis avec commander et csv-parse : [Le même outil avec commander et csv-parse](https://byte-layers.com/fr/labs/csv-import-cli-libs).

```ack
J'ai compris
```
