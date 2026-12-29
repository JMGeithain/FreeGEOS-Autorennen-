#!/usr/bin/env python3
"""Strecken fuer Autorennen: aus Eckpunkten mit Kurvenradius wird eine Rundbahn
mit 256 gleich weit entfernten Punkten. Sucht selbst freie Stellen fuer Schanze,
Geschenke, Tieruebergang, Tribuene und Reporterin, prueft Radius und Abstaende
und schreibt Rennen/rnstreck.goh sowie bilder/strecken.png.

Masse in Metern, die Welt ist 1600 x 1000 gross. Von der ersten zur zweiten Ecke
fuehrt die Zielgerade, immer nach rechts (Osten); der dritte Wert je Strecke
sagt, wo auf ihr die Ziellinie liegt.

Aufruf: python3 tools/strecken.py   (braucht numpy, pillow)
Copyright 2026 Johannes Moeller, Syhra - Apache License 2.0"""
import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
N, HALF, WW, WH = 256, 62, 1600, 1000
A, B, L, R = 110, 890, 110, 1490                # Raender der Mittellinie
# Name, Schanzen, Ziellinie x, Ecken (Radius 150, wo Platz ist)
TRACKS = [
 ('Wiesenrunde', 0, 800, [(L,B),(R,B),(R,400),(1050,400),(850,A),(L,A)]),
 ('Kuhweide', 1, 760, [(L,B),(R,B),(R,600),(1000,600),(1000,330),(R,330),(R,A),(650,A),(650,560),(380,560),(380,A),(L,A)]),
 ('Apfelkreuzung', 0, 480, [(L,B),(700,B),(1000,A),(R,A),(R,B),(1000,B),(700,A),(L,A)]),
 ('Palmenbucht', 1, 760, [(L,A),(R,A),(R,B),(1130,B),(1130,480),(800,480),(800,B),(L,B)]),
 ('Krabbenkurve', 0, 800, [(L,B),(R,B),(R,680),(400,680),(400,470),(R,470),(R,A),(L,A)]),
 ('Muschelkreuz', 1, 600, [(L,A),(900,A),(900,B),(R,B),(R,480),(450,480),(450,B),(L,B)]),
 ('Eisschlange', 0, 800, [(L,B),(R,B),(R,A),(1150,A),(1150,600),(800,600),(800,A),(450,A),(450,600),(L,600)]),
 ('Pinguinpass', 1, 480, [(L,A),(620,A),(950,390),(1230,A),(R,A),(R,B),(1180,B),(900,630),(620,B),(L,B)]),
 ('Schneegest\232ber', 1, 520, [(L,B),(760,B),(760,A),(R,A),(R,B),(1130,B),(1130,360),(330,360),(330,A),(L,A)]),
 ('Lutscherweg', 1, 800, [(L,B),(R,B),(R,A),(420,A),(420,640),(1150,640),(1150,370),(L,370)]),
 ('Tortenst\237ck', 1, 800, [(L,A),(R,A),(R,340),(1040,490),(R,650),(R,B),(L,B),(L,650),(560,500),(L,340)]),
 ('Zuckerknoten', 2, 640, [(L,A),(1200,A),(1200,B),(780,B),(780,330),(R,330),(R,700),(L,700)]),
]
def path(sx, p):
    """Ecken abrunden, gleichmaessig abtasten, Anfang auf der Ziellinie"""
    p = np.array(p, float); n = len(p); out = []
    for i in range(n):
        a, b, c = p[i-1], p[i], p[(i+1) % n]; u, v = a-b, c-b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); u /= lu; v /= lv
        w = math.acos(np.clip(u@v, -1, 1)); d = min(150/math.tan(w/2), lu/2, lv/2); r = d*math.tan(w/2)
        m = b+(u+v)/np.linalg.norm(u+v)*(r/math.sin(w/2)); s = b+u*d; e = b+v*d; a0 = math.atan2(*(s-m)[::-1]); a1 = math.atan2(*(e-m)[::-1]); da = (a1-a0+math.pi) % math.tau-math.pi
        for t in np.linspace(0, 1, 40): out.append(m+r*np.array([math.cos(a0+da*t), math.sin(a0+da*t)]))
    q = np.array(out); k = 39; q = np.vstack([[(sx, p[0][1])], q[k+1:], q[:k+1]])       # hinter der ersten Ecke
    for f in (8*N, 8*N, N):
        c = np.vstack([q, q[:1]]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]); u = np.linspace(0, s[-1], f, endpoint=False)
        q = np.stack([np.interp(u, s, c[:, j]) for j in (0, 1)], 1)
        if f > N:
            for _ in range(60): q = (np.roll(q, 1, 0)+2*q+np.roll(q, -1, 0))/4         # sanfter in die Kurve
    return q, s[-1]
def info(i, name, ramps, sx, p):
    q, ln = path(sx, p); step = ln/N; d = np.roll(q, -1, 0)-np.roll(q, 1, 0); ang = np.unwrap(np.arctan2(d[:, 1], d[:, 0]))
    k = np.abs((np.roll(ang, -1)-np.roll(ang, 1)+math.pi) % math.tau-math.pi)/2/step; idx = np.arange(N)
    cyc = lambda a, b: np.minimum((a-b) % N, (b-a) % N); D = np.linalg.norm(q[:, None]-q[None], axis=2); far = cyc(idx[:, None], idx[None]) > 20
    dot = np.abs(np.cos(ang[:, None]-ang[None])); near = np.where(far, D, 9999); cross = near.min(1) < 2*HALF
    bad = far & (D < 155) & (dot > .75); assert not bad.any(), (name, 'zu eng', np.argwhere(bad)[:3], D[bad].min())
    assert k.max() < 1/70, (name, 'Radius', 1/k.max())
    used = [0]; clear = lambda j, w: min(cyc(j, u) for u in used) >= w
    str8 = np.array([max(k[(j+np.arange(-4, 5)) % N]) for j in idx]); xr = np.array([cross[(j+np.arange(-9, 10)) % N].any() for j in idx]); res = {}
    def pick(cnt, w, lim, extra=lambda j: 0):
        got = []
        for _ in range(cnt):
            c = [j for j in idx if 14 < j < N-24 and clear(j, w) and str8[j] < lim and not xr[j]]
            if not c: break
            j = max(c, key=lambda j: min(cyc(j, u) for u in used)+extra(j)); used.append(j); got.append(int(j))
        return got
    lat = lambda j: min(near[j].min(), 230)/10
    res['ramp'] = pick(ramps, 18, .002); res['tier'] = pick(1, 16, .004, lat) or pick(1, 11, .02, lat)
    res['box'] = pick(4, 13, .006); res['box'] = sorted(res['box']+pick(4-len(res['box']), 9, .02))
    # freie Rechtecke: Abstand zur Strasse
    def free(w, h, cx, cy, avoid):
        best = None
        for x in range(10+w//2, WW-10-w//2, 10):
            for y in range(10+h//2, WH-10-h//2, 10):
                dx = np.maximum(np.abs(q[:, 0]-x)-w/2, 0); dy = np.maximum(np.abs(q[:, 1]-y)-h/2, 0)
                if np.hypot(dx, dy).min() < HALF+14: continue
                if any(abs(x-a)*2 < w+c and abs(y-b)*2 < h+e for a, b, c, e in avoid): continue
                s = math.hypot(x-cx, y-cy)
                if best is None or s < best[0]: best = (s, x, y)
        return best and (best[1], best[2], w, h)
    top = p[0][1] < 500; av = [(sx+25, p[0][1]-125, 70, 110)]      # hier weht die Zielflagge
    res['rep'] = None
    for w, h in ((330, 270), (300, 250), (270, 230), (240, 210), (200, 190), (170, 175)):
        res['rep'] = free(w, h, sx, 500, av)
        if res['rep']: break
    assert res['rep'], name; av.append(res['rep'])
    res['stand'] = free(230, 105, sx-190, p[0][1]+(150 if top else -150), av)
    return dict(name=name, q=q, ang=ang, len=ln, k=k, **res)
def main():
    root = Path(__file__).resolve().parent.parent; sheet = Image.new('RGB', (4*410, 3*280), (40, 40, 40)); out = []; D = ImageDraw.Draw(sheet)
    tr = [info(i, *t) for i, t in enumerate(TRACKS)]
    for i, t in enumerate(tr):
        ox, oy, s = i % 4*410+5, i//4*280+20, .25; P = lambda p: (ox+p[0]*s, oy+p[1]*s); D.rectangle([*P((0,0)), *P((1600,1000))], (100,170,80))
        for w, c in ((HALF+7, (230,60,60)), (HALF, (90,92,104))):
            for a in t['q']: x, y = P(a); D.ellipse([x-w*s, y-w*s, x+w*s, y+w*s], c)
        for key, c in (('ramp', (255,210,0)), ('box', (255,120,255)), ('tier', (255,255,255))):
            for j in t[key]: x, y = P(t['q'][j]); D.ellipse([x-6, y-6, x+6, y+6], c)
        x, y = P(t['q'][0]); D.line([x, y-15, x, y+15], (0,0,0), 3)
        for key, c in (('rep', (0,0,120)), ('stand', (120,60,0))):
            if t[key]: a, b, w, h = t[key]; D.rectangle([*P((a-w/2, b-h/2)), *P((a+w/2, b+h/2))], c)
        D.text((ox, oy-14), '%d %s  %d m  r>=%d  %s'%(i+1, t['name'], t['len'], 1/t['k'].max(), t['rep'][2:]), (255,255,255))
    sheet.save(root/'bilder/strecken.png')
    out.append('''/***********************************************************************
 *
 *  PROJEKT:   Autorennen 1.0 fuer FreeGEOS
 *  DATEI:     rnstreck.goh  -  die zwoelf Rennstrecken
 *
 *  ERZEUGT von tools/strecken.py - nicht von Hand aendern.
 *
 *  Die Welt ist 1600 x 1000 Meter gross, x nach rechts, y nach unten.
 *  Jede Strecke ist eine Mittellinie aus NUM_POINTS gleich weit entfernten
 *  Punkten in Sechzehntelmetern, erst x, dann y. Punkt 0 liegt auf der
 *  Ziellinie, dort geht es nach rechts.
 *
 ***********************************************************************/

#define NUM_TRACKS  12

''')
    for b in range(2):
        out.append('@start Tracks%d, data;\n\n'%b)
        for i in range(b*6, b*6+6):
            v = np.round(tr[i]['q']*16).astype(int).reshape(-1); out.append('/* %s: %d m */\n@chunk word Track%d[] = {\n'%(tr[i]['name'].encode('latin1').decode('latin1').replace('\232','oe').replace('\237','ue'), tr[i]['len'], i)+',\n'.join('    '+','.join(map(str, v[j:j+16])) for j in range(0, 512, 16))+'\n};\n\n')
        out.append('@end Tracks%d;\n\n'%b)
    out.append('/* Namen der Strecken (im ResEdit uebersetzbar) */\n@start StringsUI, data;\n'+''.join('@chunk char StrTrack%d[] = "%s";\n'%(i, t['name'].replace('\232','\\232').replace('\237','\\237')) for i, t in enumerate(tr))+'@end StringsUI;\n\n')
    out.append('''/* Was an der Strecke steht. Schanzen, Geschenke und Tieruebergang nennen den
 * Punkt der Mittellinie (0 = keine); Tribuene und Reporterin stehen in der
 * Mitte eines freien Rechtecks, in Metern (0 = keine). */
typedef struct {
    optr points, name;
    byte ramp[2], giftRow[4], animal;
    word standX, standY, elliX, elliY, elliWidth, elliHeight;
} TrackInfo;
static const TrackInfo trackTab[NUM_TRACKS] = {
''')
    z = lambda l, n: (list(l)+[0]*n)[:n]
    out.append(',\n'.join('    { @Track%d, @StrTrack%d, {%s}, {%s}, %d, %d,%d, %d,%d,%d,%d }'%(i, i, ','.join(map(str, z(t['ramp'], 2))), ','.join(map(str, z(t['box'], 4))), z(t['tier'], 1)[0], *(t['stand'] or (0, 0))[:2], *t['rep']) for i, t in enumerate(tr))+'\n};\n')
    (root/'Rennen/rnstreck.goh').write_text(''.join(out), newline='\n')
    for t in tr: print(t['name'].encode('unicode_escape').decode(), int(t['len']), t['ramp'], t['tier'], t['box'], t['stand'], t['rep'])
if __name__ == '__main__': main()
