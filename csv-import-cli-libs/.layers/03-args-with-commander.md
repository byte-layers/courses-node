---
title: "03 - Les arguments avec commander"
description: "Décrire l'outil à commander (nom, description, un argument obligatoire et répétable, une option avec ses valeurs permises et sa valeur par défaut), le laisser écrire l'aide et les erreurs d'usage, puis lire ses messages, en anglais."
---

Dans la version à la main, les arguments demandent un texte d'aide écrit à la main, un `try … catch` autour de `parseArgs` et trois `if`. commander part d'une **description** de l'outil et en déduit tout cela.

## 03.1 - Décrire l'outil à commander

<!-- goal: implement -->

commander s'utilise en chaîne : on crée un objet **`Command`**, on lui donne un nom et une description, on déclare les arguments et les options, puis **`parse()`** lit `process.argv`. Une option dont les valeurs sont limitées se déclare avec un objet **`Option`**, qui accepte `choices` (les valeurs permises) et `default` (la valeur si l'option manque). Après `parse()`, `program.args` contient les arguments, et `program.opts()` les options.

🚧 **À écrire** : créez `~/byte-layers/node/csv-import-libs/import.mjs`. Importez `Command` et `Option` de `commander`, puis décrivez l'outil :

| Ce qu'il faut déclarer | Valeur |
|---|---|
| le nom, avec `name` | `import` |
| la description, avec `description` | `Fusionne des exports CSV d'emprunts en un JSON, écrit sur la sortie standard.` |
| un argument obligatoire et répétable, avec `argument` | `<fichiers...>`, décrit comme « les exports CSV à fusionner » |
| une option, avec `addOption(new Option(…))` | `--sort <champ>`, « tri des emprunts », valeurs `date` et `title`, `date` par défaut |

Pour voir ce que l'outil a compris, terminez par une ligne provisoire, sur la sortie d'erreur : `Fichiers à lire : …`, suivi des fichiers séparés par des virgules, puis `(tri : …)` avec la valeur de `--sort`.

📖 [commander : `argument` et les arguments répétables (`...`)](https://github.com/tj/commander.js#command-arguments) · [commander : `Option`, `choices` et `default`](https://github.com/tj/commander.js#more-configuration) · [commander : `opts()` et `args`](https://github.com/tj/commander.js#options)

```hint
Les crochets pointus `<…>` rendent un argument obligatoire, les trois points le rendent répétable. L'option : `.addOption(new Option("--sort <champ>", "tri des emprunts").choices(["date", "title"]).default("date"))`. Puis `const files = program.args;` et `const { sort } = program.opts();`.
```

Le contrôle lance votre outil quatre fois : avec `--help`, sans fichier, avec `--sort auteur`, puis avec deux fichiers.

```verify
cd ~/byte-layers/node/csv-import-libs 2>/dev/null && [ -d node_modules/commander ] || { echo "commander n'est pas installé dans ~/byte-layers/node/csv-import-libs : faites l'étape 02."; exit 1; }
[ -f import.mjs ] || { echo "Il n'y a pas encore de import.mjs dans ~/byte-layers/node/csv-import-libs."; exit 1; }
grep -q "commander" import.mjs || { echo "import.mjs doit importer commander."; exit 1; }
out=$(node import.mjs --help 2>&1); code=$?
[ $code -eq 0 ] || { echo "Avec --help : attendu le code 0, trouvé $code :"; printf '%s\n' "$out" | head -3; exit 1; }
printf '%s' "$out" | grep -q -- "--sort <champ>" && printf '%s' "$out" | grep -q 'choices: "date", "title"' || { echo "L'aide doit montrer --sort <champ> et ses valeurs permises : déclarez l'option avec new Option(…).choices([…])."; exit 1; }
printf '%s' "$out" | grep -q 'default: "date"' || { echo "L'aide doit montrer la valeur par défaut de --sort : .default(\"date\")."; exit 1; }
node import.mjs >/dev/null 2>&1; code=$?
[ $code -eq 1 ] || { echo "Sans fichier : attendu le code 1, trouvé $code. L'argument doit être obligatoire : <fichiers...>."; exit 1; }
node import.mjs --sort auteur data/centre.csv >/dev/null 2>&1; code=$?
[ $code -eq 1 ] || { echo "Avec --sort auteur : attendu le code 1, trouvé $code."; exit 1; }
err=$(node import.mjs data/centre.csv data/tanneurs.csv 2>&1 >/dev/null); code=$?
[ $code -eq 0 ] || { echo "Avec deux fichiers : attendu le code 0, trouvé $code."; exit 1; }
printf '%s' "$err" | grep -q "data/centre.csv, data/tanneurs.csv" && printf '%s' "$err" | grep -q "tri : date" || { echo "Avec deux fichiers : la ligne provisoire doit donner les deux fichiers et (tri : date) ; trouvé : $err"; exit 1; }
echo "commander lit les arguments, écrit l'aide et refuse les commandes fausses."
```

````solution
`import.mjs` :

```javascript
// import.mjs : la même fusion, avec commander et csv-parse
import { Command, Option } from "commander";

const program = new Command()
  .name("import")
  .description("Fusionne des exports CSV d'emprunts en un JSON, écrit sur la sortie standard.")
  .argument("<fichiers...>", "les exports CSV à fusionner")
  .addOption(new Option("--sort <champ>", "tri des emprunts").choices(["date", "title"]).default("date"))
  .parse();

const files = program.args;
const { sort } = program.opts();
console.error(`Fichiers à lire : ${files.join(", ")} (tri : ${sort})`);
```

Pour écrire ce fichier d'un coup depuis le terminal, ce bloc le remplace par la solution :

```bash
cat > ~/byte-layers/node/csv-import-libs/import.mjs <<'EOF'
// import.mjs : la même fusion, avec commander et csv-parse
import { Command, Option } from "commander";

const program = new Command()
  .name("import")
  .description("Fusionne des exports CSV d'emprunts en un JSON, écrit sur la sortie standard.")
  .argument("<fichiers...>", "les exports CSV à fusionner")
  .addOption(new Option("--sort <champ>", "tri des emprunts").choices(["date", "title"]).default("date"))
  .parse();

const files = program.args;
const { sort } = program.opts();
console.error(`Fichiers à lire : ${files.join(", ")} (tri : ${sort})`);
EOF
```
````

## 03.2 - Les messages de commander

<!-- goal: run, observe -->

Demandez l'aide à votre outil, que vous n'avez pas écrite.

```exec
cd ~/byte-layers/node/csv-import-libs && node import.mjs --help
```

commander écrit cette aide à partir du nom, de la description, de l'argument et de l'option que vous avez déclarés :

```text
Usage: import [options] <fichiers...>

Fusionne des exports CSV d'emprunts en un JSON, écrit sur la sortie standard.

Arguments:
  fichiers        les exports CSV à fusionner

Options:
  --sort <champ>  tri des emprunts (choices: "date", "title", default: "date")
  -h, --help      display help for command
```

Lancez maintenant les trois commandes fausses que la version à la main traite avec ses `if`, chacune suivie de son code de sortie.

```exec
cd ~/byte-layers/node/csv-import-libs && node import.mjs; echo "code : $?"; node import.mjs --sort auteur data/centre.csv; echo "code : $?"; node import.mjs --trie date data/centre.csv; echo "code : $?"
```

Chaque erreur tient en une ligne, sur la sortie d'erreur, avec le code 1 :

```text
error: missing required argument 'fichiers'
code : 1
error: option '--sort <champ>' argument 'auteur' is invalid. Allowed choices are date, title.
code : 1
error: unknown option '--trie'
code : 1
```

Ce que commander donne sans une ligne de plus : l'aide, la liste des valeurs permises, les trois erreurs et leur code. Ce qu'il impose : ses mots sont en **anglais** (`Usage`, `display help for command`, `error: missing required argument`), à côté de votre description en français. On peut les remplacer, un par un : `helpOption` change la ligne de `-h, --help`, `configureHelp` le reste de l'aide, `configureOutput` permet de réécrire les messages d'erreur avant de les afficher. C'est autant de lignes reprises sur ce que la bibliothèque faisait gagner.
