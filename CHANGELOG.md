# Changelog

Un tag = une version publiée sur byte-layers.com.

## Scènes : chaque envoi sous sa phrase — 2026-12-21

Depuis le moteur layers-platform#330, un envoi sans `explain` garde la phrase précédente : un envoi placé avant sa propre phrase se jouait sous une phrase qui ne le concernait pas. Une phrase courte l'annonce désormais, avant lui ; les encarts repartent de « — » au début de chaque nouvelle requête. Forme seule, aucun geste changé : relecture des parties modifiées par un agent indépendant, sans rejeu.

- `express-basics` : `routes` (`GET /livres/nouveau`), `middlewares` (`GET /livres`)
- `node-http-server` : `routes` (`GET /livre`, `POST /livres`)
- `nestjs-intro` : `pipes` (`POST { title: "" }`, `GET /loans/99`)
- `frontend-consumes-api` : `create` (`POST sans Content-Type`)

## Bits agnostiques — 2026-12-08

Retour de Boris : un bit se lit dans n'importe quelle stack. Phrases qui nommaient le parcours ou la stack, supposaient un geste fait ailleurs ou reprenaient l'exemple d'un autre contenu, réécrites ; « La suite : » remplacé par un lien qui dit son sujet (règle et contrôle `bit-agnostic`, layers-platform#309).

- `http-polling` v3
- `node-frameworks` v3
- `node-network` v3
- `server-sent-events` v3

## node-modules, data-access-layer, node-sqlite, db-migrations v3 — 2026-12-07

Retours de Boris du 2 au 7/12 (messages 30 à 44 de `feedbacks/2026-11-30-node-bun-deno/`, hors dépôt). Le kit de
chaque étape est choisi avant d'écrire (« où vit quoi » → plan, « quelque chose qui vit » → Feuilleté, skill
byte-layers-scenes, PR byte-layers/layers-platform#303) ; une brique ne porte plus d'étiquette qui ressemble à un
nouvel état : les encarts racontent.

- **node-modules** : exercices à compléter avec `export` (calc.js) puis le même en CommonJS (`module.exports`,
  `require`) ; section CommonJS (« il faut aussi savoir le lire, et l'écrire ») ; scène `integres` sans numéros
  incohérents ni étiquettes « rend ajouter », « Darwin » ; Node 22.12 pour `require` d'un module ES ; question 1 du
  quiz sans l'alternative `.mjs`.
- **data-access-layer** : scène 2D « query builder et ORM » en deux chaînes (Knex seul ; TypeORM et son query
  builder), driver `pg, better-sqlite3` ; nouvelle section et étape « service » (loanService, deux repositories,
  bookRepository partagé) ; scène pool « cinq requêtes ».
- **node-sqlite** : étapes fichier, `:memory:` et Git en 2D (`sqlite-2d.scene.json`) ; phrase « Attention au revers »
  réécrite (SQLite accepte `'mille neuf cent'` dans un `INTEGER`, PostgreSQL 17 le refuse : vérifié).
- **db-migrations** : outils comparés en 2D (Flyway, Knex, Prisma ; « etc. » non exhaustif : Liquibase, TypeORM,
  Laravel…), Prisma et Laravel dans le tableau ; scènes « principe » et « jamais modifier » étalées, avec les encarts
  modifiées / en erreur / ajoutées ; scène « dérive » sur `returned_at` (la v2 avait déjà isbn) ; Knex, TypeORM,
  Laravel : « pas d'empreinte » ; Prisma rejoué sur 6.19.3 et 7.10.1 (`migrate dev` signale, `migrate deploy` passe).

Relecture notée par un agent indépendant (grille v4) : node-modules 86,7, data-access-layer 78,3, node-sqlite 81,7,
db-migrations 73,3 ; les défauts bloquants relevés (driver sous Knex/TypeORM, « le même SQL », scène dérive) sont
corrigés. Reste à améliorer, non bloquant : `goal_verbs` des contrats, tutoiement des scènes face au vouvoiement du
texte (toute la série).

## js-engine-runtime v4 — 2026-12-02

Retours de Boris du 2/12 (messages 13-15 de `feedbacks/2026-11-30-node-bun-deno/`, hors dépôt) :

- la phrase avant la scène du navigateur reprend sa version : l'hôte (environnement d'exécution), les fichiers de la
  page, le moteur de rendu, le moteur JavaScript et `document` ;
- section Node.js réécrite : Node.js a ses propres API (`fs`, `http`, `process`), celles du navigateur (`document`,
  `window`, `alert`) n'y sont pas ;
- scène : `lire.js` devient `script.js`, l'étape `node page.js` est retirée, un script `dom.js` (qui appelle
  `document.querySelector`) s'arrête sur `ReferenceError: document is not defined`.

Règles d'écriture tirées de ces retours : `docs/REGLES_CONTENUS.md`, PR byte-layers/layers-platform#303.
Pas fait : relecture notée par un agent indépendant.

## js-engine-runtime v3 — 2026-12-02

Décision de Boris du 2/12 (essai dans `feedbacks/2026-11-30-node-bun-deno/essai-2d/`, hors dépôt) : l'étape
« Le navigateur » passe à plat (kit plan), dans sa propre leçon `assets/browser.scene.json` (générateur
`scenes/browser.py`). Le navigateur reçoit index.html ; `<link>` fait charger style.css, `<script>` fait charger
script.js ; les trois fichiers sont dans le cadre du navigateur. Les autres étapes restent en Feuilleté.
La phrase avant la scène annonce les fichiers et les deux balises.

Demande le moteur avec l'étiquette de zone lisible en mode sombre (byte-layers/layers-platform#304) : tag posé après
sa mise en ligne. Pas fait : relecture notée par un agent indépendant.

## v2 de 31 contenus et des 7 stacks — 2026-12-01

Règles de style des bits (retours de Boris du 30/11, `feedbacks/2026-11-30-node-bun-deno/` hors dépôt ; règles dans
`docs/REGLES_CONTENUS.md` du monorepo, PR byte-layers/layers-platform#303) passées sur les 30 bits, plus le lab
node-first-steps-lab :

- texte : titre et première phrase qui se lisent seuls, une idée par phrase, le pourquoi d'abord, l'histoire dans un
  encart 📜, pas de détail avant d'en avoir besoin, la phrase avant une scène finit par un point ou une question
  (lecture théâtre), puis une relecture de cohérence section par section (aucune redite après correction) ;
- scènes : aucun lien ni paquet sous un plateau ; le plateau qui porte des blocs devient un socle plat
  (`flat_hosts` dans `tools/scenes/scene_kit.py`), sinon le trajet est redirigé ;
- node-bun-deno réécrit avec Boris (pourquoi Node.js, V8, API, libuv, npm, encart historique) ; Bun écrit en Rust
  depuis sa 1.4 (2026), encart « de Zig à Rust » ; js-engine-runtime : la section navigateur réécrite ;
- contrôles mécaniques ajoutés : `tools/checks/scene_lead_in.py` et `tools/checks/hidden_packets.py` (0 sur les 48
  contenus).

Contrôles : `layers-check --strict` sans erreur sur les 48 contenus ; scènes régénérées et validées. Non fait :
relecture notée indépendante après ces changements, lecture théâtre sur byte-layers.com, rejeu des labs (aucun
contrôle de lab modifié). Les stacks passent en v2 sans changement de `stack.yml`, pour marquer la version.

## v1 des 48 contenus et des 7 stacks — 2026-11-30

Première version, tirée du plan validé par Boris (lake/silver/2026-11-29-javascript-node/02-plan-node-v2.md),
référence Node.js 24 (LTS). Contrats pré-remplis par Claude, accord global de Boris le 30/11 (cartes non relues
une à une).

Contrôles, pour chaque contenu : `layers-check --strict` propre ; rejeu `replay.py --isolated-home --strict-exec
--must-fail-first` à 0 échec pour chaque lab et challenge (chaque verify échoue avant sa solution) ; relecture notée
indépendante (grille v4) puis corrections. Les notes ci-dessous sont celles de la première relecture, **avant**
corrections ; aucune seconde relecture notée n'a été passée.

- `stacks/js-runtimes/v1` : js-engine-runtime 86, node-bun-deno 84, blocking-io 93, js-runtimes-lab 69 → corrigé
  (nouveau calendrier Node depuis la 27, `.nvmrc` écrit par l'apprenant, verify qui chargent nvm).
- `stacks/node-first-steps/v1` : six bits de 82 à 90, node-first-steps-lab 77 → corrigé (verify cwd/dirname, guidage
  dégressif, TypeScript rejoué avec tsc).
- `stacks/node-cli/v1` : bits 92 à 100, labs 90 à 100 ; book-inbox-watcher 73 → contrôles réécrits (test de
  comportement par module, écart ≥ 900 ms entre requêtes ; les versions fautives échouent).
- `stacks/node-databases/v1` : bits 93 à 100, labs 86 à 88, knex-typeorm-lab 74 → indépendance, DataSource et
  N+1 à écrire, quiz de comparaison.
- `stacks/node-web-app/v1` : bits 83 à 100, labs 86 à 90 ; slot-booking-challenge 65 → contrôle de concurrence
  réécrit (20 requêtes `Promise.all`, index unique vérifié dans la base ; quatre versions fautives échouent) et
  geste de test `deux-a-la-fois.mjs`.
- `stacks/node-api-frontend/v1` : bits 77 à 100, labs 70 à 77, api-front-challenge 75 → contrôles du front exécutés
  dans jsdom, contrôles de tests par mutation, captures réelles (Bruno, trois états de la page).
- `stacks/node-realtime/v1` : bits 90 à 97, labs 88 à 90 → contrôles Socket.io resserrés, les quatre pages à écrire.

Non testé : Linux, Windows / Git Bash, le vrai VS Code avec l'extension, Firefox et Safari, le rendu sur
byte-layers.com.
