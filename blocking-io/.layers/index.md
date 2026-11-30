---
title: "Entrées-sorties bloquantes et non bloquantes"
description: "Pourquoi un serveur Node.js peut servir plusieurs requêtes à la fois : pendant qu'il attend le disque ou le réseau, il passe à la requête suivante. Le schéma req1 / req2, bloquant puis non bloquant, readFileSync contre readFile, et la limite : un long calcul bloque quand même tout."
tags:
  - bit
  - javascript
  - nodejs
difficulty: beginner
duration: 12
requires: "0.10.0"
contract:
  goal: "Comprendre pourquoi un serveur qui n'attend pas les entrées-sorties peut servir plusieurs requêtes à la fois."
  level: discovery
  profile: [learner]
  knows: ["savoir ce qu'est Node.js : un runtime qui exécute du JavaScript sur la machine", "savoir qu'un serveur reçoit des requêtes et y répond"]
  subject: ["entrée-sortie (E/S, I/O)", "bloquant", "non bloquant", "fonction de rappel (callback)", "libuv", "readFileSync", "readFile", "fil d'exécution (thread)"]
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

Un serveur passe la plus grande partie de son temps à **attendre** : un fichier sur le disque, une réponse de la base de données, un autre service sur le réseau. Ce bit montre deux façons d'attendre, et ce qu'elles changent quand deux requêtes arrivent en même temps. Vous saurez expliquer pourquoi Node.js sert d'autres requêtes pendant qu'il attend, lire la différence entre `readFileSync` et `readFile`, et reconnaître ce qui le bloque malgré tout.

**Prérequis** : savoir ce qu'est Node.js, par exemple avec le bit [Le moteur JavaScript et son hôte](https://byte-layers.com/fr/bits/js-engine-runtime), et qu'un **serveur** est un programme qui reçoit des requêtes et y répond.

# Entrées-sorties bloquantes et non bloquantes

Deux personnes demandent une page au même serveur, presque en même temps. Pour répondre à chacune, il doit lire un fichier. Tout dépend de ce qu'il fait pendant cette lecture.

## Une entrée-sortie : le programme attend un autre que lui

Un programme fait deux sortes de choses : calculer, et échanger avec l'extérieur. Les deux ne durent pas du tout le même temps.

```scene
lesson: assets/io.scene.json
step: io
```

Un **calcul** se fait dans le processeur, en quelques milliardièmes de seconde. Lire un fichier, interroger une base de données, appeler une API sur le réseau, c'est une **entrée-sortie** (**E/S**, en anglais *I/O*, *input/output*). Pendant une E/S, le programme dépend d'un autre que lui : le disque ou le réseau. Lire un fichier prend de quelques microsecondes, s'il est déjà en mémoire (le **cache**), à des millisecondes ; le réseau prend bien plus. C'est des milliers de fois plus long qu'un calcul. Que faire pendant cette attente ? Il y a deux réponses.

## Un serveur bloquant : req2 attend que req1 ait fini

Première réponse : attendre sans rien faire d'autre. Deux requêtes arrivent sur un serveur qui fonctionne ainsi, **req1** en bleu et **req2** en vert.

```scene
lesson: assets/io.scene.json
step: blocking
```

Le serveur lance la lecture pour req1, puis reste **bloqué** jusqu'à la fin. req2, arrivée entre-temps, patiente sans que personne s'en occupe. Avec 100 ms par lecture, req1 est servie en 100 ms, req2 en 200 ms. Avec dix requêtes, la dernière attendrait une seconde : c'est une **E/S bloquante**.

## À toi : et si le serveur n'attendait pas ?

Imaginez maintenant un serveur qui lance la lecture pour req1, puis s'occupe tout de suite de req2 au lieu d'attendre. Faites votre pronostic avant de regarder.

```quiz
title: "Un serveur qui n'attend pas"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Chaque lecture prend toujours 100 ms. Si le serveur lance la lecture de req1, puis celle de req2 sans attendre la première, vers quand req2 reçoit-elle sa réponse ?"
    answers:
      - "Vers 200 ms, comme avant"
      - "Vers 100 ms : les deux lectures attendent en même temps"
      - "Tout de suite, sans attendre le disque"
    correct: 2
    explanation: "Le disque prend toujours 100 ms par lecture, mais les deux attentes se chevauchent au lieu de s'enchaîner : req2 est servie vers 100 ms, presque en même temps que req1."
```

## Un serveur non bloquant : il passe à la requête suivante

Seconde réponse, celle de Node.js : confier l'attente à quelqu'un d'autre, et rester libre. Les deux mêmes requêtes arrivent sur ce serveur.

```scene
lesson: assets/io.scene.json
step: nonblocking
```

Le serveur confie la lecture à **libuv**, la bibliothèque en C livrée avec Node.js, avec une **fonction de rappel** (*callback*) : la fonction à exécuter quand le fichier sera lu. Aussitôt libre, il prend req2. Les deux attentes se chevauchent : req2 est servie vers 100 ms au lieu de 200. C'est une **E/S non bloquante**. La plupart des serveurs web passent leur temps à attendre : ce sont eux qui en tirent le plus.

## readFileSync attend, readFile n'attend pas

Node.js propose souvent les deux façons pour la même opération. Quand on lit un fichier avec chacune, dans quel ordre s'affichent les messages ?

```scene
lesson: assets/io.scene.json
step: code
```

**`readFileSync`** (*sync* pour synchrone) arrête le script sur sa ligne jusqu'à ce que le fichier soit lu : `Fichier lu` s'affiche avant `Fin du script`. **`readFile`** reçoit en plus une fonction de rappel : la lecture part, le script continue, et `Fin du script` s'affiche **d'abord**. Le rappel s'exécute ensuite, quand le fichier est arrivé. Dans un petit script qui ne fait qu'une chose, la version synchrone suffit ; dans un serveur, elle bloquerait toutes les requêtes.

## Ce qui bloque quand même : un long calcul

Ne pas attendre les E/S ne rend pas tout plus rapide. Que se passe-t-il quand une requête ne lit rien, mais calcule longtemps ?

```scene
lesson: assets/io.scene.json
step: cpu
```

Node.js exécute votre JavaScript sur **un seul fil d'exécution** (*thread*) : une seule instruction à la fois. Il sait confier une attente à libuv, pas un calcul. Pendant les deux secondes de calcul de req1, req2 patiente, même si elle ne demande qu'une lecture. Un calcul lourd se confie donc à un autre fil (les *worker threads* de Node.js) ou à un autre programme.

> 📖 [Bloquant ou non bloquant (nodejs.org)](https://nodejs.org/en/learn/asynchronous-work/overview-of-blocking-vs-non-blocking) · [La boucle d'événements de Node.js (nodejs.org)](https://nodejs.org/en/learn/asynchronous-work/event-loop-timers-and-nexttick) · [fs.readFile (nodejs.org)](https://nodejs.org/api/fs.html#fsreadfilepath-options-callback)

## Trois questions pour vérifier ce que vous avez retenu

```quiz
title: "Bloquant ou non bloquant"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Parmi ces opérations, laquelle est une entrée-sortie ?"
    answers:
      - "Additionner deux nombres"
      - "Lire un fichier sur le disque"
      - "Trier un tableau déjà en mémoire"
    correct: 2
    explanation: "Lire un fichier fait attendre le disque : c'est une entrée-sortie. Additionner et trier un tableau en mémoire sont des calculs."
  - prompt: "Un script écrit `readFile(\"a.txt\", \"utf8\", rappel)` puis `console.log(\"Fin\")` à la ligne suivante. Qu'affiche-t-il en premier ?"
    answers:
      - "Ce qu'affiche le rappel, puisque sa ligne vient avant"
      - "Fin, parce que readFile n'attend pas la lecture"
      - "Rien : le script s'arrête avant la fin de la lecture"
    correct: 2
    explanation: "readFile lance la lecture et rend la main tout de suite : la ligne suivante s'exécute, puis le rappel quand le fichier est lu. Node.js attend la fin des lectures en cours avant de s'arrêter."
  - prompt: "Un serveur Node.js reçoit une requête qui calcule pendant trois secondes, sans rien lire. Que vivent les autres requêtes pendant ce temps ?"
    answers:
      - "Rien de spécial : libuv s'occupe du calcul"
      - "Elles attendent : le JavaScript s'exécute sur un seul fil, occupé par le calcul"
      - "Elles sont refusées"
    correct: 2
    explanation: "libuv prend en charge les attentes, pas les calculs. Le calcul occupe l'unique fil du JavaScript : les autres requêtes patientent jusqu'à la fin."
```

## Récap

- Une **entrée-sortie** (E/S, *I/O*) fait attendre le programme : disque, base de données, réseau. Elle prend des microsecondes (cache) à des millisecondes, bien plus sur le réseau ; un calcul, des milliardièmes de seconde.
- **Bloquant** : le serveur attend la fin de l'E/S avant de faire autre chose ; les requêtes suivantes patientent.
- **Non bloquant** : Node.js confie l'attente à **libuv** avec une **fonction de rappel**, et passe à la requête suivante ; les attentes se chevauchent.
- **`readFileSync`** arrête le script sur sa ligne ; **`readFile`** continue, et son rappel s'exécute plus tard.
- Le JavaScript tourne sur **un seul fil** : un long calcul bloque tout, il se confie à un autre fil ou à un autre programme.

Pour le constater sur votre machine, avec le même script dans le navigateur puis avec Node.js : [Le même script dans le navigateur et avec Node.js](https://byte-layers.com/fr/labs/js-runtimes-lab).

```ack
J'ai compris
```
