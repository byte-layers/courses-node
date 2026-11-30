"""Repère les phrases qui annoncent une scène : la ligne avant un bloc ```scene finit par « : ».

En lecture théâtre, la scène part sur le plateau : la phrase qui l'annonce est suivie directement du paragraphe
d'après, et l'annonce tombe dans le vide (retour de Boris, 2026-11-30). La phrase avant une scène doit se lire seule.
Usage : python3 tools/checks/scene_lead_in.py <fichier.md>...   (code 1 s'il en trouve)
"""
import sys

bad = 0
for f in sys.argv[1:]:
    lines = open(f, encoding="utf-8").read().split("\n")
    for i, l in enumerate(lines):
        if l.strip().startswith("```scene"):
            j = i - 1
            while j >= 0 and not lines[j].strip():
                j -= 1
            if j >= 0 and lines[j].rstrip().endswith(":"):
                print(f"{f}:{j + 1}: {lines[j].strip()[-90:]}")
                bad += 1
print(f"{bad} annonce(s) de scène")
sys.exit(1 if bad else 0)
