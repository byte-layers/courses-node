---
title: "05 - Supprimer le dossier du lab"
description: "Supprimer ~/byte-layers/node/runtimes, garder nvm et Node.js 24 pour la suite"
---

Le lab est terminé. Ses fichiers ne servent plus : supprimez le dossier. nvm et Node.js restent installés, dans `~/.nvm`, pour les autres cours Node.js.

## 05.1 - Supprimer le dossier du lab

Cette section est un **support**. La commande efface le dossier et tout ce qu'il contient, sans passer par la corbeille :

```exec
rm -rf ~/byte-layers/node/runtimes
```

`rm` supprime (*remove*) ; `-r` entre dans le dossier et supprime aussi son contenu ; `-f` ne demande pas de confirmation, et ne dit rien si le dossier n'existe déjà plus. Vérifiez le chemin avant de lancer une telle commande : elle ne se rattrape pas.

```acknowledge
Le dossier du lab est supprimé
```

Si vous voulez aussi retirer la version 26 installée à l'étape 04 : `nvm uninstall 26`. Gardez la 24 : c'est celle des cours suivants.

## Récap

- Le même script peut tourner dans le **navigateur** et avec **Node.js** : le langage, `console` et `fetch` marchent dans les deux.
- Ce que fournit l'hôte reste à l'hôte : `document` et `window` dans le navigateur, `process` dans Node.js ; ailleurs, c'est une **`ReferenceError`**.
- **`node fichier.js`** exécute un script dans le terminal ; la console du navigateur s'ouvre avec F12.
- **nvm** installe plusieurs versions de Node.js côte à côte : `nvm install 24`, `nvm install --lts`, `nvm ls`.
- Pour un projet, on choisit une version **LTS** (maintenue environ trois ans ; depuis la 27, chaque version majeure en devient une ; calendrier sur endoflife.date), et on la fixe dans un fichier **`.nvmrc`**, que `nvm use` lit.

Pour comprendre ce que vous avez constaté : [Le moteur JavaScript et son hôte](https://byte-layers.com/fr/bits/js-engine-runtime), [Node.js, Deno et Bun](https://byte-layers.com/fr/bits/node-bun-deno) et [Entrées-sorties bloquantes et non bloquantes](https://byte-layers.com/fr/bits/blocking-io).
