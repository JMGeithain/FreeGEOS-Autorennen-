#!/usr/bin/env python3
"""Programmsymbol von Autorennen: Rennauto mit Hase und Zielflagge. Benutzt die Zeichenfunktionen aus make_sprites.py.

Erzeugt Rennen/rnicon.goh (64x40, 48x30, 32x20, 15x15 - 4 Bit mit Maske),
icon/rennen-64x40.pcx zum Nachbearbeiten im Icon-Editor und icon/vorschau.png.
Aufruf: python3 tools/make_icon.py
Copyright 2026 Johannes Moeller, Syhra - Apache License 2.0"""
from pathlib import Path
from PIL import Image
import numpy as np
import make_sprites as m
from zeichnen import C, EGA

E = [tuple(v/255 for v in c) for c in EGA]
BLACK, RED, LRED, BROWN, LGREY, DGREY, YEL, WHITE, GREEN, LGREEN = (E[i] for i in (0, 4, 12, 6, 7, 8, 14, 15, 2, 10)); BLUE, LCYAN = E[1], E[11]

def auto(g, x, y, s, small=False):
    """Rennauto von der Seite, faehrt nach rechts; Mitte unten bei x, y"""
    p = lambda *q: [(x+a*s, y+b*s) for a, b in q]
    if not small: g.poly(p((-1.55,-.95),(-1.0,-.95),(-1.0,-.82),(-1.55,-.82)), LRED, BLACK, 1); g.poly(p((-1.25,-.8),(-1.2,-.5)), None, BLACK, 1.6, False)
    g.blob(p((-.5,-.6),(-.42,-1.3),(0,-1.5),(.36,-1.3),(.4,-.6)), WHITE, BLACK, 1)          # Hase
    for q in (-.3, .05): g.blob(p((q-.12,-1.3),(q-.32,-2.1),(q-.08,-2.2),(q+.12,-1.4)), WHITE, BLACK, .9)
    g.ell(x+.16*s, y-1.06*s, .1*s, .15*s, BLACK, None)
    g.blob(p((-1.4,-.2),(-1.35,-.62),(-.5,-.68),(.4,-.66),(1.0,-.46),(1.6,-.26),(1.6,-.14)), LRED, BLACK, 1.1)
    if not small: g.poly(p((-1.1,-.42),(.9,-.42)), None, YEL, 1.5, False)
    for q, r in ((-.86,.36),(.92,.3)): g.ell(x+q*s, y-r*s, r*s, r*s, BLACK, BLACK, .8); g.ell(x+q*s, y-r*s, r*s*.42, r*s*.42, LGREY, None)
def flagge(g):
    g.poly([(50,38),(50,2)], None, BLACK, 3, False); g.poly([(50,3),(63,3),(63,18),(50,18)], WHITE, BLACK, 1)
    for i in range(4):
        for j in range(4):
            if (i+j) & 1: g.poly([(50+i*3.2,3+j*3.75),(53.2+i*3.2,3+j*3.75),(53.2+i*3.2,6.75+j*3.75),(50+i*3.2,6.75+j*3.75)], BLACK, None)
def icon(w, h):
    if w == 15: g = C(15, 15, 0, 0, 8); auto(g, 7.4, 13.6, 4.4, True)
    else:
        g = C(64, 40, 0, 0, h/5); g.poly([(2,31),(62,31),(62,39),(2,39)], DGREY, BLACK, 1)
        for q in (8, 24, 40): g.poly([(q,36.4),(q+8,36.4)], None, WHITE, 1.4, False)
        flagge(g); auto(g, 25, 35, 14)
    rgb, al = g.rgba(); d = ((rgb[..., None, :]-np.array(EGA, float)[None, None])**2).sum(3)
    return np.where(al >= .5, d.argmin(2), -1)

def raw(p):
    """unkomprimiertes 4-Bit-Bitmap mit Maske, je Zeile Maske und Punkte"""
    out = []; h, w = p.shape
    for r in p:
        out += [int(''.join('1' if v >= 0 else '0' for v in r[x:x+8]).ljust(8, '0'), 2) for x in range(0, w, 8)]
        v = [max(int(q), 0) for q in r]+[0]*(w & 1); out += [v[i] << 4 | v[i+1] for i in range(0, len(v), 2)]
    return out

root = Path(__file__).resolve().parent.parent
out = ['/* Erzeugt von tools/make_icon.py - Autorennen-Symbol */\n\n']; pics = []
for name, size, style, w, h in (('RennenLargeIconMoniker', 'large', 'icon', 64, 40), ('RennenSmallIconMoniker', 'standard', 'icon', 48, 30),
                                ('RennenTinyIconMoniker', 'tiny', 'icon', 32, 20), ('RennenMiniIconMoniker', 'tiny', 'tool', 15, 15)):
    p = icon(w, h); assert p.shape == (h, w), p.shape; pics.append(p); d = raw(p)
    out.append('@visMoniker %s = {\n    size = %s;\n    style = %s;\n    aspectRatio = normal;\n    color = color4;\n'
               '    cachedSize = %d, %d;\n    gstring {\n\tGSDrawBitmapAtCP(%d),\n\tBitmap(%d, %d, BMC_UNCOMPACTED, (BMF_4BIT | BMT_MASK)),\n'
               '%s,\n\tGSEndString()\n    }\n}\n\n' % (name, size, style, w, h, len(d)+6, w, h,
               ',\n'.join('\t\t'+', '.join('0x%02x' % v for v in d[i:i+16]) for i in range(0, len(d), 16))))
(root/'Rennen/rnicon.goh').write_text(''.join(out), newline='\n')
im = Image.fromarray(np.where(pics[0] < 0, 15, pics[0]).astype(np.uint8), 'P'); im.putpalette(sum(map(list, EGA), [])+[0]*720)
im.save(root/'icon/rennen-64x40.pcx')
sheet = Image.new('RGB', (840, 176), (170, 170, 170)); x = 8
for p in pics:
    a = np.array(EGA, np.uint8)[np.maximum(p, 0)]; a[p < 0] = 170
    i = Image.fromarray(a).resize((p.shape[1]*4, p.shape[0]*4), 0); sheet.paste(i, (x, 8)); x += i.width+20
sheet.crop((0, 0, x, 176)).save(root/'icon/vorschau.png')
