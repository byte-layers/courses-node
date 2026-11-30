---
title: "02 - Installer Node.js avec nvm"
description: "Savoir si Node.js est déjà installé, installer nvm, le gestionnaire de versions de Node.js, puis Node.js 24 avec lui"
---

Pour exécuter les mêmes scripts hors du navigateur, il faut **Node.js**, un programme qui embarque un moteur JavaScript et donne aux scripts accès à la machine. Plutôt que de l'installer directement, vous allez installer d'abord **nvm** (*Node Version Manager*), un petit outil qui installe Node.js, et surtout plusieurs versions côte à côte : un projet ancien peut demander Node.js 22 pendant qu'un autre demande Node.js 24.

## 02.1 - Savoir si Node.js est déjà là

Tapez cette commande dans le terminal ; elle demande sa version à Node.js :

```bash
node --version
```

Deux réponses possibles :

| Le terminal répond | Ce que ça veut dire |
|---|---|
| `zsh: command not found: node` (ou `bash: node: command not found`) | Node.js n'est pas installé : c'est le cas le plus courant, continuez |
| une version, par exemple `v22.18.0` | Node.js est déjà installé, peut-être depuis le site nodejs.org ; installez nvm quand même : il s'installe à côté, et c'est lui qui gérera vos versions |

## 02.2 - Installer nvm

<!-- goal: install -->

nvm s'installe par un script que ses auteurs publient sur GitHub. Cette commande le télécharge et l'exécute ; copiez-la dans le terminal, puis Entrée :

```bash
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.41.0/install.sh | bash
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `curl` | télécharge ce qui se trouve à une adresse web |
> | `-o-` | écrit ce qui est téléchargé sur la sortie du terminal, au lieu d'un fichier |
> | `https://raw.githubusercontent.com/…/v0.41.0/install.sh` | le script d'installation de nvm, version 0.41.0, sur le dépôt officiel `nvm-sh/nvm` |
> | `\|` | le **pipe** : passe ce que produit la commande de gauche à celle de droite |
> | `bash` | exécute le script reçu |

Exécuter un script téléchargé revient à faire confiance à son auteur : ici, le dépôt officiel de nvm, avec un numéro de version précis. Le script copie nvm dans `~/.nvm`, puis ajoute deux lignes au **profil** de votre terminal (`~/.zshrc` sous macOS, `~/.bashrc` sous Linux), le fichier qu'un terminal lit à son ouverture. Il termine par :

```text
=> Close and reopen your terminal to start using nvm or run the following to use it now:
```

Fermez donc **tous vos terminaux**, dont celui nommé **byte_layers** (celui où les boutons ▶ écrivent depuis l'étape 01), et rouvrez-en un : le nouveau lit le profil, et connaît la commande `nvm`. Un terminal resté ouvert ne la connaît pas, et les ▶ suivants échoueraient. Vérifiez-le :

```bash
command -v nvm
```

Le terminal répond `nvm`.

> ⚠️ **Si le terminal répond `nvm: command not found`.**
> - *Symptôme :* après avoir rouvert le terminal, `command -v nvm` ne répond rien, ou `nvm` est inconnu.
> - *Cause :* sous macOS, le fichier `~/.zshrc` n'existe pas toujours ; le script n'a alors trouvé aucun profil où écrire, et l'a dit dans ses dernières lignes (`Profile not found`).
> - *Correctif :* créez le fichier avec `touch ~/.zshrc`, relancez la commande d'installation, puis rouvrez le terminal.

```acknowledge
command -v nvm répond nvm
```

> 📖 [Installer nvm : le script d'installation (README de nvm)](https://github.com/nvm-sh/nvm#install--update-script) · [Les problèmes d'installation sous macOS (README de nvm)](https://github.com/nvm-sh/nvm#troubleshooting-on-macos)

## 02.3 - Installer Node.js 24

<!-- goal: install, run -->

Les cours Node.js de byte_layers utilisent **Node.js 24**. 🚧 **À taper** : demandez-le à nvm, avec sa commande `install` suivie de la version majeure. Il télécharge la dernière version 24 depuis nodejs.org, vérifie le fichier, et l'installe dans `~/.nvm`. Tapez-la vous-même dans le terminal rouvert en 02.2 :

```bash
nvm install 24
```

Le téléchargement prend quelques secondes. La fin de la sortie ressemble à ceci, avec un numéro de version peut-être plus récent :

```text
Downloading and installing node v24.22.3...
Checksums matched!
Now using node v24.22.3 (npm v11.19.1)
Creating default alias: default -> 24 (-> v24.22.3)
```

`Checksums matched!` : le fichier téléchargé est bien celui que publie nodejs.org. `default -> 24` : c'est la version par défaut, celle que chaque nouveau terminal utilisera. Node.js arrive avec **npm**, l'outil qui installe des paquets de code, que les cours suivants utilisent. Le contrôle suivant demande à nvm si une version 24 est installée :

```verify
NVM_DIR="${NVM_DIR:-$HOME/.nvm}"
[ -s "$NVM_DIR/nvm.sh" ] || { echo "nvm n'est pas installé : refaites la section 02.2."; exit 1; }
. "$NVM_DIR/nvm.sh"
V=$(nvm version 24)
if [ "$V" = "N/A" ]; then
  echo "Node.js 24 n'est pas installé. Lancez nvm install 24."
  exit 1
fi
echo "Node.js $V est installé."
```

````solution
```bash
nvm install 24
```
````

Demandez maintenant sa version à Node.js :

```exec
node --version
```

Le terminal répond `v24.22.3`, ou une version 24 plus récente. Le numéro se lit en trois parties : **24** est la version **majeure** (celle qui peut changer le fonctionnement), **22** la mineure (des ajouts), **3** le correctif.


> 📖 [Utiliser nvm : installer une version (README de nvm)](https://github.com/nvm-sh/nvm#usage)
