---
title: "06 - Le même convertisseur en TypeScript"
description: "Réécrire convertir.js en convertir.ts avec un type Emprunt, le lancer directement avec node, installer typescript et @types/node, ajouter un script npm check qui lance tsc --noEmit, puis constater ce que Node laisse passer et ce qu'il refuse"
---

**TypeScript** ajoute des **types** au JavaScript : `jours: number` dit qu'une valeur est un nombre, et un outil peut signaler l'erreur avant l'exécution. Node.js 24 lance un fichier `.ts` simple sans rien installer : il **efface** les types, puis exécute le JavaScript qui reste. Il ne les **vérifie** pas : c'est le travail de `tsc`, le compilateur de TypeScript, que vous ajouterez au projet.

## 06.1 - Écrire convertir.ts

<!-- goal: implement, run, observe -->

Cette section est un **objectif**, et la **moins guidée** du lab : vous avez déjà écrit `convertir.js`, il s'agit maintenant de lui donner des types, avec un indice qui oriente seulement. Un **type** décrit la forme d'une valeur : `type Livre = { titre: string; pages: number };` déclare un objet à deux champs. Une **annotation** dit le type d'une variable, d'un paramètre ou d'un retour : `function resumer(livre: Livre): string` prend un livre et rend une chaîne.

🚧 **À écrire** : créez `convertir.ts`, le même convertisseur que `convertir.js`, en TypeScript. Il respecte ces critères :

- il déclare un type `Emprunt`, avec `livre` et `lecteur` en `string`, et `jours` en `number` ;
- une fonction `lireLigne(ligne: string): Emprunt` transforme une ligne du CSV en emprunt ;
- les emprunts sont construits avec `.map(lireLigne)`, dans un tableau annoté `Emprunt[]` ;
- `node convertir.ts`, lancé depuis n'importe quel dossier, écrit le même `data/emprunts.json` et affiche le même message.

> 📖 [TypeScript dans Node.js (doc Node.js)](https://nodejs.org/docs/latest-v24.x/api/typescript.html#type-stripping) · [Les types objet (manuel TypeScript)](https://www.typescriptlang.org/docs/handbook/2/objects.html) · [Annoter une fonction (manuel TypeScript)](https://www.typescriptlang.org/docs/handbook/2/everyday-types.html#functions)

```hint
Partez d'une copie de `convertir.js`. Trois ajouts suffisent : un type objet, une fonction annotée (paramètre et retour) qui reprend le corps de la boucle, et `map` à la place de la boucle.
```

```verify
cd ~/byte-layers/node/first-steps 2>/dev/null || { echo "Le dossier ~/byte-layers/node/first-steps n'existe pas : lancez l'étape 01."; exit 1; }
[ -f data/emprunts.csv ] || { echo "Il manque data/emprunts.csv : lancez la section 03.1."; exit 1; }
[ -f convertir.ts ] || { echo "Il n'y a pas de convertir.ts dans ~/byte-layers/node/first-steps."; exit 1; }
grep -Eq "(type|interface) Emprunt" convertir.ts || { echo "convertir.ts doit déclarer un type Emprunt."; exit 1; }
grep -q "lireLigne" convertir.ts && grep -Eq "\(ligne: string\): Emprunt" convertir.ts || { echo "convertir.ts doit contenir une fonction lireLigne, annotée (ligne: string): Emprunt (en function ou en fonction fléchée)."; exit 1; }
grep -q "map(lireLigne)" convertir.ts || { echo "Les emprunts doivent être construits avec .map(lireLigne)."; exit 1; }
rm -f data/emprunts.json
OUT=$(cd / && node ~/byte-layers/node/first-steps/convertir.ts 2>&1) || { echo "node convertir.ts, lancé depuis /, s'arrête sur une erreur :"; echo "$OUT" | grep -m3 -E "Error|error" ; exit 1; }
echo "$OUT" | grep -q "^5 emprunts écrits dans data/emprunts.json" || { echo "node convertir.ts doit afficher « 5 emprunts écrits dans data/emprunts.json » ; il affiche : $OUT"; exit 1; }
node -e '
const d = JSON.parse(require("node:fs").readFileSync("data/emprunts.json", "utf8"));
if (!Array.isArray(d) || d.length !== 5 || d[0].livre !== "Dune" || typeof d[0].jours !== "number") { console.log("data/emprunts.json doit contenir les 5 emprunts, avec jours en nombre."); process.exit(1); }
' 2>/dev/null || { echo "data/emprunts.json, écrit par convertir.ts, doit contenir les 5 emprunts, avec jours en nombre."; exit 1; }
echo "node convertir.ts écrit les 5 emprunts : Node a effacé les types et exécuté le reste."
```

````solution
`convertir.ts` :

```typescript
import { readFileSync, writeFileSync } from "node:fs";
import path from "node:path";

type Emprunt = {
  livre: string;
  lecteur: string;
  jours: number;
};

const source: string = path.join(import.meta.dirname, "data", "emprunts.csv");
const cible: string = path.join(import.meta.dirname, "data", "emprunts.json");

function lireLigne(ligne: string): Emprunt {
  const colonnes: string[] = ligne.split(",");
  return {
    livre: colonnes[0],
    lecteur: colonnes[1],
    jours: Number(colonnes[2]),
  };
}

const texte: string = readFileSync(source, "utf8");
const lignes: string[] = texte.split("\n").filter((ligne) => ligne !== "");
const emprunts: Emprunt[] = lignes.slice(1).map(lireLigne);

writeFileSync(cible, JSON.stringify(emprunts, null, 2));
console.log(emprunts.length + " emprunts écrits dans data/emprunts.json");
```

La même chose, écrite depuis le terminal :

```bash
cat > ~/byte-layers/node/first-steps/convertir.ts <<'EOF'
import { readFileSync, writeFileSync } from "node:fs";
import path from "node:path";

type Emprunt = {
  livre: string;
  lecteur: string;
  jours: number;
};

const source: string = path.join(import.meta.dirname, "data", "emprunts.csv");
const cible: string = path.join(import.meta.dirname, "data", "emprunts.json");

function lireLigne(ligne: string): Emprunt {
  const colonnes: string[] = ligne.split(",");
  return {
    livre: colonnes[0],
    lecteur: colonnes[1],
    jours: Number(colonnes[2]),
  };
}

const texte: string = readFileSync(source, "utf8");
const lignes: string[] = texte.split("\n").filter((ligne) => ligne !== "");
const emprunts: Emprunt[] = lignes.slice(1).map(lireLigne);

writeFileSync(cible, JSON.stringify(emprunts, null, 2));
console.log(emprunts.length + " emprunts écrits dans data/emprunts.json");
EOF
```
````

Lancez le fichier TypeScript directement, comme un fichier JavaScript :

```exec
cd ~/byte-layers/node/first-steps && node convertir.ts
```

Node.js affiche `5 emprunts écrits dans data/emprunts.json`, sans étape de compilation : il a remplacé chaque annotation par des espaces, puis exécuté le JavaScript qui restait. Node.js n'écrit aucun fichier `.js` compilé : le seul fichier écrit est `emprunts.json`, par votre script.

## 06.2 - Installer TypeScript dans le projet

Cette section est un **support**. `tsc` vient du paquet `typescript` ; `@types/node` décrit les types des API de Node.js (`process`, `node:fs`, `node:path`). On les installe en **dépendances de développement** : ils servent à écrire le projet, pas à le faire tourner.

```exec
cd ~/byte-layers/node/first-steps && npm install --save-dev typescript @types/node
```

npm télécharge les deux paquets dans `node_modules`, et les inscrit sous la clé `"devDependencies"` de `package.json`.

> ⚖️ **La version de TypeScript.** npm inscrit la version installée avec un `^` (par exemple `"^7.0.2"`), et le fichier `package-lock.json` retient la version exacte. Une nouvelle version majeure de TypeScript peut signaler des erreurs que l'ancienne laissait passer : dans une équipe, on garde le `package-lock.json` dans Git pour que tout le monde vérifie avec la même.

Vérifiez maintenant les types de `convertir.ts` :

```exec
cd ~/byte-layers/node/first-steps && npx tsc --noEmit --types node convertir.ts && echo "aucune erreur de type"
```

| Morceau | Rôle |
|---|---|
| `npx tsc` | lance le `tsc` installé dans `node_modules` |
| `--noEmit` | vérifie seulement : n'écrit aucun fichier `.js`, puisque Node.js lance le `.ts` lui-même |
| `--types node` | charge les types de Node.js, depuis `@types/node` ; sans lui, `tsc` ne connaît pas `node:fs` |
| `convertir.ts` | le fichier à vérifier |

`tsc` ne dit rien quand tout va bien : `aucune erreur de type` s'affiche parce que `tsc` a rendu le code de sortie 0.

## 06.3 - Ajouter le script npm check

<!-- goal: create, run -->

Cette section est un **objectif**. Une commande aussi longue se range dans un script npm : n'importe qui vérifie le projet avec un nom court, et une intégration continue peut le lancer à chaque modification.

🚧 **À écrire** : ajoutez à `package.json` un script `check`, qui lance `tsc --noEmit --types node convertir.ts`. Dans un script npm, `npx` est inutile : npm trouve tout seul les commandes installées dans `node_modules`.

> 📖 [Les options de `tsc` (manuel TypeScript)](https://www.typescriptlang.org/docs/handbook/compiler-options.html#compiler-options) · [La clé `scripts` (docs npm)](https://docs.npmjs.com/cli/v11/configuring-npm/package-json#scripts)

```hint
C'est le geste de l'étape 05, avec la commande de vérification de la section 06.2, sans `npx`.
```

```verify
cd ~/byte-layers/node/first-steps 2>/dev/null || { echo "Le dossier ~/byte-layers/node/first-steps n'existe pas : lancez l'étape 01."; exit 1; }
[ -x node_modules/.bin/tsc ] || { echo "typescript n'est pas installé dans le projet : lancez la section 06.2."; exit 1; }
CHECK=$(npm pkg get scripts.check)
echo "$CHECK" | grep -q "tsc --noEmit" || { echo "Le script check doit lancer tsc --noEmit ; npm pkg get scripts.check donne : $CHECK"; exit 1; }
echo "$CHECK" | grep -q "convertir.ts" || { echo "Le script check doit vérifier convertir.ts ; il vaut : $CHECK"; exit 1; }
OUT=$(npm run check 2>&1) || { echo "npm run check signale des erreurs :"; echo "$OUT" | grep -m3 "error"; exit 1; }
echo "npm run check vérifie convertir.ts : aucune erreur de type."
```

````solution
Dans la clé `"scripts"` de `package.json`, ajoutez :

```json
"check": "tsc --noEmit --types node convertir.ts"
```

Ou, depuis le terminal :

```bash
cd ~/byte-layers/node/first-steps && npm pkg set scripts.check="tsc --noEmit --types node convertir.ts"
```
````

Lancez la vérification par son nom court, comme le ferait une intégration continue :

```exec
cd ~/byte-layers/node/first-steps && npm run check
```

npm affiche la commande, puis rien : aucune erreur de type, et le code de sortie vaut 0.

## 06.4 - 🧪 Expérience : effacés, pas vérifiés

Glissez une erreur de type dans `convertir.ts` : dans `lireLigne`, remplacez `jours: Number(colonnes[2]),` par `jours: colonnes[2],`. La valeur est maintenant une chaîne, alors que le type `Emprunt` demande un nombre. Lancez le script, puis la vérification. Ce bloc n'a pas de bouton ▶, parce que la vérification échoue exprès :

```bash
cd ~/byte-layers/node/first-steps
node convertir.ts
npm run check
```

`node` exécute le script sans un mot, et écrit `"jours": "21"` dans le JSON. `tsc`, lui, trouve l'erreur, et donne la ligne et la colonne :

```text
5 emprunts écrits dans data/emprunts.json

> first-steps@1.0.0 check
> tsc --noEmit --types node convertir.ts

convertir.ts(18,5): error TS2322: Type 'string' is not assignable to type 'number'.
```

C'est la règle à retenir : Node.js **efface** les types, il ne les **vérifie** pas. Seul `tsc` les vérifie. Remettez `Number(colonnes[2])`, et `npm run check` se tait de nouveau.

## 06.5 - 🧪 Expérience : ce que Node refuse

Node.js sait seulement remplacer les types par des espaces. Une syntaxe TypeScript qui doit **devenir du code**, comme un `enum`, ne peut pas s'effacer. Créez `statut.ts` et lancez-le. Ce bloc n'a pas de bouton ▶, parce qu'il échoue exprès :

```bash
cd ~/byte-layers/node/first-steps
printf 'enum Statut { EnCours, EnRetard }\nconsole.log(Statut.EnRetard);\n' > statut.ts
node statut.ts
```

Node.js refuse le fichier avant même de l'exécuter :

```text
SyntaxError [ERR_UNSUPPORTED_TYPESCRIPT_SYNTAX]: TypeScript enum is not supported in strip-only mode
```

Même refus pour un paramètre de constructeur (`constructor(public titre: string)`) et pour un `namespace`. À la place d'un `enum`, on écrit une union de textes, un pur type que Node efface sans problème : `type Statut = "en-cours" | "en-retard";`. Supprimez `statut.ts` (`rm statut.ts`) avant de passer à la suite.
