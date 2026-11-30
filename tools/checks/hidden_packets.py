"""Repère, dans les scènes, les liens et paquets cachés sous un plateau.

Le moteur peint liens et paquets sous les entités. Un trajet entre un bloc posé sur un plateau (`in: <layer>`) et une
entité hors de ce plateau traverse donc le plateau en passant dessous : on ne le voit pas arriver.
Usage : python3 tools/checks/hidden_packets.py <fichier.scene.json>...   (code 1 s'il en trouve)
"""
import json, sys

def refs(step):
    for l in step.get("links", []):
        yield "lien", l.get("path") or [l["from"], l["to"]]
    for a in step.get("script", []):
        if a.get("do") == "send":
            yield "paquet", a["path"]
        if a.get("do") == "scene":
            for l in a.get("link", []):
                yield "lien", l.get("path") or [l["from"], l["to"]]

bad = 0
for f in sys.argv[1:]:
    les = json.load(open(f))
    ents = {e["id"]: e for e in les["entities"]}
    def host(i):
        e = ents.get(i.split(":")[0], {})
        p = e.get("in")
        return p if p and ents.get(p, {}).get("kind") == "layer" else None
    for st in les["steps"]:
        for what, path in refs(st):
            for a, b in zip(path, path[1:]):
                ha, hb = host(a), host(b)
                if (ha or hb) and ha != hb and a.split(":")[0] != hb and b.split(":")[0] != ha:
                    print(f"{f}: étape {st['id']}: {what} {a} → {b} passe sous le plateau {ha or hb}")
                    bad += 1
print(f"{bad} trajet(s) caché(s)")
sys.exit(1 if bad else 0)
