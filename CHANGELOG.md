# Changelog

Un tag = une version publiée sur byte-layers.com.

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
