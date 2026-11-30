---
title: "05 - Comparer les deux versions"
description: "Mettre les deux versions côte à côte : lignes de code, emprunts importés, poids de node_modules et paquets installés, puis décider ce que chaque bibliothèque a valu."
---

Les deux versions font le même travail. Reste à les mesurer, sur ce qu'on gagne et sur ce qu'on paie, avec des commandes plutôt qu'une impression.

## 05.1 - Mesurer ce qu'on gagne et ce qu'on paie

<!-- goal: run, observe -->

D'abord, le code : `wc -l` compte les lignes de chaque fichier.

```exec
cd ~/byte-layers/node/csv-import-libs && wc -l import-main.mjs import.mjs loans.mjs
```

Le terminal donne une ligne par fichier, puis le total :

```text
      97 import-main.mjs
      60 import.mjs
      51 loans.mjs
     208 total
```

Ensuite, les emprunts. Les deux JSON sont dans le dossier du lab : `ref.json`, écrit à l'étape 01 par la version à la main, et `loans.json`, écrit à l'étape 04 par la vôtre.

🚧 **À écrire** : trouvez les titres que seule une des deux versions importe. Gardez les lignes des titres de chaque JSON avec **`grep`**, chacune dans un fichier, puis comparez ces deux fichiers avec **`diff`**, et enregistrez la sortie de `diff` dans `~/byte-layers/node/csv-import-libs/compare.txt`.

📖 [`diff` : lire sa sortie, `a` pour ajouté, `<` et `>` (manuel GNU)](https://www.gnu.org/software/diffutils/manual/html_node/Detailed-Normal.html) · [`grep` (manuel GNU)](https://www.gnu.org/software/grep/manual/grep.html#Invoking)

```hint
`grep '"title"' ref.json > titles-ref.txt` garde les lignes qui contiennent `"title"`. Faites de même pour `loans.json`, puis `diff titles-ref.txt titles-new.txt > compare.txt`.
```

Le contrôle lit `compare.txt` et y cherche le titre qui sépare les deux versions.

```verify
cd ~/byte-layers/node/csv-import-libs 2>/dev/null && [ -f ref.json ] && [ -f loans.json ] || { echo "Il faut ref.json (étape 01.3) et loans.json (étape 04.2) dans ~/byte-layers/node/csv-import-libs."; exit 1; }
[ -s compare.txt ] || { echo "compare.txt est absent ou vide : enregistrez la sortie de diff avec > compare.txt."; exit 1; }
grep -q "^> .*Le Seigneur des anneaux, tome 1" compare.txt || { echo "compare.txt doit montrer, marqué par >, le titre que seule votre version importe."; exit 1; }
[ "$(grep -c '^[<>]' compare.txt)" -eq 1 ] || { echo "compare.txt doit contenir une seule ligne différente : comparez les titres de ref.json (en premier) et de loans.json."; exit 1; }
echo "Une seule différence entre les deux versions : Le Seigneur des anneaux, lu par csv-parse."
```

````solution
Trois commandes, depuis le dossier du lab : deux `grep`, puis `diff`, dont la sortie va dans `compare.txt`.

```bash
cd ~/byte-layers/node/csv-import-libs && grep '"title"' ref.json > titles-ref.txt && grep '"title"' loans.json > titles-new.txt && diff titles-ref.txt titles-new.txt > compare.txt; cat compare.txt
```
````

Le fichier `compare.txt` contient un seul titre, en plus dans votre version :

```text
4a5
>     "title": "Le Seigneur des anneaux, tome 1",
```

`4a5` se lit : après la ligne 4 du premier fichier, ajouter la ligne 5 du second. `diff` rend le code 1 quand il trouve une différence ; c'est pourquoi la commande de la solution se termine par `; cat` plutôt que `&& cat`.

Enfin, ce qu'on paie : la place des bibliothèques sur le disque, puis l'arbre des paquets installés.

```exec
cd ~/byte-layers/node/csv-import-libs && du -sh node_modules && npm ls --all
```

`du -sh` donne la taille du dossier, `npm ls --all` les paquets installés, dépendances des dépendances comprises :

```text
1.8M	node_modules
csv-import-libs@1.0.0 /Users/vous/byte-layers/node/csv-import-libs
├── commander@15.1.0
└── csv-parse@7.0.3
```

Ni commander ni csv-parse n'apporte d'autre paquet : pas de **dépendance transitive**. Ce n'est pas le cas de toutes les bibliothèques : yargs, qui fait le même travail que commander, s'installe avec 14 autres paquets.

## 05.2 - Ce que chaque bibliothèque a valu

<!-- goal: observe -->

Les mesures, réunies :

| | À la main | Avec les bibliothèques |
|---|---|---|
| lignes de l'outil (sans `loans.mjs`) | 97 | 60 |
| emprunts importés | 9 | 10 : la ligne entre guillemets est lue |
| aide et erreurs d'usage | écrites à la main, en français | écrites par commander, en anglais |
| CSV mal formé (guillemets non fermés) | ligne rejetée pour une « date illisible », un message qui égare | refusé avec la vraie cause : `Quote Not Closed` |
| ce qu'il faut installer | Node | Node, puis `npm install` : 2 paquets, 1,8 Mo |

Les deux bibliothèques ne valent pas la même chose. **csv-parse** corrige un défaut : écrite à la main, la lecture des CSV était fausse sur un cas réel, et la rendre juste (guillemets, guillemets doublés, retours à la ligne dans un champ) demanderait bien plus que 30 lignes. **commander** fait gagner une trentaine de lignes justes, et les remplace par des messages dans une autre langue que celle de l'outil : pour trois options, `util.parseArgs` suffisait. Le choix tient à cette question : **écrit à la main, ce code serait-il faux dans des cas que je ne vois pas ?** Pour le CSV, oui ; pour trois options, non.

## Récap

- Une bibliothèque s'installe avec **`npm install <nom>`**, notée dans les `dependencies` de `package.json`, son code dans `node_modules/` et ses versions exactes dans `package-lock.json`.
- **commander** part d'une description de l'outil, avec `argument`, `Option`, `choices` et `default`, et en déduit l'aide, les erreurs d'usage et le code 1 ; ses messages sont en anglais.
- **csv-parse** lit le format CSV en entier : `bom`, `delimiter`, `columns`, `trim`, `skip_empty_lines` et `info` remplacent le découpage à la main, et les champs entre guillemets sont lus.
- Une dépendance se juge sur des mesures : ce qu'elle corrige ou fait gagner, contre ce qu'elle installe et ce qu'elle impose.

Pour un outil qui parle à une API publique, poliment, avec un cache : [Enrichir une liste de livres avec l'API d'Open Library](https://byte-layers.com/fr/labs/openlibrary-cli).

## Nettoyage

Ce bloc supprime le dossier du lab, `node_modules` compris, et les fichiers que les contrôles ont écrits dans `/tmp`.

```exec
rm -rf ~/byte-layers/node/csv-import-libs /tmp/csv-libs-*
```
