---
title: "08 - Récap et nettoyage"
description: "Ce qu'il faut retenir d'un front qui consomme une API sur une autre origine, ce qu'un framework ferait de plus, et comment tout arrêter et supprimer."
---

Le front tient dans un fichier d'environ cent cinquante lignes, sans dépendance : `fetch`, le DOM et quelques événements. Un framework comme Vue ou React ne change pas les requêtes ; il remplace surtout `render()` : vous décrivez le tableau à partir de `loans`, et il met à jour la page seul quand `loans` change, au lieu de tout reconstruire.

📖 [MDN : la Fetch API](https://developer.mozilla.org/fr/docs/Web/API/Fetch_API) · [MDN : CORS](https://developer.mozilla.org/fr/docs/Web/HTTP/Guides/CORS)

> ⚖️ **Mettre à jour `loans` avec la réponse, ou tout recharger.** Le lab ajoute, remplace ou retire l'emprunt dans `loans` à partir de la réponse de l'API : une requête par action, et une page qui réagit tout de suite. Le prix : si un collègue modifie les emprunts depuis un autre onglet, votre page ne le voit qu'au prochain rechargement. Recharger toute la liste après chaque action règle ce point, pour une requête de plus. Un framework, ou une bibliothèque de cache de requêtes, offre souvent les deux.

> ⚖️ **`textContent`, pas `innerHTML`.** Les titres et les noms viennent de l'API, donc de ce qu'un visiteur a saisi. `textContent` les insère comme du texte ; `innerHTML` les interpréterait comme du HTML, et un titre `<img src=x onerror=…>` exécuterait son script dans la page de tous les visiteurs : c'est une injection, dite XSS.

## Récap

- Une page sur `http://localhost:3053` et une API sur `http://localhost:3052` sont deux **origines** : le navigateur cache la réponse au JavaScript tant que l'API n'envoie pas `Access-Control-Allow-Origin` pour cette origine.
- Une erreur CORS se lit dans la **console** (le message) et l'onglet **Réseau** (la requête est partie, le statut existe, la réponse est bloquée) ; elle se corrige **côté API**.
- Un `POST` ou un `PUT` en JSON, et tout `DELETE`, déclenchent une **pré-vérification** `OPTIONS` avant la vraie requête.
- **`fetch` ne lève pas d'erreur pour un 4xx ou un 5xx** : on teste `response.ok`, une fois, dans une fonction `request`.
- Une page montre ses **états** : chargement, erreur, succès, dans une ligne d'état `role="status"`.
- Les données chargées vivent dans une variable ; chaque action la met à jour avec la réponse de l'API, puis `render()` reconstruit l'affichage ; filtrer ou compter ne demande aucune requête.
- Le front ne dépend que de l'adresse de l'API et du format de ses réponses : il se branche sur une autre API en changeant une constante, et en lisant son format d'erreur.

Pour aller plus loin : le challenge [Une API et son front](https://byte-layers.com/fr/challenges/api-front-challenge) vous fait écrire les deux, sur un sujet au choix.

## Nettoyage

Arrêtez l'API et le serveur de la page avec **Ctrl+C** dans leurs terminaux, puis supprimez le dossier du lab. Le clone du dépôt du cours, `~/byte-layers/node/courses-node`, peut servir à d'autres labs : gardez-le, ou supprimez-le aussi.

```exec
rm -rf ~/byte-layers/node/front-vanilla
```
