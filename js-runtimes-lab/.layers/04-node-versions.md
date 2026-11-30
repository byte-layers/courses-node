---
title: "04 - Gérer ses versions de Node.js : LTS et .nvmrc"
description: "Lire le calendrier des versions de Node.js, installer la dernière version LTS à côté de la 24, puis fixer la version du projet avec un fichier .nvmrc et nvm use"
---

Node.js sort régulièrement de nouvelles versions majeures, et un projet ne suit pas toujours la dernière. Avec nvm, plusieurs versions vivent côte à côte, et chaque projet peut dire laquelle il attend.

## 04.1 - Les versions LTS et leur calendrier

Toutes les versions de Node.js ne se valent pas pour un vrai projet. Jusqu'à la 26, Node.js sortait **deux versions majeures par an** : les paires (22, 24, 26) devenaient, six mois après leur sortie, des versions **LTS** (*Long Term Support*, support à long terme), maintenues environ trois ans ; les impaires (23, 25) ne vivaient que quelques mois. **Depuis la 27**, le calendrier a changé : **une version majeure par an**, en avril, et **toutes deviennent LTS** en octobre. Chacune est précédée de six mois de **phase alpha**, des préversions (`27.0.0-alpha.1`…) pour tester en avance, pas pour un vrai projet. Pour une application, on choisit une LTS.

Le site **endoflife.date** tient ce calendrier à jour. Ouvrez [endoflife.date/nodejs](https://endoflife.date/nodejs) dans votre navigateur :

```gallery
- src: assets/04-endoflife-nodejs.png
  caption: "endoflife.date/nodejs le 30 novembre 2026 : 26, 24 et 22 sont des LTS encore maintenues (en vert), 25 et 23 ne le sont plus (barrées)"
```

Chaque ligne est une version majeure. La colonne **Active Support** (support actif) dit jusqu'à quand elle reçoit des améliorations ; la colonne **Security Support**, jusqu'à quand elle reçoit des correctifs de sécurité ; une version barrée n'est plus maintenue. Le 30 novembre 2026, le tableau dit ceci (vérifiez à la date où vous lisez) :

| Version | Support actif | Correctifs de sécurité |
|---|---|---|
| 26 (LTS) | jusqu'au 27 octobre 2027 | jusqu'au 30 avril 2029 |
| 25 | terminé | terminés (1er juin 2026) |
| 24 (LTS) | terminé (20 octobre 2026) | jusqu'au 30 avril 2028 |
| 22 (LTS) | terminé | jusqu'au 30 avril 2027 |
| 27 (alpha) | préversions depuis novembre 2026, sortie prévue en avril 2027 | — |

Node.js 24 est donc une LTS qui reçoit encore ses correctifs de sécurité, jusqu'en 2028 : c'est celle des cours byte_layers. La 26 est la LTS la plus récente, en support actif. La 27 n'existe encore qu'en alpha : endoflife.date ne la liste pas encore.

## 04.2 - Installer la dernière LTS à côté de la 24

<!-- goal: install, observe -->

🚧 **À taper** : nvm sait installer « la dernière LTS » sans que vous ayez à chercher son numéro, avec l'option `--lts` de sa commande `install`. Tapez-la dans le terminal :

```bash
nvm install --lts
```

Il télécharge et installe la version 26, puis bascule dessus :

```text
Installing latest LTS version.
Downloading and installing node v26.13.1...
Checksums matched!
Now using node v26.13.1 (npm v11.20.0)
```

Dans **ce terminal**, `node` est maintenant la version 26 : tapez `node --version`, il répond `v26.13.1`. La version 24 n'a pas disparu. Pour voir tout ce que nvm a installé :

```exec
nvm ls
```

Les premières lignes listent les versions installées ; la flèche `->` montre celle qu'utilise le terminal, et `default` celle d'un nouveau terminal (la première installée, la 24) :

```text
       v24.22.3 *
->     v26.13.1 *
default -> 24 (-> v24.22.3 *)
```

Les lignes suivantes donnent les noms de code des versions LTS (`lts/krypton` pour la 24, `lts/lithium` pour la 26) : vous pouvez les ignorer.

```verify
NVM_DIR="${NVM_DIR:-$HOME/.nvm}"
[ -s "$NVM_DIR/nvm.sh" ] || { echo "nvm n'est pas installé : refaites l'étape 02."; exit 1; }
. "$NVM_DIR/nvm.sh"
[ "$(nvm version 24)" != "N/A" ] || { echo "Node.js 24 n'est plus installé. Lancez nvm install 24."; exit 1; }
LTS=$(nvm version 'lts/*')
[ "$LTS" != "N/A" ] || { echo "La dernière LTS n'est pas installée. Lancez nvm install --lts."; exit 1; }
echo "Deux versions côte à côte : $(nvm version 24) et $LTS (la dernière LTS)."
```

````solution
```bash
nvm install --lts
```
````

## 04.3 - Fixer la version du projet avec .nvmrc

<!-- goal: install, run -->

Le dossier du lab doit tourner avec Node.js 24, quelle que soit la version active. Un fichier **`.nvmrc`**, à la racine du projet, le dit à nvm : c'est un simple fichier texte, qui contient la version attendue. Le point au début du nom en fait un fichier **caché** : `ls` ne le montre pas, `ls -a` oui.

🚧 **À écrire** : créez le fichier `.nvmrc` dans `~/byte-layers/node/runtimes`. Il respecte ces critères :

- il contient **une seule ligne** : la version de Node.js du projet, ici la **majeure 24** (nvm accepte aussi une version complète, comme `v24.22.3`, ou le nom de la LTS, `lts/krypton`) ;
- il est à la **racine** du dossier du lab, à côté de `bonjour.js`.

Vous pouvez l'écrire avec votre éditeur, ou d'une seule commande dans le terminal, avec la redirection `>` de l'étape 01.

> 📖 [Le fichier .nvmrc (README de nvm)](https://github.com/nvm-sh/nvm#nvmrc)

```hint
Le README de nvm montre la commande : `echo` affiche un texte, et `>` l'écrit dans un fichier au lieu de l'afficher. Le chemin du fichier commence par `~/byte-layers/node/runtimes/` et finit par le nom `.nvmrc`, point compris.
```



Placez-vous ensuite dans le dossier, et demandez à nvm d'utiliser la version qu'il y trouve. Tapez :

```bash
cd ~/byte-layers/node/runtimes && nvm use
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `cd ~/byte-layers/node/runtimes` | se place dans le dossier du lab (*change directory*) |
> | `&&` | lance la commande suivante seulement si la première a réussi |
> | `nvm use` | sans numéro de version, cherche un fichier `.nvmrc` dans le dossier courant et bascule sur sa version |

nvm répond en nommant le fichier qu'il a lu :

```text
Found '/Users/vous/byte-layers/node/runtimes/.nvmrc' with version <24>
Now using node v24.22.3 (npm v11.19.1)
```

Tapez `node --version` : `v24.22.3`. Quelqu'un qui récupère ce dossier n'a qu'à taper `nvm use` (ou `nvm install`, si la version lui manque) pour travailler avec la même version que vous. C'est pour cela que le fichier `.nvmrc` se range avec le code du projet.

```verify
D=~/byte-layers/node/runtimes
[ -f "$D/.nvmrc" ] || { echo "Le fichier .nvmrc n'existe pas dans ~/byte-layers/node/runtimes (vérifiez le point au début du nom, avec ls -a)."; exit 1; }
grep -qxE 'v?24(\..*)?|lts/krypton' "$D/.nvmrc" || { echo ".nvmrc devrait contenir la version 24 (24, v24.22.3 ou lts/krypton) ; il contient : $(cat "$D/.nvmrc")"; exit 1; }
NVM_DIR="${NVM_DIR:-$HOME/.nvm}"
. "$NVM_DIR/nvm.sh"
cd "$D" && nvm use >/dev/null || { echo "nvm use échoue dans le dossier du lab. Lancez nvm install 24."; exit 1; }
V=$(node --version)
case "$V" in
  v24.*) echo "Dans le dossier du lab, nvm use donne Node.js $V." ;;
  *) echo "nvm use donne $V au lieu d'une version 24."; exit 1 ;;
esac
```

````solution
Une seule commande, qui écrit `24` dans le fichier :

```bash
echo 24 > ~/byte-layers/node/runtimes/.nvmrc
```

| Morceau | Rôle |
|---|---|
| `echo 24` | affiche le texte `24` |
| `>` | la redirection : au lieu d'afficher, écrit dans le fichier qui suit (et le remplace s'il existe) |
| `~/byte-layers/node/runtimes/.nvmrc` | le fichier écrit, à la racine du dossier du lab |
````

> 💡 **Remarque.** `nvm use` ne vaut que pour le terminal où vous le tapez : un nouveau terminal reprend la version `default`. Pour changer la version par défaut : `nvm alias default 26`. Le README de nvm montre aussi comment faire lancer `nvm use` automatiquement en entrant dans un dossier qui a un `.nvmrc`.

> 📖 [Le fichier .nvmrc (README de nvm)](https://github.com/nvm-sh/nvm#nvmrc) · [Les versions LTS avec nvm (README de nvm)](https://github.com/nvm-sh/nvm#long-term-support) · [Le calendrier des versions de Node.js (nodejs.org)](https://nodejs.org/en/about/previous-releases) · [Le nouveau calendrier, depuis la 27 (nodejs.org)](https://nodejs.org/en/blog/announcements/evolving-the-nodejs-release-schedule)
