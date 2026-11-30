---
title: "Tester une API : curl, Bruno ou Postman, fichiers .http"
description: "Une API se teste avant d'avoir un front : curl dans le terminal, un client graphique comme Bruno ou Postman qui garde ses requêtes en collection, ou un fichier .http versionné à côté du code. Ce que chacun sait faire, ce qu'il coûte, et le piège du Content-Type oublié."
tags:
  - bit
  - nodejs
  - api
  - http
difficulty: intermediate
duration: 15
requires: "0.13.0"
contract:
  goal: "Tester une API sans interface, avec curl, Postman ou Bruno et des fichiers .http."
  level: intermediate
  profile: [learner, professional]
  knows: ["les ressources, verbes et codes d'une API REST", "le format JSON", "un terminal"]
  subject: ["client HTTP", "curl et ses options -i, -X, -H, -d", "collection et variables d'environnement (Bruno, Postman)", "fichier .http", "en-tête Content-Type"]
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

Une API se teste **avant** d'avoir un front, et souvent sans en avoir jamais : un **client HTTP** envoie la requête que vous composez et vous montre la réponse brute, statut et en-têtes compris. Vous saurez écrire une requête complète avec `curl`, garder vos requêtes dans un client graphique comme Bruno ou Postman, ou dans un fichier `.http` rangé à côté du code, et choisir selon ce que vous voulez en faire.

**Prérequis** : les ressources, les verbes et les codes d'une API REST, ce qu'enseigne le bit [Une API REST : ressources, verbes et codes de réponse](https://byte-layers.com/fr/bits/rest-api).

# Tester une API

Le navigateur ne teste qu'une partie d'une API : sa barre d'adresse n'envoie que des `GET`, sans corps ni en-tête choisi. Pour un `POST` ou un `DELETE`, il faut un vrai client HTTP. Les exemples de ce bit visent une API d'emprunts de livres qui écoute sur `http://localhost:3050`, avec les routes `GET /loans`, `POST /loans`, `GET`, `PUT` et `DELETE /loans/:id`.

## curl : la requête écrite à la main

**`curl`** est un client HTTP en ligne de commande, installé avec macOS, la plupart des Linux et Windows 10 et suivants. Sans option, il envoie un `GET` et affiche le corps de la réponse. Chaque option ajoute un morceau de la requête.

```scene
lesson: assets/clients.scene.json
step: curl
```

| Option | Ce qu'elle fait | Exemple |
|---|---|---|
| `-i` | affiche aussi la ligne de statut et les en-têtes de la réponse | `curl -i http://localhost:3050/loans/1` |
| `-X <méthode>` | choisit la méthode | `-X DELETE` |
| `-H "<en-tête>"` | ajoute un en-tête à la requête | `-H "Content-Type: application/json"` |
| `-d '<corps>'` | envoie un corps ; sans `-X`, la méthode devient `POST` | `-d '{"title":"Dune"}'` |
| `-s` | supprime la barre de progression, utile dans un script | `curl -s …` |

Voici une création complète, puis un extrait de la réponse réelle de l'API, affichée grâce à `-i` (la réponse contient aussi d'autres en-têtes, comme `Date` ou `Content-Length`) :

```bash
curl -i -X POST http://localhost:3050/loans -H "Content-Type: application/json" -d '{"title":"Dune","borrower":"Karim","dueDate":"2026-12-15"}'
```

L'API répond `201`, donne l'adresse du nouvel emprunt dans `Location`, et renvoie l'emprunt créé, avec l'identifiant qu'elle a choisi :

```text
HTTP/1.1 201 Created
Location: /loans/1
Content-Type: application/json; charset=utf-8

{"id":1,"title":"Dune","borrower":"Karim","dueDate":"2026-12-15","returned":false}
```

> ⚠️ **Le `Content-Type` oublié.** Avec `-d` seul, `curl` annonce un corps de formulaire (`application/x-www-form-urlencoded`), pas du JSON. Une API Express ne lit alors pas le corps : `req.body` reste vide. Si l'API valide ses entrées, comme celle des emprunts avec un schéma zod, c'est cette validation qui répond `400`, avec « expected object, received undefined » ; une API sans validation créerait un emprunt vide, en `201`. Le même oubli arrive avec `fetch` dans une page : le corps part, mais le serveur ne sait pas le lire.

## Bruno ou Postman : des requêtes qu'on garde

Un **client graphique** fait la même chose dans une fenêtre : on choisit la méthode, on tape l'adresse, on remplit le corps, et la réponse s'affiche mise en forme. Son intérêt est ailleurs : il **garde** les requêtes, rangées dans une **collection**, et leurs adresses viennent de **variables d'environnement** (`{{baseUrl}}/loans`), qu'on change pour viser une autre API.

```scene
lesson: assets/clients.scene.json
step: gui
```

| Outil | Où vivent les requêtes | Ce qui peut bloquer |
|---|---|---|
| **Postman** | dans le compte Postman, synchronisé en ligne ; un export JSON est possible | un compte est demandé pour la plupart des fonctions ; le travail en équipe a des limites sur l'offre gratuite |
| **Bruno** | dans un dossier de fichiers texte (`.bru`) sur votre disque, qu'on versionne avec Git | aucun compte ; logiciel libre (licence MIT) ; quelques fonctions avancées sont payantes |
| **Insomnia**, **Hoppscotch** | compte en ligne ou fichiers locaux, selon le mode | à vérifier selon la version |

Une requête Bruno est un fichier texte. Celle-ci crée un emprunt, et son bloc `assert` vérifie le statut de la réponse :

```text
post {
  url: http://localhost:3050/loans
  body: json
}

body:json {
  {
    "title": "Dune",
    "borrower": "Karim",
    "dueDate": "2026-12-15"
  }
}

assert {
  res.status: eq 201
}
```

Les assertions font d'une collection une petite suite de tests, que le client en ligne de commande de Bruno rejoue sans fenêtre (`npx @usebruno/cli run`, depuis le dossier de la collection) ; Postman a l'équivalent avec Newman.

Voici une collection de deux requêtes, `create-loan` (la requête ci-dessus) et `list-loans`, rejouée par la ligne de commande de Bruno contre l'API Express du port 3050. L'option `--reporter-html rapport.html` écrit en plus un rapport qui montre, requête par requête, ce qui est parti et ce qui est revenu :

```gallery
- src: assets/bruno-run.png
  caption: "npx @usebruno/cli run (version 4.4.0) : chaque requête avec son statut et sa durée, puis ses assertions cochées, et un résumé : 2 requêtes, 2 assertions passées."
- src: assets/bruno-report.png
  caption: "Le rapport HTML de la même exécution : le POST sur http://localhost:3050/loans, son corps JSON, la réponse 201 et l'emprunt créé, avec l'id que l'API lui a donné. Les cadres d'en-têtes, vides avec --reporter-skip-all-headers, sont masqués."
```

## Un fichier .http, versionné avec le code

Un **fichier `.http`** décrit des requêtes en texte brut, séparées par `###`. Il vit dans le dépôt, à côté du code : un collègue qui clone le projet a aussi les requêtes qui le testent.

```scene
lesson: assets/clients.scene.json
step: httpfile
```

Voici `loans.http`, avec une variable pour l'adresse de l'API :

```http
@baseUrl = http://localhost:3050

### Lister les emprunts
GET {{baseUrl}}/loans

### Créer un emprunt
POST {{baseUrl}}/loans
Content-Type: application/json

{ "title": "Dune", "borrower": "Karim", "dueDate": "2026-12-15" }

### Supprimer l'emprunt 1
DELETE {{baseUrl}}/loans/1
```

VS Code ne lit pas ce format tout seul : l'extension **REST Client** (éditeur Huachao Mao) ajoute un lien **Send Request** au-dessus de chaque requête et ouvre la réponse à côté. Les IDE de JetBrains (WebStorm, IntelliJ) le lisent sans extension, avec quelques différences de syntaxe.

## Lequel choisir

Le choix se fait sur ce que vous voulez **garder** et **partager**, pas sur la puissance : les trois envoient les mêmes requêtes.

| Votre besoin | Prenez | Parce que |
|---|---|---|
| un essai ponctuel, dans le terminal où tourne déjà le serveur | **`curl`** | il est déjà installé, et `-i` montre le statut et les en-têtes |
| explorer une API, voir les réponses mises en forme, sans rien écrire | **Bruno** ou **Postman** | on compose la requête à la souris, la réponse s'affiche à côté |
| des requêtes qui évoluent avec le code, dans le dépôt Git, sans compte | **un fichier `.http`** ou **une collection Bruno** | ce sont des fichiers texte, relus et versionnés avec le code |
| rejouer les requêtes comme des tests, en ligne de commande ou en CI | **la CLI de Bruno** ou **Newman** (Postman) | les assertions de chaque requête deviennent une suite de tests |
| une collection partagée en ligne avec une équipe qui l'utilise déjà | **Postman** | la synchronisation est dans le compte ; vérifiez les limites de l'offre gratuite |

Deux situations pour vous entraîner à choisir :

```quiz
title: "Choisir un client HTTP"
tracksProgress: false
showNotice: false
questions:
  - prompt: "Vous voulez vérifier en dix secondes que la route DELETE répond 204, depuis le terminal où tourne déjà le serveur. Que prenez-vous ?"
    answers:
      - "curl, avec -i pour voir le statut"
      - "Postman, après avoir créé un compte"
      - "Un fichier .http"
    correct: 1
    explanation: "Pour un essai ponctuel, curl est déjà là. Les collections servent quand on veut garder et rejouer."
  - prompt: "Votre équipe veut que les requêtes de test évoluent avec le code, dans le même dépôt Git, sans compte en ligne. Que retenez-vous ?"
    answers:
      - "Une collection Postman synchronisée"
      - "Un fichier .http ou une collection Bruno, rangés dans le dépôt"
      - "Des commandes curl dans un message de chat"
    correct: 2
    explanation: "Les deux sont des fichiers texte, versionnés et relus avec le code."
```

## Trois questions pour vérifier ce que vous avez retenu

```quiz
title: "Tester une API"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Que fait `curl -X DELETE -i http://localhost:3050/loans/3` ?"
    answers:
      - "Il envoie une requête DELETE et affiche le statut et les en-têtes de la réponse"
      - "Il supprime le fichier loans/3 sur votre disque"
      - "Il envoie un GET, -X n'ayant d'effet qu'avec -d"
    correct: 1
    explanation: "-X choisit la méthode ; -i affiche la ligne de statut et les en-têtes."
  - prompt: "`curl -d '{\"title\":\"Dune\"}' http://localhost:3050/loans` répond 400 alors que le JSON est correct. Pourquoi ?"
    answers:
      - "Parce que -d envoie un GET"
      - "Parce que sans -H \"Content-Type: application/json\", le corps est annoncé comme un formulaire, et l'API ne le lit pas en JSON"
      - "Parce que curl ne sait pas envoyer de JSON"
    correct: 2
    explanation: "L'en-tête Content-Type dit au serveur comment lire le corps ; avec -d seul, c'est application/x-www-form-urlencoded."
  - prompt: "À quoi sert la variable `baseUrl` d'une collection ou d'un fichier .http ?"
    answers:
      - "À chiffrer les requêtes"
      - "À viser une autre API (un autre port, un serveur de test) en changeant une seule valeur"
      - "À donner un nom à la collection"
    correct: 2
    explanation: "Les adresses des requêtes commencent par la variable : la changer déplace toute la collection."
```

## Récap

- Un **client HTTP** envoie la requête que vous composez et montre la réponse brute : de quoi tester une API sans front.
- **`curl`** : `-X` la méthode, `-H` un en-tête, `-d` le corps, `-i` le statut et les en-têtes de la réponse. Pour du JSON, toujours `-H "Content-Type: application/json"`.
- **Bruno** ou **Postman** gardent les requêtes en **collection**, avec des **variables d'environnement** et des **assertions** ; Bruno écrit des fichiers texte versionnables, sans compte, Postman synchronise dans son compte en ligne.
- Un **fichier `.http`** range les requêtes dans le dépôt, à côté du code ; VS Code le lit avec l'extension REST Client.

📖 [Le manuel de curl](https://curl.se/docs/manpage.html) · [Bruno : documentation](https://docs.usebruno.com/) · [Postman : envoyer une requête](https://learning.postman.com/docs/sending-requests/requests/) · [L'extension REST Client pour VS Code](https://marketplace.visualstudio.com/items?itemName=humao.rest-client)

Pour vous en servir sur une API que vous écrivez vous-même : [Une API CRUD avec Express, brique par brique](https://byte-layers.com/fr/labs/express-api-lab).

```ack
J'ai compris
```
