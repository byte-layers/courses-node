---
title: "04 - Interroger une API et filtrer sa réponse"
description: "Regarder dans le navigateur ce que rend l'API publique JSONPlaceholder, puis écrire todos.js : fetch et await au niveau du module, le contrôle de reponse.ok, un filtre sur l'utilisateur et les tâches non terminées, le numéro d'utilisateur lu dans les arguments"
---

Une **API** web rend des données à qui les demande, souvent en JSON, à une adresse précise. **JSONPlaceholder** est une API publique et gratuite, faite pour s'entraîner : elle rend de fausses données (des utilisateurs, des articles, des tâches à faire) en texte latin de remplissage. Node.js 24 sait l'interroger sans rien installer, avec **`fetch`**, la même fonction que dans le navigateur.

## 04.1 - Regarder la réponse de l'API dans le navigateur

Cette section est un **support**. Ouvrez dans votre navigateur l'adresse des tâches de l'utilisateur 1 : [https://jsonplaceholder.typicode.com/todos?userId=1](https://jsonplaceholder.typicode.com/todos?userId=1). Le navigateur affiche le JSON brut, un tableau d'objets :

```gallery
- src: assets/api-todos-user1.png
  caption: "/todos?userId=1 : les tâches de l'utilisateur 1, dans Chromium"
- src: assets/api-todo-1.png
  caption: "/todos/1 : une seule tâche, un objet"
```

Chaque tâche a quatre champs :

| Champ | Ce qu'il contient |
|---|---|
| `userId` | le numéro de l'utilisateur à qui appartient la tâche |
| `id` | le numéro de la tâche |
| `title` | son intitulé |
| `completed` | `true` si elle est terminée, `false` sinon |

L'adresse sans `?userId=1`, `https://jsonplaceholder.typicode.com/todos`, rend les 200 tâches des dix utilisateurs. C'est celle que votre script va demander, pour filtrer lui-même.

> ⚖️ **En vrai, on laisse filtrer le serveur.** Dans une application, on demanderait `/todos?userId=3` : le serveur ne renvoie que les tâches utiles, et moins de données traversent le réseau. Ici, le script télécharge les 200 tâches et filtre lui-même, pour pratiquer `filter` sur un vrai tableau.

## 04.2 - Écrire todos.js

<!-- goal: implement, run -->

Cette section est un **objectif**. `fetch(adresse)` envoie la requête et rend une **promesse** : la réponse arrive plus tard. **`await`** attend cette réponse ; dans un module ES, il s'écrit directement dans le fichier, hors de toute fonction. La réponse a une propriété **`ok`**, qui vaut `true` quand le serveur a répondu avec succès (un code HTTP entre 200 et 299), et une méthode **`json()`**, qui rend, elle aussi par une promesse, les données lues.

🚧 **À écrire** : créez `todos.js`. Il respecte ces critères :

- il lit le numéro d'utilisateur dans le premier argument, et prend **1** s'il n'y en a pas ; ce numéro est un **nombre** ;
- il demande `https://jsonplaceholder.typicode.com/todos` avec `fetch` et `await` ;
- si `reponse.ok` est faux, il affiche une erreur avec le code HTTP (`reponse.status`) et s'arrête avec le code de sortie 1 ;
- il garde les tâches de cet utilisateur qui ne sont **pas terminées** ;
- il affiche `Utilisateur 1 : 9 tâches à faire`, avec le numéro et le nombre calculés, puis une ligne `- intitulé` par tâche.

> 📖 [`fetch` (doc Node.js)](https://nodejs.org/docs/latest-v24.x/api/globals.html#fetch) · [`Response.ok` (MDN)](https://developer.mozilla.org/fr/docs/Web/API/Response/ok#valeur) · [`Array.prototype.filter()` (MDN)](https://developer.mozilla.org/fr/docs/Web/JavaScript/Reference/Global_Objects/Array/filter#syntaxe) · [`await` au niveau du module (MDN)](https://developer.mozilla.org/fr/docs/Web/JavaScript/Reference/Operators/await#await_au_niveau_supérieur)

```hint
Pour le numéro : un argument est un texte, et il peut manquer ; l'opérateur `??` donne une valeur par défaut. Il faut ensuite deux `await` : un pour la réponse, un pour ses données. Le filtre a deux conditions reliées par `&&` : le bon `userId`, et une tâche non terminée.
```

```verify
cd ~/byte-layers/node/first-steps 2>/dev/null || { echo "Le dossier ~/byte-layers/node/first-steps n'existe pas : lancez l'étape 01."; exit 1; }
[ -f todos.js ] || { echo "Il n'y a pas de todos.js dans ~/byte-layers/node/first-steps."; exit 1; }
grep -q "fetch(" todos.js || { echo "todos.js doit interroger l'API avec fetch."; exit 1; }
grep -q "\.ok" todos.js || { echo "todos.js doit contrôler reponse.ok avant de lire les données."; exit 1; }
for U in 1 3; do
  OUT=$(node todos.js $U 2>&1) || { echo "node todos.js $U s'arrête sur une erreur :"; echo "$OUT" | head -4; exit 1; }
  ATTENDU=$(node --input-type=module -e "const t = await (await fetch('https://jsonplaceholder.typicode.com/todos')).json(); console.log(t.filter((x) => x.userId === $U && !x.completed).length);") || { echo "La vérification n'a pas pu joindre l'API JSONPlaceholder : vérifiez votre connexion."; exit 1; }
  echo "$OUT" | head -1 | grep -q "^Utilisateur $U : $ATTENDU tâches à faire" || { echo "node todos.js $U doit commencer par « Utilisateur $U : $ATTENDU tâches à faire » ; il affiche : $(echo "$OUT" | head -1)"; exit 1; }
  N=$(echo "$OUT" | grep -c "^- ")
  [ "$N" = "$ATTENDU" ] || { echo "node todos.js $U doit afficher $ATTENDU lignes « - intitulé », il en affiche $N."; exit 1; }
done
OUT=$(node todos.js 2>&1)
echo "$OUT" | head -1 | grep -q "^Utilisateur 1 :" || { echo "Sans argument, todos.js doit prendre l'utilisateur 1 ; il affiche : $(echo "$OUT" | head -1)"; exit 1; }
echo "todos.js interroge l'API et liste les tâches à faire de l'utilisateur demandé (1 par défaut)."
```

````solution
`todos.js` :

```javascript
const utilisateur = Number(process.argv[2] ?? 1);

const reponse = await fetch("https://jsonplaceholder.typicode.com/todos");
if (!reponse.ok) {
  console.error("Erreur HTTP " + reponse.status);
  process.exit(1);
}
const taches = await reponse.json();

const aFaire = taches.filter(
  (tache) => tache.userId === utilisateur && !tache.completed,
);

console.log(`Utilisateur ${utilisateur} : ${aFaire.length} tâches à faire`);
for (const tache of aFaire) {
  console.log("- " + tache.title);
}
```

La même chose, écrite depuis le terminal :

```bash
cat > ~/byte-layers/node/first-steps/todos.js <<'EOF'
const utilisateur = Number(process.argv[2] ?? 1);

const reponse = await fetch("https://jsonplaceholder.typicode.com/todos");
if (!reponse.ok) {
  console.error("Erreur HTTP " + reponse.status);
  process.exit(1);
}
const taches = await reponse.json();

const aFaire = taches.filter(
  (tache) => tache.userId === utilisateur && !tache.completed,
);

console.log(`Utilisateur ${utilisateur} : ${aFaire.length} tâches à faire`);
for (const tache of aFaire) {
  console.log("- " + tache.title);
}
EOF
```

`await` hors de toute fonction ne marche que dans un module ES : c'est le cas ici grâce à `"type": "module"` dans `package.json`.
````

Lancez le script pour l'utilisateur 1, celui de la capture de la section 04.1 :

```exec
cd ~/byte-layers/node/first-steps && node todos.js 1
```

L'API rend les neuf tâches non terminées de l'utilisateur 1, en latin de remplissage :

```text
Utilisateur 1 : 9 tâches à faire
- delectus aut autem
- quis ut nam facilis et officia qui
- fugiat veniam minus
- laboriosam mollitia et enim quasi adipisci quia provident illum
- qui ullam ratione quibusdam voluptatem quia omnis
- illo expedita consequatur quia in
- molestiae perspiciatis ipsa
- et doloremque nulla
- dolorum est consequatur ea mollitia in culpa
```

Comparez avec la capture de la section 04.1 : la tâche 4, `et porro tempora`, a `"completed": true`, et n'apparaît pas. Essayez `node todos.js 3` : l'utilisateur 3 a 13 tâches à faire.

## 04.3 - 🧪 Expérience : une adresse qui n'existe pas

Changez l'adresse dans `todos.js` en `https://jsonplaceholder.typicode.com/todoz`, avec un `z`, puis lancez le script. Ce bloc n'a pas de bouton ▶, parce qu'il échoue exprès :

```bash
cd ~/byte-layers/node/first-steps
node todos.js
echo $?
```

Le serveur répond, mais avec le code HTTP 404 (« introuvable ») : `fetch` ne lève pas d'erreur pour autant, et c'est votre contrôle de `reponse.ok` qui arrête le script :

```text
Erreur HTTP 404
1
```

Sans ce contrôle, `reponse.json()` lirait la réponse vide `{}`, et le script annoncerait tranquillement une erreur bien moins claire, `taches.filter is not a function`. Remettez l'adresse d'origine.
