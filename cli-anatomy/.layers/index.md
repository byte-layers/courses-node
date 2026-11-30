---
title: "Anatomie d'un outil en ligne de commande"
description: "Ce qui rend un outil en ligne de commande fiable : les arguments et les options reçus dans process.argv, le résultat sur la sortie standard et les messages sur la sortie d'erreur, le code de sortie que lisent les scripts qui enchaînent, puis le shebang et le champ bin de npm pour lancer l'outil par son nom."
tags:
  - bit
  - nodejs
  - cli
difficulty: beginner
duration: 15
requires: "0.9.0"
contract:
  goal: "Connaître ce qui fait un outil en ligne de commande fiable : arguments, options, sorties standard et d'erreur, code de retour."
  level: beginner
  profile: [learner]
  knows: ["lancer un script avec node", "process.argv et process.exit", "les modules ES (import)", "npm et package.json"]
  subject: ["argument positionnel", "option", "stdin, stdout, stderr", "redirection >", "code de sortie", "&&", "shebang", "champ bin de package.json", "PATH"]
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

Un outil en ligne de commande est un programme qu'on lance depuis un terminal, ou depuis un autre script, pour faire une tâche précise : convertir un fichier, préparer un import, vérifier un dossier. Vous saurez ce qu'il reçoit (des **arguments** et des **options**), où il écrit (la **sortie standard** pour le résultat, la **sortie d'erreur** pour les messages), comment il dit s'il a réussi (le **code de sortie**), et comment le lancer par son nom.

**Prérequis** : [L'environnement de Node.js](https://byte-layers.com/fr/bits/node-environment), pour `node fichier.js`, `process.argv` et `process.exit`, et [npm et les paquets](https://byte-layers.com/fr/bits/npm-packages), pour `package.json`.

# Anatomie d'un outil en ligne de commande

Deux outils servent d'exemple. `import.mjs` fusionne des exports CSV d'emprunts de bibliothèques en un fichier JSON, qu'une autre application importera ensuite. `compter.mjs`, plus court, compte les lignes d'un fichier ; il sert pour le code de sortie et le lancement par son nom. `import.mjs` se lance ainsi :

```bash
node import.mjs centre.csv --sort date > loans.json
```

Chaque morceau de cette ligne a un rôle, et chacun peut mal tourner.

## Arguments et options : ce que reçoit `process.argv`

Le **shell** (le programme du terminal) découpe la ligne aux espaces et lance `node` avec ces mots. Le script les retrouve dans le tableau **`process.argv`**. Avec un script `args.mjs` qui ne contient que `console.log(process.argv)`, on obtient :

```text
$ node args.mjs livres.csv --sort date
[
  '/Users/vous/.nvm/versions/node/v24.18.0/bin/node',
  '/Users/vous/byte-layers/node/args.mjs',
  'livres.csv',
  '--sort',
  'date'
]
```

Chaque mot de la ligne tapée devient une case du tableau.

```scene
lesson: assets/cli.scene.json
step: argv
```

Les deux premières cases sont toujours le chemin de `node` et celui du script. Viennent ensuite les **arguments positionnels**, reconnus à leur place (`livres.csv`, le fichier à lire), et les **options**, reconnues à leur nom, qui commence par `--` (`--sort date`). Node ne fait pas la différence : c'est au programme de reconnaître `--sort` et sa valeur. Un mot qui contient des espaces se met entre guillemets, `"Le Nom du vent"`, pour rester une seule case.

## Trois canaux : stdin, stdout, stderr

Un outil produit deux sortes de texte : son résultat, qu'on veut pouvoir envoyer dans un fichier ou à un autre programme, et ses messages, destinés à la personne devant l'écran. Il faut donc pouvoir les séparer. Tout programme lancé par le shell reçoit pour cela trois canaux : l'**entrée standard** (*stdin*), la **sortie standard** (*stdout*) et la **sortie d'erreur** (*stderr*). L'entrée standard vient du clavier, ou d'un fichier envoyé avec `<`. Les deux sorties s'affichent à l'écran par défaut. En Node, `console.log` écrit sur stdout, `console.error` sur stderr.

```scene
lesson: assets/cli.scene.json
step: streams
```

La différence se voit dès qu'on **redirige** : `> loans.json` envoie stdout dans un fichier, mais laisse stderr à l'écran. Le résultat va donc sur stdout, et seulement lui ; les messages (rapport, avertissements, erreurs) vont sur stderr. Un outil qui écrit ses erreurs avec `console.log` les glisse dans le JSON, et l'application qui l'importe échoue sur une ligne de texte qu'elle n'attendait pas.

## Le code de sortie : ce que lit la commande suivante

Un script qui enchaîne des commandes doit savoir si la précédente a réussi, sans lire ses messages. Pour cela, un programme qui se termine rend au shell un nombre : le **code de sortie**. **0** veut dire « réussi », tout autre nombre « échoué ». `echo $?` l'affiche juste après la commande. `&&` ne lance la commande suivante que si la précédente a rendu 0. Voici `compter.mjs` lancé deux fois, sur un fichier qui existe puis sur un fichier absent :

```text
$ node compter.mjs livres.txt && echo suite
3
suite
$ node compter.mjs absent.txt && echo suite
compter : impossible de lire absent.txt (ENOENT)
$ echo $?
2
```

Au second lancement, `compter` rend 2, et `echo suite` ne s'exécute pas.

```scene
lesson: assets/cli.scene.json
step: exit
```

Node rend 0 quand le script va au bout, et 1 quand une erreur n'est pas rattrapée. Le piège est entre les deux : un `try … catch` qui affiche l'erreur et laisse le script finir rend **0**. Pour le shell, tout s'est bien passé, et le script qui enchaîne continue avec un fichier vide. Après une erreur, on choisit un code avec **`process.exit(code)`**, ou `process.exitCode = code` pour laisser le programme finir ce qu'il fait. Voici le cœur de `compter.mjs` :

```javascript
try {
  const lines = readFileSync(path, "utf8").split("\n").filter((l) => l !== "");
  console.log(lines.length);
} catch (error) {
  console.error(`compter : impossible de lire ${path} (${error.code})`);
  process.exit(2);
}
```

## Lancer l'outil par son nom : shebang et `bin`

Taper `node compter.mjs` suffit pour soi. Pour en faire une commande qu'on lance par son nom, il faut deux pièces : le **shebang**, en première ligne du fichier, et le champ **`bin`** de `package.json`. Le shebang dit au système quel programme doit lancer le fichier :

```javascript
#!/usr/bin/env node
```

`/usr/bin/env node` cherche `node` dans le **`PATH`**, la liste des dossiers où le shell cherche les commandes. Une fois le fichier rendu exécutable (`chmod +x compter.mjs`), `./compter.mjs livres.txt` fonctionne sous macOS et Linux. Le champ `bin` donne un nom de commande à un fichier du paquet :

```json
{
  "name": "compter",
  "version": "1.0.0",
  "type": "module",
  "bin": { "compter": "./compter.mjs" }
}
```

Reste à installer le paquet, pour que `compter` se lance comme n'importe quelle commande.

```scene
lesson: assets/cli.scene.json
step: bin
```

À l'installation globale (`npm install -g .` dans le dossier du paquet, ou `npm link` pendant le développement), npm crée un lien nommé `compter` dans un dossier du `PATH`. Sous Windows, il crée à la place de petits fichiers de lancement (`compter.cmd`), et le shebang n'est pas lu par le système.

> 📖 [`process.argv`](https://nodejs.org/api/process.html#processargv) · [`process.exit` et `process.exitCode`](https://nodejs.org/api/process.html#processexitcode) · [Les codes de sortie de Node](https://nodejs.org/api/process.html#exit-codes) · [Le champ `bin` de package.json](https://docs.npmjs.com/cli/v11/configuring-npm/package-json#bin)

## Trois questions pour vérifier ce que vous avez retenu

```quiz
title: "Anatomie d'un outil en ligne de commande"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Dans `node import.mjs centre.csv --sort date`, que contient `process.argv[2]` ?"
    answers:
      - "import.mjs"
      - "centre.csv"
      - "--sort"
    correct: 2
    explanation: "Les cases 0 et 1 sont le chemin de node et celui du script ; les arguments commencent à la case 2."
  - prompt: "Un outil écrit son JSON avec console.log et son rapport avec console.error. On le lance avec `> loans.json`. Que contient loans.json ?"
    answers:
      - "Le JSON et le rapport, mélangés"
      - "Le JSON seulement : le rapport, sur stderr, reste à l'écran"
      - "Rien : la redirection capture seulement stderr"
    correct: 2
    explanation: "`>` redirige la sortie standard, celle de console.log. La sortie d'erreur, celle de console.error, n'est pas redirigée."
  - prompt: "Un script attrape une erreur dans un `catch`, l'affiche avec console.error, puis va au bout. Quel code de sortie rend-il ?"
    answers:
      - "1, parce qu'une erreur a eu lieu"
      - "0 : pour le shell, le programme a réussi, et `&&` lance la suite"
      - "2, le code réservé aux erreurs de fichier"
    correct: 2
    explanation: "Une erreur rattrapée ne change pas le code de sortie. Il faut le choisir : process.exit(2), ou process.exitCode = 2."
```

## Récap

- Le shell découpe la ligne de commande en mots ; le script les reçoit dans **`process.argv`**, à partir de la case 2 : des **arguments positionnels** et des **options**, que le programme doit reconnaître.
- Le résultat va sur la **sortie standard** (`console.log`), les messages sur la **sortie d'erreur** (`console.error`) : une **redirection** `>` ne capture que le résultat.
- Le **code de sortie** dit au shell si tout s'est bien passé : 0 pour réussi, un autre nombre sinon. Après une erreur rattrapée, on le choisit avec `process.exit(code)`.
- Le **shebang** `#!/usr/bin/env node` et le champ **`bin`** de `package.json` font de votre fichier une commande qu'on lance par son nom.

Pour l'écrire vous-même, sur un cas réel : [Un outil en ligne de commande, à la main : fusionner des exports CSV](https://byte-layers.com/fr/labs/csv-import-cli).

```ack
J'ai compris
```
