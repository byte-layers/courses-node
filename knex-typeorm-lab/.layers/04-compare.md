---
title: "04 - Comparer les trois versions, et Knex sur PostgreSQL"
description: "Le bilan des trois repositories : ce que chacun fait écrire, ses migrations, sa table de suivi, ce qu’on voit de la requête ; un quiz noté pour choisir entre eux. Puis, en option, le même repository Knex sur un PostgreSQL lancé dans Docker, sans changer une ligne du repository."
---

Les trois versions passent le même contrôle. Cette étape les compare, vous fait choisir entre elles, puis, en **option**, fait tourner la version Knex sur PostgreSQL.

## 04.1 - Ce que chaque version vous a fait écrire

Les trois repositories ont à peu près la même taille : le gain n'est pas dans le nombre de lignes, mais dans **ce qu'elles disent**.

| | `node:sqlite` | Knex | TypeORM |
|---|---|---|---|
| Ce que vous écrivez | le SQL, en texte | des appels qui construisent le SQL | des entités, puis des objets |
| Le schéma | `schema.sql`, à la main | une migration écrite en JavaScript | une migration **générée** depuis les entités |
| La table de suivi | aucune : `schema.sql` se rejoue à chaque ouverture | `knex_migrations`, nom et lot | `migrations`, horodatage et nom |
| Changer de base | réécrire le SQL et le driver | changer le knexfile | changer la DataSource |
| La requête envoyée | sous vos yeux | proche du code ; `.toSQL()` la montre | cachée ; il faut allumer `logging` |
| Le N+1 | visible : une requête par tour de boucle | visible de la même façon | visible dans la boucle ; **caché** quand la relation est paresseuse (`await loan.book`) : il faut le journal pour le compter |
| Dépendances | aucune | `knex`, `better-sqlite3` | `typeorm`, `better-sqlite3` |

Prisma et Drizzle, les deux autres ORM courants, se placent à côté de TypeORM : le schéma s'écrit dans un fichier `schema.prisma` ou en TypeScript, et les migrations se génèrent aussi. Le bit [Query builder et ORM](https://byte-layers.com/fr/bits/query-builder-orm) les situe.

## 04.2 - Choisir pour trois situations

<!-- goal: implement -->

Trois projets, trois choix. Pour chacun, choisissez l'accès aux données qui lui va le mieux, parmi les trois versions de ce lab.

```quiz
title: "Driver, Knex ou TypeORM"
tracksProgress: true
showNotice: true
place: stage
questions:
  - prompt: "Un modèle riche : des dizaines d'entités liées entre elles, une équipe habituée aux classes, et un schéma qui change chaque semaine. Que prenez-vous ?"
    answers:
      - "Le driver seul, avec le SQL écrit à la main"
      - "Knex"
      - "TypeORM"
    correct: 3
    explanation: "Les entités décrivent le modèle une fois, et TypeORM en génère les migrations à chaque changement. En contrepartie, gardez le journal à portée de main pour repérer les N+1."
  - prompt: "Un petit outil en ligne de commande lit une base SQLite locale avec trois requêtes, et doit s'installer sans dépendance. Que prenez-vous ?"
    answers:
      - "Le driver seul, avec le SQL écrit à la main"
      - "Knex"
      - "TypeORM"
    correct: 1
    explanation: "Trois requêtes paramétrées tiennent dans un module, et node:sqlite est livré avec Node : aucune dépendance, et la requête reste sous vos yeux."
  - prompt: "Une application tourne sur SQLite en développement et sur PostgreSQL en production. L'équipe veut écrire ses requêtes elle-même, sans entités, avec des migrations versionnées. Que prenez-vous ?"
    answers:
      - "Le driver seul, avec le SQL écrit à la main"
      - "Knex"
      - "TypeORM"
    correct: 2
    explanation: "Knex écrit le SQL dans le dialecte de chaque base, garde la requête proche du code, et versionne les migrations dans knex_migrations ; seul le knexfile change d'une base à l'autre."
```

## 04.3 - Option : Knex sur PostgreSQL, dans Docker

Cette section est **facultative** et demande Docker. Elle montre la promesse du query builder : le même repository, une autre base. Lancez un PostgreSQL 17, joignable sur le port 3032 de votre machine seulement :

```exec
docker run -d --name bl-orm-postgres -e POSTGRES_PASSWORD=orm-lab -e POSTGRES_DB=library -p 127.0.0.1:3032:5432 postgres:17.11-alpine3.24 && until docker exec bl-orm-postgres pg_isready -U postgres -d library > /dev/null 2>&1; do sleep 1; done && echo "PostgreSQL est prêt sur le port 3032."
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `docker run -d --name bl-orm-postgres` | lance le conteneur en arrière-plan, sous ce nom |
> | `-e POSTGRES_PASSWORD=orm-lab -e POSTGRES_DB=library` | le mot de passe de l'utilisateur `postgres` (une valeur d'exercice) et la base créée au démarrage |
> | `-p 127.0.0.1:3032:5432` | publie le port 5432 du conteneur sur le port 3032 de la machine, joignable depuis votre machine seulement |
> | `until docker exec … pg_isready …; do sleep 1; done` | attend que PostgreSQL accepte les connexions |

Installez le driver PostgreSQL, `pg`, et remplacez le knexfile par une version qui choisit la base selon la variable `DATABASE_URL` : PostgreSQL si elle est définie, SQLite sinon.

```exec
cd ~/byte-layers/node/orm-lab && npm install pg && cat > knexfile.js <<'EOF'
const common = {
  migrations: { directory: "./knex/migrations", extension: "mjs", loadExtensions: [".mjs"] },
  seeds: { directory: "./knex/seeds", extension: "mjs", loadExtensions: [".mjs"] },
};

const sqlite = {
  client: "better-sqlite3",
  connection: { filename: "./knex.db" },
  useNullAsDefault: true,
};

const postgres = {
  client: "pg",
  connection: process.env.DATABASE_URL,
};

export default { ...(process.env.DATABASE_URL ? postgres : sqlite), ...common };
EOF
```

Lancez la même migration, le même seed et le même contrôle, cette fois sur PostgreSQL :

```exec
cd ~/byte-layers/node/orm-lab && export DATABASE_URL=postgres://postgres:orm-lab@127.0.0.1:3032/library && npx knex migrate:latest && npx knex seed:run && node check-repository.js knex
```

Huit `ok` : ni la migration, ni le seed, ni le repository n'ont changé. Knex a écrit `"books"` et `$1` au lieu de `` `books` `` et `?`.

> ⚠️ **Un seed qui écrit ses `id`.** Si le seed insérait des livres avec `id: 1`, `id: 2`, SQLite s'en accommoderait, mais PostgreSQL ne ferait pas avancer sa **séquence** : le premier `create` du contrôle échouerait sur `duplicate key value violates unique constraint "books_pkey"`. C'est pourquoi le seed laisse la base numéroter, et relit les `id` avec `.returning("id")`.

Le conteneur tourne jusqu'au nettoyage, en fin d'étape, qui le supprime avec le dossier du lab.

## Récap

- Un même **contrat** de repository, contrôlé par un même programme, permet de comparer trois façons d'accéder aux données.
- **Knex** construit le SQL dans le dialecte de chaque base ; ses migrations s'écrivent en JavaScript, et dans un projet en modules ES, le knexfile doit déclarer `extension` et `loadExtensions`.
- **TypeORM** part des **entités** (`EntitySchema` en JavaScript), **génère** les migrations, et passe par le driver `better-sqlite3` pour SQLite.
- Un ORM cache ses requêtes : le **journal** (`logging`) les montre, et c'est là qu'un **N+1** se compte.

## 🧹 Nettoyage

Le lab tient dans un dossier, bases comprises. Pour le supprimer, ainsi que le conteneur de l'option s'il tourne encore :

```exec
rm -rf ~/byte-layers/node/orm-lab && docker rm -f bl-orm-postgres 2> /dev/null; echo "Nettoyé."
```
