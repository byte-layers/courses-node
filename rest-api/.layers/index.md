---
title: "Une API REST : ressources, verbes et codes de réponse"
description: "Une API REST range ses données en ressources, chacune à son adresse ; le verbe HTTP dit ce qu'on en fait (GET, POST, PUT, PATCH, DELETE) et le code de statut dit comment ça s'est passé (201, 204, 400, 404, 500). Et deux pièges : le verbe caché dans l'adresse, l'erreur répondue en 200."
tags:
  - bit
  - nodejs
  - api
  - rest
difficulty: intermediate
duration: 15
requires: "0.9.0"
contract:
  goal: "Concevoir une API REST : ressources, verbes, codes de réponse."
  level: intermediate
  profile: [learner, professional]
  knows: ["HTTP : une requête, une réponse, une méthode, un statut, des en-têtes", "le format JSON", "un serveur web écrit avec Node ou Express"]
  subject: ["API REST", "ressource", "collection", "verbes HTTP (GET, POST, PUT, PATCH, DELETE)", "codes de statut", "idempotence"]
  delivery: platform
  validated_by: boris
  validated_on: 2026-11-30
---

Une **API** (*Application Programming Interface*) web est un serveur qui ne renvoie pas des pages, mais des **données**, le plus souvent en JSON, à d'autres programmes : une page qui les affiche, une application mobile, un autre serveur. **REST** est la manière la plus courante de la concevoir : des ressources rangées à des adresses, et les verbes et les codes de HTTP pour dire ce qu'on en fait et comment ça s'est passé. Vous saurez nommer les routes d'une API d'emprunts de livres, choisir le verbe et le code de chaque réponse, et reconnaître les deux erreurs de conception les plus fréquentes.

**Prérequis** : savoir ce que sont une requête et une réponse HTTP, leur méthode et leur statut, ce qu'enseigne le bit [Un serveur HTTP avec l'API de Node](https://byte-layers.com/fr/bits/node-http-server).

# Une API REST

Une bibliothèque veut suivre ses **emprunts** : quel livre, qui l'a emprunté, pour quand, et s'il est rendu. Une page web les affichera, une application mobile aussi, et un script de relance enverra les rappels. Plutôt que d'écrire trois fois l'accès aux données, on écrit une API, et les trois programmes l'appellent. Un emprunt, en JSON, ressemble à ceci :

```json
{ "id": 3, "title": "Dune", "borrower": "Karim", "dueDate": "2026-12-15", "returned": false }
```

## Une ressource, une adresse

Une API REST range ses données en **ressources**. Les emprunts forment une **collection**, à l'adresse `/loans` ; chaque emprunt est un **élément**, à l'adresse `/loans/<identifiant>`. L'adresse nomme la chose, jamais l'action.

```scene
lesson: assets/rest.scene.json
step: resources
```

| Adresse | Ce qu'elle désigne |
|---|---|
| `/loans` | la collection : tous les emprunts |
| `/loans/3` | l'emprunt dont l'identifiant vaut 3 |
| `/loans?returned=false` | la même collection, filtrée par un paramètre de requête : les emprunts en cours |

Les noms sont au pluriel, en minuscules, et le plus souvent en anglais, comme le reste du code. REST n'est pas une norme qu'un outil vérifie, mais un **style** : ce sont des conventions, que la plupart des API publiques suivent.

> 📜 **Repère historique : d'où vient REST ?**
>
> En 2000, **Roy Fielding**, l'un des auteurs de la norme HTTP/1.1, décrit REST dans sa thèse de doctorat. Il y met
> en mots les principes qui ont guidé la conception du web : des ressources nommées par des adresses, et un petit
> nombre de méthodes que tous les programmes comprennent. Les API web reprennent ensuite ces principes pour échanger
> des données plutôt que des pages.

## Les verbes : lire, créer, remplacer, modifier, supprimer

Ce qu'on fait d'une ressource, c'est la **méthode** HTTP qui le dit, qu'on appelle aussi le **verbe**. Les cinq verbes d'une API couvrent les quatre opérations qu'on abrège **CRUD** (*Create, Read, Update, Delete*).

```scene
lesson: assets/rest.scene.json
step: verbs
```

| Requête | Ce qu'elle fait | Corps envoyé |
|---|---|---|
| `GET /loans` | lit la collection | aucun |
| `GET /loans/3` | lit un emprunt | aucun |
| `POST /loans` | crée un emprunt ; l'API choisit l'identifiant | l'emprunt, sans `id` |
| `PUT /loans/3` | **remplace** l'emprunt 3 par celui envoyé | l'emprunt complet |
| `PATCH /loans/3` | modifie seulement les champs envoyés | `{ "returned": true }` |
| `DELETE /loans/3` | supprime l'emprunt 3 | aucun |

Deux propriétés comptent pour le client. `GET` est **sûr** : il ne change rien, un navigateur ou un cache peut le rejouer. `GET`, `PUT` et `DELETE` sont **idempotents** : envoyés deux fois, ils laissent le même état qu'envoyés une fois. `POST` ne l'est pas : deux `POST` créent deux emprunts. C'est pourquoi un client peut relancer un `PUT` après une coupure réseau, mais doit se méfier d'un `POST` relancé.

## Le code de statut : comment ça s'est passé

Chaque réponse porte un **code de statut**, un nombre à trois chiffres. Le premier chiffre suffit au client pour décider : **2xx**, c'est réussi ; **4xx**, c'est sa requête qui est en cause ; **5xx**, c'est le serveur qui a échoué.

```scene
lesson: assets/rest.scene.json
step: codes
```

| Code | Quand le renvoyer |
|---|---|
| `200 OK` | une lecture ou une modification réussie, avec un corps |
| `201 Created` | une création réussie ; l'en-tête `Location` donne l'adresse du nouvel élément |
| `204 No Content` | un succès sans corps, typiquement après `DELETE` |
| `400 Bad Request` | un corps invalide : champ manquant, date mal écrite |
| `404 Not Found` | la ressource n'existe pas |
| `500 Internal Server Error` | une erreur du serveur, que le client ne peut pas corriger |

Le corps d'une erreur reste du JSON, avec un message lisible : `{ "error": "Emprunt introuvable" }`. Le code est pour le programme, le message pour l'humain qui lit les journaux.

## Deux pièges : le verbe dans l'adresse, l'erreur répondue 200

Le premier piège vient des formulaires HTML, qui ne savent envoyer que `GET` et `POST` : on finit par écrire `POST /supprimer?id=3` ou `GET /loans/delete/3`. Le second vient d'un serveur qui « répond toujours » : il renvoie `200` avec un corps `{ "error": … }`.

```scene
lesson: assets/rest.scene.json
step: pitfalls
```

Dans les deux cas, le client ne peut plus se fier au protocole. Un `GET /loans/delete/3` peut être déclenché par un robot d'indexation ou un préchargement du navigateur, puisque `GET` est censé ne rien changer. Et un `200` d'erreur passe pour un succès : `fetch` le considère comme réussi (`response.ok` vaut `true`), `curl --fail` ne s'arrête pas, et les tableaux de bord comptent une erreur comme une réponse normale.

## Trois questions pour vérifier ce que vous avez retenu

```quiz
title: "Une API REST"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Quelle requête marque l'emprunt 7 comme rendu, en n'envoyant que ce champ ?"
    answers:
      - "POST /loans/7/rendre"
      - "PATCH /loans/7 avec le corps { \"returned\": true }"
      - "GET /loans/7?returned=true"
    correct: 2
    explanation: "PATCH modifie seulement les champs envoyés. Le verbe dans l'adresse (rendre) est le premier piège ; un GET ne doit rien changer."
  - prompt: "Un client envoie un emprunt sans titre. Quel code renvoyer ?"
    answers:
      - "200, avec { \"error\": \"titre manquant\" }"
      - "400, avec un message qui dit que le titre manque"
      - "500, parce que l'emprunt n'a pas pu être créé"
    correct: 2
    explanation: "C'est la requête du client qui est fausse : 4xx, ici 400. 200 serait un faux succès, 500 accuserait le serveur."
  - prompt: "Pourquoi un client peut-il relancer sans risque un DELETE /loans/3 après une coupure réseau, mais pas un POST /loans ?"
    answers:
      - "Parce que DELETE est idempotent : deux suppressions laissent le même état qu'une seule, alors que deux POST créent deux emprunts"
      - "Parce que DELETE est plus rapide"
      - "Parce que POST n'a pas de code de statut"
    correct: 1
    explanation: "GET, PUT et DELETE sont idempotents ; POST ne l'est pas."
```

## Récap

- Une API REST range ses données en **ressources** : une **collection** (`/loans`) et ses **éléments** (`/loans/3`). L'adresse nomme la chose, jamais l'action.
- Le **verbe** dit l'action : `GET` lit, `POST` crée, `PUT` remplace, `PATCH` modifie, `DELETE` supprime. `GET` est sûr ; `GET`, `PUT` et `DELETE` sont **idempotents**, pas `POST`.
- Le **code de statut** dit le résultat : **2xx** réussi (`200`, `201` avec `Location`, `204` sans corps), **4xx** la faute du client (`400`, `404`), **5xx** celle du serveur.
- Pas de verbe dans l'adresse, pas d'erreur en `200` : le client se fie au protocole, et le corps d'erreur garde un message lisible.

📖 [Les méthodes de requête HTTP (MDN)](https://developer.mozilla.org/fr/docs/Web/HTTP/Reference/Methods) · [Les codes de statut HTTP (MDN)](https://developer.mozilla.org/fr/docs/Web/HTTP/Reference/Status) · [Idempotence (MDN)](https://developer.mozilla.org/fr/docs/Glossary/Idempotent)

Pour appeler une API sans écrire de front : [Tester une API : curl, Bruno ou Postman, fichiers .http](https://byte-layers.com/fr/bits/api-clients). Pour écrire celle des emprunts : [Une API CRUD avec Express, brique par brique](https://byte-layers.com/fr/labs/express-api-lab).

```ack
J'ai compris
```
