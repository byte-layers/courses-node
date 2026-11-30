---
title: "01 - Les exports, puis les arguments et l'aide de l'outil"
description: "Créer le dossier du lab et les trois exports CSV avec leurs pièges, puis écrire le début de import.mjs : util.parseArgs, une aide sur la sortie standard, les erreurs d'usage sur la sortie d'erreur avec le code 1, et une option mal tapée rattrapée proprement."
---

Avant de traiter des données, un outil en ligne de commande doit comprendre ce qu'on lui demande : quels fichiers lire, avec quelles options, et quoi répondre quand la commande est fausse. Cette étape crée d'abord les données, puis ce premier étage de l'outil.

## 01.1 - Créer le dossier du lab et les trois exports

Cette section est un **support** : elle prépare les données, que vous pouvez créer avec le bouton ▶ de chaque bloc sans tout lire. Le premier bloc crée le dossier du lab et son sous-dossier `data/` ; `-p` crée aussi les dossiers parents qui manquent, sans erreur s'ils existent déjà.

```exec
mkdir -p ~/byte-layers/node/csv-import/data
```

La médiathèque du Centre exporte avec des virgules et des dates au format `AAAA-MM-JJ`. Son export contient un titre entre guillemets, parce qu'il contient lui-même une virgule, et une ligne en double : l'export a repris deux fois le même emprunt.

```exec
cat > ~/byte-layers/node/csv-import/data/centre.csv <<'EOF'
titre,auteur,date_emprunt,carte
Dune,Frank Herbert,2026-11-03,C-1042
Fondation,Isaac Asimov,2026-11-04,C-1187
"Le Seigneur des anneaux, tome 1",J. R. R. Tolkien,2026-11-04,C-1042
Les Fourmis,Bernard Werber,2026-11-05,C-0931
L'Étranger,Albert Camus,2026-11-06,C-1187
Dune,Frank Herbert,2026-11-03,C-1042
EOF
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `cat > …/centre.csv` | `cat` recopie ce qu'il reçoit ; `>` envoie le résultat dans le fichier, créé ou remplacé |
> | `<<'EOF'` … `EOF` | un *heredoc* : les lignes jusqu'à `EOF` sont données à `cat` comme si on les tapait ; les guillemets autour de `EOF` empêchent le shell de toucher à leur contenu |

La bibliothèque des Tanneurs exporte depuis un tableur : des points-virgules, des dates `JJ/MM/AAAA` (parfois sans le zéro, `8/11/2026`), des fins de ligne Windows, un **BOM** en tête de fichier (trois octets invisibles qu'Excel ajoute au début d'un fichier UTF-8), un espace en trop après un titre, une ligne vide à la fin, et un emprunt sans date. Ces caractères invisibles ne se tapent pas dans un heredoc, d'où la commande `printf` du bloc suivant.

```exec
printf '\xef\xbb\xbfTitre;Auteur;Date;N\xc2\xb0 carte\r\nLe Nom du vent;Patrick Rothfuss;02/11/2026;T-0457\r\nDune ;Frank Herbert;07/11/2026;T-0102\r\nChroniques martiennes;Ray Bradbury;;T-0457\r\nFondation;Isaac Asimov;8/11/2026;T-0233\r\n\r\n' > ~/byte-layers/node/csv-import/data/tanneurs.csv
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `printf '…'` | écrit le texte entre apostrophes, en remplaçant les codes qui commencent par `\` |
> | `\xef\xbb\xbf` | les trois octets du BOM |
> | `N\xc2\xb0 carte` | `N° carte` : `\xc2\xb0` sont les deux octets du signe `°` en UTF-8 |
> | `\r\n` | une fin de ligne Windows : retour chariot, puis saut de ligne |
> | `> …/tanneurs.csv` | envoie le tout dans le fichier |

La bibliothèque de Lardenne met la carte de l'emprunteur en première colonne et date chaque emprunt à la seconde près. Son export contient le même emprunt écrit une fois avec une majuscule, une fois sans, ainsi qu'une date impossible, le 31 novembre.

```exec
cat > ~/byte-layers/node/csv-import/data/lardenne.csv <<'EOF'
carte,titre,auteur,emprunte_le
L-0078,Hypérion,Dan Simmons,2026-11-01T10:24:00
L-0078,hypérion,Dan Simmons,2026-11-01T10:24:00
L-0112,La Horde du Contrevent,Alain Damasio,2026-11-09T16:02:00
L-0112,Les Fourmis,Bernard Werber,2026-11-31T09:00:00
EOF
```

Les caractères invisibles se voient avec `cat -v`, qui les affiche sous forme de codes : le BOM devient `M-oM-;M-?` et chaque retour chariot `^M`.

```exec
cat -v ~/byte-layers/node/csv-import/data/tanneurs.csv
```

Le terminal affiche ces six lignes, la dernière étant la ligne vide de fin :

```text
M-oM-;M-?Titre;Auteur;Date;NM-BM-0 carte^M
Le Nom du vent;Patrick Rothfuss;02/11/2026;T-0457^M
Dune ;Frank Herbert;07/11/2026;T-0102^M
Chroniques martiennes;Ray Bradbury;;T-0457^M
Fondation;Isaac Asimov;8/11/2026;T-0233^M
^M
```

Le fichier que le nouveau logiciel attend est un tableau JSON, un objet par emprunt, toujours avec les mêmes cinq clés, les dates au format `AAAA-MM-JJ`, comme ce premier élément :

```json
[
  {
    "library": "lardenne",
    "card": "L-0078",
    "title": "Hypérion",
    "author": "Dan Simmons",
    "loanedOn": "2026-11-01"
  }
]
```

## 01.2 - Ce qu'un outil en ligne de commande reçoit et rend

L'outil se lancera ainsi, depuis le dossier du lab :

```bash
node import.mjs data/centre.csv data/tanneurs.csv data/lardenne.csv --sort date > loans.json
```

Node range les mots de cette commande dans le tableau **`process.argv`** : le chemin de `node`, celui du script, puis les **arguments**. Deux sortes d'arguments se mélangent : les **arguments positionnels**, reconnus à leur place (les fichiers CSV), et les **options**, reconnues à leur nom qui commence par `--` (`--sort date`). Les séparer à la main est fastidieux ; Node fournit **`util.parseArgs`**, qui reçoit la description des options et rend deux choses :

| Ce que rend `parseArgs` | Ce qu'il contient ici |
|---|---|
| `values` | les options : `values.sort` vaut `"date"`, `values.help` vaut `true` si `--help` ou `-h` est donné |
| `positionals` | les arguments positionnels, dans l'ordre : `["data/centre.csv", …]` |

L'outil écrit à deux endroits. Le JSON, son résultat, va sur la **sortie standard** (*stdout*), avec `console.log` : `> loans.json` l'enverra dans un fichier. Les messages d'erreur et le rapport vont sur la **sortie d'erreur** (*stderr*), avec `console.error` : ils restent à l'écran et ne se mélangent jamais au JSON. Seule exception : l'aide demandée avec `--help` est le résultat de la commande, elle va donc sur stdout. Enfin, l'outil rend au shell un **code de sortie** : **0** si tout va bien, un autre nombre sinon, avec **`process.exit(code)`**. C'est ce code que lit un script qui enchaîne (`node import.mjs … && envoyer.sh`).

## 01.3 - Écrire les arguments, l'aide et les erreurs d'usage

<!-- goal: implement -->

🚧 **À écrire** : créez `~/byte-layers/node/csv-import/import.mjs` avec le squelette suivant, et remplacez les quatre `TODO`. L'aide, `USAGE`, est déjà écrite : c'est le texte que l'outil affiche avec `--help`.

```javascript
// import.mjs : fusionne des exports CSV d'emprunts en un JSON à importer
import { parseArgs } from "node:util";

const USAGE = `Usage : node import.mjs [options] <fichier.csv>...

Fusionne des exports CSV d'emprunts en un JSON, écrit sur la sortie standard.

Options :
  --sort <champ>  tri des emprunts : date (par défaut) ou title
  -h, --help      affiche cette aide`;

function readArgs() {
  // TODO : rendre le résultat de parseArgs, avec allowPositionals: true
  //        et deux options : sort (type "string", default "date") et
  //        help (type "boolean", short "h")
}

const { values, positionals } = readArgs();
// TODO : values.help => USAGE sur stdout (console.log), puis process.exit(0)
// TODO : positionals vide => un message et USAGE sur stderr
//        (console.error), puis process.exit(1)
// TODO : values.sort ni "date" ni "title" => un message sur stderr, code 1

console.error(`Fichiers à lire : ${positionals.join(", ")}`);
```

La dernière ligne est provisoire : elle montre ce que l'outil a compris, sur la sortie d'erreur, en attendant de lire les fichiers à l'étape 02.

📖 [`util.parseArgs` : `allowPositionals`, `options`, `type`, `short`, `default`](https://nodejs.org/api/util.html#utilparseargsconfig) · [`process.exit`](https://nodejs.org/api/process.html#processexitcode) · [`console.error` écrit sur stderr](https://nodejs.org/api/console.html#consoleerrordata-args)

```hint
`parseArgs` reçoit un seul objet : `parseArgs({ allowPositionals: true, options: { sort: { … }, help: { … } } })`. Sans `allowPositionals: true`, il refuse les noms de fichiers. Pour une valeur hors liste : `!["date", "title"].includes(values.sort)`.
```

Le contrôle lance votre outil quatre fois : avec `--help`, sans fichier, avec `--sort auteur`, puis avec un fichier.

```verify
cd ~/byte-layers/node/csv-import 2>/dev/null || { echo "Le dossier ~/byte-layers/node/csv-import n'existe pas : jouez la section 01.1."; exit 1; }
[ -f import.mjs ] || { echo "Il n'y a pas encore de import.mjs dans ~/byte-layers/node/csv-import."; exit 1; }
node --check import.mjs 2>/dev/null || { echo "import.mjs contient une erreur de syntaxe :"; node --check import.mjs 2>&1 | grep -m1 Error; exit 1; }
out=$(node import.mjs --help 2>/dev/null); code=$?
[ $code -eq 0 ] || { echo "Avec --help : attendu le code 0, trouvé $code."; exit 1; }
printf '%s' "$out" | grep -q -- "--sort" || { echo "Avec --help : l'aide (USAGE) doit s'écrire sur la sortie standard, avec console.log."; exit 1; }
out=$(node import.mjs 2>/dev/null); code=$?
[ $code -eq 1 ] || { echo "Sans fichier : attendu le code 1, trouvé $code. Regardez le TODO de positionals vide."; exit 1; }
[ -z "$out" ] || { echo "Sans fichier : rien ne doit s'écrire sur la sortie standard ; le message va sur stderr, avec console.error."; exit 1; }
[ -n "$(node import.mjs 2>&1 >/dev/null)" ] || { echo "Sans fichier : un message est attendu sur la sortie d'erreur."; exit 1; }
node import.mjs --sort auteur data/centre.csv >/dev/null 2>&1; code=$?
[ $code -eq 1 ] || { echo "Avec --sort auteur : attendu le code 1, trouvé $code."; exit 1; }
node import.mjs data/centre.csv >/dev/null 2>&1; code=$?
[ $code -eq 0 ] || { echo "Avec un fichier et sans option : attendu le code 0, trouvé $code."; exit 1; }
echo "L'outil comprend ses arguments : aide sur stdout, erreurs d'usage sur stderr avec le code 1."
```

````solution
`import.mjs` :

```javascript
// import.mjs : fusionne des exports CSV d'emprunts en un JSON à importer
import { parseArgs } from "node:util";

const USAGE = `Usage : node import.mjs [options] <fichier.csv>...

Fusionne des exports CSV d'emprunts en un JSON, écrit sur la sortie standard.

Options :
  --sort <champ>  tri des emprunts : date (par défaut) ou title
  -h, --help      affiche cette aide`;

function readArgs() {
  return parseArgs({
    allowPositionals: true,
    options: {
      sort: { type: "string", default: "date" },
      help: { type: "boolean", short: "h" },
    },
  });
}

const { values, positionals } = readArgs();
if (values.help) {
  console.log(USAGE);
  process.exit(0);
}
if (positionals.length === 0) {
  console.error(`Erreur : aucun fichier CSV donné.\n\n${USAGE}`);
  process.exit(1);
}
if (!["date", "title"].includes(values.sort)) {
  console.error(`Erreur : --sort accepte date ou title, pas « ${values.sort} ».`);
  process.exit(1);
}

console.error(`Fichiers à lire : ${positionals.join(", ")}`);
```

Pour écrire ce fichier d'un coup depuis le terminal, ce bloc le remplace par la solution :

```bash
cat > ~/byte-layers/node/csv-import/import.mjs <<'EOF'
// import.mjs : fusionne des exports CSV d'emprunts en un JSON à importer
import { parseArgs } from "node:util";

const USAGE = `Usage : node import.mjs [options] <fichier.csv>...

Fusionne des exports CSV d'emprunts en un JSON, écrit sur la sortie standard.

Options :
  --sort <champ>  tri des emprunts : date (par défaut) ou title
  -h, --help      affiche cette aide`;

function readArgs() {
  return parseArgs({
    allowPositionals: true,
    options: {
      sort: { type: "string", default: "date" },
      help: { type: "boolean", short: "h" },
    },
  });
}

const { values, positionals } = readArgs();
if (values.help) {
  console.log(USAGE);
  process.exit(0);
}
if (positionals.length === 0) {
  console.error(`Erreur : aucun fichier CSV donné.\n\n${USAGE}`);
  process.exit(1);
}
if (!["date", "title"].includes(values.sort)) {
  console.error(`Erreur : --sort accepte date ou title, pas « ${values.sort} ».`);
  process.exit(1);
}

console.error(`Fichiers à lire : ${positionals.join(", ")}`);
EOF
```
````

Essayez l'outil avec deux fichiers ; la ligne provisoire répète ce qu'il a compris.

```exec
cd ~/byte-layers/node/csv-import && node import.mjs data/centre.csv data/tanneurs.csv
```

Le terminal affiche la liste des deux fichiers, sur la sortie d'erreur :

```text
Fichiers à lire : data/centre.csv, data/tanneurs.csv
```

## 01.4 - Une option mal tapée : rattraper l'erreur de `parseArgs`

<!-- goal: run, observe, debug -->

Tapez `--trie` au lieu de `--sort`. Le bloc suivant lance la commande, puis affiche son code de sortie avec `echo $?` ; le `;` lance `echo` même quand la commande échoue.

```exec
cd ~/byte-layers/node/csv-import && node import.mjs --trie date data/centre.csv; echo "code de sortie : $?"
```

Le code de sortie est déjà le bon, 1, mais voici ce que lit la personne qui a fait la faute :

```text
node:internal/util/parse_args/parse_args:102
      throw new ERR_PARSE_ARGS_UNKNOWN_OPTION(
            ^

TypeError [ERR_PARSE_ARGS_UNKNOWN_OPTION]: Unknown option '--trie'. To specify a positional argument starting with a '-', place it at the end of the command after '--', as in '-- "--trie"
    at checkOptionUsage (node:internal/util/parse_args/parse_args:102:13)
    at node:internal/util/parse_args/parse_args:377:9
    …
Node.js v24.18.0
code de sortie : 1
```

`parseArgs` **lève une erreur** (*throw*) sur une option inconnue. Personne ne la rattrape : Node arrête le programme et affiche la pile d'appels, utile au développeur, illisible pour l'utilisateur. La seule ligne qui l'intéresse est `Unknown option '--trie'`.

🚧 **À écrire** : dans `import.mjs`, fonction `readArgs`, entourez l'appel à `parseArgs` d'un **`try … catch`**. Dans le `catch`, écrivez sur stderr `Erreur : `, suivi de `error.message` (le message de l'erreur, sans la pile), puis `USAGE`, et sortez avec le code 1.

📖 [`try...catch` (MDN)](https://developer.mozilla.org/fr/docs/Web/JavaScript/Reference/Statements/try...catch) · [La propriété `message` d'une erreur (MDN)](https://developer.mozilla.org/fr/docs/Web/JavaScript/Reference/Global_Objects/Error/message)

```hint
`try { return parseArgs({ … }); } catch (error) { console.error(`Erreur : ${error.message}\n\n${USAGE}`); process.exit(1); }`
```

Le contrôle relance la commande fautive et cherche les lignes de la pile, qui commencent par `at`.

```verify
cd ~/byte-layers/node/csv-import 2>/dev/null && [ -f import.mjs ] || { echo "Il n'y a pas de import.mjs : commencez par la section 01.3."; exit 1; }
err=$(node import.mjs --trie date data/centre.csv 2>&1 >/dev/null); code=$?
[ $code -eq 1 ] || { echo "Avec --trie : attendu le code 1, trouvé $code."; exit 1; }
printf '%s' "$err" | grep -q "Unknown option '--trie'" || { echo "Avec --trie : le message de parseArgs (Unknown option '--trie') doit rester dans ce qui s'affiche."; exit 1; }
if printf '%s' "$err" | grep -q "^    at "; then echo "Avec --trie : la pile d'appels s'affiche encore (lignes « at … ») : rattrapez l'erreur avec try … catch et n'affichez que error.message."; exit 1; fi
node import.mjs data/centre.csv >/dev/null 2>&1 || { echo "Avec un fichier et sans option, l'outil doit toujours sortir avec le code 0."; exit 1; }
echo "Une option inconnue donne un message court et le code 1."
```

````solution
`import.mjs` :

```javascript
// import.mjs : fusionne des exports CSV d'emprunts en un JSON à importer
import { parseArgs } from "node:util";

const USAGE = `Usage : node import.mjs [options] <fichier.csv>...

Fusionne des exports CSV d'emprunts en un JSON, écrit sur la sortie standard.

Options :
  --sort <champ>  tri des emprunts : date (par défaut) ou title
  -h, --help      affiche cette aide`;

function readArgs() {
  try {
    return parseArgs({
      allowPositionals: true,
      options: {
        sort: { type: "string", default: "date" },
        help: { type: "boolean", short: "h" },
      },
    });
  } catch (error) {
    console.error(`Erreur : ${error.message}\n\n${USAGE}`);
    process.exit(1);
  }
}

const { values, positionals } = readArgs();
if (values.help) {
  console.log(USAGE);
  process.exit(0);
}
if (positionals.length === 0) {
  console.error(`Erreur : aucun fichier CSV donné.\n\n${USAGE}`);
  process.exit(1);
}
if (!["date", "title"].includes(values.sort)) {
  console.error(`Erreur : --sort accepte date ou title, pas « ${values.sort} ».`);
  process.exit(1);
}

console.error(`Fichiers à lire : ${positionals.join(", ")}`);
```

Pour écrire ce fichier d'un coup depuis le terminal, ce bloc le remplace par la solution :

```bash
cat > ~/byte-layers/node/csv-import/import.mjs <<'EOF'
// import.mjs : fusionne des exports CSV d'emprunts en un JSON à importer
import { parseArgs } from "node:util";

const USAGE = `Usage : node import.mjs [options] <fichier.csv>...

Fusionne des exports CSV d'emprunts en un JSON, écrit sur la sortie standard.

Options :
  --sort <champ>  tri des emprunts : date (par défaut) ou title
  -h, --help      affiche cette aide`;

function readArgs() {
  try {
    return parseArgs({
      allowPositionals: true,
      options: {
        sort: { type: "string", default: "date" },
        help: { type: "boolean", short: "h" },
      },
    });
  } catch (error) {
    console.error(`Erreur : ${error.message}\n\n${USAGE}`);
    process.exit(1);
  }
}

const { values, positionals } = readArgs();
if (values.help) {
  console.log(USAGE);
  process.exit(0);
}
if (positionals.length === 0) {
  console.error(`Erreur : aucun fichier CSV donné.\n\n${USAGE}`);
  process.exit(1);
}
if (!["date", "title"].includes(values.sort)) {
  console.error(`Erreur : --sort accepte date ou title, pas « ${values.sort} ».`);
  process.exit(1);
}

console.error(`Fichiers à lire : ${positionals.join(", ")}`);
EOF
```
````

Relancez la commande fautive : le message tient maintenant en une ligne, suivie de l'aide.

```exec
cd ~/byte-layers/node/csv-import && node import.mjs --trie date data/centre.csv; echo "code de sortie : $?"
```

Le terminal affiche le message de `parseArgs`, l'aide, puis le code :

```text
Erreur : Unknown option '--trie'. To specify a positional argument starting with a '-', place it at the end of the command after '--', as in '-- "--trie"

Usage : node import.mjs [options] <fichier.csv>...
…
code de sortie : 1
```
