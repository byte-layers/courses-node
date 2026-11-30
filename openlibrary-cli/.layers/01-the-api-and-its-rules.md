---
title: "01 - La liste, l'API d'Open Library et ses règles"
description: "Créer la liste de livres et la copie locale de l'API, lire les règles d'usage d'Open Library (identification, débit, cache, pas d'usage en masse), puis faire une vraie requête à l'API de recherche et lire sa réponse."
---

Avant d'écrire une ligne de code qui appelle un service, on regarde deux choses : ce qu'il répond, et ce qu'il demande à ceux qui l'appellent. Cette étape prépare les fichiers du lab, puis fait les deux.

## 01.1 - Créer la liste de livres et la copie locale de l'API

Cette section est un **support** : vous pouvez créer les fichiers avec le bouton ▶ de chaque bloc sans tout lire. Le premier bloc crée le dossier du lab et son sous-dossier `tools/`.

```exec
mkdir -p ~/byte-layers/node/openlibrary-enrich/tools
```

La liste de l'association : huit livres, dont un en double (*Dune*, à la dernière ligne) et un roman d'une autrice locale, publié à compte d'auteur, qu'aucun catalogue ne connaît.

```exec
cat > ~/byte-layers/node/openlibrary-enrich/books.csv <<'EOF'
title,author
Dune,Frank Herbert
L'Étranger,Albert Camus
Les Fourmis,Bernard Werber
Fondation,Isaac Asimov
Le Nom du vent,Patrick Rothfuss
Hypérion,Dan Simmons
Chroniques du jardin imaginaire,Inès Morel
Dune,Frank Herbert
EOF
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `cat > …/books.csv` | `cat` recopie ce qu'il reçoit ; `>` envoie le résultat dans le fichier, créé ou remplacé |
> | `<<'EOF'` … `EOF` | un *heredoc* : les lignes jusqu'à `EOF` sont données à `cat` ; les guillemets autour de `EOF` empêchent le shell de toucher à leur contenu |

La **copie locale de l'API** est un petit serveur Node qui répond comme Open Library, avec des réponses enregistrées sur le vrai service. Les vérifications la lancent pour tester votre outil sans charger le vrai service, et elle note chaque requête reçue (heure de début et de fin, User-Agent, titre cherché) dans un **journal**, ce qui permet de vérifier que votre outil est poli. Le titre `Erreur 503` lui fait répondre une erreur, pour l'étape 05.

```exec
cat > ~/byte-layers/node/openlibrary-enrich/tools/fake-openlibrary.mjs <<'EOF'
// fake-openlibrary.mjs : un faux Open Library, pour tester sans le réseau
// Réponses enregistrées sur openlibrary.org le 2026-11-30 (listes d'ISBN raccourcies).
// Usage : node tools/fake-openlibrary.mjs [port] [journal]
import { createServer } from "node:http";
import { appendFileSync } from "node:fs";

const port = Number(process.argv[2] ?? 3025);
const log = process.argv[3];
const DOCS = {
  "dune": {"key": "/works/OL893414W", "title": "Dune", "author_name": ["Frank Herbert"], "first_publish_year": 1965, "isbn": ["2266320548", "6586064694", "9029002573"]},
  "l'étranger": {"key": "/works/OL1230613W", "title": "L’étranger", "author_name": ["Albert Camus"], "first_publish_year": 1942, "isbn": ["9798842233755", "1515141675", "1535093072"]},
  "les fourmis": {"key": "/works/OL136531W", "title": "Les fourmis", "author_name": ["Bernard Werber"], "first_publish_year": 1991, "isbn": ["2226052577", "9755710329", "9782253063339"]},
  "fondation": {"key": "/works/OL32890850W", "title": "Prélude à Fondation", "author_name": ["Isaac Asimov"], "first_publish_year": 1989, "isbn": ["9782266256988", "226625698X"]},
  "hypérion": {"key": "/works/OL1963268W", "title": "Hyperion", "author_name": ["Dan Simmons"], "first_publish_year": 1989, "isbn": ["8374805579", "9780553283686", "1491514973"]},
};

createServer((req, res) => {
  const url = new URL(req.url, "http://localhost");
  const title = url.searchParams.get("title") ?? "";
  const start = Date.now();
  setTimeout(() => {
    if (log) {
      const line = { start, end: Date.now(), ua: req.headers["user-agent"] ?? "", title };
      appendFileSync(log, JSON.stringify(line) + "\n");
    }
    if (url.pathname !== "/search.json") {
      res.writeHead(404).end();
    } else if (title === "Erreur 503") {
      res.writeHead(503, { "Content-Type": "text/plain" }).end("Service Unavailable");
    } else {
      const doc = DOCS[title.toLowerCase()];
      const body = { numFound: doc ? 1 : 0, start: 0, docs: doc ? [doc] : [] };
      res.writeHead(200, { "Content-Type": "application/json" }).end(JSON.stringify(body));
    }
  }, 150);
}).listen(port, "127.0.0.1", () => console.error(`Faux Open Library sur http://127.0.0.1:${port}`));
EOF
```

Pour essayer votre outil contre la copie locale, un petit script shell la démarre, lance la commande que vous lui donnez avec la variable d'environnement `OPENLIBRARY_URL` qui pointe vers elle, puis l'arrête.

```exec
cat > ~/byte-layers/node/openlibrary-enrich/tools/with-fake.sh <<'EOF'
#!/usr/bin/env bash
# with-fake.sh : lance une commande contre la copie locale de l'API (port 3025), puis arrête la copie
# Usage : bash tools/with-fake.sh <commande> [arguments...]
node "$(dirname "$0")/fake-openlibrary.mjs" 3025 2>/dev/null &
server=$!
trap 'kill $server 2>/dev/null' EXIT
for i in 1 2 3 4 5 6 7 8 9 10; do curl -s -o /dev/null http://127.0.0.1:3025/ && break; sleep 0.3; done
OPENLIBRARY_URL=http://127.0.0.1:3025 "$@"
exit $?
EOF
```

## 01.2 - Ce qu'Open Library demande à ceux qui l'appellent

Open Library publie ses règles d'usage sur la page de ses API. Ce qui concerne un outil comme le vôtre :

| Ce que demande Open Library | Ce que cela veut dire pour l'outil |
|---|---|
| s'identifier avec un en-tête **User-Agent** qui donne le nom de l'application et un e-mail de contact, comme `MyLibraryApp (contact@example.org)` | l'équipe peut vous écrire si votre outil pose problème, au lieu de le bloquer |
| sans identification, **1 requête par seconde** ; identifié, 3 par seconde | une requête à la fois, avec une pause ; une seconde laisse de la marge |
| **mettre en cache** les réponses dès que possible | ne jamais redemander ce qu'on a déjà reçu |
| ne pas s'en servir comme base de données en masse ; pour beaucoup de données, télécharger les **exports mensuels** (*dumps*) | une liste de quelques dizaines de livres, oui ; tout un catalogue, non |

Les abus sont sanctionnés par un débit réduit ou un blocage. L'**en-tête** `User-Agent` est une ligne que le client envoie avec sa requête pour dire qui il est ; sans rien préciser, `fetch` envoie `node`, ce qui ne dit rien à personne.

📖 [Open Library : la page des API, sections *Usage Guidelines* et *Rate Limits*](https://openlibrary.org/developers/api) · [Open Library : les exports mensuels](https://openlibrary.org/developers/dumps)

## 01.3 - Une vraie requête à l'API de recherche

L'API de recherche s'appelle `search.json`. Elle prend ses critères dans l'**URL**, après le `?`, sous forme de **paramètres** `nom=valeur` séparés par `&` : `title` et `author` pour chercher, `fields` pour choisir les champs à recevoir, `limit` pour le nombre de résultats. Le bloc suivant fait une requête avec `curl`, en s'identifiant avec `-A`, l'option de `curl` pour le User-Agent. C'est un appel au vrai service : il demande le réseau.

```exec
curl -s --max-time 30 -A "byte-layers-enrich/1.0 (vous@exemple.fr)" "https://openlibrary.org/search.json?title=Dune&author=Frank+Herbert&fields=key,title,author_name,first_publish_year&limit=1"; echo
```

Le 30 novembre 2026, Open Library a répondu cet objet JSON, sur une seule ligne :

```json
{"numFound":50,"start":0,"numFoundExact":true,"num_found":50,"documentation_url":"https://openlibrary.org/dev/docs/api/search","q":"","offset":null,"docs":[{"author_name":["Frank Herbert"],"first_publish_year":1965,"key":"/works/OL893414W","title":"Dune"}]}
```

`numFound` dit combien d'œuvres correspondent, 50 ici (des éditions, des traductions, des suites), et `docs` contient les premières, une seule avec `limit=1`. `key` est l'identifiant de l'œuvre, celui que veut l'application de catalogue. Le même appel, ouvert dans un navigateur, avec le champ `isbn` en plus, puis une recherche qui ne trouve rien :

```gallery
- src: assets/01-search-json.png
  caption: "search.json pour Dune et Frank Herbert, avec le champ isbn : la liste des ISBN de toutes les éditions, puis key et title à la fin"
- src: assets/01-search-empty.png
  caption: "search.json pour Le Nom du vent et Patrick Rothfuss : numFound vaut 0 et docs est vide"
```

La deuxième capture montre le cas que l'outil devra traiter : *Le Nom du vent* existe, mais Open Library ne le connaît pas sous son titre français. Une réponse vide n'est pas une erreur ; c'est un livre **introuvable**, à signaler.

📖 [Open Library : l'API de recherche, ses paramètres et ses champs](https://openlibrary.org/dev/docs/api/search)
