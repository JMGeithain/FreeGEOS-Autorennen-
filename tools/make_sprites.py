#!/usr/bin/env python3
"""Zeichnet die Bilder von Autorennen (Rennautos, Tiere, Landschaft) und
schreibt Rennen/rnsprite.goh sowie die Liste der Bloecke in rennen.gp.

Alle Bilder benutzen eine eigene Palette aus 16 Reihen zu 16 Helligkeiten:
Farbe = 16 * Reihe + Helligkeit. Schatten und Licht sind damit einfach ein paar
Stufen weniger oder mehr. Fuer Bildschirme mit 256 oder 16 Farben stehen
Umrechnungstabellen dabei. Die Rennautos rechnet tools/autos.c.

Aufruf: python3 tools/make_sprites.py    (braucht numpy, pillow, cairocffi, gcc)
Copyright 2026 Johannes Moeller, Syhra - Apache License 2.0"""
import subprocess, tempfile
from pathlib import Path
from PIL import Image
from zeichnen import *

SCALES = (8, 10, 13, 16)                   # Massstab: z/20 Punkte je Meter

# ------------------------------------------------------------- Die Palette
# je Reihe: dunkel, mittel, hell
RAMPS = [('000000','7f7f7f','ffffff'),    # 0 grau
         ('24262e','6c707c','b8bcc4'),    # 1 Asphalt
         ('4c0a12','dc3038','ffb0a4'),    # 2 rot
         ('5a2406','f08420','ffdca0'),    # 3 orange
         ('5c4004','f4c820','fff8b0'),    # 4 gelb  
         ('0c3c18','3cb04c','c8f4a4'),    # 5 gruen
         ('0c1c5c','3474dc','b4dcff'),    # 6 blau 
         ('34104c','9c50c8','f0ccff'),    # 7 violett   |
         ('4a4650','d8d2c8','ffffff'),    # 8 weiss    /
         ('1c0e08','84543a','ecc49c'),    # 9 Holz, Umriss
         ('0c3444','4cb0c8','e4fcff'),    # 10 Glas
         ('1c5420','64b040','c4e878'),    # 11 Gras
         ('8c6c3c','e4c88c','fff4d0'),    # 12 Sand
         ('08281e','2c7444','8ccc80'),    # 13 Laub
         ('7088b4','d4e2f4','ffffff'),    # 14 Schnee
         ('54143c','e868a0','ffd4e8')]    # 15 rosa
def ramps():
    p = []
    for r in RAMPS:
        a, b, c = (np.array(hexc(h))*255 for h in r)
        for i in range(16): t = i/15; p.append(a+(b-a)*t*2 if t < .5 else b+(c-b)*(t*2-1))
    return np.round(np.array(p)).astype(int)
PAL = ramps()
def topal(rgb):
    v = rgb.reshape(-1, 3); wt = np.array([.8, 1.1, .7]); u, inv = np.unique(np.round(v).astype(int), axis=0, return_inverse=True)
    d = (((u[:, None]-PAL[None])*wt)**2).sum(2); return d.argmin(1)[inv.reshape(-1)].reshape(rgb.shape[:2])

WHT, BLK = hexc("fff8ee"), hexc("2c2830")
RED, GELB, BLAU, ROSA, GRUEN = hexc('dc3038'), hexc('f4c820'), hexc('3474dc'), hexc('e868a0'), hexc('3cb04c')

# ---------------------------------------------------------- Die sechs Fahrer
def kopf(z, k):
    """Gesicht von vorn mit Rennhelmriemen; Bezugspunkt Mitte. 0 Hase, 1 Frosch, 2 Schwein, 3 Baer, 4 Katze, 5 Huhn"""
    g = C(48, 52, 24, 28, z); x, y = 24, 31; L = [hexc(c) for c in ('dc3038','f4c820','3474dc','3cb04c','9c50c8','e868a0')][k]
    F = [hexc(c) for c in ('f2ece4','64b040','f08cb8','8c5c3c','f09c3c','fffdf6')][k]
    g.blob([(6,51),(11,44),(24,41),(37,44),(42,51)], L, OUT, 1.4); g.poly([(21,42),(27,42),(26,51),(22,51)], WHT, None)      # Rennanzug
    if k == 0:
        for s in (-1, 1): g.blob([(x+s*4,20),(x+s*5,6),(x+s*9,1.5),(x+s*13,6),(x+s*12,20)], F, OUT, 1.4); g.blob([(x+s*7,18),(x+s*8,8),(x+s*9.4,5),(x+s*10.4,9),(x+s*9.6,18)], hexc('ffb0c8'), None)
    if k == 1:
        for s in (-1, 1): g.ell(x+s*10, 16, 8, 8, F, OUT, 1.4)
    if k == 2:
        for s in (-1, 1): g.blob([(x+s*6,17),(x+s*16,9),(x+s*19,20),(x+s*14,24)], hexc('d8608c'), OUT, 1.4)
    if k == 3:
        for s in (-1, 1): g.ell(x+s*13, 17, 6.2, 6.2, F, OUT, 1.4); g.ell(x+s*13, 17.5, 3.4, 3.4, hexc('e4c08c'), None)
    if k == 4:
        for s in (-1, 1): g.poly([(x+s*5,18),(x+s*17,6),(x+s*18,25)], F, OUT, 1.4); g.poly([(x+s*10,17),(x+s*15.4,11),(x+s*16,21)], hexc('ffb0c8'), None)
    if k == 5: [g.ell(a, b, 4.6, 5.6, RED, OUT, 1.2) for a, b in ((17.6,13),(30.4,13),(24,10))]
    g.ell(x, y, 17.5, 15.5, F, OUT, 1.5)
    if k == 4: [g.poly([(x+q,16.4),(x+q*.7,22)], None, hexc('b06018'), 2, False) for q in (-6, 0, 6)]; [g.poly([(x+s*17,33+q),(x+s*11,34+q*.5)], None, hexc('b06018'), 1.6, False) for s in (-1, 1) for q in (-3, 2)]
    ey = 16 if k == 1 else 28; ex = 10 if k == 1 else 7
    for s in (-1, 1):
        g.ell(x+s*ex, ey, 4.9, 5.6, (1,1,1), OUT, .8); g.ell(x+s*(ex-1), ey+.7, 2.9, 3.6, hexc('140c10'), None); g.ell(x+s*(ex-1)-1, ey-.8, 1.1, 1.2, (1,1,1), None)
        g.ell(x+s*12.6, 36, 2.8, 1.9, hexc('ffa8a8') if k != 1 else hexc('98d868'), None)
    if k == 0: g.ell(x, 35, 2.4, 1.8, ROSA, OUT, .7); g.poly([(x-2.4,38.6),(x+2.4,38.6),(x+2.2,43),(x-2.2,43)], (1,1,1), OUT, .8); g.blob([(x-6,37.6),(x-3,39.4),(x,37),(x+3,39.4),(x+6,37.6)], None, OUT, 1.2, False)
    if k == 1: g.blob([(x-11,34),(x-6,39),(x,40.4),(x+6,39),(x+11,34)], None, OUT, 1.8, False); [g.ell(x+s*2, 30, .9, 1, OUT, None) for s in (-1, 1)]
    if k == 2: g.ell(x, 36, 7, 5, hexc('ffb4d0'), OUT, 1.1); [g.ell(x+s*2.5, 36, 1.3, 2, hexc('8c3058'), None) for s in (-1, 1)]; g.blob([(x-4,42.4),(x,43.8),(x+4,42.4)], None, OUT, 1.1, False)
    if k == 3: g.ell(x, 37.4, 7.6, 6, hexc('ecd0a0'), OUT, 1); g.ell(x, 34.4, 3, 2.1, hexc('241814'), None); g.blob([(x-4,39),(x-2,40.6),(x,38.6),(x+2,40.6),(x+4,39)], None, OUT, 1.1, False)
    if k == 4: g.ell(x-2.7, 38, 3.8, 3, (1,1,1), None); g.ell(x+2.7, 38, 3.8, 3, (1,1,1), None); g.ell(x, 35.4, 1.9, 1.4, ROSA, OUT, .5); g.blob([(x-5,38.6),(x-2.4,40.6),(x,37.4),(x+2.4,40.6),(x+5,38.6)], None, OUT, 1.1, False)
    if k == 5: g.ell(x, 42, 2.6, 3.6, RED, OUT, 1); g.poly([(x-5,34),(x+5,34),(x,40.5)], hexc('f0a020'), OUT, 1.1)
    return g

# ------------------------------------------------- Elli Elster, die Reporterin
def elster(z, pose):
    """Bezugspunkt: Fuesse. REDE/STILL mit Mikrofon, JUBEL0/1 Fluegel hoch, SCHRECK Fluegel vor den Augen"""
    g = C(84, 84, 42, 80, z); x = 42; K, KL, W = hexc('283048'), hexc('4868a8'), hexc('fff8ee'); up = 3 if pose == 'JUBEL1' else 0
    for s in (-1, 1): g.poly([(x+s*6,66),(x+s*7,78)], None, OUT, 3, False); g.poly([(x+s*2,79),(x+s*7,76.5),(x+s*13,79)], None, hexc('f08420'), 2.6, False)
    y = -up; g.blob([(x+12,56+y),(x+30,70+y),(x+34,76+y),(x+22,74+y),(x+6,66+y)], KL, OUT, 1.3)                          # Schwanz
    g.blob([(x-13,36+y),(x,32+y),(x+13,36+y),(x+18,54+y),(x+11,67+y),(x-11,67+y),(x-18,54+y)], K, OUT, 1.4)
    g.blob([(x-8,44+y),(x+8,44+y),(x+12,56+y),(x+6,66+y),(x-6,66+y),(x-12,56+y)], W, None)
    def wing(s, pts): g.blob([(x+s*a, b+y) for a, b in pts], K, OUT, 1.3); g.blob([(x+s*(a*.6+pts[2][0]*.4), b*.6+pts[2][1]*.4+y) for a, b in pts], KL, None)
    if pose[:5] == 'JUBEL':
        for s in (-1, 1): wing(s, [(13,40),(22,24),(34,8 if not up else 12),(33,24),(26,40),(16,50)])
    elif pose in ('REDE', 'STILL'):
        wing(1, [(14,40),(21,46),(23,58),(17,64),(13,54)]); wing(-1, [(13,40),(24,44),(27,38),(29,43),(24,54),(14,54)])
        g.poly([(x-27,46),(x-22,32)], None, OUT, 5, False); g.poly([(x-27,46),(x-22,32)], None, hexc('8c8c98'), 3, False); g.ell(x-21, 28.4, 4.6, 5.2, hexc('5c5c68'), OUT, 1.2); g.ell(x-22.4, 26.6, 1.6, 1.8, hexc('c8c8d4'), None)
    if pose == 'SCHRECK': [wing(s, [(13,42),(22,34),(17,17),(5,18),(6,27),(12,38)]) for s in (1,)]
    g.ell(x, 23+y, 16.5, 15, K, OUT, 1.4); g.blob([(x-9,12+y),(x-3,10+y),(x-5,14+y),(x-11,18+y)], KL, None)
    if pose != 'SCHRECK' or 1:
        for s in (-1, 1):
            if pose[:5] == 'JUBEL': g.ell(x+s*6.6, 21+y, 5.4, 6, (1,1,1), None); g.blob([(x+s*6.6-3.4,22.4+y),(x+s*6.6,18.4+y),(x+s*6.6+3.4,22.4+y)], None, OUT, 1.9, False)
            else: r = 6.6 if pose == 'SCHRECK' else 5.6; g.ell(x+s*6.6, 21+y, r, r+.6, (1,1,1), OUT, .6); q = 1.8 if pose == 'SCHRECK' else 3; g.ell(x+s*5.6, 21.6+y, q, q*1.2, hexc('140c10'), None); g.ell(x+s*5.6-1, 20.2+y, 1, 1, (1,1,1), None)
    if pose == 'STILL': g.poly([(x-5,28+y),(x+5,28+y),(x,36+y)], hexc('f0a020'), OUT, 1.2)
    else: g.poly([(x-5.4,34+y),(x+5.4,34+y),(x,40+y)], hexc('c87010'), OUT, 1.1); g.poly([(x-6,27+y),(x+6,27+y),(x+5,33+y),(x-5,33+y)], hexc('f0a020'), OUT, 1.2)
    g.blob([(x-17,20+y),(x-15,8+y),(x,3.4+y),(x+15,8+y),(x+17,20+y)], None, OUT, 4.6, False); g.blob([(x-17,20+y),(x-15,8+y),(x,3.4+y),(x+15,8+y),(x+17,20+y)], None, RED, 2.8, False)
    for s in (-1, 1): g.ell(x+s*17, 23+y, 4.4, 6, RED, OUT, 1.2)
    return g

# ---------------------------------------------------------- Rund um die Strecke
def tribuene(z, t):
    """Bezugspunkt unten Mitte; t = 0, 1: die Zuschauer huepfen abwechselnd"""
    g = C(94, 56, 47, 52, z); rng = np.random.default_rng(4)
    for i in range(13): g.poly([(3+i*6.8,9),(9.8+i*6.8,9),(9.2+i*6.8,16),(6.4+i*6.8,18.6),(3.4+i*6.8,16)], (RED, (1,1,1))[i & 1], OUT, .9)
    g.poly([(2,3),(92,3),(92,10),(2,10)], hexc('b82028'), OUT, 1.2)
    g.poly([(5,17),(89,17),(89,40),(5,40)], hexc('6c4428'), OUT, 1.2)
    F = [hexc(c) for c in ('f2ece4','64b040','f08cb8','8c5c3c','f09c3c','a8a8b4','f4c820','c87848')]
    for r in range(2):
        for i in range(8 if r else 7):
            k = (i*3+r*2) % 8; q = 10+i*10.4+(0 if r else 5); hop = 3.4 if (i+r+t) & 1 else 0; y = 24+r*12-hop
            if hop and (i*5+r) % 3 == 0: [g.poly([(q+s*3,y+5),(q+s*6,y-5)], None, OUT, 3, False) or g.poly([(q+s*3,y+5),(q+s*6,y-5)], None, F[k], 1.8, False) for s in (-1, 1)]
            g.blob([(q-4.6,y+11),(q-4,y+5),(q,y+3.4),(q+4,y+5),(q+4.6,y+11)], [RED,GELB,BLAU,GRUEN,ROSA][(i+r*2) % 5], OUT, .8)
            for s in (-1, 1): g.ell(q+s*3, y-4, 1.9, 2.4 if k & 1 else 3.2, F[k], OUT, .8)
            g.ell(q, y, 4.6, 4.3, F[k], OUT, .9)
            for s in (-1, 1): g.ell(q+s*1.7, y-.5, .85, 1.1, OUT, None)
            if hop: g.ell(q, y+2, 1.4, 1.2, hexc('8c2030'), None)
            else: g.poly([(q-1.2,y+1.8),(q+1.2,y+1.8)], None, OUT, .8, False)
        g.poly([(3,33.6+r*12),(91,33.6+r*12),(91,40+r*12),(3,40+r*12)], hexc('b07848'), OUT, 1); g.poly([(4,34.6+r*12),(90,34.6+r*12)], None, hexc('d8a878'), 1, False)
    return g
def flagge(z, t):
    """karierte Zielflagge; Bezugspunkt: Fuss der Stange"""
    g = C(30, 44, 5, 41, z); w = (lambda x: 1.8*math.sin(x*.32+t*math.pi)); g.poly([(5,41),(5,3)], None, OUT, 3.2, False); g.poly([(5,41),(5,3)], None, hexc('d8c8a0'), 1.6, False)
    top = [(5+x, 4+w(x)) for x in range(0, 23, 2)]; bot = [(5+x, 21+w(x)) for x in range(22, -1, -2)]; g.poly(top+bot, (1,1,1), OUT, 1.3)
    for i in range(5):
        for j in range(4):
            if (i+j) & 1: a, b = 5+i*4.4, 5+(i+1)*4.4; g.poly([(a,4+w(a-5)+j*4.25),(b,4+w(b-5)+j*4.25),(b,8.25+w(b-5)+j*4.25),(a,8.25+w(a-5)+j*4.25)], hexc('181418'), None)
    return g
def teich(z, k):
    """0 Teich mit Ente, 1 Wasserbecken mit Quietscheente, 2 Eisloch mit Robbe, 3 Kakaosee mit Keks"""
    g = C(72, 44, 36, 38, z); c = [('c8a060','3c8cc8','8cd0f0'),('f4e4b8','38b0d0','a8f0f8'),('ffffff','3c80b8','90c4ec'),('ffd4e8','6c4028','a87850')][k]
    p = [(4,24),(12,12),(28,9),(44,10),(62,14),(68,24),(60,34),(40,38),(18,36)]; g.blob(p, hexc(c[0]), OUT, 1.2); q = [(36+(a-36)*.88, 24+(b-24)*.82) for a, b in p]; g.blob(q, hexc(c[1]), None)
    for a, b, l in ((14,20,10),(46,30,12),(50,17,9)): g.poly([(a,b),(a+l,b)], None, hexc(c[2]), 1.5, False)
    if k < 2:
        y = hexc('f4c820'); g.blob([(24,24),(20,19),(28,21),(36,19),(41,24),(36,29),(28,29)], y if k else (1,1,1), OUT, 1.1); g.ell(38, 15.5, 5.4, 5, y if k else hexc('2c7444'), OUT, 1.1); g.poly([(42.6,14.6),(48,16.4),(42.6,18.2)], hexc('f08420'), OUT, .9); g.ell(39.4, 14.6, 1, 1.3, OUT, None)
    elif k == 2:
        g.blob([(27,30),(27,18),(35,11),(43,18),(43,30)], hexc('8c94a4'), OUT, 1.2); g.ell(35, 22.4, 4.6, 3.3, hexc('d8dce4'), None); g.ell(35, 20.6, 1.6, 1.2, OUT, None); [g.ell(35+s*4, 17, 1.2, 1.6, OUT, None) for s in (-1, 1)]; g.poly([(26,30),(44,30)], None, hexc(c[2]), 2, False)
    else:
        g.ell(35, 22, 11, 9, hexc('d8a060'), OUT, 1.2); [g.ell(a, b, 1.7, 1.5, hexc('4c2814'), None) for a, b in ((30,19),(37,17),(41,23),(33,26),(35,21.6))]
    return g
def suess(z, k):
    """Zuckerland: 0 Lutscherbaum, 1 Gummibaer, 2 Toertchen, 3 Zuckerstange; Bezugspunkt unten"""
    if k == 0:
        g = C(48, 74, 24, 70, z); g.poly([(24,70),(24,34)], None, OUT, 6.4, False); g.poly([(24,70),(24,34)], None, WHT, 4, False); g.ell(24, 23, 21, 21, ROSA, OUT, 1.5)
        for i in range(3):
            a0 = math.tau*i/3; p = [(24+(2+r*1.13)*math.cos(a0+r*.24), 23+(2+r*1.13)*math.sin(a0+r*.24)) for r in range(0, 17)]; g.blob(p, None, ((1,1,1), hexc('f4c820'), (1,1,1))[i], 3.2, False)
        g.blob([(16,53),(24,49),(32,53),(28,57),(24,51.6),(20,57)], RED, OUT, 1); return g
    if k == 1:
        g = C(24, 32, 12, 29, z); c, l = GRUEN, hexc('98e890')
        for s in (-1, 1): g.ell(12+s*5, 5.4, 3, 3, c, OUT, 1); g.ell(12+s*6.8, 17, 3, 4, c, OUT, 1); g.ell(12+s*4.6, 26, 4, 3.4, c, OUT, 1)
        g.ell(12, 19.4, 7, 7.4, c, OUT, 1); g.ell(12, 9, 6.8, 6, c, OUT, 1); g.ell(12, 20, 4.4, 5, l, None)
        for s in (-1, 1): g.ell(12+s*2.6, 8, 1, 1.3, OUT, None)
        g.ell(12, 10.8, 1.6, 1.1, OUT, None); return g
    if k == 2:
        g = C(30, 34, 15, 31, z); g.poly([(6,18),(24,18),(21.6,31),(8.4,31)], hexc('3474dc'), OUT, 1.2)
        for q in (10, 14, 18, 21): g.poly([(q,19),(q*.86+2.1,30)], None, hexc('b4dcff'), 1, False)
        g.blob([(3,18),(4,12),(9,10),(11,6),(15,4.6),(19,6),(21,10),(26,12),(27,18),(15,20)], hexc('ffd4e8'), OUT, 1.2); g.ell(15, 4.6, 3.2, 3.2, RED, OUT, 1)
        for a, b, c in ((9,14,'f4c820'),(15,12,'3cb04c'),(21,15,'9c50c8'),(13,16.4,'dc3038')): g.ell(a, b, 1.1, 1.1, hexc(c), None)
        return g
    g = C(24, 40, 12, 37, z); p = [(9,37),(9,14),(10,7),(15,5),(19.6,9),(19.4,14)]; g.blob(p, None, OUT, 7.2, False); g.blob(p, None, WHT, 5, False)
    for y in (33, 26, 19, 12): g.poly([(7,y+1.6),(11,y-1.8)], None, RED, 2.6, False)
    g.poly([(13,4),(14.6,8)], None, RED, 2.4, False); g.poly([(17,11.6),(21.6,11)], None, RED, 2.4, False); return g
def tier(z, k, t):
    """laeuft nach rechts ueber die Strasse; Bezugspunkt Mitte unten. 0 Kuh, 1 Krabbe, 2 Pinguin, 3 Lebkuchenmann"""
    d = 2.4 if t else -2.4
    if k == 0:
        g = C(54, 44, 26, 40, z)
        for x, s in ((14,1),(20,-1),(33,1),(39,-1)): g.poly([(x-2.4,26),(x+2.4,26),(x+2+s*d,39),(x-2+s*d,39)], (1,1,1), OUT, 1.1); g.poly([(x-2+s*d,36.4),(x+2+s*d,36.4),(x+2+s*d,39.4),(x-2+s*d,39.4)], BLK, None)
        g.blob([(9,17),(3,20),(4,29)], None, OUT, 2, False); g.ell(4, 30, 1.8, 2.6, BLK, None)
        g.ell(29, 30, 4.6, 3.4, hexc('ffa8c8'), OUT, .9); g.blob([(8,16),(14,11),(36,11),(43,16),(43,26),(36,31),(14,31),(8,26)], (1,1,1), OUT, 1.4)
        for p in ([(12,13),(20,12),(21,19),(14,21)], [(27,21),(34,19),(36,27),(28,29)], [(30,11.6),(35,11.6),(34,15),(30,14)]): g.blob(p, BLK, None)
        g.blob([(37,5.6),(39,1.6)], None, OUT, 2.6, False); g.blob([(47,5.6),(48,1.6)], None, OUT, 2.6, False); g.ell(35, 10, 4, 2.2, (1,1,1), OUT, 1, 20); g.ell(50, 9.6, 3, 2, (1,1,1), OUT, 1, -20)
        g.blob([(37,7),(43,4.4),(49,7),(49.6,14),(43,19),(37,14)], (1,1,1), OUT, 1.2); g.ell(44.6, 16, 6.6, 4.4, hexc('ffb8d0'), OUT, 1.1); [g.ell(44.6+s*2.6, 15.4, .9, 1.3, OUT, None) for s in (-1, 1)]; [g.ell(43.4+s*2.8, 9.4, 1.2, 1.7, OUT, None) for s in (-1, 1)]
        g.ell(39, 22, 2.4, 2.8, GELB, OUT, .9); return g
    if k == 1:
        g = C(48, 34, 24, 31, z); c = hexc('e84830')
        for s in (-1, 1):
            for i, a in enumerate((8, 12, 15)): e = d*(1 if (i+(s > 0)) & 1 else -1)*.6; g.blob([(24+s*a,21),(24+s*(a+6),21+e),(24+s*(a+7),30+e*.4)], None, OUT, 3.4, False); g.blob([(24+s*a,21),(24+s*(a+6),21+e),(24+s*(a+7),30+e*.4)], None, c, 1.9, False)
            g.blob([(24+s*11,18),(24+s*17,13)], None, OUT, 4.4, False); g.blob([(24+s*11,18),(24+s*17,13)], None, c, 2.8, False)
            q = -s*d*.5; g.blob([(24+s*15,12+q),(24+s*13.4,4+q),(24+s*17,2+q),(24+s*17.6,7+q),(24+s*20,3+q),(24+s*22,8+q),(24+s*20,13+q)], c, OUT, 1.1)
            g.poly([(24+s*4.4,14),(24+s*5,8)], None, OUT, 2.4, False); g.ell(24+s*5, 6, 3.2, 3.6, (1,1,1), OUT, 1); g.ell(24+s*5+.8, 6.4, 1.4, 1.8, OUT, None)
        g.blob([(10,20),(15,13.6),(24,12),(33,13.6),(38,20),(33,26),(24,28),(15,26)], c, OUT, 1.4); g.ell(19, 16, 4, 1.7, hexc('ff9078'), None, 0, -16); g.blob([(19,21.4),(24,24),(29,21.4)], None, OUT, 1.4, False); return g
    if k == 2:
        g = C(38, 46, 19, 42, z); g.c.translate(19, 42); g.c.rotate(math.radians(d*2.6)); g.c.translate(-19, -42)
        for s in (-1, 1): g.ell(19+s*5.4, 40, 5, 2.4, hexc('f08420'), OUT, 1)
        for s in (-1, 1): g.blob([(19+s*10,20),(19+s*17,28+d*s*.8),(19+s*15.6,32+d*s*.8),(19+s*9,30)], hexc('283048'), OUT, 1.2)
        g.blob([(8,30),(10,14),(13,6),(19,3),(25,6),(28,14),(30,30),(26,39),(12,39)], hexc('283048'), OUT, 1.4); g.blob([(12,30),(14,20),(19,17),(25,20),(27,30),(23,37.6),(15,37.6)], (1,1,1), None); g.blob([(13.6,13),(17,8.6),(20.4,10.4),(24,8.6),(27,13),(20,18)], (1,1,1), None)
        [g.ell(20.4+s*3.1, 12, 1.3, 1.8, OUT, None) for s in (-1, 1)]; g.poly([(17.6,14),(23.4,14),(21,18)], hexc('f0a020'), OUT, .9)
        g.blob([(11,20),(19,23),(27,20)], None, OUT, 5, False); g.blob([(11,20),(19,23),(27,20)], None, RED, 3.2, False); g.poly([(13,21),(10.6,30),(14.6,30.6),(16,22)], RED, OUT, .9); return g
    g = C(40, 46, 20, 42, z); b = hexc('b87038'); w = (1,1,1); g.c.translate(20, 42); g.c.rotate(math.radians(d*2)); g.c.translate(-20, -42)
    for s in (-1, 1):
        for f in ((OUT, 10.6), (b, 8)): g.poly([(20+s*4,29),(20+s*7.6,38+s*d*.5)], None, *f, False); g.poly([(20+s*6,21),(20+s*14.6,19-s*d*1.6)], None, *f, False)
    g.ell(20, 25, 8.6, 9, b, OUT, 1.3); g.poly([(20-4,29),(20-7.4,37)], None, b, 7.6, False); g.poly([(24,29),(27.4,37)], None, b, 7.6, False); g.poly([(13,21),(27,21)], None, b, 7, False); g.ell(20, 10.6, 9.6, 8.6, b, OUT, 1.3)
    [g.ell(20+s*3.6, 9.4, 1.5, 1.9, OUT, None) for s in (-1, 1)]; g.blob([(15.4,12.6),(20,15.6),(24.6,12.6)], None, w, 1.5, False); [g.ell(20, y, 1.4, 1.4, c, OUT, .5) for y, c in ((22,RED),(26.6,GRUEN))]
    for s in (-1, 1): g.blob([(20+s*4.6,36.4),(20+s*7,34.6),(20+s*9.4,36)], None, w, 1.3, False); g.blob([(20+s*13,17),(20+s*13.6,20),(20+s*13,23)], None, w, 1.3, False)
    return g

# ------------------------------------------------------- Extras auf der Strasse
def geschenk(z):
    g = C(26, 26, 13, 21, z); g.poly([(4,9),(22,9),(22,23),(4,23)], ROSA, OUT, 1.3); g.poly([(2.6,7),(23.4,7),(23.4,12),(2.6,12)], hexc('ff9cc8'), OUT, 1.2); g.poly([(11,7),(15,7),(15,23),(11,23)], GELB, OUT, .7)
    for s in (-1, 1): g.blob([(13,7),(13+s*7,1.4),(13+s*8,6)], GELB, OUT, 1)
    g.poly([(7,16),(8.6,14),(8.6,14)], None, (1,1,1), 1, False); return g
def banane(z):
    g = C(28, 22, 14, 14, z); y = hexc('f8d830')
    for p in ([(13,8),(5,10),(2.6,18),(8,15),(14,13)], [(14,8),(22,9),(25.6,17),(19,15),(13,13)], [(11,8),(12,15),(15,20.4),(17.4,15),(17,8)]): g.blob(p, y, OUT, 1.2)
    g.blob([(11,9),(13,3),(16,2),(17.4,9)], y, OUT, 1.2); g.poly([(13.4,2.4),(15.6,2)], None, OUT, 2.4, False); return g
def extra(z, k):
    """Bild in der Leiste: 0 Chili, 1 Banane, 2 Hupe, 3 Seifenblase"""
    g = C(24, 24, 12, 12, z)
    if k == 0: g.blob([(16,6),(19,10),(16,17),(8,21.6),(2.6,20.6),(8,17),(10,10),(13,6)], RED, OUT, 1.2); g.blob([(15,9),(15,13),(11,17.6)], None, hexc('ff9c90'), 1.4, False); g.blob([(12,7),(15,4.6),(19,6.6),(16,8.4)], GRUEN, OUT, 1); g.blob([(16,5),(17,2.6),(19,2)], None, OUT, 1.8, False)
    if k == 1: g.blob([(5,3),(7.6,3.6),(9,11),(14,16),(21,17),(21,20),(13,21.6),(6,16.6),(3.6,9)], hexc('f8d830'), OUT, 1.2); g.poly([(5,2.4),(7,2.8)], None, OUT, 2.6, False); g.poly([(20.6,18),(22,19)], None, OUT, 2.4, False)
    if k == 2: g.poly([(8,9),(20,2.6),(20,20),(8,14.6)], hexc('f0b020'), OUT, 1.2); g.ell(20, 11.4, 2.6, 8.8, hexc('b07010'), OUT, 1.1); g.ell(5, 11.8, 4, 4.4, RED, OUT, 1.1)
    if k == 3: g.ell(12, 12, 9.6, 9.6, hexc('b8ecfa'), hexc('3c98c0'), 1.2); g.ell(12, 12.6, 6.8, 6.6, hexc('d8f6ff'), None); g.blob([(6.4,10),(8,6.6),(11,5)], None, (1,1,1), 2.2, False); g.ell(16.6, 16.4, 1.5, 1.5, (1,1,1), None)
    return g
def blase(z):
    """Schutz um ein Auto: nur Rand und Glanz"""
    g = C(48, 48, 24, 27, z); q = lambda r, a, b, c, w: g.blob([(24+r*math.cos(math.radians(t)), 24+r*math.sin(math.radians(t))) for t in np.linspace(a, b, 24)], None, c, w, False)
    q(21.4, 0, 360, hexc('4cb0c8'), 2.6); q(20, 0, 360, hexc('d0f4ff'), 1.4); q(16, 200, 250, (1,1,1), 3); q(16, 262, 272, (1,1,1), 3); q(16.6, 30, 60, (1,1,1), 1.6); return g
def ampel(z, n):
    """Startampel, n Lampen rot, 4 = gruen; Bezugspunkt Mitte"""
    g = C(92, 36, 46, 18, z); g.poly([(3,3),(89,3),(89,33),(3,33)], hexc('2c3040'), OUT, 2); g.poly([(5,5),(87,5)], None, hexc('6c7490'), 1.4, False)
    for i in range(3):
        on = n == 4 or i < n; c = (GRUEN if n == 4 else hexc('f03038')) if on else hexc('50545c'); g.ell(18+i*28, 18, 11, 11, c, OUT, 1.6)
        if on: g.ell(15+i*28, 14, 4.4, 3.4, hexc('d8ffc8') if n == 4 else hexc('ffb8b0'), None)
    return g
def marke(z, k):
    """zeigt auf das eigene Auto; Bezugspunkt: Spitze"""
    g = C(20, 24, 10, 22, z); g.poly([(2,2),(18,2),(18,13),(10,22),(2,13)], (GELB, hexc('7cd8f0'))[k], OUT, 1.4)
    if k == 0: g.poly([(7.6,6),(10.6,4.4),(10.6,14)], None, OUT, 2.1, False)
    else: g.blob([(7,6.4),(10,4.4),(13,6.6),(11,10),(7,13.6)], None, OUT, 1.9, False); g.poly([(7,13.8),(13.4,13.8)], None, OUT, 1.9, False)
    return g
def pokal(z):
    g = C(40, 44, 20, 22, z)
    for s in (-1, 1): g.blob([(20+s*9,9),(20+s*17,9),(20+s*15,18),(20+s*8,21)], None, OUT, 4.4, False); g.blob([(20+s*9,9),(20+s*17,9),(20+s*15,18),(20+s*8,21)], None, GELB, 2.4, False)
    g.blob([(8,4),(32,4),(30,18),(24,26),(16,26),(10,18)], GELB, OUT, 1.5); g.blob([(12,7),(17,7),(17,20),(13,17)], hexc('fff8b0'), None); g.poly([(18,26),(22,26),(23,34),(17,34)], GELB, OUT, 1.2); g.poly([(10,34),(30,34),(32,42),(8,42)], hexc('84543a'), OUT, 1.3); return g
def wirbel(z):
    """schwindlig"""
    g = C(28, 20, 14, 18, z); p = [(14+r*.78*math.cos(r*.75), 10+r*.5*math.sin(r*.75)) for r in np.arange(0, 15.5, .5)]; g.blob(p, None, OUT, 3.6, False); g.blob(p, None, GELB, 1.9, False); return g
def flamme(z, t):
    g = C(18, 18, 9, 9, z); r = (1, .72, .45)[t]; f = lambda q: [(9+math.cos(a)*q*(1 if i & 1 else .68), 9+math.sin(a)*q*(1 if i & 1 else .68)) for i, a in enumerate(np.arange(0, math.tau, math.tau/12))]
    g.blob(f(8*r), hexc('f05018'), OUT, .8); g.blob(f(5.4*r), GELB, None); return g

def baum(z, k):
    """0 Laubbaum, 1 Palme, 2 Tanne im Schnee; Bezugspunkt: Stamm unten"""
    if k == 0:
        g = C(66, 78, 33, 73, z); g.poly([(29,52),(37,52),(39,73),(27,73)], hexc('84543a'), OUT, 1.3); g.poly([(29,52),(32,52),(31,72),(28,72)], hexc('b07c54'), None)
        for x, y, r in ((18,38,14),(48,38,14),(33,46,15),(22,22,14),(44,22,14),(33,14,13)): g.ell(x, y, r, r*.93, hexc('2c7444'), OUT, 1.5)
        for x, y, r in ((18,37,13),(48,37,13),(33,45,14),(22,21,13),(44,21,13),(33,13,12),(33,30,14)): g.ell(x, y, r, r*.93, hexc('3c8c48'), None)
        for x, y, r in ((16,32,7),(30,37,7),(46,32,7),(20,16,8),(34,9,7),(43,17,6)): g.ell(x, y, r, r*.75, hexc('64b050'), None)
        for x, y in ((14,30),(32,7),(19,14),(45,30)): g.ell(x, y, 3.2, 2.2, hexc('98d870'), None)
        for x, y in ((24,42),(42,43),(36,24),(12,42),(50,24)): g.ell(x, y, 2, 2, hexc('dc3038'), OUT, .6)
        return g
    if k == 1:
        g = C(74, 84, 36, 79, z); p = [(36,79),(33,60),(35,42),(40,27)]
        g.blob(p, None, OUT, 9, False); g.blob(p, None, hexc('a87848'), 6.4, False)
        for y in range(34, 78, 7): x = np.interp(y, [27,42,60,79], [40,35,33,36]); g.poly([(x-3,y),(x+3,y+1.4)], None, hexc('6c4428'), 1.2, False)
        for a, l in ((-170,31),(-130,27),(-95,22),(-50,26),(-12,30),(25,27),(155,29)):
            w = math.radians(a); ex, ey = 40+l*math.cos(w), 26+l*math.sin(w)*.8+7; mx_, my_ = 40+l*.55*math.cos(w), 26+l*.55*math.sin(w)*.8-5; nx, ny = -math.sin(w)*4.6, math.cos(w)*4.6
            g.blob([(40,26),(mx_+nx,my_+ny),(ex,ey),(mx_-nx,my_-ny)], hexc('3c9c48') if a % 2 else hexc('2c8440'), OUT, 1.2); g.blob([(40,26),(mx_,my_),(ex,ey)], None, hexc('8cd068'), 1, False)
        for x, y in ((37,29),(43,30),(40,33)): g.ell(x, y, 3.2, 3.2, hexc('84543a'), OUT, .9)
        return g
    g = C(60, 84, 30, 79, z); g.poly([(26,66),(34,66),(35,79),(25,79)], hexc('84543a'), OUT, 1.3)
    for y, w in ((70,27),(54,23),(38,18),(24,12)):
        g.blob([(30,y-28 if y > 24 else y-20),(30+w*.55,y-9),(30+w,y),(30+w*.4,y+1.5),(30,y+3),(30-w*.4,y+1.5),(30-w,y),(30-w*.55,y-9)], hexc('2c7444'), OUT, 1.4)
        g.blob([(30,y-26 if y > 24 else y-19),(30+w*.5,y-9),(30+w*.86,y-2),(30+w*.35,y-6),(30+w*.1,y-3),(30-w*.3,y-6),(30-w*.86,y-2),(30-w*.5,y-9)], WHT, None)
    return g
def deko(z, k):
    """Bezugspunkt unten; 0..2 Wiese, 3..5 Strand, 6..8 Winter"""
    if k < 3: return bluete(z, k if k < 2 else 3)
    if k == 3:                                      # Seestern
        g = C(20, 20, 10, 17, z); p = []
        for i in range(10): a = math.pi*i/5; r = 8.2 if not i & 1 else 3.8; p.append((10+r*math.sin(a), 10-r*math.cos(a)))
        g.blob(p, hexc('f08420'), OUT, 1); [g.ell(10+4*math.sin(math.tau*i/5), 10-4*math.cos(math.tau*i/5), .8, .8, hexc('ffdca0'), None) for i in range(5)]; return g
    if k == 4:                                      # Sandburg
        g = C(38, 32, 19, 28, z); s, d = hexc('e4c88c'), hexc('b89858')
        g.poly([(4,28),(6,14),(32,14),(34,28)], s, OUT, 1.2); g.poly([(26,14),(32,14),(34,28),(27,28)], d, None)
        for x in (6, 27): g.poly([(x-2,14),(x-2,9),(x,9),(x,11),(x+2,11),(x+2,9),(x+5,9),(x+5,11),(x+7,11),(x+7,14)], s, OUT, 1)
        g.blob([(15,28),(16,20),(19,18),(22,20),(23,28)], hexc('6c4c28'), OUT, .8); g.poly([(19,14),(19,2)], None, OUT, 1.2, False); g.poly([(19,2),(28,4.6),(19,7.4)], hexc('dc3038'), OUT, .9); return g
    if k == 5:                                      # Sonnenschirm von oben
        g = C(46, 40, 23, 34, z); g.poly([(23,20),(25,34)], None, OUT, 2.6, False)
        for i in range(8):
            a, b = math.tau*i/8, math.tau*(i+1)/8; g.poly([(23,14),(23+20*math.cos(a),16+13*math.sin(a)),(23+21*math.cos((a+b)/2),16+14*math.sin((a+b)/2)),(23+20*math.cos(b),16+13*math.sin(b))], hexc('3474dc') if i & 1 else WHT, OUT, .9)
        g.ell(23, 14, 2, 1.6, hexc('f4c820'), OUT, .7); return g
    if k == 6:                                      # Schneemann
        g = C(40, 50, 20, 46, z); w, s = WHT, hexc('b8cce8')
        g.ell(20, 36, 12, 10.5, w, OUT, 1.3); g.blob([(29,30),(31.4,37),(26,45),(17,45.6),(26,41)], s, None); g.ell(20, 19, 8.6, 8.2, w, OUT, 1.3)
        g.poly([(12,12),(28,12),(28,10),(25,10),(25,2),(15,2),(15,10),(12,10)], BLK, OUT, 1); g.poly([(15,8.8),(25,8.8)], None, hexc('dc3038'), 1.8, False)
        for x in (17, 23): g.ell(x, 17.4, 1.1, 1.4, OUT, None)
        g.poly([(20,19.4),(28,21.6),(20,22.4)], hexc('f08420'), OUT, .7); g.blob([(12.4,25.4),(20,28),(27.6,25.4)], None, hexc('3cb04c'), 3.4, False)
        for y in (33, 38): g.ell(20, y, 1.1, 1.1, OUT, None)
        for s2 in (-1, 1): g.poly([(20+s2*11,33),(20+s2*18,26)], None, hexc('84543a'), 1.6, False)
        return g
    if k == 7: g = C(32, 20, 16, 16, z); g.blob([(3,16),(5,8),(13,3),(24,5),(29,16)], hexc('98948c'), OUT, 1.2); g.blob([(4.4,9),(13,3.4),(24,5.4),(28,12),(21,8.6),(12,9.4)], WHT, None); return g
    g = C(28, 16, 14, 12, z); g.blob([(2,12),(7,5),(14,3),(22,6),(26,12)], WHT, None); g.blob([(4,12),(14,9),(25,12)], hexc('b8cce8'), None); return g
def laune(z, k):
    """kleine Blase ueber einem Auto: 0 Aerger, 1 Hupe, 2 Herz"""
    g = C(28, 28, 14, 26, z)
    g.blob([(3,11),(7,3.5),(14,1.6),(21,3.5),(25,11),(20,18.6),(16,19.6),(13,25.4),(12,19.6),(8,18.6)], (1,1,1), OUT, 1.2)
    if k == 0:
        r = hexc('dc3038')
        for a in range(4): g.c.save(); g.c.translate(14, 10.6); g.c.rotate(math.pi/2*a); g.blob([(1.6,-7),(1.9,-1.9),(7,-1.6)], None, r, 2.1, False); g.c.restore()
    elif k == 1:
        for x in (9.4, 17): g.poly([(x+1.8,14),(x+1.8,6)], None, OUT, 1.6, False); g.ell(x, 14, 2.6, 2.1, OUT, None)
        g.poly([(11.2,6),(18.8,5)], None, OUT, 2.4, False)
    else: g.blob([(14,17),(6.6,10.4),(8,5.6),(12,5.4),(14,8),(16,5.4),(20,5.6),(21.4,10.4)], hexc('e84870'), None)
    return g
def goldstern(z, on):
    g = C(34, 34, 17, 17, z); p = []
    for i in range(10): a = math.pi*i/5; r = 14.6 if not i & 1 else 6.6; p.append((17+r*math.sin(a), 18-r*math.cos(a)))
    g.poly(p, hexc('f4c820' if on else 'a8a8a8'), OUT if on else hexc('707070'), 1.6)
    if on: g.poly([(17+(a-17)*.6, 17+(b-18)*.6) for a, b in p], hexc('fff080'), None)
    return g
def puff(z, r):
    g = C(26, 22, 13, 13, z)
    for x, y, q in ((9,14,5),(17,14,5.4),(13,10,6)): g.ell(13+(x-13)*r, 13+(y-13)*r, q*r, q*r*.9, hexc('e4e4ea'), None)
    for x, y, q in ((9,13,3),(13,8.6,4)): g.ell(13+(x-13)*r, 13+(y-13)*r, q*r, q*r*.8, (1,1,1), None)
    return g
class Feld:
    """fertige Punkte aus tools/autos.c, auf das Noetige zugeschnitten"""
    def __init__(s, pix, ax, ay):
        ys, xs = np.where(pix >= 0); y0, y1, x0, x1 = ys.min(), ys.max()+1, xs.min(), xs.max()+1
        s.pix = pix[y0:y1, x0:x1]; s.h, s.w = s.pix.shape; s.ax, s.ay = ax-x0, ay-y0
def autos(z, prog):
    raw = subprocess.run([prog, str(1.8*z)], capture_output=True, check=True).stdout; S = {}; p = 0
    while p < len(raw):
        e = raw.index(b'\n', p); n, w, h, ax, ay = raw[p:e].decode().split(); w, h = int(w), int(h); p = e+1
        S[n] = Feld(np.frombuffer(raw[p:p+w*h*2], np.int16).reshape(h, w).astype(int), int(ax), int(ay)); p += w*h*2
    return S

def sprites(z, prog):
    S = autos(z, prog)
    for k in range(6): S['KOPF%d'%k] = kopf(z, k)
    for k in range(6): S['MINI%d'%k] = kopf(z*.42, k)
    for k in ('STILL','REDE','JUBEL0','JUBEL1','SCHRECK'): S['ELLI_'+k] = elster(z, k)
    for t in (0, 1): S['VOLK%d'%t] = tribuene(z, t)
    for t in (0, 1): S['FLAG%d'%t] = flagge(z*.9, t)
    for k in range(4): S['BAUM%d'%k] = baum(z*.72, k) if k < 3 else suess(z*.76, 0)
    for k in range(12): S['DEKO%d'%k] = deko(z*.86, k) if k < 9 else suess(z*.86, k-8)
    for k in range(4): S['TEICH%d'%k] = teich(z, k)
    for k in range(4):
        for t in (0, 1): S['TIER%d_%d'%(k, t)] = tier(z*.86, k, t)
    S['BOX'] = geschenk(z*.8); S['BANANE'] = banane(z*.78); S['BLASE'] = blase(z*.95)
    for k in range(4): S['EXTRA%d'%k] = extra(z, k)
    for n in range(5): S['AMPEL%d'%n] = ampel(z, n)
    for k in (0, 1): S['MARKE%d'%k] = marke(z*.8, k)
    for k in range(3): S['LAUNE%d'%k] = laune(z*.86, k)
    S['WIRBEL'] = wirbel(z)
    S['GOLD'] = goldstern(z*.8, True); S['GREY'] = goldstern(z*.8, False); S['POKAL'] = pokal(z)
    for i, r in enumerate((3, 5, 7.4)): S['STAR%d'%i] = stern(z*.8, r)
    for i, r in enumerate((.5, .8, 1.1)): S['PUFF%d'%i] = puff(z*.8, r)
    for i in range(3): S['FEUER%d'%i] = flamme(z*.9, i)
    for i, o in enumerate((1, .62, .25)): S['BFLY%d'%i] = falter(z*.8, o)
    return S

# ---------------------------------------------- Muster 128 x 64, Stufen 0..15
def asphalt():
    rng = np.random.default_rng(5); f = 7.5+rng.normal(0, .55, (64, 128))
    for _ in range(260): f[rng.integers(64), rng.integers(128)] += rng.choice([-2.4, 2.2])
    return np.clip(np.round(f), 0, 15).astype(int)
def sand():
    rng = np.random.default_rng(9); y, x = np.mgrid[0:64, 0:128]
    f = 8+1.5*np.sin(math.tau*(4*y/64+.35*np.sin(math.tau*2*x/128)+.12*np.sin(math.tau*5*x/128)))+rng.normal(0, .4, (64, 128))
    for _ in range(90): f[rng.integers(64), rng.integers(128)] -= 3
    return np.clip(np.round(f), 0, 15).astype(int)

# ------------------------------------------- Umrechnung fuer 256 und 16 Farben
# 16 Farben von Hand gemischt; je Reihe: (bis zu dieser Helligkeit, Farbe, Farbe)
EGAMIX = [[(1,0,0),(4,0,8),(6,8,8),(8,8,7),(10,7,7),(13,7,15),(15,15,15)],      # grau
          [(2,0,8),(8,8,8),(10,8,7),(15,7,7)],                                  # Asphalt
          [(1,0,0),(4,0,4),(7,4,4),(9,4,12),(12,12,12),(15,12,15)],             # rot
          [(2,0,6),(5,6,6),(9,6,12),(12,12,14),(15,14,15)],                     # orange
          [(2,0,6),(4,6,6),(6,6,14),(12,14,14),(15,14,15)],                     # gelb
          [(1,0,0),(4,0,2),(7,2,2),(9,2,10),(12,10,10),(15,10,15)],             # gruen
          [(1,0,0),(4,0,1),(6,1,1),(8,1,9),(12,9,9),(15,11,15)],                # blau
          [(1,0,0),(4,0,5),(7,5,5),(9,5,13),(12,13,13),(15,13,15)],             # violett
          [(1,0,0),(3,8,8),(6,8,7),(8,7,15),(15,15,15)],                        # weiss
          [(2,0,0),(4,0,6),(8,6,6),(11,6,7),(15,6,14)],                         # Holz
          [(2,0,3),(5,3,3),(8,3,11),(12,11,11),(15,11,15)],                     # Glas
          [(3,0,2),(9,2,2),(12,2,10),(15,10,10)],                               # Gras
          [(3,6,6),(6,6,14),(10,14,7),(12,14,15),(15,15,15)],                   # Sand
          [(2,0,0),(6,0,2),(9,2,2),(15,2,10)],                                  # Laub
          [(3,9,7),(6,7,15),(8,11,15),(15,15,15)],                              # Schnee
          [(1,0,0),(4,0,5),(7,5,12),(10,13,12),(12,13,13),(15,13,15)]]          # rosa
def tables():
    """je Farbe zwei Nummern, die sich schachbrettartig abwechseln"""
    lv = np.arange(6)*51; cube = np.array([(r, g, b) for r in lv for g in lv for b in lv], float); num = np.arange(216)+40
    gray = np.array([(17*i,)*3 for i in range(1, 15)], float); cube = np.vstack([cube, gray]); num = np.append(num, np.arange(17, 31))
    num = np.where(num == 40, 0, np.where(num == 255, 15, num)); wt = np.array([.9, 1.15, .7])
    def best(P, N, c, pen):
        i, j = np.triu_indices(len(P)); m = (P[i]+P[j])/2; q = ((P[i]-P[j])**2).sum(1)*pen; k = ((((m-c)*wt)**2).sum(1)+q).argmin(); return N[i[k]], N[j[k]]
    a = [best(cube, num, c, .10) for c in PAL]
    b = [EGAMIX[r][next(k for k in range(len(EGAMIX[r])) if i <= EGAMIX[r][k][0])][1:] for r in range(16) for i in range(16)]
    return [[p[0] for p in a], [p[1] for p in a], [p[0] for p in b], [p[1] for p in b]]

HEAD = """/***********************************************************************
 *
 *  PROJEKT:   Autorennen 1.0 fuer FreeGEOS
 *  DATEI:     rnsprite.goh  -  Palette und alle Bilder
 *
 *  ERZEUGT von tools/make_sprites.py - nicht von Hand aendern.
 *
 *  Jeder Chunk beginnt mit der Lage seiner Zeilen (je ein Wort), dann
 *  folgen die Zeilen als Lauflaengen; Aufbau siehe RUN_SAME in rnmal.goh.
 *  Die Ziffer im Namen ist die Groesse 0 .. 3.
 *
 *  CARk_n: Fahrer k in 13 Richtungen, n * 15 Grad von Nord ueber Ost nach
 *  Sued. Tex...: Muster von 128 x 64 Punkten mit den Helligkeiten 0 .. 15.
 *
 ***********************************************************************/

/* Die eigene Palette: 16 Reihen (Nummern ROW_... in rennen.goc) zu 16
 * Helligkeiten, je Farbe Rot, Gruen, Blau */
"""
def main():
    root = Path(__file__).resolve().parent.parent
    prog = tempfile.mkdtemp()+'/autos'; subprocess.run(['gcc','-O3','-ffast-math','-w','-o',prog,str(root/'tools/autos.c'),'-lm'], check=True)
    sets = [sprites(z, prog) for z in SCALES]; names = list(sets[0]); arr = lambda d, n=20: ',\n'.join('    '+','.join(map(str, d[i:i+n])) for i in range(0, len(d), n))
    out = [HEAD, 'static const byte paletteRGB[768] = {\n'+arr([int(v) for v in PAL.reshape(-1)], 24)+'\n};\n\n']
    T = tables()
    out.append('/* Ersatzfarben: [0], [1] = 256-Farben-Palette von GEOS, [2], [3] = die 16\n * Standardfarben; beide wechseln sich schachbrettartig ab */\nstatic const byte paletteMap[4][256] = {\n'+',\n'.join('  {\n'+arr([int(v) for v in t], 24)+'\n  }' for t in T)+'\n};\n\n')
    out.append('/* Nummern der Bilder (Index in spriteTable und spriteSize) */\n'); out += ['#define SP_%-10s %d\n'%(n, i) for i, n in enumerate(names)]
    out.append('#define SP_NUM        %d\n\n'%len(names)); res = []; prev = {}; total = 0
    for i in range(4):
        blk, size, body = 0, 0, []
        def flush():
            nonlocal blk, size, body
            if not body: return
            nm = 'Spr%d%02d'%(i, blk); res.append(nm); out.append('@start %s, data;\n\n'%nm+''.join(body)+'@end %s;\n\n'%nm); blk += 1; size = 0; body = []
        for n in names:
            o = sets[i][n]
            if isinstance(o, Feld): pix = o.pix
            else: rgb, al = o.rgba(); pix = np.where(al >= .5, topal(rgb), -1)
            assert max(o.w, o.h) < 256, (n, o.w, o.h); prev[i, n] = pix; d = packed(pix); total += len(d)
            if size+len(d) > 8000: flush()          # GEOS mag kleine Bloecke
            body.append('@chunk byte B%d_%s[] = {\n%s\n};\n\n'%(i, n, arr(d))); size += len(d)
        flush()
    for nm, f in (('TexGrass', grass), ('TexSand', sand), ('TexRoad', asphalt)):
        res.append('Spr'+nm); out.append('@start Spr%s, data;\n\n@chunk byte %s[] = {\n%s\n};\n\n@end Spr%s;\n\n'%(nm, nm, arr([int(v) for v in f().reshape(-1)], 32), nm)); total += 8192
    out.append('/* Verweise auf die Bilder: [szi] */\nstatic const optr spriteTable[4][SP_NUM] = {\n')
    for i in range(4): out.append('  {\n'+',\n'.join('    '+', '.join('@B%d_%s'%(i, n) for n in names[k:k+5]) for k in range(0, len(names), 5))+'\n  },\n')
    out.append('};\n\n/* Breite, Hoehe und Bezugspunkt, damit zum Rechnen kein Bild geladen\n * werden muss */\nstatic const byte spriteSize[4][SP_NUM][4] = {\n')
    for i in range(4): out.append('  {\n'+',\n'.join('    '+', '.join('{%d,%d,%d,%d}'%(sets[i][n].w, sets[i][n].h, sets[i][n].ax, sets[i][n].ay) for n in names[k:k+5]) for k in range(0, len(names), 5))+'\n  },\n')
    out.append('};\n'); (root/'Rennen/rnsprite.goh').write_text(''.join(out), newline='\n')
    gp = root/'Rennen/rennen.gp'
    if gp.exists():
        a, rest = gp.read_text().split('# >>> Bilder\n'); _, e = rest.split('# <<< Bilder\n')
        gp.write_text(a+'# >>> Bilder\n'+''.join('resource %-12s lmem read-only shared\n'%r for r in res)+'# <<< Bilder\n'+e, newline='\n')
    print(len(names), 'Bilder,', len(res), 'Bloecke,', total, 'Bytes', max(max(c.w, c.h) for c in sets[3].values()))
    # Uebersicht
    im = np.full((9000, 1400, 3), (128, 134, 144), np.uint8); y = m = 0; P8 = PAL.astype(np.uint8)
    for mode in (0, 1):
        i = 2 if mode == 0 else 0; x = 4; y += m+6; m = 0
        for n in names:
            p = prev[i, n]; h, w = p.shape
            if x+w > 1400: x = 4; y += m+4; m = 0
            col = P8[np.maximum(p, 0)]
            if mode: ch = (np.add.outer(np.arange(h), np.arange(w)) & 1); q = np.where(ch, np.array(T[3])[np.maximum(p, 0)], np.array(T[2])[np.maximum(p, 0)]); col = np.array(EGA, np.uint8)[q]
            t = im[y:y+h, x:x+w]; t[:] = np.where(p[..., None] < 0, t, col); x += w+4; m = max(m, h)
    y += m+8
    for r in range(16):
        for i in range(16): im[y+r*12:y+r*12+12, 4+i*20:24+i*20] = P8[r*16+i]
    Image.fromarray(im[:y+200]).save(root/'bilder/figuren.png')
if __name__ == '__main__': main()
