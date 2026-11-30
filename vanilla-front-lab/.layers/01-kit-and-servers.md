---
title: "01 - Récupérer le kit, lancer l'API et servir la page"
description: "Cloner le dépôt du cours, copier le kit (l'API des emprunts et la page HTML), installer et lancer l'API sur le port 3052, servir la page sur le port 3053 avec serve, et faire le tour des fichiers."
---

Cette étape est un **support** : elle installe ce qui est fourni. Chaque bloc ▶ se lance d'un clic ; les deux serveurs, qui restent occupés, se copient chacun dans son propre terminal.

## 01.1 - Le kit : une API et une page

Le kit est dans le dépôt public du cours. Clonez-le, s'il n'est pas déjà là :

```exec
mkdir -p ~/byte-layers/node && { [ -d ~/byte-layers/node/courses-node ] || git clone --depth 1 https://github.com/byte-layers/courses-node.git ~/byte-layers/node/courses-node; }
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `[ -d … ] \|\| git clone …` | ne clone que si le dossier n'existe pas encore |
> | `--depth 1` | ne télécharge que la dernière version, sans l'historique |

Copiez les deux dossiers du kit dans le dossier du lab, puis installez les dépendances de l'API :

```exec
mkdir -p ~/byte-layers/node/front-vanilla && cp -R ~/byte-layers/node/courses-node/vanilla-front-lab/kit/api ~/byte-layers/node/courses-node/vanilla-front-lab/kit/front ~/byte-layers/node/front-vanilla/
```

Le dossier `api` est un projet Express complet, et `front` une page sans JavaScript :

| Fichier | Rôle |
|---|---|
| `api/src/app.js` | l'API : Express, la validation avec zod, et deux réglages lus dans l'environnement, `CORS_ORIGIN` et `API_DELAY_MS` |
| `api/data/loans.json` | quatre emprunts de départ, dont deux en retard |
| `api/.env.example` | un modèle de fichier `.env` pour ces deux réglages ; il ne sert pas tant qu'il n'est pas copié en `.env` |
| `front/index.html` | la page : le formulaire `#loan-form`, les onglets `[data-filter]`, la ligne d'état `#status`, le corps de tableau `#loans`, le résumé `#summary` ; elle charge `app.js`, que vous allez écrire |
| `front/style.css` | la mise en forme, dont les classes `late`, `returned`, `loading` et `error`, prêtes à servir |

```exec
cd ~/byte-layers/node/front-vanilla/api && npm install
```

npm finit par `found 0 vulnerabilities` : l'API a ses dépendances, Express, zod et cors.

```acknowledge
Le kit est copié, et les dépendances de l'API sont installées
```

## 01.2 - Lancer l'API et servir la page

Ouvrez un **deuxième terminal** pour l'API : le bloc suivant reste occupé tant qu'elle tourne. **Copiez-le** dans ce terminal.

```bash
cd ~/byte-layers/node/front-vanilla/api && npm start
```

Le terminal affiche `API des emprunts sur http://localhost:3052` et `CORS : aucune origine autorisée` ; retenez cette ligne, elle servira à l'étape suivante. Puis, chaque requête reçue s'y écrit. Dans votre terminal de commandes :

```bash
curl http://localhost:3052/loans
```

Les quatre emprunts arrivent en JSON. Ouvrez un **troisième terminal** pour servir la page : **serve** est un petit serveur de fichiers statiques, lancé par `npx` sans installation.

```bash
cd ~/byte-layers/node/front-vanilla && npx -y serve@14.2.8 -l 3053 front
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `npx -y serve@14.2.8` | lance le paquet `serve`, version 14.2.8, téléchargé au besoin |
> | `-l 3053` | écoute sur le port 3053 |
> | `front` | sert les fichiers du dossier `front` |

Ouvrez [http://localhost:3053](http://localhost:3053) : le titre, le formulaire, les onglets et un tableau vide. Le tableau restera vide tant que `app.js` n'existe pas.

📖 [serve : les options de la ligne de commande](https://github.com/vercel/serve#usage)

```acknowledge
L'API répond sur le port 3052, et la page s'affiche sur le port 3053
```
