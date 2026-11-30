---
title: "01 - Trois scripts dans la console du navigateur"
description: "Créer le dossier du lab, trois petits scripts et une page qui les charge, puis ouvrir la page et lire ce que la console du navigateur affiche"
---

Le premier hôte du JavaScript, c'est le navigateur. Vous allez lui donner trois scripts : un qui n'utilise que le langage, `console` et `fetch`, un qui parle à la page, et un qui demande des informations sur le programme qui l'exécute.

## 01.1 - Créer le dossier du lab

Cette section et la suivante sont un **support** : elles préparent les fichiers, que vous pouvez créer avec le bouton ▶ sans tout comprendre. Commencez par le dossier :

```exec
mkdir -p ~/byte-layers/node/runtimes
```

`mkdir` crée un dossier (*make directory*). `~` désigne votre **dossier personnel** (`/Users/vous` sous macOS, `/home/vous` sous Linux). L'option `-p` crée aussi les dossiers parents qui manquent, `byte-layers` et `node`, et ne dit rien si le dossier existe déjà.

```acknowledge
Le dossier du lab est créé
```

## 01.2 - Écrire les trois scripts et la page

Le premier script, `bonjour.js`, n'utilise que ce qui devrait marcher partout : le langage (un tableau, sa longueur), `console.log` pour afficher, et `fetch` pour interroger l'API publique d'Open Library, un catalogue de livres en ligne. La dernière ligne, `.catch`, affiche un message au lieu de planter si le site ne répond pas. Cette commande écrit le fichier :

```exec
cat > ~/byte-layers/node/runtimes/bonjour.js <<'EOF'
// Ce qui devrait marcher partout : le langage, console et fetch
console.log("Bonjour depuis JavaScript !");

const livres = ["Dune", "Fondation", "Hypérion"];
console.log(livres.length + " livres :", livres.join(", "));

fetch("https://openlibrary.org/search.json?q=dune&limit=1&fields=title,first_publish_year")
  .then((reponse) => reponse.json())
  .then((donnees) => {
    const livre = donnees.docs[0];
    console.log("Open Library :", livre.title, livre.first_publish_year);
  })
  .catch((erreur) => console.log("Open Library ne répond pas :", erreur.message));
EOF
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `cat` | affiche ce qu'il reçoit ; ici, il reçoit les lignes qui suivent |
> | `> ~/byte-layers/node/runtimes/bonjour.js` | la **redirection** : au lieu d'afficher, écrit dans ce fichier (le crée, ou le remplace) |
> | `<<'EOF'` | donne à `cat` toutes les lignes suivantes, jusqu'à la ligne `EOF` ; les guillemets autour de `EOF` gardent le texte tel quel |
> | `EOF` | la ligne qui marque la fin du texte (*end of file*) ; elle n'est pas écrite dans le fichier |

Le deuxième, `page.js`, parle à la page et à la fenêtre : `document.title` est le titre de la page, `window.innerWidth` la largeur de la fenêtre, en pixels. Même commande, autre fichier :

```exec
cat > ~/byte-layers/node/runtimes/page.js <<'EOF'
// Ce que seul le navigateur a : la page (document) et la fenêtre (window)
console.log("Titre de la page :", document.title);
console.log("Largeur de la fenêtre :", window.innerWidth, "px");
EOF
```

Le troisième, `machine.js`, demande des informations sur le programme qui l'exécute : `process.version` donne la version de Node.js, `process.platform` le système (`darwin` pour macOS, `linux`, `win32`).

```exec
cat > ~/byte-layers/node/runtimes/machine.js <<'EOF'
// Ce que seul Node.js a : le processus (process) et le système
console.log("Version de Node.js :", process.version);
console.log("Système :", process.platform);
EOF
```

Reste la page, `bonjour.html`, qui charge les trois scripts dans l'ordre, chacun avec sa balise `<script>` :

```exec
cat > ~/byte-layers/node/runtimes/bonjour.html <<'EOF'
<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <title>Bonjour</title>
</head>
<body>
  <h1>Le même JavaScript, deux hôtes</h1>
  <p>Ouvrez la console : F12, onglet Console.</p>
  <script src="bonjour.js"></script>
  <script src="page.js"></script>
  <script src="machine.js"></script>
</body>
</html>
EOF
```

Pour voir ce que contient le dossier, `ls` (*list*) en donne la liste :

```exec
ls ~/byte-layers/node/runtimes
```

Le terminal répond par les quatre noms :

```text
bonjour.html	bonjour.js	machine.js	page.js
```

La page et ses trois scripts sont prêts : place au navigateur.

```acknowledge
Les quatre fichiers sont en place
```

## 01.3 - Ouvrir la page et lire la console

<!-- goal: run, observe -->

C'est le navigateur qui va exécuter les trois scripts. Ouvrez `bonjour.html` avec la commande de votre système, à taper dans le terminal :

| Système | Commande |
|---|---|
| macOS | `open ~/byte-layers/node/runtimes/bonjour.html` |
| Linux | `xdg-open ~/byte-layers/node/runtimes/bonjour.html` |

Vous pouvez aussi double-cliquer sur le fichier dans le Finder ou l'explorateur de fichiers. La barre d'adresse commence par `file://` : le navigateur lit le fichier sur votre disque. La page n'affiche qu'un titre et une phrase : tout se passe dans la **console**, l'outil du navigateur où les scripts écrivent leurs messages. Ouvrez-la :

| Navigateur | Raccourci |
|---|---|
| Chrome, Edge | F12, puis l'onglet **Console** ; ou Ctrl+Maj+J (Cmd+Option+J sous macOS) |
| Firefox | F12, puis l'onglet **Console** ; ou Ctrl+Maj+K (Cmd+Option+K sous macOS) |
| Safari | dans **Réglages**, onglet **Avancés**, cochez « Afficher les fonctionnalités pour les développeurs web », puis Cmd+Option+C |

Voici la page et sa console dans Chrome, à droite :

```gallery
- src: assets/01-console-navigateur.png
  caption: "bonjour.html dans Chrome, avec la console ouverte à droite : cinq messages et une erreur rouge, dans machine.js"
```

La console affiche, dans cet ordre (Chrome écrit l'erreur en rouge) :

```text
Bonjour depuis JavaScript !
3 livres : Dune, Fondation, Hypérion
Titre de la page : Bonjour
Largeur de la fenêtre : 1000 px
Uncaught ReferenceError: process is not defined
Open Library : Dune 1965
```

Lisez-la script par script :

- `bonjour.js` marche : le langage, `console` et `fetch` existent dans le navigateur. La réponse d'Open Library arrive **en dernier**, parfois après quelques secondes : `fetch` n'attend pas la réponse pour laisser passer la suite.
- `page.js` marche : `document` et `window` sont des **API du navigateur**, des objets qu'il prête aux scripts. La largeur dépend de votre fenêtre.
- `machine.js` casse : `process` n'existe pas dans le navigateur. **`ReferenceError`** veut dire « ce nom ne désigne rien ». À droite de l'erreur, la console indique le fichier et la ligne, `machine.js:2`.

Si la console affiche `Open Library ne répond pas`, ou rien au bout de dix secondes, vérifiez votre connexion ; le site peut aussi être en panne passagère. Le reste du lab n'en dépend pas.

```acknowledge
J'ai lu la console : deux scripts marchent, machine.js casse
```

## 01.4 - À vous : lire une erreur de la console

Une dernière lecture, sans rien taper : retrouvez dans la console ce qu'elle vous a dit de `machine.js`.

```quiz
title: "L'erreur de machine.js"
tracksProgress: false
showNotice: false
questions:
  - prompt: "Que signifie `Uncaught ReferenceError: process is not defined` ?"
    answers:
      - "Le fichier machine.js est introuvable"
      - "Le nom process ne désigne rien dans ce navigateur"
      - "Le script a mis trop de temps"
    correct: 2
    explanation: "Une ReferenceError signale un nom inconnu. Le fichier a bien été chargé et lu : c'est le nom process qui n'existe pas dans le navigateur."
  - prompt: "Pourquoi le message d'Open Library arrive-t-il après celui de page.js, alors que bonjour.js est chargé en premier ?"
    answers:
      - "Parce que fetch n'attend pas la réponse : les scripts suivants s'exécutent pendant qu'elle voyage"
      - "Parce que le navigateur exécute les scripts dans le désordre"
      - "Parce que page.js est plus court"
    correct: 1
    explanation: "fetch envoie la demande et rend la main tout de suite. La fonction du .then ne s'exécute qu'à l'arrivée de la réponse, après les autres scripts."
```

> 📖 [Les outils de développement du navigateur (MDN)](https://developer.mozilla.org/fr/docs/Learn_web_development/Howto/Tools_and_setup/What_are_browser_developer_tools) · [ReferenceError (MDN)](https://developer.mozilla.org/fr/docs/Web/JavaScript/Reference/Global_Objects/ReferenceError)
