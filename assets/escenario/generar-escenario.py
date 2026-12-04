"""Touchgrass - arte de escenario (estilo "Noche de faroles").
Pixel doble: se dibuja a resolucion nativa y se exporta x2 con vecino mas cercano.
Contorno de 1 px nativo en tinta, 3 tonos por material, sombra fria a la izquierda,
filo de luz calida a la derecha (el lado del farol).

Uso: python3 escenario.py [carpeta_x2] [carpeta_nativa]
Por defecto: sitio/demo/img/escenario (x2) y arte/nativo/escenario (nativo)."""
from PIL import Image, ImageDraw
import os, random, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(AQUI, '..', 'sitio', 'demo', 'img', 'escenario')
NATIVO = sys.argv[2] if len(sys.argv) > 2 else os.path.join(AQUI, 'nativo', 'escenario')

def H(h): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4)) + (255,)
def mix(a, b, t): return tuple(round(a[i]*(1-t)+b[i]*t) for i in range(3)) + (255,)
INK = H('0b0e1a'); NOCHE = H('141827')
S1, S2, S3, S4 = H('232a45'), H('2f3860'), H('3d4878'), H('56639a')
FAROL, LUZ, AMBAR, COBRE = H('ffd166'), H('ffe9a8'), H('e09f3e'), H('8a5a3c')
G1, G2, G3 = H('1f4a44'), H('2c6b57'), H('47916a')
TEXTO, TEXTO2 = H('eef0f7'), H('9aa2bd')
VIVO, CORAL = H('2bb3a3'), H('ff8e72')
AZUL = H('5aa9ff'); VIOLETA = H('8b6cf0')
CLARO = (0, 0, 0, 0)

def lienzo(w, h): im = Image.new('RGBA', (w, h)); return im, ImageDraw.Draw(im)
def up(im, k=2): return im.resize((im.width*k, im.height*k), Image.NEAREST)
def contorno(img, ink=INK):
    w, h = img.size; src = img.load(); out = img.copy(); o = out.load()
    for y in range(h):
        for x in range(w):
            if src[x, y][3] == 0:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x+dx, y+dy
                    if 0 <= nx < w and 0 <= ny < h and src[nx, ny][3] > 0: o[x, y] = ink; break
    return out
def sombra_suelo(im, caja, a=110):
    """Sombra de contacto en tinta, tramada en damero (sin degradado)."""
    base = Image.new('RGBA', im.size); x0, y0, x1, y1 = caja
    cx, cy, rx, ry = (x0+x1)/2, (y0+y1)/2, (x1-x0)/2+.5, (y1-y0)/2+.5; p = base.load()
    for y in range(max(0, y0), min(im.height, y1+1)):
        for x in range(max(0, x0), min(im.width, x1+1)):
            dd = ((x-cx)/rx)**2 + ((y-cy)/ry)**2
            if dd < .62 or (dd < 1 and (x+y) % 2 == 0): p[x, y] = INK[:3] + (a,)
    base.alpha_composite(im); return base
def guardar(im, nombre):
    os.makedirs(SALIDA, exist_ok=True); os.makedirs(NATIVO, exist_ok=True)
    im.save(os.path.join(NATIVO, nombre + '.png')); up(im).save(os.path.join(SALIDA, nombre + '.png'), optimize=True)
    return nombre

# ---------- Suelo (mismas funciones aprobadas en paso1.py) ----------
def filas_rombo(w, h):
    for y in range(h):
        half = 2*(y+1) if y < h//2 else 2*(h-y)
        yield y, w//2-half, w//2+half-1
def baldosa(seed=0, grieta=False):
    r = random.Random(seed); im = Image.new('RGBA', (32, 16)); p = im.load()
    b = S2; hi = mix(b, S4, .45); lo = mix(b, INK, .45)
    for y, x0, x1 in filas_rombo(32, 16):
        for x in range(x0, x1+1): p[x, y] = b
        c = hi if y < 8 else lo
        p[x0, y] = c; p[x0+1, y] = c; p[x1, y] = c; p[x1-1, y] = c
    for _ in range(r.randint(2, 4)):
        x = r.randint(8, 23); y = r.randint(5, 10); c = r.choice([hi, lo, mix(b, S1, .5)])
        p[x, y] = c
        if r.random() < .5: p[x+1, y] = c
    if grieta:
        x, y = 11, 6
        for dx, dy in ((0, 0), (1, 0), (2, 1), (3, 1), (4, 2), (5, 2), (5, 3), (6, 4)): p[x+dx, y+dy] = lo
    return im
def pasto(seed=0, flores=False):
    r = random.Random(seed); im = Image.new('RGBA', (32, 16)); p = im.load()
    for y, x0, x1 in filas_rombo(32, 16):
        for x in range(x0, x1+1): p[x, y] = G1 if (y >= 8 and (x < x0+2 or x > x1-2)) else G2
    for _ in range(9):
        x = r.randint(7, 24); y = r.randint(4, 11); p[x, y] = G3; p[x, y+1] = G1
    if flores:
        for x, y in ((12, 6), (19, 9), (15, 11)): p[x, y] = LUZ
    return im

# ---------- Farol ----------
def farol(encendido=True):
    im, d = lienzo(16, 48); m, mh, ms = S3, S4, S1
    d.rectangle((5, 44, 10, 46), fill=ms); d.rectangle((6, 42, 9, 43), fill=m)
    d.rectangle((7, 14, 8, 42), fill=m); d.rectangle((8, 14, 8, 42), fill=mh)
    d.rectangle((4, 12, 11, 13), fill=ms)
    if encendido:
        d.rectangle((4, 4, 11, 11), fill=FAROL); d.rectangle((6, 5, 9, 10), fill=LUZ); d.rectangle((4, 4, 4, 11), fill=AMBAR)
    else:
        d.rectangle((4, 4, 11, 11), fill=S2); d.rectangle((6, 5, 9, 10), fill=S3); d.rectangle((4, 4, 4, 11), fill=S1)
        d.point((10, 5), fill=S4)
    d.rectangle((7, 4, 8, 11), fill=ms)
    d.rectangle((3, 2, 12, 3), fill=ms); d.rectangle((6, 0, 9, 1), fill=m)
    return contorno(im)

# ---------- Cordillera y ciudad (repetibles en horizontal) ----------
def perfil(w, y0, amp, seed, paso=(9, 20), valle=3):
    """Linea de cumbres periodica: devuelve la altura y para cada x en [0, w)."""
    rr = random.Random(seed); pts = []; x = 0; arriba = True
    while x < w - paso[0]:
        pts.append((x, y0 - rr.randint(amp//2, amp) if arriba else y0 + rr.randint(0, valle))); x += rr.randint(*paso); arriba = not arriba
    if len(pts) % 2: pts.pop()
    pts.append((w + pts[0][0], pts[0][1])); ys = []
    for x in range(w):
        xx = x if x >= pts[0][0] else x + w
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            if xa <= xx < xb: ys.append(round(ya + (yb-ya)*(xx-xa)/(xb-xa))); break
    return ys, pts
def macizo(w, base, seed, n, alto, hombros=True):
    """Perfil periodico de macizo: cumbres de alturas variadas, valles altos y hombros escalonados."""
    rr = random.Random(seed); paso = w//n; xs = [i*paso + rr.randint(0, paso*45//100) for i in range(n)]; pk = [(x, rr.randint(alto[0], alto[1])) for x in xs]
    pts = []
    for i, (x, hh) in enumerate(pk):
        nx, nh = pk[(i+1) % n]; nx += w if i == n-1 else 0
        pts.append((x, base-hh))
        if hombros and nx - x > 28:
            pts.append((x + (nx-x)*rr.randint(22, 36)//100, base - hh*rr.randint(50, 68)//100))
        pts.append((x + (nx-x)*rr.randint(45, 60)//100, base - min(hh, nh)*rr.randint(18, 48)//100))
        if hombros and nx - x > 40:
            pts.append((x + (nx-x)*rr.randint(70, 82)//100, base - nh*rr.randint(48, 70)//100))
    pts.append((pts[0][0]+w, pts[0][1])); ys = []
    for x in range(w):
        xx = x if x >= pts[0][0] else x + w
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            if xa <= xx < xb: ys.append(round(ya + (yb-ya)*(xx-xa)/(xb-xa))); break
    return ys, [(x, base-hh) for x, hh in pk]
def cordillera_lejana(w=320, h=64):
    im, d = lienzo(w, h); cuerpo, sombra = H('1e2644'), H('181f38'); nieve, nieve_s = S4, S3
    base = h-8; ys, cumbres = macizo(w, base, 23, 7, (24, 52))
    for x in range(w): d.line((x, ys[x], x, h), fill=cuerpo)
    p = im.load()
    for (cx, cy) in cumbres:                               # cara en sombra a la izquierda de cada cumbre
        for k in range(0, base-cy):
            y = cy + k; ancho = k*3//4 + (k % 3 == 0); filo = k//4 + (k % 5 == 0)   # la arista baja inclinada, no vertical
            for x in range(cx - ancho, cx + filo):
                xx = x % w
                if ys[xx] <= y < h: p[xx, y] = sombra
    linea = base - 21                                      # altura de la nieve
    for x in range(w):
        y0 = ys[x]
        if y0 >= linea: continue
        prof = (linea - y0)*75//100 + (2 if x % 5 in (0, 1) else 0) + (x % 3 == 0) - (x % 11 == 0)*2
        for y in range(y0, min(linea+3, y0 + max(1, prof))):
            p[x, y] = nieve_s if p[x, y] == sombra else nieve
    for x in range(w):                                     # filo claro en la cresta nevada que mira a la derecha
        if ys[x] < linea - 4 and ys[(x+1) % w] >= ys[x] and ys[(x-1) % w] >= ys[x]: p[x, ys[x]] = TEXTO2
    return im
def cordillera_cercana(w=320, h=40):
    im, d = lienzo(w, h); cuerpo, sombra, filo = H('252e52'), H('1c2342'), H('2f3860')
    base = h-10; ys, cumbres = macizo(w, base, 8, 9, (10, 26))
    for x in range(w): d.line((x, ys[x], x, h), fill=cuerpo)
    p = im.load()
    for (cx, cy) in cumbres:
        for k in range(0, base-cy):
            y = cy + k
            for x in range(cx - k - 1, cx + k//3):
                xx = x % w
                if ys[xx] <= y < h: p[xx, y] = sombra
    for x in range(w):                                    # filo de luz en las laderas que miran a la derecha
        if ys[(x+1) % w] > ys[x] and x % 2 == 0: p[x, ys[x]] = filo
    return im
def ciudad_luces(w=320, h=24):
    """Franja de ciudad: siluetas bajas con luces arriba y una base lisa de 10 px que queda tapada por la plaza."""
    im, d = lienzo(w, h); r = random.Random(3); base = H('171c30'); bloque = H('1b2138'); piso = h-10
    x = 0
    while x < w:                                          # siluetas bajas de edificios
        a = r.randint(4, 12); alto = r.choice([2, 3, 3, 4, 5, 7])
        d.rectangle((x, piso-4-alto, min(w-1, x+a-1), h), fill=bloque if alto > 3 else base); x += a
    d.rectangle((0, piso-4, w, h), fill=base)
    for _ in range(120):
        x, y = r.randint(0, w-1), r.randint(piso-9, piso-1)
        if im.getpixel((x, y))[3]: im.putpixel((x, y), r.choice([AMBAR, FAROL, COBRE, S4, COBRE, AMBAR]))
    for _ in range(9):                                    # avenidas: tiras cortas de luces
        x, y = r.randint(0, w-12), r.randint(piso-4, piso-1)
        for k in range(0, r.randint(6, 12), 2): im.putpixel(((x+k) % w, y), AMBAR)
    return im

# ---------- Cajas isometricas (2:1) ----------
def cara(d, pts, c): d.polygon(pts, fill=c)
def caja(d, cx, by, a, b, h, top, izq, der):
    """Caja con vertice frontal inferior en (cx,by); a = lado hacia la derecha, b = lado hacia la izquierda (px en x)."""
    F = (cx, by); R = (cx+a, by-a//2); L = (cx-b, by-b//2); B = (cx+a-b, by-a//2-b//2)
    U = lambda p: (p[0], p[1]-h)
    cara(d, [L, F, U(F), U(L)], izq); cara(d, [F, R, U(R), U(F)], der); cara(d, [U(L), U(F), U(R), U(B)], top)

# ---------- Fuente (3 cuadros de agua) ----------
def fuente(cuadro=0):
    W, Hh = 64, 56; im, d = lienzo(W, Hh); cx = 32
    agua, agua_s, agua_h = mix(S3, AZUL, .55), mix(S2, AZUL, .35), mix(AZUL, TEXTO, .55)
    # pileta: muro exterior
    d.ellipse((2, 26, 61, 53), fill=S1)                    # cara del muro (sombra)
    d.rectangle((2, 34, 61, 40), fill=S1)
    d.ellipse((2, 20, 61, 47), fill=S3)                    # borde superior
    d.pieslice((2, 26, 61, 53), 20, 80, fill=S2)           # cara que mira al farol (derecha)
    d.ellipse((2, 20, 61, 47), fill=S3)
    d.ellipse((6, 23, 57, 44), fill=agua_s)                # agua
    d.ellipse((8, 25, 55, 43), fill=agua)
    d.arc((2, 20, 61, 47), 300, 30, fill=S4)               # filo de luz
    d.arc((6, 23, 57, 44), 150, 250, fill=S1)
    # ondas
    ondas = [((16, 30), (40, 38), (24, 40)), ((20, 28), (44, 36), (14, 36)), ((12, 33), (36, 40), (46, 31))][cuadro]
    for (x, y) in ondas: d.line((x, y, x+4, y), fill=agua_h)
    # pedestal y plato
    d.rectangle((29, 20, 34, 35), fill=S3); d.rectangle((29, 20, 30, 35), fill=S1); d.rectangle((34, 20, 34, 35), fill=S4)
    d.ellipse((22, 14, 41, 23), fill=S1); d.ellipse((22, 12, 41, 21), fill=S3); d.ellipse((25, 14, 38, 19), fill=agua)
    d.arc((22, 12, 41, 21), 300, 40, fill=S4)
    d.rectangle((31, 8, 32, 14), fill=S4)
    # chorro y gotas
    ch = [(31, 3), (32, 3), (31, 4), (32, 4), (31, 5), (32, 6), (31, 7)]
    gotas = [[(28, 5), (35, 6), (26, 9), (37, 10), (24, 22), (39, 23)], [(29, 3), (34, 4), (27, 7), (36, 8), (23, 24), (40, 21)], [(30, 2), (33, 2), (28, 6), (35, 5), (25, 20), (38, 25)]][cuadro]
    for x, y in ch: im.putpixel((x, y - (cuadro == 1)), agua_h)
    for x, y in gotas: im.putpixel((x, y), agua_h)
    for x in ((23, 40), (24, 39), (22, 41))[cuadro]:        # caida del plato
        d.line((x, 19, x, 27 + cuadro), fill=agua_h)
    return sombra_suelo(contorno(im), (0, 30, 63, 55), 90)

# ---------- Quiosco ----------
def quiosco():
    W, Hh = 64, 80; im, d = lienzo(W, Hh); cx, by = 30, 74
    madera, madera_s, madera_h = COBRE, mix(COBRE, INK, .42), mix(COBRE, AMBAR, .5)
    caja(d, cx, by, 26, 22, 34, S3, madera_s, madera)
    # tablas
    for k in range(4, 26, 5): d.line((cx+k, by-k//2-1, cx+k, by-k//2-33), fill=madera_s)
    for k in range(5, 22, 5): d.line((cx-k, by-k//2-1, cx-k, by-k//2-33), fill=mix(madera_s, INK, .3))
    # ventana encendida (cara derecha) y repisa
    d.polygon([(cx+5, by-17), (cx+22, by-25), (cx+22, by-38), (cx+5, by-30)], fill=FAROL)
    d.polygon([(cx+8, by-20), (cx+19, by-25), (cx+19, by-35), (cx+8, by-30)], fill=LUZ)
    d.line((cx+13, by-21, cx+13, by-34), fill=AMBAR)
    d.polygon([(cx+3, by-14), (cx+24, by-24), (cx+24, by-22), (cx+3, by-12)], fill=madera_h)
    # revistas en la cara izquierda
    for i, c in enumerate((CORAL, AZUL, TEXTO)):
        x = cx-6-i*5; y = by-22-(x-cx)//(-2)
        d.rectangle((x-2, y, x, y+5), fill=mix(c, INK, .35))
    # techo a dos aguas con toldo a rayas
    A = (cx-26, by-46); B = (cx, by-33); C = (cx+30, by-48); T = (cx+2, by-60)
    d.polygon([A, B, T], fill=mix(CORAL, INK, .5)); d.polygon([B, C, T], fill=CORAL)
    for k in range(0, 30, 8):
        x0 = cx+k; d.polygon([(x0, by-33-k//2), (x0+4, by-35-k//2), T], fill=TEXTO)
    for k in range(0, 26, 8):
        x0 = cx-k; d.polygon([(x0, by-33-k//2), (x0-4, by-35-k//2), T], fill=TEXTO2)
    d.polygon([A, B, (B[0], B[1]+3), (A[0], A[1]+3)], fill=mix(CORAL, INK, .6)); d.polygon([B, C, (C[0], C[1]+3), (B[0], B[1]+3)], fill=mix(CORAL, INK, .25))
    d.rectangle((cx+1, by-64, cx+3, by-60), fill=S4)
    return sombra_suelo(contorno(im), (2, 58, 60, 79), 90)

# ---------- Arbol ----------
def arbol():
    W, Hh = 48, 72; im, d = lienzo(W, Hh); r = random.Random(4)
    tr, tr_s, tr_h = COBRE, mix(COBRE, INK, .45), mix(COBRE, AMBAR, .45)
    d.rectangle((21, 40, 26, 66), fill=tr); d.rectangle((21, 40, 22, 66), fill=tr_s); d.rectangle((26, 42, 26, 66), fill=tr_h)
    d.polygon([(19, 67), (21, 62), (26, 62), (29, 67)], fill=tr); d.line((19, 67, 21, 62), fill=tr_s)
    d.line((23, 44, 17, 37), fill=tr_s, width=2); d.line((25, 44, 31, 36), fill=tr, width=2)
    copas = [(6, 16, 30, 40, G1), (20, 20, 44, 42, G1), (10, 4, 36, 28, G1), (8, 14, 30, 36, G2), (20, 16, 42, 38, G2), (13, 4, 35, 24, G2), (26, 10, 40, 24, G3), (16, 6, 30, 16, G3), (28, 22, 41, 33, G3)]
    for x0, y0, x1, y1, c in copas: d.ellipse((x0, y0, x1, y1), fill=c)
    p = im.load()
    for _ in range(70):                                    # textura de hojas por grupos
        x, y = r.randint(6, 43), r.randint(5, 40); c = p[x, y]
        if c == G2: p[x, y] = r.choice([G1, G3]); p[min(W-1, x+1), y] = p[x, y] if p[min(W-1, x+1), y] in (G2,) else p[min(W-1, x+1), y]
        elif c == G1 and r.random() < .5: p[x, y] = G2
        elif c == G3 and r.random() < .3: p[x, y] = mix(G3, LUZ, .45)
    for y in range(8, 34):                                 # filo de luz calida a la derecha
        for x in range(W-1, 20, -1):
            if p[x, y][3]:
                if y % 2 == 0: p[x, y] = mix(G3, LUZ, .5)
                break
    return sombra_suelo(contorno(im), (8, 60, 40, 71), 100)

# ---------- Banca ----------
def banca():
    W, Hh = 40, 28; im, d = lienzo(W, Hh)
    mad, mad_s, mad_h = COBRE, mix(COBRE, INK, .42), mix(COBRE, AMBAR, .55)
    # patas (fierro)
    for x, y in ((6, 15), (27, 5)):
        d.rectangle((x, y+4, x+1, y+10), fill=S1)
    for x, y in ((14, 19), (35, 9)):
        d.rectangle((x-1, y+2, x, y+7), fill=S3)
    # asiento: paralelogramo hacia arriba a la derecha
    d.polygon([(4, 18), (12, 22), (36, 10), (28, 6)], fill=mad)
    d.line((8, 20, 32, 8), fill=mad_s); d.line((12, 22, 36, 10), fill=mad_h)
    d.polygon([(12, 22), (36, 10), (36, 12), (12, 24)], fill=mad_s)
    # respaldo
    d.polygon([(3, 8), (27, -4 + 0), (27, 3), (3, 15)], fill=mad_s)
    d.polygon([(4, 7), (28, -5), (28, -1), (4, 11)], fill=mad)
    d.line((4, 7, 28, -5), fill=mad_h)
    d.polygon([(4, 12), (28, 0), (28, 3), (4, 15)], fill=mad)
    d.rectangle((3, 7, 4, 19), fill=S1); d.rectangle((27, 0, 28, 7), fill=S1)
    out = Image.new('RGBA', (W, Hh)); out.alpha_composite(im, (0, 0))
    return sombra_suelo(contorno(out), (3, 17, 38, 27), 90)
def banca_v2():
    """Banca mirando hacia abajo-derecha. Lienzo con aire arriba para el respaldo."""
    W, Hh = 40, 32; im, d = lienzo(W, Hh); oy = 8
    mad, mad_s, mad_h = COBRE, mix(COBRE, INK, .42), mix(COBRE, AMBAR, .55)
    P = lambda x, y: (x, y+oy)
    for x, y in ((5, 14), (27, 3)): d.rectangle((x, y+oy, x+1, y+oy+8), fill=S1)           # patas traseras
    # respaldo: dos tablas
    for dy, c in ((0, mad), (5, mad)):
        d.polygon([P(3, 4+dy), P(27, -8+dy), P(27, -5+dy), P(3, 7+dy)], fill=c)
        d.line((P(3, 4+dy), P(27, -8+dy)), fill=mad_h); d.line((P(3, 7+dy), P(27, -5+dy)), fill=mad_s)
    d.rectangle((2, oy+3, 3, oy+17), fill=S3); d.rectangle((27, oy-9, 28, oy+5), fill=S3)    # postes
    d.point([(3, oy+3), (28, oy-9)], fill=S4)
    # asiento
    d.polygon([P(4, 15), P(12, 19), P(36, 7), P(28, 3)], fill=mad)
    d.line((P(8, 17), P(32, 5)), fill=mad_s); d.line((P(5, 15), P(28, 4)), fill=mad_h)
    d.polygon([P(12, 19), P(36, 7), P(36, 9), P(12, 21)], fill=mad_s)
    for x, y in ((12, 21), (35, 9)): d.rectangle((x, y+oy, x+1, y+oy+1), fill=S3)           # patas delanteras
    return sombra_suelo(contorno(im), (3, oy+13, 38, oy+23), 90)

# ---------- Escenario del evento ----------
def escenario(vivo=False):
    W, Hh = 112, 112; im, d = lienzo(W, Hh); cx, by = 52, 106
    # tarima
    caja(d, cx, by, 52, 44, 8, S3, S1, S2)
    for k in range(8, 52, 8): d.line((cx+k, by-k//2-1, cx+k, by-k//2-7), fill=S1)
    d.line((cx-44, by-22-8, cx, by-8), fill=S4); d.line((cx, by-8, cx+52, by-26-8), fill=S4)
    # torres (reticulado) atras: izquierda y derecha del fondo
    Lb = (cx-40, by-28); Rb = (cx+48-40+44-44+4, by-52)     # base de las torres sobre la tarima
    Lb = (cx-38, by-30); Rb = (cx+14, by-56)
    alto = 46
    for (x, y) in (Lb, Rb):
        d.rectangle((x, y-alto, x+3, y), fill=S2); d.rectangle((x, y-alto, x, y), fill=S1); d.rectangle((x+3, y-alto, x+3, y), fill=S4)
        for k in range(4, alto, 6): d.point([(x+1, y-k), (x+2, y-k-3)], fill=S1)
    # pantalla / telon de fondo entre las torres (plano inclinado iso)
    p0 = (Lb[0]+4, Lb[1]-4); p1 = (Rb[0]-1, Rb[1]-3); top = 34
    pant = [p0, p1, (p1[0], p1[1]-top), (p0[0], p0[1]-top)]
    if vivo:
        d.polygon(pant, fill=mix(VIVO, INK, .35))
        inner = [(p0[0]+3, p0[1]-4), (p1[0]-3, p1[1]-3), (p1[0]-3, p1[1]-top+3), (p0[0]+3, p0[1]-top+5)]
        d.polygon(inner, fill=VIVO)
        # barras de sonido en la pantalla
        for i, hh in enumerate((6, 12, 9, 16, 7, 13, 10, 5)):
            x = p0[0]+8+i*5; yb = p0[1]-8-(x-p0[0])//2
            d.rectangle((x, yb-hh, x+2, yb), fill=mix(VIVO, TEXTO, .7))
        d.rectangle((p0[0]+5, p0[1]-top+7, p0[0]+8, p0[1]-top+10), fill=TEXTO)      # punto "en vivo"
    else:
        d.polygon(pant, fill=S1)
        inner = [(p0[0]+3, p0[1]-4), (p1[0]-3, p1[1]-3), (p1[0]-3, p1[1]-top+3), (p0[0]+3, p0[1]-top+5)]
        d.polygon(inner, fill=mix(S1, INK, .35))
        d.line((p0[0]+8, p0[1]-top+12, p0[0]+20, p0[1]-top+6), fill=S2)
    # viga superior con focos
    d.polygon([(Lb[0], Lb[1]-alto), (Rb[0]+3, Rb[1]-alto), (Rb[0]+3, Rb[1]-alto-4), (Lb[0], Lb[1]-alto-4)], fill=S3)
    d.line((Lb[0], Lb[1]-alto-4, Rb[0]+3, Rb[1]-alto-4), fill=S4)
    for i in range(4):
        x = Lb[0]+8+i*12; y = Lb[1]-alto-(x-Lb[0])//2+1
        d.rectangle((x, y, x+4, y+4), fill=S1)
        d.rectangle((x+1, y+3, x+3, y+5), fill=(FAROL if vivo else S2))
        if vivo: d.point((x+2, y+4), fill=LUZ)
    # parlantes a los lados
    for (x, y) in ((cx-30, by-18), (cx+36, by-30)):
        d.rectangle((x, y-12, x+7, y), fill=S1); d.rectangle((x+7, y-12, x+7, y), fill=S3)
        d.rectangle((x+2, y-10, x+5, y-7), fill=S2 if not vivo else S4); d.rectangle((x+2, y-5, x+5, y-2), fill=S2 if not vivo else S4)
    # microfono al centro
    mx, my = cx+6, by-22
    d.rectangle((mx, my-14, mx, my), fill=S4); d.rectangle((mx-1, my-16, mx+1, my-14), fill=TEXTO2 if not vivo else TEXTO)
    d.rectangle((mx-2, my, mx+2, my), fill=S4)
    # banderines
    if vivo:
        for i, c in enumerate((CORAL, FAROL, VIVO, CORAL, FAROL, VIVO, CORAL)):
            x = Lb[0]+6+i*7; y = Lb[1]-alto-(x-Lb[0])//2+8
            d.polygon([(x, y), (x+3, y-1), (x+1, y+4)], fill=c)
    return sombra_suelo(contorno(im), (4, 82, 108, 111), 90)

# ---------- Puerta con marco para el QR ----------
def puerta():
    W, Hh = 72, 88; im, d = lienzo(W, Hh)
    # dos pilares de piedra en diagonal (la puerta mira abajo-derecha)
    def pilar(cx, by, alto):
        caja(d, cx, by, 8, 8, alto, S4, S1, S3)
        for k in range(8, alto, 9):
            d.line((cx-8, by-4-k, cx, by-k), fill=mix(S1, INK, .35)); d.line((cx, by-k, cx+8, by-4-k), fill=S2)
        caja(d, cx, by-alto, 10, 10, 3, S4, S2, S3)                                       # capitel
    A = (14, 60); B = (46, 76)
    pilar(A[0], A[1], 44)
    # arco / dintel entre pilares
    d.polygon([(A[0], A[1]-52), (B[0], B[1]-52), (B[0], B[1]-44), (A[0], A[1]-44)], fill=S3)
    d.polygon([(A[0], A[1]-52), (B[0], B[1]-52), (B[0]+6, B[1]-55), (A[0]+6, A[1]-55)], fill=S4)
    d.line((A[0], A[1]-44, B[0], B[1]-44), fill=S1)
    d.line((A[0], A[1]-45, B[0], B[1]-45), fill=S2)
    # letrero colgante con farolito
    lx, ly = 30, 26
    d.rectangle((lx-1, ly, lx, ly+5), fill=S1); d.rectangle((lx-3, ly+5, lx+2, ly+11), fill=FAROL); d.rectangle((lx-2, ly+6, lx+1, ly+10), fill=LUZ)
    d.rectangle((lx-4, ly+4, lx+3, ly+5), fill=S1); d.rectangle((lx-3, ly+11, lx+2, ly+11), fill=S1)
    pilar(B[0], B[1], 44)
    # panel del QR: tablero sobre un poste, delante y a la derecha
    px, py = 60, 84
    d.rectangle((px-1, py-22, px, py), fill=S3); d.rectangle((px, py-22, px, py), fill=S4)
    d.rectangle((px-3, py, px+2, py+1), fill=S1)
    d.rectangle((px-9, py-42, px+8, py-22), fill=S1)                                       # marco
    d.rectangle((px-8, py-41, px+7, py-25), fill=TEXTO)                                    # fondo claro del QR (16x17)
    d.rectangle((px-9, py-24, px+8, py-22), fill=S3)
    d.point([(px-7, py-23), (px-5, py-23), (px-3, py-23)], fill=FAROL)                     # lucecitas del lector
    return sombra_suelo(contorno(im), (2, 56, 70, 87), 90)
# Posicion del fondo claro del QR dentro de puerta.png (nativo): x 52..67, y 43..59
QR_NATIVO = (52, 43, 16, 17)

def todo():
    hechos = []
    hechos.append(guardar(cordillera_lejana(), 'cordillera-lejana'))
    hechos.append(guardar(cordillera_cercana(), 'cordillera-cercana'))
    hechos.append(guardar(ciudad_luces(), 'ciudad-luces'))
    for i, (s, g) in enumerate(((3, False), (11, False), (20, True))): hechos.append(guardar(baldosa(s, g), f'baldosa-{i+1}'))
    hechos.append(guardar(pasto(2), 'pasto-1')); hechos.append(guardar(pasto(9, True), 'pasto-2'))
    hechos.append(guardar(farol(True), 'farol-encendido')); hechos.append(guardar(farol(False), 'farol-apagado'))
    for i in range(3): hechos.append(guardar(fuente(i), f'fuente-{i+1}'))
    hechos.append(guardar(quiosco(), 'quiosco')); hechos.append(guardar(arbol(), 'arbol')); hechos.append(guardar(banca_v2(), 'banca'))
    hechos.append(guardar(escenario(False), 'escenario-apagado')); hechos.append(guardar(escenario(True), 'escenario-vivo'))
    hechos.append(guardar(puerta(), 'puerta'))
    return hechos

def lamina(nombres, archivo, k=3):
    """Hoja de revision: todas las piezas ampliadas sobre fondo noche."""
    ims = [Image.open(os.path.join(NATIVO, n + '.png')) for n in nombres]
    w = sum(i.width*k + 16 for i in ims) + 16; h = max(i.height for i in ims)*k + 32
    out = Image.new('RGBA', (w, h), NOCHE); x = 16
    for i in ims:
        s = up(i, k); out.alpha_composite(s, (x, h-16-s.height)); x += s.width + 16
    out.save(archivo)

if __name__ == '__main__':
    print(len(todo()), 'imagenes en', os.path.normpath(SALIDA), 'y', os.path.normpath(NATIVO))
