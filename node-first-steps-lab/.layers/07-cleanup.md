---
title: "07 - Récap et nettoyage"
description: "Trois questions sur ce que vous avez écrit, le récap du lab, puis la suppression du dossier ~/byte-layers/node/first-steps"
---

Vos six scripts tournent : `bonjour.js`, `salut.js`, `convertir.js`, `todos.js`, le même convertisseur en `convertir.ts`, et les scripts npm qui les lancent. Trois questions pour vérifier ce que vous en retenez, puis le dossier du lab se supprime.

## 07.1 - Trois questions

Ces questions reprennent les pièges rencontrés pendant le lab : les arguments, les chemins, et les types.

```quiz
title: "Premiers scripts avec Node.js"
tracksProgress: false
showNotice: false
questions:
  - prompt: "`node todos.js 3` : que vaut `process.argv[2]` ?"
    answers:
      - "Le nombre 3"
      - "La chaîne \"3\""
      - "Le chemin de todos.js"
    correct: 2
    explanation: "Les arguments sont toujours des chaînes. D'où le Number(process.argv[2] ?? 1) de todos.js, pour comparer au userId avec ===."
  - prompt: "convertir.js lit `\"data/emprunts.csv\"`, sans import.meta.dirname. Lancé depuis votre dossier personnel, il affiche ENOENT. Pourquoi ?"
    answers:
      - "Un chemin relatif part du dossier du terminal, pas de celui du script"
      - "Node.js ne lit que les fichiers du dossier personnel"
      - "Le fichier CSV a été supprimé"
    correct: 1
    explanation: "Node.js complète un chemin relatif avec process.cwd(), le dossier du terminal. path.join(import.meta.dirname, …) part du dossier du script, d'où qu'on le lance."
  - prompt: "convertir.ts range un texte dans `jours`, déclaré `number`. Que font `node convertir.ts` puis `npm run check` ?"
    answers:
      - "node refuse de lancer le fichier"
      - "node l'exécute sans rien dire ; tsc signale l'erreur TS2322"
      - "Les deux l'exécutent sans rien dire"
    correct: 2
    explanation: "Node.js efface les types sans les lire. Seul tsc --noEmit les vérifie, et rend un code de sortie non nul."
```

## 07.2 - Supprimer le dossier du lab

Cette section est un **support**. La commande efface le dossier et tout ce qu'il contient, `node_modules` compris, sans passer par la corbeille :

```exec
rm -rf ~/byte-layers/node/first-steps
```

`rm` supprime (*remove*) ; `-r` entre dans le dossier et supprime aussi son contenu ; `-f` ne demande pas de confirmation, et ne dit rien si le dossier n'existe déjà plus. Vérifiez le chemin avant de lancer une telle commande : elle ne se rattrape pas. Node.js et npm restent installés.

## Récap

- **`npm init -y`** crée `package.json` ; **`"type": "module"`** fait des fichiers `.js` des modules ES, avec `import` et `export`.
- **`process`** décrit le programme : `process.version`, `process.platform`, `process.cwd()` ; **`process.argv.slice(2)`** rend les arguments, toujours des chaînes.
- **`process.exit(1)`** arrête un script en échec ; un **code de sortie** non nul arrête `&&`, npm et l'intégration continue.
- **`readFileSync(chemin, "utf8")`** et **`writeFileSync`** lisent et écrivent ; **`path.join(import.meta.dirname, …)`** fait un chemin qui part du script, d'où qu'on le lance.
- **`await fetch(adresse)`** interroge une API, directement dans un module ES ; on contrôle **`reponse.ok`** avant `reponse.json()`.
- La clé **`"scripts"`** de `package.json` range les commandes du projet ; **`npm run todos -- 3`** passe un argument au script.
- Node.js lance un fichier **`.ts`** en **effaçant** ses types, sans les vérifier ; **`tsc --noEmit`** les vérifie. Un `enum` est refusé.

Pour aller plus loin, chaque notion a son bit : [L'environnement Node.js](https://byte-layers.com/fr/bits/node-environment), [Les modules](https://byte-layers.com/fr/bits/node-modules), [npm : le projet, ses dépendances et ses scripts](https://byte-layers.com/fr/bits/npm-packages), [Lire et écrire des fichiers avec Node](https://byte-layers.com/fr/bits/node-fs-paths), [La boucle d'événements](https://byte-layers.com/fr/bits/node-async) et [TypeScript lancé par Node](https://byte-layers.com/fr/bits/node-typescript).
