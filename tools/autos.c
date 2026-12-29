/* Rechnet die Rennautos von Autorennen aus kleinen Raummodellen (Abstands-
 * funktionen, "ray marching") und gibt sie an make_sprites.py weiter.
 *
 * Blick schraeg von vorn oben: Der Boden bleibt unverkuerzt, Hoehe verschiebt
 * nach oben (Faktor TILT). Licht ohne Seitenanteil, darum genuegen die
 * Richtungen von Nord ueber Ost nach Sued; der Rest entsteht im Spiel durch
 * Spiegeln.
 *
 * Aufruf: autos MASS   (halbe Wagenlaenge in Punkten)
 * Ausgabe: je Bild "Name w h ax ay\n", dann w*h Worte Farbe, -1 = frei
 * Copyright 2026 Johannes Moeller, Syhra - Apache License 2.0 */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#define TILT .62f
#define SS 6
/* Reihen der Palette */
enum { GRAY, ASPH, RED, ORANGE, YELLOW, GREEN, BLUE, VIOLET, WHITE, WOOD, GLASS, GRASS, SAND, LEAF, SNOW, PINK };
/* Material = Reihe * 100 + Art: 0 matt, 1 Lack (glaenzt), 2 dunkel, 3 hell */
#define M(row, k) ((row)*100+(k))
typedef struct { float x, y, z; } V;
static float mx(float a, float b) { return a > b ? a : b; } static float mn(float a, float b) { return a < b ? a : b; }
static float box(V p, float cx, float cy, float cz, float bx, float by, float bz, float r) {
    float x = fabsf(p.x-cx)-bx+r, y = fabsf(p.y-cy)-by+r, z = fabsf(p.z-cz)-bz+r;
    return sqrtf(mx(x,0)*mx(x,0)+mx(y,0)*mx(y,0)+mx(z,0)*mx(z,0))+mn(mx(x,mx(y,z)),0)-r;
}
static float ball(V p, float cx, float cy, float cz, float r) { return sqrtf((p.x-cx)*(p.x-cx)+(p.y-cy)*(p.y-cy)+(p.z-cz)*(p.z-cz))-r; }
/* Ellipsoid, genaehert */
static float egg(V p, float cx, float cy, float cz, float rx, float ry, float rz) {
    float x = (p.x-cx)/rx, y = (p.y-cy)/ry, z = (p.z-cz)/rz; return (sqrtf(x*x+y*y+z*z)-1)*mn(rx,mn(ry,rz));
}
/* Stab von a nach b, Dicke r0 .. r1 */
static float rod(V p, float ax, float ay, float az, float bx, float by, float bz, float r0, float r1) {
    float dx = bx-ax, dy = by-ay, dz = bz-az, t = ((p.x-ax)*dx+(p.y-ay)*dy+(p.z-az)*dz)/(dx*dx+dy*dy+dz*dz); if (t < 0) t = 0; if (t > 1) t = 1;
    return ball(p, ax+dx*t, ay+dy*t, az+dz*t, r0+(r1-r0)*t);
}
static float wheel(V p, float cx, float cy, float r, float w) {
    float d = sqrtf((p.x-cx)*(p.x-cx)+(p.z-r)*(p.z-r))-r+.05f, h = fabsf(fabsf(p.y)-cy)-w+.05f;
    return mn(mx(d,h),0)+sqrtf(mx(d,0)*mx(d,0)+mx(h,0)*mx(h,0))-.05f;
}
static float smin(float a, float b, float k) { float h = mx(k-fabsf(a-b),0)/k; return mn(a,b)-h*h*k*.25f; }
static int kind;                                    /* 0 Hase 1 Frosch 2 Schwein 3 Baer 4 Katze 5 Huhn */
static const int lack[6] = { RED, YELLOW, BLUE, GREEN, VIOLET, PINK };
static const int fell[6] = { WHITE, GRASS, PINK, WOOD, ORANGE, GRAY };
#define HX -.20f
#define HZ .92f
/* vorn ist +x. mat bekommt das Material */
static float scene(V p, int *mat) {
    float d, e, ay = fabsf(p.y); int m = M(lack[kind],1), f = M(fell[kind], kind == 5 || kind == 0 ? 3 : 0); V q = p; q.y = ay;
#define ADD(g, k) { e = (g); if (e < d) { d = e; m = (k); } }
    d = smin(box(p, -.10f,0,.26f, .78f,.34f,.15f, .12f), egg(p, .62f,0,.25f, .46f,.27f,.15f), .12f);      /* Rumpf und Nase */
    d = smin(d, box(q, -.22f,.33f,.28f, .42f,.12f,.12f, .09f), .08f);                                     /* Seitenkaesten */
    if ((p.x-.62f)*(p.x-.62f)+p.y*p.y < .030f && p.z > .3f) m = M(WHITE,3);                               /* Startnummer */
    if (ay < .055f && (p.x < .43f || p.x > .81f) && p.z > .28f) m = M(WHITE,3);                           /* Rallyestreifen */
    ADD(box(p, 1.0f,0,.16f, .07f,.44f,.04f,.03f), M(lack[kind],1))                                        /* Frontfluegel */
    ADD(wheel(q, .62f,.50f,.21f,.11f), M(ASPH,2)) ADD(wheel(q, -.66f,.52f,.26f,.14f), M(ASPH,2))
    if (m == M(ASPH,2)) { float cx = p.x > 0 ? .62f : -.66f, r = p.x > 0 ? .21f : .26f; if (ay > .57f && (p.x-cx)*(p.x-cx)+(p.z-r)*(p.z-r) < .014f) m = M(YELLOW,3); }
    ADD(box(p, -.98f,0,.66f, .13f,.50f,.035f,.03f), M(lack[kind],1)) ADD(box(q, -.98f,.50f,.62f, .15f,.03f,.12f,.03f), M(WHITE,3)) ADD(box(q, -.92f,.2f,.5f, .04f,.03f,.16f,.02f), M(GRAY,2))
    ADD(rod(q, -.75f,.18f,.36f, -1.12f,.2f,.40f, .06f,.075f), M(GRAY,3))                                  /* Auspuff */
    ADD(box(p, .16f,0,.50f, .03f,.17f,.10f,.03f), M(GRAY,2))                                              /* Lenkrad */
    ADD(egg(p, HX,0,.48f, .24f,.27f,.26f), f)                                                             /* Koerper */
    ADD(rod(q, HX+.05f,.24f,.55f, .13f,.14f,.55f, .08f,.075f), f)                                         /* Arme */
    { float h = egg(p, HX,0,HZ, .40f,.43f,.39f); ADD(h, f) }
    if (kind == 0) {
        ADD(rod(q, HX-.06f,.15f,HZ+.30f, HX-.26f,.21f,HZ+.86f, .10f,.09f), f) ADD(rod(q, HX+.0f,.155f,HZ+.36f, HX-.19f,.215f,HZ+.80f, .06f,.05f), M(PINK,3))
        ADD(egg(q, HX+.33f,.08f,HZ-.11f, .13f,.12f,.10f), M(GRAY,3)) ADD(ball(p, HX+.47f,0,HZ-.03f,.055f), M(PINK,0))
    } else if (kind == 1) {
        ADD(ball(q, HX+.10f,.23f,HZ+.34f,.185f), f) if (m == f && p.x > HX+.12f && p.z < HZ-.08f && p.z > HZ-.14f) m = M(LEAF,2);
        if (m == f && p.x > HX+.1f && p.z <= HZ-.14f) m = M(YELLOW,3);
    } else if (kind == 2) {
        ADD(rod(p, HX+.30f,0,HZ-.06f, HX+.47f,0,HZ-.06f, .15f,.14f), M(PINK,3)) if (m == M(PINK,3) && p.x > HX+.56f && fabsf(ay-.055f) < .032f && fabsf(p.z-HZ+.06f) < .05f) m = M(WOOD,2);
        ADD(egg(q, HX+.02f,.29f,HZ+.36f, .07f,.13f,.15f), M(PINK,0))
    } else if (kind == 3) {
        ADD(ball(q, HX-.04f,.33f,HZ+.31f,.145f), f) ADD(ball(q, HX+.06f,.33f,HZ+.31f,.09f), M(SAND,0))
        ADD(egg(p, HX+.33f,0,HZ-.10f, .17f,.19f,.14f), M(SAND,3)) ADD(ball(p, HX+.50f,0,HZ-.03f,.065f), M(GRAY,2))
    } else if (kind == 4) {
        ADD(rod(q, HX-.02f,.26f,HZ+.26f, HX-.05f,.34f,HZ+.56f, .15f,.02f), f) ADD(rod(q, HX+.06f,.27f,HZ+.28f, HX+.02f,.33f,HZ+.47f, .09f,.02f), M(PINK,3))
        if (m == f && p.z > HZ+.05f) { float w = p.y*20; if (sinf(w+1.57f) > .55f && ay < .24f && p.x < HX+.30f) m = M(WOOD,0); }
        ADD(egg(q, HX+.34f,.08f,HZ-.12f, .11f,.11f,.09f), M(WHITE,3)) ADD(ball(p, HX+.45f,0,HZ-.05f,.05f), M(PINK,0))
    } else {
        ADD(ball(p, HX+.20f,0,HZ+.40f,.11f), M(RED,1)) ADD(ball(p, HX+.03f,0,HZ+.47f,.135f), M(RED,1)) ADD(ball(p, HX-.16f,0,HZ+.42f,.11f), M(RED,1))
        ADD(rod(p, HX+.32f,0,HZ-.03f, HX+.62f,0,HZ-.09f, .12f,.025f), M(ORANGE,1)) ADD(egg(p, HX+.40f,0,HZ-.24f, .06f,.07f,.11f), M(RED,1))
    }
    if (kind == 1) { ADD(ball(q, HX+.215f,.245f,HZ+.38f,.125f), M(GRAY,3)) ADD(ball(q, HX+.30f,.245f,HZ+.41f,.075f), M(GRAY,2)) }
    else { ADD(ball(q, HX+.265f,.215f,HZ+.12f,.145f), M(GRAY,3)) ADD(ball(q, HX+.355f,.225f,HZ+.13f,.085f), M(GRAY,2)) }
    *mat = m; return d*.8f;
}
int main(int ac, char **av) {
    float c = atof(av[1]); int n, w, h, ax, ay, x, y, i, j;
    for (kind = 0; kind < 6; kind++) for (n = 0; n <= 12; n++) {
        float a = (-90+15*n)*M_PI/180, cs = cosf(a), sn = sinf(a);
        w = 2.7f*c; h = 3.3f*c; w |= 1; ax = w/2; ay = h*.63f;
        short *o = malloc(w*h*2);
        for (y = 0; y < h; y++) for (x = 0; x < w; x++) {
            int cnt[16] = {0}, tot = 0; float sum[16] = {0};
            for (j = 0; j < SS; j++) for (i = 0; i < SS; i++) {
                float sx = (x-ax+(i+.5f)/SS)/c, sy = (y-ay+(j+.5f)/SS)/c, t = 0, d; int m = 0, k; V p, q, g;
                float Ln = sqrtf(1+TILT*TILT), dy = -TILT/Ln, dz = -1/Ln, z0 = 1.9f;
                for (k = 0; k < 110; k++) {
                    float X = sx, Y = sy+TILT*z0+dy*t, Z = z0+dz*t;
                    p.x = X*cs+Y*sn; p.y = -X*sn+Y*cs; p.z = Z; d = scene(p, &m); if (d < .002f || Z < 0) break; t += d*.9f; }
                if (z0+dz*t < 0 || k == 110) continue;
                { int z; float e = .004f; q = p; q.x += e; g.x = scene(q,&z)-d; q = p; q.y += e; g.y = scene(q,&z)-d; q = p; q.z += e; g.z = scene(q,&z)-d; }
                { float l = 1/sqrtf(g.x*g.x+g.y*g.y+g.z*g.z+1e-12f), ny = (g.x*sn+g.y*cs)*l, nz = g.z*l, lam = mx(0, ny*.42f+nz*.907f), s; int r = m/100, art = m%100;
                  float hy = .42f+TILT/Ln, hz = .907f+1/Ln, hl = sqrtf(hy*hy+hz*hz), sp = powf(mx(0,(ny*hy+nz*hz)/hl), 40);
                  s = art == 1 ? 2.6f+7.6f*lam+3.4f*sp : art == 2 ? 1+2.4f*lam+2*sp : art == 3 ? 8+7*lam : 4+6.4f*lam;
                  if (r == GRAY && art == 2) s = .6f+3*sp;
                  if (p.z < .13f && r != ASPH) s -= 1.5f;
                  cnt[r]++; sum[r] += s; tot++; }
            }
            { int b = 0, k; for (k = 1; k < 16; k++) if (cnt[k] > cnt[b]) b = k; k = -1;
              if (tot*2 >= SS*SS) { float s = sum[b]/cnt[b]+.5f; k = b*16+(s < 0 ? 0 : s > 15 ? 15 : (int)s); } o[y*w+x] = k; }
        }
        /* dunkler Umriss, dann auf das Noetige zuschneiden */
        short *u = malloc(w*h*2); int x0 = w, x1 = 0, y0 = h, y1 = 0;
        for (y = 0; y < h; y++) for (x = 0; x < w; x++) { int v = o[y*w+x], e = 0;
            if (v >= 0) { e = !x || !y || x == w-1 || y == h-1 || o[y*w+x-1] < 0 || o[y*w+x+1] < 0 || o[y*w-w+x] < 0 || o[y*w+w+x] < 0; if (e) v = 9*16+1;
                if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; } u[y*w+x] = v; }
        printf("CAR%d_%d %d %d %d %d\n", kind, n, x1-x0+1, y1-y0+1, ax-x0, ay-y0);
        for (y = y0; y <= y1; y++) fwrite(u+y*w+x0, 2, x1-x0+1, stdout);
        free(o); free(u);
    }
    return 0;
}
