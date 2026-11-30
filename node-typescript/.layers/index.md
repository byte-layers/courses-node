---
title: "TypeScript lancé par Node : des types effacés, pas vérifiés"
description: "Node 24 lance un fichier .ts simple sans réglage : il efface les annotations de types et exécute le JavaScript qui reste. Ce que cela ne fait pas (vérifier les types : tsc --noEmit), ce que Node refuse (enum, paramètres de constructeur, namespace, et l'option --erasableSyntaxOnly de tsc pour le voir venir), et les deux règles des imports : l'extension .ts et import type."
tags:
  - bit
  - nodejs
  - typescript
difficulty: beginner
duration: 15
requires: "0.10.0"
contract:
  goal: "Lancer un fichier TypeScript avec Node et savoir que les types y sont effacés, pas vérifiés."
  level: beginner
  profile: [learner]
  knows: ["lancer un script avec node fichier.js", "les modules : import et export", "installer une dépendance de développement avec npm", "JavaScript : objets, fonctions"]
  subject: ["TypeScript", "annotation de type", "type", "effacement des types (type stripping)", "tsc", "tsc --noEmit", "@types/node", "erreur TS2322", "ERR_UNSUPPORTED_TYPESCRIPT_SYNTAX", "enum", "paramètre de constructeur", "--erasableSyntaxOnly", "import type"]
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

**TypeScript** ajoute des **types** au JavaScript : `jours: number` dit qu'une variable contient un nombre, et un outil peut signaler l'erreur avant l'exécution. Depuis Node 22.18 et 23.6, Node lance un fichier `.ts` simple, sans réglage. Vous saurez lancer un `.ts` avec Node, comprendre que ses types sont **effacés, pas vérifiés**, les vérifier avec `tsc --noEmit`, et reconnaître ce que Node refuse.

**Prérequis** : les modules ([Les modules : import, export](https://byte-layers.com/fr/bits/node-modules)) et l'installation d'une dépendance de développement ([npm : le projet, ses dépendances et ses scripts](https://byte-layers.com/fr/bits/npm-packages)). Ce bit ne fait pas un cours de TypeScript : il montre ce que Node en fait.

# TypeScript lancé par Node

Pendant des années, lancer du TypeScript demandait une étape de compilation (`tsc` écrit des `.js`, Node lance les `.js`) ou un outil à part comme `ts-node` ou `tsx`. Node 24 sait le faire seul pour un fichier simple. Il le fait en enlevant les types, ce qui a une conséquence importante.

> ⚖️ **Ce que « simple » exclut.** Node ne lit pas `tsconfig.json` (pas d'alias de chemins comme `@/lib`), refuse les fichiers `.ts` placés dans `node_modules`, et ne transforme aucune syntaxe : il efface, rien de plus. Pour un projet qui compte sur ces réglages, on garde `tsc` pour compiler, ou un outil comme `tsx`.

## `node emprunt.ts` : Node lance le fichier directement

Voici un petit fichier TypeScript, `emprunt.ts`. La première ligne déclare un **type** : la forme d'un emprunt. Les **annotations** (`: Emprunt`, `: string`) disent ce qu'attend ou rend chaque élément :

```typescript
type Emprunt = { livre: string; jours: number };

function statut(e: Emprunt): string {
  return e.jours < 0 ? "en retard" : "en cours";
}

const dune: Emprunt = { livre: "Dune", jours: 21 };
console.log(dune.livre, statut(dune));
```

La scène suit `node emprunt.ts`, de la commande à la sortie :

```scene
lesson: assets/typescript.scene.json
step: lancer
```

Node remplace chaque annotation par des espaces (on parle d'**effacement des types**, *type stripping*), puis V8 exécute le JavaScript qui reste. Rien n'est écrit sur le disque, et les numéros de ligne des erreurs restent ceux de votre fichier.

## Effacés, pas vérifiés : une erreur de type passe

Effacer n'est pas vérifier. Node ne compare jamais une valeur à son type : un texte rangé là où le type demande un nombre s'exécute sans un mot.

```scene
lesson: assets/typescript.scene.json
step: efface
```

Le bug est réel : `"21" < 0` vaut `false`, l'emprunt paraît « en cours » par hasard, et le premier calcul sur `jours` donnera un résultat faux, plus tard et ailleurs. C'est exactement ce que TypeScript devait empêcher.

## `tsc --noEmit` : vérifier les types

La vérification est le travail de **`tsc`**, le compilateur du paquet `typescript`. On l'installe dans le projet, en dépendance de développement, avec **`@types/node`**, qui décrit les types des API de Node (`process`, `node:fs`) :

```bash
npm install --save-dev typescript @types/node
```

Puis on vérifie le fichier sans rien écrire, grâce à **`--noEmit`** :

```scene
lesson: assets/typescript.scene.json
step: tsc
```

| Morceau | Rôle |
|---|---|
| `npx tsc` | lance le `tsc` installé dans `node_modules` |
| `--noEmit` | vérifie seulement : n'écrit aucun fichier `.js` |
| `--types node` | charge les types de Node (`@types/node`) ; sans lui, `process` est inconnu (erreur `TS2591`) |
| `emprunt.ts` | le fichier à vérifier |

`tsc` rend un code de sortie non nul dès qu'il trouve une erreur : rangé dans un script npm (`"check": "tsc --noEmit --types node emprunt.ts"`), il arrête une chaîne de commandes avant qu'un bug de type parte en production.

> ⚖️ **Dans un vrai projet**, ces options ne se tapent pas à chaque fois : elles s'écrivent une fois pour toutes dans un fichier `tsconfig.json`, que `tsc` lit tout seul. Node, lui, ne le lit pas.

## Ce que Node refuse : `enum`, paramètres de constructeur

Node sait seulement **remplacer par des espaces**. Une syntaxe TypeScript qui doit **devenir du code** ne peut pas s'effacer : Node la refuse au lancement.

```scene
lesson: assets/typescript.scene.json
step: refus
```

Voici les trois syntaxes refusées, constatées avec Node 24.18, et ce qu'on écrit à la place :

| Refusé par Node | Pourquoi | À la place |
|---|---|---|
| `enum Statut { EnCours, EnRetard }` | devient un objet en JavaScript | `type Statut = "en-cours" \| "en-retard"` |
| `constructor(public titre: string) {}` | crée le champ `this.titre` en cachette | déclarer `titre: string;` et écrire `this.titre = titre;` |
| `namespace A { … }` | devient un objet | un module (`export`) |

L'option **`--erasableSyntaxOnly`** de `tsc` signale ces syntaxes avant même de lancer Node (`error TS1294: This syntax is not allowed when 'erasableSyntaxOnly' is enabled`).

## Les imports : l'extension `.ts`, et `import type`

Deux règles reviennent dès qu'un fichier TypeScript en importe un autre. D'abord, comme pour un module ES en JavaScript, le chemin garde son **extension réelle** : `import { statut } from "./statut.ts"`. Node le lance tel quel ; `tsc`, lui, refuse par défaut un import qui finit en `.ts` (`error TS5097`) : on ajoute l'option **`--allowImportingTsExtensions`**, permise avec `--noEmit`.

Ensuite, un import qui ne contient que des types se marque **`import type`** : Node l'efface entièrement. Sans le mot `type`, Node cherche une vraie valeur à l'exécution et s'arrête sur `does not provide an export named 'Emprunt'`.

À vous : complétez la ligne qui importe le type `Emprunt` depuis `types.ts`.

```fill
place: stage
text: "import _____ { Emprunt } from \"./types.ts\";"
blanks:
  - answers: ["type"]
    hint: "Le mot qui dit à Node : cet import ne contient que des types, efface-le."
```

> 📖 [TypeScript dans Node.js (doc officielle)](https://nodejs.org/docs/latest-v24.x/api/typescript.html#type-stripping) · [Lancer TypeScript nativement](https://nodejs.org/en/learn/typescript/run-natively) · [Les options de `tsc`](https://www.typescriptlang.org/docs/handbook/compiler-options.html) · [`erasableSyntaxOnly`](https://www.typescriptlang.org/tsconfig/erasableSyntaxOnly.html)

## Trois questions pour vérifier ce que vous avez retenu

```quiz
title: "TypeScript lancé par Node"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "`prix.ts` contient `const total: number = \"12\";`. Que fait `node prix.ts` avec Node 24 ?"
    answers:
      - "Il refuse de lancer le fichier : le type est faux"
      - "Il l'exécute sans rien signaler : les types sont effacés, pas vérifiés"
      - "Il convertit \"12\" en nombre"
    correct: 2
    explanation: "Node efface les annotations sans les lire. Seul tsc --noEmit signale l'erreur TS2322 : un texte n'est pas un nombre."
  - prompt: "`node statut.ts` répond `ERR_UNSUPPORTED_TYPESCRIPT_SYNTAX: TypeScript enum is not supported`. Que faire ?"
    answers:
      - "Remplacer l'enum par une union de textes : type Statut = \"en-cours\" | \"en-retard\""
      - "Installer le paquet enum avec npm"
      - "Renommer le fichier en .js"
    correct: 1
    explanation: "Un enum doit devenir du code, que Node ne sait pas générer : il sait seulement effacer. Une union de textes est un pur type, effacé sans problème."
  - prompt: "À quoi sert `--noEmit` dans `npx tsc --noEmit --types node emprunt.ts` ?"
    answers:
      - "À vérifier les types sans écrire de fichier .js"
      - "À lancer le fichier plus vite"
      - "À cacher les erreurs"
    correct: 1
    explanation: "tsc sait aussi compiler en .js. Avec --noEmit, il ne fait que vérifier : Node lance le .ts lui-même."
```

## Récap

- **Node 24** lance un fichier **`.ts`** simple : il **efface les types** et exécute le JavaScript qui reste, sans rien écrire sur le disque.
- Les types sont **effacés, pas vérifiés** : une erreur de type s'exécute sans un mot.
- **`npx tsc --noEmit`** vérifie les types, avec `typescript` et `@types/node` en dépendances de développement ; il rend un code non nul en cas d'erreur.
- Node refuse ce qui doit devenir du code : **`enum`**, **paramètres de constructeur** (`public titre`), `namespace` ; `--erasableSyntaxOnly` les signale.
- Les imports gardent l'extension **`.ts`**, et un import de types seuls s'écrit **`import type`**.

Pour pratiquer sur votre machine, jusqu'au même script en `.ts` : le lab [Premiers scripts avec Node.js](https://byte-layers.com/fr/labs/node-first-steps-lab).

```ack
J'ai compris
```
