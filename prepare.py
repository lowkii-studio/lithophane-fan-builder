# SPDX-License-Identifier: GPL-3.0-or-later
"""Liest die Original-3MF (Standard: fan01.3mf) und erzeugt daraus lokal
  blades.json       Drehpunkt (Mitte des Lochs), Spitze und Laenge je Klinge
  faecher-maske.png Umriss des aufgeklappten Faechers (2 px/mm, Drehpunkt in der Mitte)
Beides wird nicht ins Repo eingecheckt (abgeleitet vom Fremdmodell).  Aufruf: python3 prepare.py [fan01.3mf]"""
import re, sys, json, zipfile, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

SC, R = 4, 260  # Aufloesung der Rasterung (px/mm) und Radius der Maske (mm)
z = zipfile.ZipFile(sys.argv[1] if len(sys.argv) > 1 else 'fan01.3mf')
blades, canvas = {}, Image.new('L', (2 * R * SC, 2 * R * SC), 0); cd = ImageDraw.Draw(canvas)
for name in sorted(z.namelist()):
    m = re.fullmatch(r'3D/Objects/object_(\d+)\.model', name)
    if not m: continue
    t = z.read(name).decode()
    V = np.array(re.findall(r'<vertex x="([-\d.e]+)" y="([-\d.e]+)" z="([-\d.e]+)"', t), float)
    T = np.array(re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', t), int)
    if not len(V) or np.ptp(V[:, 2]) > 30: continue  # Stifte sind ueber 30 mm hoch, Klingen nicht
    xy = V[:, :2]; mn = xy.min(0) - 2; W, H = ((xy.max(0) + 2 - mn) * SC).astype(int)
    im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im)
    for tri in T: d.polygon([tuple((xy[i] - mn) * SC) for i in tri], fill=255)
    mask = np.array(im) > 0; lab, k = ndi.label(~mask); best = None
    for i in range(1, k + 1):  # groesste vollstaendig eingeschlossene Luecke = Drehloch
        h = lab == i
        if h[0].any() or h[-1].any() or h[:, 0].any() or h[:, -1].any(): continue
        if best is None or h.sum() > best.sum(): best = h
    if best is None: sys.exit(f'{name}: kein Drehloch gefunden')
    c = np.array(ndi.center_of_mass(best))[::-1] / SC + mn; r = float(np.sqrt(best.sum() / np.pi) / SC)
    ys, xs = np.nonzero(mask); P = np.c_[xs, ys] / SC + mn; dist = np.hypot(*(P - c).T)
    blades[m.group(1)] = dict(hole=c.tolist(), r=r, tip=P[dist.argmax()].tolist(), len=float(dist.max()), verts=len(V))
    p = (xy - c) * SC  # Klinge mit Loch im Ursprung in die Faechermaske zeichnen (Koordinaten sind schon die des aufgeklappten Faechers)
    px = np.c_[R * SC + p[:, 0], R * SC - p[:, 1]]
    for tri in T: cd.polygon([tuple(px[i]) for i in tri], fill=255)
if not blades: sys.exit('keine Klingen gefunden - ist das die Original-3MF?')
json.dump(blades, open('blades.json', 'w'))
a = np.zeros((2 * R * SC, 2 * R * SC, 4), np.uint8); a[..., :3] = 255; a[..., 3] = np.array(canvas)
Image.fromarray(a).resize((R * 4, R * 4), Image.LANCZOS).save('faecher-maske.png')
print(f'{len(blades)} Klingen -> blades.json, faecher-maske.png')
