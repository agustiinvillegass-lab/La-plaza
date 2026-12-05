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
    agua, agua_s, agua_h = H('2b5d8a'), mix(H('2b5d8a'), INK, .3), H('4f93c4')   # azules de agua nuevos (antes: mezclas con el azul de taller)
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

# ====================================================================
# PIEZAS NUEVAS DE LA PLAZA GRANDE (suelos, bordes, mobiliario, primer plano y fondo)
# Convencion de la grilla: +x baja hacia la derecha (lado SE), +y baja hacia la izquierda (lado SO).
# Vertices del rombo: N arriba, E derecha, S abajo, O izquierda. Lados: NE, NO, SE, SO.
# ====================================================================
import math
MAD, S23, G23, SETO = H('b07a4f'), H('364069'), H('3a7d60'), H('173a36')
A1, A2, GRAV = H('2b5d8a'), H('4f93c4'), H('4a4f6a')
PANEL, BORDE = H('1d2236'), H('2f3650')
MURAL, ROSA, CANCHA = H('e8a33d'), H('e0567a'), H('4caf6e')
MAD_S = mix(COBRE, INK, .42)

def _rombo(): return [(x, y) for y, x0, x1 in filas_rombo(32, 16) for x in range(x0, x1+1)]

def mata(im, matas, c0, c1, c2, wrap=None):
    """Follaje por matas (cx, cy, rx, ry): sombra abajo-izquierda, luz arriba-derecha, tramado en damero."""
    p = im.load(); W, Hh = im.size
    for cx, cy, rx, ry in matas:
        for y in range(int(cy-ry), int(cy+ry)+1):
            if not 0 <= y < Hh: continue
            for x in range(int(cx-rx), int(cx+rx)+1):
                dx, dy = (x-cx)/rx, (y-cy)/ry; dd = dx*dx + dy*dy
                if dd > .97: continue
                xx = x % wrap if wrap else x
                if not 0 <= xx < W: continue
                l = (dx - dy)*.7; c = c1
                if dd > .5 and l > .45: c = c2
                elif dd > .3 and l > .2 and (x+y) % 2 == 0: c = c2
                elif l < -.4: c = c0
                elif l < -.12 and (x+y) % 2 == 0: c = c0
                p[xx, y] = c

# ---------- Suelos nuevos (rombos 32x16 nativos; se solapan 1 linea con el vecino, igual que baldosa) ----------
def adoquin(seed=0, claro=False):
    """Adoquin chico en hiladas trabadas (piedras de 7 x 2 px nativos). Sin marco: el dibujo es periodico
    con la grilla (periodo 8 x 4), asi que no deja costura entre baldosas vecinas."""
    r = random.Random(seed); im = Image.new('RGBA', (32, 16)); p = im.load()
    if claro: junta, tonos, luz = S2, [S3, S3, S3, S23], mix(S3, S4, .45)
    else: junta, tonos, luz = mix(S2, INK, .38), [S2, S2, S2, S23], S23
    px = set(_rombo()); piedras = {}
    for x, y in px: piedras.setdefault((y//2, (x - 4*((y//2) % 2))//8), []).append((x, y))
    for (fila, k), pts in piedras.items():
        x0 = 8*k + 4*(fila % 2); entera = all((x0 + i, 2*fila + j) in px for i in range(8) for j in range(2))
        base = r.choice(tonos) if entera else tonos[0]
        for x, y in pts:
            i = x - x0; arriba = y % 2 == 0
            if i == 7: c = junta
            elif arriba and i >= 4: c = luz if base == tonos[0] else base
            elif not arriba and i <= 1: c = mix(base, junta, .5)
            else: c = base
            p[x, y] = c
    return im
def gravilla(seed=0):
    r = random.Random(seed); im = Image.new('RGBA', (32, 16)); p = im.load()
    lo, hi = mix(GRAV, INK, .3), mix(GRAV, LUZ, .28)
    for x, y in _rombo(): p[x, y] = GRAV
    for x, y in _rombo():
        t = r.random()
        if t < .13:
            p[x, y] = lo
            if p[min(31, x+1), y] == GRAV and r.random() < .5: p[min(31, x+1), y] = lo
        elif t < .19: p[x, y] = hi
    return im
def madera(seed=0):
    """Deck: tablas a lo largo del eje x de la grilla (bajan hacia la derecha)."""
    r = random.Random(seed); im = Image.new('RGBA', (32, 16)); p = im.load()
    tonos = [mix(COBRE, INK, .14), mix(COBRE, INK, .26), mix(COBRE, INK, .08), mix(COBRE, INK, .2)]
    sep = mix(COBRE, INK, .58); juntas = {i: r.randrange(4, 30, 2) for i in range(-3, 4)}
    for x, y in _rombo():
        a = x - 2*y; i = a//8; m = a % 8
        if m < 2: c = sep
        else:
            c = tonos[i % 4]
            if m >= 6: c = mix(c, MAD, .5)
            if (x + 2*y - juntas[i]) % 32 < 2 and -2 <= i <= 1: c = sep
        p[x, y] = c
    if seed % 2:                                           # nudo
        for (x, y) in ((13, 9), (14, 9)): p[x, y] = sep
    return im
def _flor(p, x, y, c):
    p[x, y] = c; p[x+1, y] = c; p[x, y+1] = G1; p[x+1, y+1] = G1
    if c == CORAL: p[x, y-1] = mix(CORAL, LUZ, .4)
    elif c == TEXTO: p[x+1, y] = LUZ
def pasto_flores(seed=0, n=3):
    im = pasto(seed); p = im.load(); r = random.Random(seed*7 + 1); puestos = []
    for k in range(n):
        for _ in range(40):
            x, y = r.randint(8, 22), r.randint(4, 10)
            if all(abs(x-a) + 2*abs(y-b) > 7 for a, b in puestos): break
        puestos.append((x, y)); _flor(p, x, y, (CORAL, LUZ, TEXTO)[(k + seed) % 3])
    return im
def pasto_alto(seed=0):
    r = random.Random(seed); im = pasto(seed); p = im.load(); punta = mix(G3, LUZ, .45)
    dentro = lambda x, y: 0 <= x < 32 and 0 <= y < 16 and im.getpixel((x, y))[3]
    for gy in range(3, 13, 2):
        for gx in range(4, 28, 3):
            x, y = gx + r.randint(-1, 1) + (gy % 4 == 1), gy + r.randint(0, 1); t = r.choice((-1, 0, 0, 1))
            if not all(dentro(x + dx, yy) for dx in (-2, 2) for yy in (y-2, y+1)): continue
            p[x, y+1] = G1; p[x, y] = G23; p[x, y-1] = G3; p[x + t, y-2] = punta if r.random() < .45 else G3
    return im
def agua(cuadro=0):
    im = Image.new('RGBA', (32, 16)); p = im.load(); hondo = mix(A1, INK, .22); brillo = mix(A2, LUZ, .5)
    for x, y in _rombo(): p[x, y] = hondo if ((x + 2*y) % 16 < 5 and (x + y) % 2 == 0) else A1
    ondas = [[(9, 6, 4), (19, 4, 3), (15, 9, 5), (23, 9, 3), (6, 9, 2), (13, 12, 3)], [(11, 5, 3), (20, 6, 4), (8, 8, 3), (17, 11, 4), (24, 8, 2), (14, 3, 2)]][cuadro]
    for x, y, l in ondas:
        for k in range(l): p[x+k, y] = A2
    for x, y in ([(12, 6), (22, 10)], [(14, 5), (19, 11)])[cuadro]: p[x, y] = brillo
    return im

# ---------- Soleras (se dibujan encima del pasto) ----------
def solera(lados):
    """Borde de piedra clara de 3 lineas a lo largo de los lados dados ('ne','no','se','so')."""
    im = Image.new('RGBA', (32, 16)); p = im.load(); lados = set(lados)
    for x, y in _rombo():
        k = {'ne': (17 - (x - 2*y))//2, 'no': ((x + 2*y) - 14)//2, 'se': (47 - (x + 2*y))//2, 'so': ((x - 2*y) + 16)//2}
        largo = {'ne': x + 2*y, 'so': x + 2*y, 'no': x - 2*y, 'se': x - 2*y}
        c = None
        for l in ('se', 'so'):                             # cara exterior (queda contra la losa)
            if l in lados and k[l] == 0: c = S2 if l == 'se' else S1
        if c is None:
            for l in lados:
                if (l in ('ne', 'no') and k[l] < 2) or (l in ('se', 'so') and 1 <= k[l] <= 2):
                    c = S3 if largo[l] % 16 < 2 else S4
                    if l in ('no', 'se') and c == S4 and k[l] == (0 if l == 'no' else 1): c = mix(S4, LUZ, .25)
        if c is None:
            for l in ('ne', 'no'):                         # cara interior (mira al pasto)
                if l in lados and k[l] == 2: c = S1 if l == 'ne' else S2
        if c: p[x, y] = c
    return im

# ---------- Marcas de piso ----------
def rayuela():
    """Rayuela de tiza sobre 3 baldosas apiladas en vertical (diagonal de la grilla). Sin numeros: puntos."""
    im = Image.new('RGBA', (32, 48)); p = im.load(); r = random.Random(3)
    tiza, tiza2 = mix(TEXTO, INK, .18), TEXTO2
    celdas = [(8, 40), (0, 36), (16, 36), (8, 32), (0, 28), (16, 28), (8, 24), (0, 20), (16, 20), (8, 16)]
    for cx, cy in celdas:
        for y, x0, x1 in filas_rombo(16, 8):
            for x in (x0, x0+1, x1-1, x1):
                if r.random() < .9: p[cx+x, cy+y] = tiza if r.random() < .7 else tiza2
    puntos = [CORAL, LUZ, VIVO, CORAL, LUZ, VIVO, CORAL, LUZ, VIVO, CORAL]
    for n, ((cx, cy), c) in enumerate(zip(celdas, puntos)):
        for k in range(1 + n % 3): p[cx + 6 + 2*k - (n % 3), cy + 3 + (k % 2)] = c
    for y in range(6, 17):                                 # "cielo": medio circulo tramado arriba
        for x in range(8, 24):
            dd = ((x-15.5)/8)**2 + ((y-16)/8)**2
            if y < 16 and .72 < dd <= 1.05 and r.random() < .9: p[x, y] = tiza
            elif y < 15 and dd <= .72 and (x + y) % 2 == 0 and (x//2 + y) % 2 == 0: p[x, y] = LUZ
    return im
def manta():
    """Manta de picnic a cuadros coral y crema (rombo de 24 x 12 nativo centrado en la baldosa)."""
    im = Image.new('RGBA', (32, 16)); p = im.load()
    for y, x0, x1 in filas_rombo(24, 12):
        for x in range(x0, x1+1):
            X, Y = x+4, y+2; a = (X + 2*Y + 2)//8 + (X - 2*Y + 32)//8
            c = CORAL if a % 2 else LUZ
            if y >= 6 and x in (x0, x0+1, x1-1, x1): c = mix(c, INK, .3)
            p[X, Y] = c
    return contorno(im)

# ---------- Andamiaje isometrico para objetos ----------
class Iso:
    """Lienzo con una huella de a x b baldosas centrada y apoyada abajo. Coordenadas (u, v, z) en px nativos:
    u baja a la derecha (eje x de la grilla), v baja a la izquierda (eje y), z sube. 16 unidades = 1 baldosa."""
    def __init__(s, W, Hh, a=1, b=1, pie=1):
        s.im, s.d = lienzo(W, Hh); s.W, s.H, s.a, s.b = W, Hh, a, b
        s.ox = W//2 + (b-a)*8; s.oy = Hh - pie - (a+b)*8
    def P(s, u, v, z=0): return (s.ox + u - v, s.oy + (u+v)/2 - z)
    def cara(s, pts, c): s.d.polygon([s.P(*q) for q in pts], fill=c)
    def linea(s, a, b, c, w=1): s.d.line([s.P(*a), s.P(*b)], fill=c, width=w)
    def caja(s, u0, v0, u1, v1, z0, z1, top, izq, der):
        s.cara([(u0, v1, z0), (u1, v1, z0), (u1, v1, z1), (u0, v1, z1)], izq)
        s.cara([(u1, v1, z0), (u1, v0, z0), (u1, v0, z1), (u1, v1, z1)], der)
        s.cara([(u0, v0, z1), (u1, v0, z1), (u1, v1, z1), (u0, v1, z1)], top)
    def poste(s, u, v, z0, z1, c, luz=None, sombra=None, w=2):
        x, y0 = s.P(u, v, z0); y1 = s.P(u, v, z1)[1]; x = int(x) - w//2; y0, y1 = int(y0), int(y1)
        s.d.rectangle((x, y1, x+w-1, y0), fill=c)
        if sombra: s.d.line((x, y1, x, y0), fill=sombra)
        if luz: s.d.line((x+w-1, y1, x+w-1, y0), fill=luz)
    def ancla(s): return (s.W, 2*(s.H - 1 - 4*(s.a + s.b)))    # en px exportados (x2)
    def fin(s, huella=None, a=90, bajo=None):
        out = contorno(s.im)
        if huella: out = sombra_rombo(out, s, *huella, a=a)
        if bajo: bajo = bajo.copy(); bajo.alpha_composite(out); out = bajo
        return out
def sombra_rombo(im, g, u0, v0, u1, v1, a=90):
    """Sombra de contacto con la forma de la huella, corrida a la izquierda, borde tramado."""
    m = Image.new('L', im.size, 0); dm = ImageDraw.Draw(m)
    dm.polygon([g.P(u0-2, v0-2), g.P(u1+2, v0-2), g.P(u1+2, v1+2), g.P(u0-2, v1+2)], fill=1)
    dm.polygon([g.P(u0, v0), g.P(u1, v0), g.P(u1, v1), g.P(u0, v1)], fill=2)
    base = Image.new('RGBA', im.size); p = base.load(); pm = m.load(); W, Hh = im.size
    for y in range(Hh):
        for x in range(W):
            t = pm[min(W-1, x+2), y]
            if t == 2 or (t == 1 and (x+y) % 2 == 0): p[x, y] = INK[:3] + (a,)
    base.alpha_composite(im); return base

# ---------- Mobiliario ----------
def jardinera():
    g = Iso(32, 24)
    g.caja(2, 2, 14, 14, 0, 6, S4, S1, S3)
    g.cara([(4, 4, 6), (12, 4, 6), (12, 12, 6), (4, 12, 6)], mix(COBRE, INK, .55))
    g.linea((14, 13, 3), (14, 3, 3), S2); g.linea((3, 14, 3), (13, 14, 3), mix(S1, INK, .35))
    mata(g.im, [(11, 9, 4, 3), (21, 9, 4, 3), (16, 6, 6, 4)], G1, G2, G3)
    for (x, y), c in zip(((13, 6), (19, 4), (17, 9), (23, 9), (9, 10)), (CORAL, LUZ, TEXTO, CORAL, LUZ)): g.im.putpixel((x, y), c)
    return g.fin((2, 2, 14, 14))
def mesa_sillas():
    g = Iso(32, 32); d = g.d
    def silla(u0, v0, resp):
        g.caja(u0, v0, u0+5, v0+5, 0, 5, MAD, MAD_S, COBRE)
        if resp == 'u': g.caja(u0, v0, u0+1, v0+5, 5, 11, MAD, MAD_S, COBRE)
        else: g.caja(u0, v0, u0+5, v0+1, 5, 11, MAD, MAD_S, COBRE)
    silla(1, 10, 'u'); silla(10, 1, 'v')
    x, y = g.P(8, 8, 0); x, y = int(x), int(y)
    d.ellipse((x-3, y-1, x+2, y+1), fill=S1); d.rectangle((x-1, y-9, x, y), fill=S3); d.line((x-1, y-9, x-1, y), fill=S1)
    d.ellipse((x-8, y-12, x+7, y-5), fill=MAD_S); d.ellipse((x-8, y-13, x+7, y-6), fill=MAD)
    d.arc((x-8, y-13, x+7, y-6), 290, 40, fill=mix(MAD, LUZ, .55))
    d.rectangle((x-3, y-11, x-2, y-10), fill=TEXTO); d.point((x-2, y-11), fill=CORAL); d.rectangle((x+2, y-9, x+3, y-9), fill=LUZ)
    return g.fin((2, 2, 14, 14))
def mesa_larga():
    """Mesa de trabajo con dos computadores. Huella 2 x 1: el largo va en el eje x de la grilla."""
    g = Iso(64, 40, 2, 1)
    g.caja(5, 1, 27, 3, 0, 4, MAD, MAD_S, COBRE)
    for u, v in ((4, 5), (28, 5), (4, 11), (28, 11)): g.poste(u, v, 0, 8, S1)
    g.caja(3, 4, 29, 12, 8, 10, MAD, MAD_S, COBRE); g.linea((4, 8, 10), (28, 8, 10), COBRE)
    for u, c in ((7, AZUL), (19, VIVO)):
        g.cara([(u, 8, 10), (u+6, 8, 10), (u+6, 11, 10), (u, 11, 10)], S1)
        g.cara([(u, 7, 10), (u+6, 7, 10), (u+6, 7, 17), (u, 7, 17)], S1)
        g.cara([(u+1, 7, 11.5), (u+5, 7, 11.5), (u+5, 7, 16), (u+1, 7, 16)], c)
        x, y = g.P(u+2, 7, 15); g.im.putpixel((int(x), int(y)), mix(c, LUZ, .6))
    g.caja(5, 13, 27, 15, 0, 4, MAD, MAD_S, COBRE)
    return g.fin((3, 1, 29, 15))
def bancas_l():
    g = Iso(64, 48, 2, 2)
    g.caja(2, 2, 10, 10, 0, 7, S4, S1, S3); g.cara([(4, 4, 7), (8, 4, 7), (8, 8, 7), (4, 8, 7)], mix(COBRE, INK, .55))
    mata(g.im, [(28, 12, 4, 4), (36, 12, 4, 4), (32, 8, 6, 5)], G1, G2, G3)
    for (x, y), c in zip(((30, 6), (35, 9), (27, 12)), (CORAL, LUZ, TEXTO)): g.im.putpixel((x, y), c)
    g.caja(11, 2, 30, 3, 5, 12, MAD, MAD_S, COBRE); g.linea((11, 3, 9), (30, 3, 9), COBRE)       # respaldos
    g.caja(2, 11, 3, 30, 5, 12, MAD, MAD_S, COBRE); g.linea((3, 11, 9), (3, 30, 9), MAD_S)
    for u, v in ((13, 8), (28, 8), (8, 13), (8, 28)): g.poste(u, v, 0, 4, S1)
    g.caja(11, 3, 30, 9, 4, 6, MAD, MAD_S, COBRE); g.linea((11, 6, 6), (30, 6, 6), COBRE)
    g.caja(3, 11, 9, 30, 4, 6, MAD, MAD_S, COBRE); g.linea((6, 11, 6), (6, 30, 6), COBRE)
    return g.fin((2, 2, 30, 30), a=80)
def carrito():
    """Carrito de comida. Huella 2 x 1 con el largo en el eje x de la grilla."""
    g = Iso(48, 48, 2, 1); d = g.d
    for u, v in ((5, 4), (27, 4)): g.poste(u, v, 3, 20, S3, w=1)
    g.caja(5, 4, 27, 13, 3, 12, MAD, MAD_S, COBRE)
    g.cara([(5, 13, 9), (27, 13, 9), (27, 13, 12), (5, 13, 12)], mix(CORAL, INK, .45)); g.cara([(27, 13, 9), (27, 4, 9), (27, 4, 12), (27, 13, 12)], CORAL)
    for u in range(9, 27, 4): g.linea((u, 13, 3.5), (u, 13, 8), mix(MAD_S, INK, .3))
    for u in (9, 23):
        x, y = g.P(u, 13.5, 3); x, y = int(x), int(y); d.ellipse((x-3, y-3, x+3, y+3), fill=S1); d.ellipse((x-1, y-1, x+1, y+1), fill=S4)
    for u, v, c in ((9, 8, CORAL), (13, 7, LUZ), (18, 9, VIVO), (22, 7, TEXTO)):
        x, y = g.P(u, v, 12); x, y = int(x), int(y); d.rectangle((x, y-2, x+1, y), fill=c); d.point((x, y), fill=mix(c, INK, .3))
    for u, v in ((5, 13), (27, 13), (27, 4)): g.poste(u, v, 12, 21, S4, w=1)
    for i, u in enumerate(range(2, 30, 4)):                # toldo a rayas crema y ambar
        c = LUZ if i % 2 == 0 else AMBAR; zb = 19 if i % 2 == 0 else 20
        g.cara([(u, 1, 23), (u+4, 1, 23), (u+4, 16, 23), (u, 16, 23)], c)
        g.cara([(u, 16, zb), (u+4, 16, zb), (u+4, 16, 23), (u, 16, 23)], mix(c, INK, .34))
    g.cara([(30, 16, 20), (30, 1, 20), (30, 1, 23), (30, 16, 23)], mix(LUZ, INK, .12)); g.linea((30, 16, 20), (30, 1, 20), AMBAR)
    x, y = g.P(20, 15, 15); x, y = int(x), int(y)          # luz colgante
    d.line((x, y-4, x, y-2), fill=S1); d.rectangle((x-1, y-1, x+1, y+1), fill=FAROL); d.point((x, y), fill=LUZ)
    return g.fin((4, 3, 28, 14))
def bicicletero():
    """Dos bicicletas en un bicicletero. Huella 2 x 1 con el largo en el eje x de la grilla."""
    g = Iso(48, 32, 2, 1); d = g.d
    I = lambda q: (int(q[0]), int(q[1]))
    for u in (2, 16, 30): g.poste(u, 4, 0, 6, S3, w=1)
    g.linea((2, 4, 6), (30, 4, 6), S4)
    def bici(u, c):
        R, F, S, Hd, B = I(g.P(u, 13, 3)), I(g.P(u, 5, 3)), I(g.P(u, 11, 8)), I(g.P(u, 6.5, 9)), I(g.P(u, 9.5, 3))
        for (x, y) in (R, F): d.ellipse((x-2, y-3, x+2, y+3), outline=TEXTO2); d.point((x, y), fill=S3)
        d.line((Hd, F), fill=TEXTO2)
        for a, b in ((R, S), (S, B), (B, R), (S, Hd), (B, Hd)): d.line((a, b), fill=c)
        d.line((S[0]-1, S[1]-1, S[0]+1, S[1]-1), fill=S1); d.line((Hd[0]-1, Hd[1]-1, Hd[0]+2, Hd[1]-1), fill=TEXTO)
    bici(9, CORAL); bici(23, VIVO)
    return g.fin((3, 3, 29, 14), a=70)
def graderia():
    """Graderia de tres peldanos que mira al lado SO. Huella 2 x 1 con el largo en el eje x de la grilla."""
    g = Iso(64, 32, 2, 1)
    for v0, v1, z in ((2, 6.5, 7), (6.5, 11, 4.5), (11, 15.5, 2)):
        g.caja(1, v0, 31, v1, 0, z, S3, S1, S2); g.linea((1, v1, z), (31, v1, z), S4)
        g.cara([(2, v0+1, z), (30, v0+1, z), (30, v1-1.5, z), (2, v1-1.5, z)], MAD); g.linea((2, v0+1, z), (30, v0+1, z), COBRE)
        for u in range(5, 31, 6): g.linea((u, v1, 0), (u, v1, z-1), mix(S1, INK, .35))
    return g.fin((1, 2, 31, 15))
def arco_cancha():
    """Arco chico: la boca mira al lado SE (hacia +x)."""
    g = Iso(32, 32); m = Image.new('L', (32, 32), 0); dm = ImageDraw.Draw(m); Z = 15
    for pts in ([(12, 2, 0), (12, 2, Z), (4, 2, 0)], [(12, 14, 0), (12, 14, Z), (4, 14, 0)], [(12, 2, Z), (12, 14, Z), (4, 14, 0), (4, 2, 0)]):
        dm.polygon([g.P(*q) for q in pts], fill=1)
    red = Image.new('RGBA', (32, 32)); pr = red.load(); pm = m.load(); cr = mix(TEXTO2, INK, .2)
    for y in range(32):
        for x in range(32):
            if pm[x, y] and (x + y) % 2 == 0: pr[x, y] = cr
    g.linea((4, 2, 0), (4, 14, 0), TEXTO2); g.linea((4, 2, 0), (12, 2, Z), TEXTO2); g.linea((4, 14, 0), (12, 14, Z), TEXTO2)
    g.linea((4, 14, 0), (12, 14, 0), TEXTO2)
    g.poste(12, 2, 0, Z, TEXTO, sombra=TEXTO2); g.poste(12, 14, 0, Z, TEXTO, sombra=TEXTO2)
    g.linea((12, 2, Z), (12, 14, Z), TEXTO, 2)
    return g.fin((4, 2, 12, 14), a=60, bajo=red)
def pizarra():
    g = Iso(24, 40); PZ = mix(G1, INK, .55)
    g.linea((8, 8, 20), (2, 8, 0), MAD_S)
    g.linea((8, 2, 9), (9, 1, 0), COBRE); g.linea((8, 14, 9), (9, 15, 0), COBRE)
    g.cara([(8, 1, 8), (8, 15, 8), (8, 15, 26), (8, 1, 26)], COBRE)
    g.cara([(8, 2.5, 10), (8, 13.5, 10), (8, 13.5, 24.5), (8, 2.5, 24.5)], PZ)
    g.linea((8, 4, 22), (8, 11, 22), TEXTO2); g.linea((8, 4, 19), (8, 12, 19), TEXTO2); g.linea((8, 4, 16), (8, 9, 16), TEXTO2)
    g.linea((8, 9, 13), (8, 12, 13), CORAL); g.linea((8, 4, 13), (8, 6, 13), LUZ)
    g.linea((8, 1, 26), (8, 15, 26), MAD); g.linea((8, 1, 8), (8, 15, 8), MAD)
    return g.fin((5, 2, 11, 14), a=70)
def andamio():
    """Andamio con tablon. Huella 2 x 1 con el largo en el eje x de la grilla."""
    g = Iso(64, 64, 2, 1); d = g.d
    for u in (3, 29): g.poste(u, 3, 0, 38, S2, w=2)
    for z in (19, 38): g.linea((3, 3, z), (29, 3, z), S2)
    g.linea((3, 3, 0), (29, 3, 19), S1); g.linea((29, 3, 19), (3, 3, 38), S1)
    for u in (3, 29):
        for z in (10, 19, 29, 38): g.linea((u, 3, z), (u, 13, z), S3)
    g.caja(2, 4, 30, 12, 19, 21, MAD, MAD_S, COBRE); g.linea((3, 8, 21), (29, 8, 21), COBRE)
    x, y = g.P(21, 8, 21); x, y = int(x), int(y)           # tarro sobre el tablon
    d.rectangle((x, y-4, x+3, y), fill=TEXTO2); d.rectangle((x, y-4, x+3, y-4), fill=MURAL); d.line((x+3, y-3, x+3, y), fill=TEXTO); d.point((x+1, y-2), fill=MURAL)
    for u in (3, 29): g.poste(u, 13, 0, 38, S3, luz=S4, w=2)
    for z in (19, 38): g.linea((3, 13, z), (29, 13, z), S4)
    g.linea((3, 13, 0), (29, 13, 19), S2)
    for u, v in ((3, 13), (29, 13), (29, 3)):
        x, y = g.P(u, v, 0); x, y = int(x), int(y); d.rectangle((x-2, y, x+1, y), fill=S1)
    return g.fin((3, 3, 29, 13), a=70)
def tarros():
    im, d = lienzo(16, 16)
    def lata(x, y, c):
        d.rectangle((x, y+1, x+4, y+6), fill=TEXTO2); d.line((x, y+1, x, y+6), fill=S3); d.line((x+4, y+2, x+4, y+6), fill=TEXTO)
        d.rectangle((x, y, x+4, y+1), fill=c); d.line((x+1, y, x+3, y), fill=mix(c, LUZ, .45)); d.line((x+1, y+2, x+1, y+4), fill=c); d.point((x+3, y+2), fill=c)
    lata(1, 2, MURAL); lata(10, 3, ROSA); lata(5, 8, AZUL)
    return sombra_suelo(contorno(im), (0, 9, 15, 15), 80)
def pergola():
    """Pergola de madera con enredadera y guirnalda. Huella 3 x 2 (3 en el eje x de la grilla)."""
    g = Iso(96, 80, 3, 2); d = g.d
    def pilar(u, v):
        g.caja(u-2, v-2, u+2, v+2, 0, 3, S4, S1, S3); g.poste(u, v, 2, 32, COBRE, luz=MAD, sombra=MAD_S, w=3)
    for u in (3, 24, 45): pilar(u, 3)
    g.caja(1, 2, 47, 4, 32, 35, MAD, MAD_S, COBRE)
    for u in (3, 24, 45): pilar(u, 29)
    g.caja(1, 28, 47, 30, 32, 35, MAD, MAD_S, COBRE)
    for u in range(2, 46, 6): g.caja(u, 0, u+2, 32, 35, 37, MAD, MAD_S, COBRE)
    mata(g.im, [(24, 19, 7, 4), (31, 14, 8, 5), (41, 11, 7, 4), (35, 20, 6, 4), (50, 13, 5, 3), (17, 24, 5, 4)], G1, G2, G3)
    mata(g.im, [(14, 28, 5, 4), (13, 35, 3, 4), (15, 41, 3, 3)], G1, G2, G3)
    for (x, y), c in zip(((27, 12), (37, 9), (20, 22), (13, 31), (45, 12), (33, 19)), (CORAL, LUZ, CORAL, LUZ, TEXTO, CORAL)): g.im.putpixel((x, y), c)
    for u0, u1 in ((3, 24), (24, 45)):                     # guirnalda bajo la viga de adelante
        pts = [g.P(u0 + (u1-u0)*t/12, 31, 31 - 5*4*(t/12)*(1-t/12)) for t in range(13)]
        d.line(pts, fill=S1)
        for t in (2, 4, 6, 8, 10):
            x, y = int(pts[t][0]), int(pts[t][1]); d.rectangle((x, y+1, x+1, y+2), fill=FAROL); d.point((x+1, y+1), fill=LUZ)
    return g.fin((2, 2, 46, 30), a=60)
def carpa():
    """Carpa abierta del hackathon. Huella 3 x 3. Solo se ve el piso iluminado de la mitad de adelante."""
    g = Iso(96, 88, 3, 3); d = g.d; p = g.im.load()
    V, Vs, Vl = VIOLETA, mix(VIOLETA, INK, .45), mix(VIOLETA, LUZ, .3); piso = mix(VIOLETA, INK, .72)
    g.cara([(5, 5, 0), (43, 5, 0), (43, 43, 0), (5, 43, 0)], piso)
    cx, cy = g.P(34, 34)                                   # charco de luz calida en el piso
    for y in range(40, 88):
        for x in range(96):
            dd = ((x-cx)/30)**2 + ((y-cy)/10)**2
            if p[x, y] == piso and (dd < .35 or (dd < 1 and (x+y) % 2 == 0)): p[x, y] = mix(AMBAR, INK, .35) if dd > .12 else AMBAR
    g.caja(34, 12, 40, 30, 5, 7, MAD, MAD_S, COBRE)        # mesa de la derecha con una pantalla
    g.cara([(36, 16, 7), (36, 22, 7), (36, 22, 13), (36, 16, 13)], S1); g.cara([(36, 17, 8), (36, 21, 8), (36, 21, 12), (36, 17, 12)], VIVO)
    for u, v in ((13, 39), (29, 39), (29, 35)): g.poste(u, v, 0, 5, S1)
    g.caja(12, 34, 30, 40, 5, 7, MAD, MAD_S, COBRE)        # mesa de la izquierda con dos pantallas
    for u, c in ((14, AZUL), (22, LUZ)):
        g.cara([(u, 36, 7), (u+6, 36, 7), (u+6, 36, 13), (u, 36, 13)], S1); g.cara([(u+1, 36, 8), (u+5, 36, 8), (u+5, 36, 12), (u+1, 36, 12)], c)
    for u, v in ((5, 43), (43, 5), (43, 43)): g.poste(u, v, 0, 26, S4, sombra=S2, w=2)
    L, F, R, A = (2, 46, 26), (46, 46, 26), (46, 2, 26), (24, 24, 56)
    g.cara([L, F, A], Vs); g.cara([F, R, A], V)
    for t in (1/3, 2/3):
        g.linea((2 + 44*t, 46, 26), A, mix(Vs, INK, .3)); g.linea((46, 46 - 44*t, 26), A, mix(V, INK, .22))
    g.linea(F, A, Vl); g.linea(R, A, Vl)
    for i in range(11):                                    # cenefa a dos colores
        k = 2 + 4*i; zb = 22 if i % 2 else 21
        g.cara([(k, 46, zb), (k+4, 46, zb), (k+4, 46, 26), (k, 46, 26)], (Vs, mix(LUZ, INK, .4))[i % 2])
        g.cara([(46, 46-4*i, zb), (46, 42-4*i, zb), (46, 42-4*i, 26), (46, 46-4*i, 26)], (V, LUZ)[i % 2])
    for i in range(1, 6):                                  # ampolletas bajo la cenefa
        for q in ((2 + 44*i/6, 46, 20), (46, 2 + 44*i/6, 20)):
            x, y = g.P(*q); x, y = int(x), int(y); d.rectangle((x, y, x+1, y+1), fill=FAROL); d.point((x+1, y), fill=LUZ)
    x, y = g.P(*A); x, y = int(x), int(y)
    d.rectangle((x, y-5, x, y), fill=S4); d.polygon([(x+1, y-5), (x+5, y-3), (x+1, y-2)], fill=FAROL)
    return g.fin((5, 5, 43, 43), a=70)
def sala(abierta=False):
    """Sala de reuniones. Huella 5 x 2: 2 baldosas en el eje x y 5 en el eje y; la fachada larga mira al lado SE."""
    g = Iso(160, 120, 2, 5); d = g.d; ZT = 46
    R, Rs, Rl = ROSA, mix(ROSA, INK, .45), mix(ROSA, LUZ, .35)
    def F(v0, v1, z0, z1, c): g.cara([(29, v0, z0), (29, v1, z0), (29, v1, z1), (29, v0, z1)], c)
    def E(u0, u1, z0, z1, c): g.cara([(u0, 77, z0), (u1, 77, z0), (u1, 77, z1), (u0, 77, z1)], c)
    g.caja(3, 3, 29, 77, 0, ZT, S3, S1, S3)
    g.cara([(5, 5, ZT), (27, 5, ZT), (27, 75, ZT), (5, 75, ZT)], S2)
    g.linea((3, 3, ZT), (29, 3, ZT), S4); g.linea((5, 75, ZT), (27, 75, ZT), S1); g.linea((27, 5, ZT), (27, 75, ZT), S1)
    g.caja(11, 12, 19, 24, ZT, ZT+6, S3, S1, S2); g.linea((19, 14, ZT+3), (19, 22, ZT+3), S1)       # equipo de aire
    g.caja(10, 42, 20, 60, ZT, ZT+3, mix(AMBAR, INK, .12), mix(COBRE, INK, .4), COBRE)          # claraboya encendida
    g.linea((10, 51, ZT+3), (20, 51, ZT+3), COBRE); g.linea((12, 44, ZT+3), (12, 49, ZT+3), FAROL)
    F(3, 77, 0, 4, S2); E(3, 29, 0, 4, mix(S1, INK, .3))
    F(3, 77, 38, ZT, R); E(3, 29, 38, ZT, Rs)
    g.linea((29, 3, ZT), (29, 77, ZT), Rl); g.linea((29, 3, 38), (29, 77, 38), mix(R, INK, .35)); g.linea((3, 77, 38), (29, 77, 38), mix(Rs, INK, .3))
    luzv, luzc = (FAROL, LUZ) if abierta else (AMBAR, FAROL)
    for v0 in (8, 53):
        F(v0-1, v0+20, 12, 33, S1); F(v0, v0+19, 13, 32, luzv); F(v0+11, v0+17, 21, 30, luzc)
        g.linea((29, v0+9.5, 13), (29, v0+9.5, 32), S1); g.linea((29, v0, 24), (29, v0+19, 24), S1)
        F(v0-2, v0+21, 10.5, 12, S4)
    E(9, 23, 13, 32, mix(S1, INK, .4)); E(10, 22, 14, 31, mix(AMBAR, INK, .3)); E(10, 22, 14, 21, mix(COBRE, INK, .2))
    g.linea((16, 77, 14), (16, 77, 31), mix(S1, INK, .4))
    F(35, 45, 30, 36, S1); g.linea((29, 37, 34), (29, 43, 34), TEXTO2); g.linea((29, 37, 32), (29, 41, 32), TEXTO2)   # cartel con rayitas
    for v in (31.5, 49.5):                                 # apliques
        x, y = g.P(29, v, 24); x, y = int(x), int(y); d.rectangle((x-1, y-1, x, y+2), fill=FAROL); d.point((x, y), fill=LUZ); d.line((x-1, y-2, x, y-2), fill=S1)
    g.caja(29, 32, 32, 48, 0, 2, S4, S1, S2)               # peldano
    F(33, 47, 2, 28, S1)
    bajo = None
    if abierta:
        F(34, 46, 2, 27, FAROL); F(36, 44, 8, 27, LUZ); F(34, 46, 2, 5, AMBAR)
        g.cara([(29, 34, 2), (40, 34, 2), (40, 34, 27), (29, 34, 27)], COBRE)                   # hoja abierta hacia afuera
        g.linea((40, 34, 2), (40, 34, 27), MAD); g.cara([(31, 34, 6), (38, 34, 6), (38, 34, 23), (31, 34, 23)], MAD_S)
        bajo = Image.new('RGBA', g.im.size); m = Image.new('L', g.im.size, 0); dm = ImageDraw.Draw(m)
        dm.polygon([g.P(32, 34), g.P(32, 47), g.P(54, 56), g.P(54, 27)], fill=1); dm.polygon([g.P(32, 36), g.P(32, 45), g.P(44, 48), g.P(44, 33)], fill=2)
        pm = m.load(); pb = bajo.load()
        for y in range(g.H):
            for x in range(g.W):
                if pm[x, y] == 2 or (pm[x, y] == 1 and (x + y) % 2 == 0): pb[x, y] = FAROL[:3] + (120,)
    else:
        F(34, 46, 2, 27, COBRE); F(36, 44, 5, 13, MAD_S); F(36, 44, 16, 25, MAD_S); g.linea((29, 34, 2), (29, 34, 27), MAD)
        x, y = g.P(29, 40, 14); x, y = int(x), int(y)      # candado
        d.rectangle((x-3, y-1, x+3, y+4), fill=INK); d.rectangle((x-2, y-5, x+2, y-1), fill=INK)
        d.rectangle((x-2, y, x+2, y+3), fill=FAROL); d.line((x-2, y+3, x+2, y+3), fill=AMBAR); d.line((x, y+1, x, y+2), fill=INK)
        d.line((x-1, y-4, x+1, y-4), fill=TEXTO2); d.line((x-1, y-4, x-1, y-1), fill=TEXTO2); d.line((x+1, y-4, x+1, y-1), fill=TEXTO)
    return g.fin((3, 3, 29, 77), a=80, bajo=bajo)
# Marco claro del QR dentro de arco-entrada.png, en px exportados: x, y, ancho, alto
QR_ARCO = (96, 44, 28, 28)
def arco_entrada():
    """Arco de entrada. Huella 2 x 1 con el largo en el eje y de la grilla (el frente mira al lado SE).
    El tablero claro del QR (14 x 14 nativo) va en un poste, adelante a la derecha."""
    g = Iso(64, 72, 1, 2); d = g.d
    zo = lambda v: 33 + 12*math.sin(math.pi*(v-2)/28)
    zi = lambda v: 23 + 12*math.sin(math.pi*(v-8)/16)
    for v in range(2, 30):                                 # trasdos
        dz = zo(v+1) - zo(v)
        if dz < .8: g.cara([(5, v, zo(v)), (12, v, zo(v)), (12, v+1, zo(v+1)), (5, v+1, zo(v+1))], S4 if dz > -.75 else S2)
    g.cara([(5, 30, 0), (12, 30, 0), (12, 30, zo(30)), (5, 30, zo(30))], S1)
    g.cara([(5, 8, 0), (12, 8, 0), (12, 8, zi(8)), (5, 8, zi(8))], S1)
    for v in range(8, 24):                                 # intrados
        if zi(v+1) - zi(v) > .8: g.cara([(5, v, zi(v)), (12, v, zi(v)), (12, v+1, zi(v+1)), (5, v+1, zi(v+1))], mix(S1, INK, .25))
    frente = [(12, v, zo(v)) for v in range(2, 31)] + [(12, 30, 0), (12, 24, 0)] + [(12, v, zi(v)) for v in range(24, 7, -1)] + [(12, 8, 0), (12, 2, 0)]
    g.cara(frente, S3)
    for v in (9.5, 12.5, 19.5, 22.5):                      # dovelas
        g.linea((12, v, zi(v)), (12, v + (v-16)*.3, zi(v) + 6), S2)
    g.cara([(12, 14.5, zi(16)-1), (12, 17.5, zi(16)-1), (12, 18.5, zo(16)), (12, 13.5, zo(16))], S4)
    for v0, v1 in ((2, 8), (24, 30)):
        for z in (9, 15): g.linea((12, v0, z), (12, v1, z), S2)
        g.cara([(12, v0, 0), (12, v1, 0), (12, v1, 3), (12, v0, 3)], S2); g.cara([(12, v0, 21), (12, v1, 21), (12, v1, 23), (12, v0, 23)], S4)
    x, y = g.P(8.5, 16, zi(16)); x, y = int(x), int(y)     # farol colgante
    d.line((x, y, x, y+3), fill=S1); d.rectangle((x-2, y+3, x+2, y+3), fill=S1); d.rectangle((x-2, y+4, x+2, y+8), fill=FAROL); d.rectangle((x-1, y+5, x+1, y+7), fill=LUZ); d.rectangle((x-1, y+9, x+1, y+9), fill=S1)
    bx, by = 48, 22                                        # tablero del QR
    d.rectangle((bx+6, by+15, bx+7, 56), fill=S3); d.line((bx+7, by+15, bx+7, 56), fill=S4); d.rectangle((bx+4, 56, bx+9, 57), fill=S1)
    d.rectangle((bx-1, by-1, bx+14, by+16), fill=S1); d.rectangle((bx, by, bx+13, by+13), fill=TEXTO)
    d.point([(bx+1, by+15), (bx+3, by+15), (bx+5, by+15)], fill=FAROL)
    return g.fin((5, 2, 12, 30), a=80)
def seto():
    g = Iso(32, 32); r = random.Random(6); p = g.im.load()
    g.caja(1, 1, 15, 15, 0, 13, G2, SETO, G1)
    for _ in range(150):
        x, y = r.randint(1, 30), r.randint(2, 30); c = p[x, y]; n = None
        if c == G2: n = r.choice([G3, G3, G23]) if r.random() < .55 else None
        elif c == SETO: n = r.choice([G1, mix(SETO, INK, .3)])
        elif c == G1: n = r.choice([G23, SETO, SETO])
        if n:
            p[x, y] = n
            if p[x+1, y] == c and r.random() < .6: p[x+1, y] = n
    for y in range(32):                                    # filo de luz en los cantos de la derecha
        for x in range(31, 15, -1):
            if p[x, y][3]:
                if y % 2 == 0 and y < 20: p[x, y] = mix(G3, LUZ, .45)
                break
    g.linea((1, 15, 13), (15, 15, 13), G23); g.linea((15, 15, 13), (15, 1, 13), G3)
    return g.fin((1, 1, 15, 15))
def reja():
    """Tramo de reja sobre zocalo, a lo largo del eje x de la grilla, por el medio de la baldosa (se encadena)."""
    g = Iso(32, 32); d = g.d
    g.caja(0, 6, 16, 10, 0, 4, S4, S1, S3)
    g.linea((0, 8, 8), (16, 8, 8), S2); g.linea((0, 8, 17), (16, 8, 17), S3)
    for u in (5, 9, 13):
        x, y = g.P(u, 8, 4); x, y = int(x), int(y); d.line((x, y-15, x, y), fill=S3); d.point((x, y-16), fill=S4)
    x, y = g.P(1, 8, 4); x, y = int(x), int(y)
    d.rectangle((x-1, y-17, x, y), fill=S3); d.line((x, y-17, x, y), fill=S4); d.rectangle((x-1, y-19, x, y-18), fill=S4)
    return g.fin((0, 6, 16, 10), a=70)
def guirnalda():
    """Tramo de luces de 64 px nativos: los dos extremos quedan a la misma altura (y = 2 nativo, fila 4-5 exportada)."""
    im, d = lienzo(64, 16); ys = [2 + round(9*(1 - ((x-31.5)/31.5)**2)) for x in range(64)]
    luces = Image.new('RGBA', (64, 16)); dl = ImageDraw.Draw(luces)
    for n, x in enumerate(range(4, 64, 8)):
        y = ys[x] + 1; c = (FAROL, LUZ, FAROL, AMBAR)[n % 4]
        dl.rectangle((x, y, x+1, y+1), fill=c); dl.point((x+1, y), fill=LUZ if c != LUZ else TEXTO)
    luces = contorno(luces)
    for x in range(64):
        y0 = ys[x]; y1 = ys[min(63, x+1)]
        for y in range(min(y0, y1), max(y0, y1)+1): im.putpixel((x, y), BORDE)
    im.alpha_composite(luces); return im
def _mapa(filas, col):
    assert all(len(f) == len(filas[0]) for f in filas), [len(f) for f in filas]
    im = Image.new('RGBA', (len(filas[0]), len(filas)))
    for y, f in enumerate(filas):
        for x, ch in enumerate(f):
            if ch != '.': im.putpixel((x, y), col[ch])
    return im
def perro(cuadro=0):
    """Perro chico sentado, mirando a la derecha. Dos cuadros: solo cambia la cola."""
    col = {'b': MAD, 'd': COBRE, 'k': MAD_S, 'w': LUZ, 'n': INK, 'c': CORAL, 'h': mix(MAD, LUZ, .45)}
    cuerpo = ["................",
              "................",
              ".........kbbh...",
              "........kkbbbh..",
              "........kkbnbww.",
              "........kkbbwwn.",
              ".........kbbwww.",
              "..........ccc...",
              ".........dbbw...",
              ".......ddbbbw...",
              "......dbbbbww...",
              ".....dbbbbbww...",
              ".....dbbkbbbw...",
              ".....dbkkdbb.bb.",
              "................",
              "................"]
    cola = [[(1, 7), (2, 7), (1, 8), (2, 8), (2, 9), (3, 9), (3, 10), (4, 10), (4, 11)], [(3, 6), (4, 6), (3, 7), (4, 7), (3, 8), (4, 8), (4, 9), (4, 10), (4, 11)]][cuadro]
    im = _mapa(cuerpo, col)
    for x, y in cola: im.putpixel((x, y), COBRE)
    im.putpixel(cola[0], MAD); im.putpixel(cola[1], MAD)
    return sombra_suelo(contorno(im), (3, 11, 15, 14), 80)
def pelota():
    col = {'w': TEXTO, 'c': CORAL, 't': TEXTO2}
    return contorno(_mapa(["........", "..wwww..", ".wwccww.", ".wcwwwt.", ".wwwwct.", ".twwctt.", "..tttt..", "........"], col))

# ---------- Primer plano ----------
def arbol_primer_plano():
    """Arbol grande, casi silueta, con filo de luz calida a la derecha. El tronco va a la izquierda y la copa cuelga hacia la derecha."""
    W, Hh = 96, 144; im, d = lienzo(W, Hh); p = im.load()
    T0, T1, T2 = mix(COBRE, INK, .7), mix(COBRE, INK, .5), mix(COBRE, AMBAR, .25)
    d.polygon([(19, 142), (25, 132), (27, 112), (28, 88), (30, 62), (41, 62), (41, 88), (42, 112), (44, 132), (49, 142)], fill=T0)
    d.line((33, 72, 18, 46), fill=T0, width=5); d.line((37, 72, 58, 44), fill=T0, width=5); d.line((35, 66, 37, 38), fill=T0, width=4)
    for y in range(40, 143):                               # filo de luz y corteza
        for x in range(70, 20, -1):
            if p[x, y][3]:
                p[x, y] = T2 if y % 3 else T1; p[x-1, y] = T1
                if y % 4 == 0: p[x-2, y] = T1
                break
    for x, y0, y1 in ((31, 90, 104), (34, 108, 126), (30, 116, 130), (36, 78, 88), (33, 132, 139)): d.line((x, y0, x, y1), fill=mix(COBRE, INK, .8))
    D0, D1, D2 = mix(SETO, INK, .5), SETO, G1
    matas = [(30, 58, 22, 14), (62, 60, 24, 13), (80, 50, 13, 12), (14, 46, 12, 13), (46, 44, 22, 16), (72, 36, 20, 15), (24, 30, 20, 15),
             (50, 22, 22, 15), (76, 20, 15, 12), (34, 14, 16, 10), (60, 10, 14, 8), (86, 34, 8, 9), (10, 30, 8, 9), (42, 64, 12, 8), (72, 67, 12, 7), (88, 60, 6, 6), (56, 70, 7, 5)]
    mata(im, matas, D0, D1, D2)
    for y in range(1, 80):
        for x in range(1, W-1):
            c = p[x, y]
            if c not in (D0, D1, D2): continue
            if p[x+1, y][3] == 0 and y % 2 == 0: p[x, y] = mix(G3, LUZ, .4)
            elif p[x, y-1][3] == 0 and x % 3 == 0: p[x, y] = G2
    return sombra_suelo(contorno(im), (10, 134, 60, 143), 100)
def farol_primer_plano():
    im, d = lienzo(32, 96); m, mh, ms = S3, S4, S1
    d.rectangle((8, 90, 23, 93), fill=ms); d.rectangle((10, 86, 21, 89), fill=m); d.rectangle((12, 82, 19, 85), fill=m)
    d.line((21, 86, 21, 89), fill=mh); d.line((19, 82, 19, 85), fill=mh); d.line((10, 86, 10, 89), fill=ms); d.line((12, 82, 12, 85), fill=ms); d.line((9, 90, 22, 90), fill=S2)
    d.rectangle((14, 32, 17, 82), fill=m); d.line((14, 32, 14, 82), fill=ms); d.line((17, 32, 17, 82), fill=mh)
    for y in (46, 76): d.rectangle((13, y, 18, y+1), fill=m); d.line((13, y+1, 18, y+1), fill=ms); d.point((18, y), fill=mh)
    for dx in (-1, 1):                                     # mensulas
        x = 15 if dx < 0 else 16
        d.line((x + dx*2, 36, x + dx*5, 33), fill=ms); d.point((x + dx*6, 34), fill=m)
    d.rectangle((10, 30, 21, 31), fill=ms); d.rectangle((8, 28, 23, 29), fill=m); d.line((8, 29, 23, 29), fill=ms); d.point((23, 28), fill=mh)
    d.polygon([(6, 10), (25, 10), (23, 27), (8, 27)], fill=FAROL); d.polygon([(11, 12), (20, 12), (19, 25), (12, 25)], fill=LUZ)
    d.polygon([(6, 10), (8, 10), (10, 27), (8, 27)], fill=AMBAR)
    d.rectangle((15, 10, 16, 27), fill=ms)
    d.polygon([(4, 9), (27, 9), (22, 4), (9, 4)], fill=m); d.line((4, 9, 27, 9), fill=ms); d.line((22, 4, 27, 9), fill=mh); d.line((9, 4, 22, 4), fill=mh)
    d.rectangle((14, 1, 17, 3), fill=m); d.point((17, 1), fill=mh); d.line((14, 1, 14, 3), fill=ms)
    return sombra_suelo(contorno(im), (3, 86, 28, 95), 100)

# ---------- Fondo (tiras repetibles en horizontal) ----------
def edificios(w=320, h=80):
    im, d = lienzo(w, h)
    def fila(color, alto, ancho, seed, dens, luces):
        rr = random.Random(seed); x = 0; anchos = []
        while x < w:
            a = rr.randint(*ancho)
            if w - (x + a) < ancho[0]: a = w - x
            anchos.append(a); x += a
        x = 0
        for a in anchos:
            hh = rr.randint(*alto); y0 = h - hh; t = rr.random()
            d.rectangle((x, y0, x+a-1, h-1), fill=color)
            if t < .3 and a > 12: d.rectangle((x+3, y0-3, x+8, y0-1), fill=color); d.line((x+8, y0-3, x+8, y0-1), fill=mix(color, BORDE, .6))
            elif t < .5: d.line((x + a//2, y0-6, x + a//2, y0-1), fill=color)
            elif t < .72 and a > 14: d.rectangle((x+2, y0-2, x+a-3, y0-1), fill=color)
            d.line((x, y0, x, h-1), fill=mix(color, INK, .3)); d.line((x+a-1, y0, x+a-1, h-1), fill=mix(color, BORDE, .6))
            for wy in range(y0+3, h-3, 5):
                for wx in range(x+3, x+a-3, 4):
                    t = rr.random()
                    if t < dens: d.rectangle((wx, wy, wx+1, wy+1), fill=rr.choice(luces))
                    elif t < dens + .3: d.rectangle((wx, wy, wx+1, wy+1), fill=mix(color, INK, .25))
            x += a
    fila(mix(PANEL, INK, .32), (46, 73), (18, 30), 21, .07, [AMBAR, mix(AMBAR, INK, .3)])
    fila(PANEL, (18, 44), (14, 28), 9, .15, [FAROL, AMBAR, AMBAR, FAROL])
    return im
def arboleda(w=320, h=64):
    im, d = lienzo(w, h); r = random.Random(5)
    B0, B1 = mix(SETO, INK, .6), mix(SETO, INK, .38)
    F0, F1, F2 = mix(SETO, INK, .38), SETO, G1
    atras = []; x = 0
    while x < w: atras.append((x + r.randint(-3, 3), r.randint(22, 30), r.randint(14, 19), r.randint(13, 18))); x += r.randint(17, 24)
    d.rectangle((0, 30, w-1, h-1), fill=B0); mata(im, atras, B0, B0, B1, wrap=w)
    frente = []; x = 8
    while x < w: frente.append((x + r.randint(-3, 3), r.randint(40, 47), r.randint(11, 16), r.randint(9, 13))); x += r.randint(14, 21)
    d.rectangle((0, 48, w-1, h-1), fill=F0); mata(im, frente, F0, F1, F2, wrap=w)
    p = im.load()
    for y in range(54, h):
        for x in range(w):
            if y > 57 or (x + y) % 2 == 0: p[x, y] = F0
    return im

# ---------- Registro: nombre -> (funcion, tamano exportado esperado, baldosas, ancla exportada, nota) ----------
T = (32, 16)
NUEVAS = [
    ('adoquin-1', lambda: adoquin(1), (64, 32), '1x1', T), ('adoquin-2', lambda: adoquin(5), (64, 32), '1x1', T), ('adoquin-3', lambda: adoquin(8, True), (64, 32), '1x1', T),
    ('gravilla-1', lambda: gravilla(1), (64, 32), '1x1', T), ('gravilla-2', lambda: gravilla(2), (64, 32), '1x1', T),
    ('madera-1', lambda: madera(0), (64, 32), '1x1', T), ('madera-2', lambda: madera(3), (64, 32), '1x1', T),
    ('pasto-flores-1', lambda: pasto_flores(2, 2), (64, 32), '1x1', T), ('pasto-flores-2', lambda: pasto_flores(4, 3), (64, 32), '1x1', T), ('pasto-flores-3', lambda: pasto_flores(9, 3), (64, 32), '1x1', T),
    ('pasto-alto-1', lambda: pasto_alto(2), (64, 32), '1x1', T),
    ('agua-1', lambda: agua(0), (64, 32), '1x1', T), ('agua-2', lambda: agua(1), (64, 32), '1x1', T),
    ('solera-ne', lambda: solera(['ne']), (64, 32), '1x1', T), ('solera-no', lambda: solera(['no']), (64, 32), '1x1', T),
    ('solera-se', lambda: solera(['se']), (64, 32), '1x1', T), ('solera-so', lambda: solera(['so']), (64, 32), '1x1', T),
    ('solera-esquina-n', lambda: solera(['ne', 'no']), (64, 32), '1x1', T), ('solera-esquina-s', lambda: solera(['se', 'so']), (64, 32), '1x1', T),
    ('solera-esquina-e', lambda: solera(['ne', 'se']), (64, 32), '1x1', T), ('solera-esquina-o', lambda: solera(['no', 'so']), (64, 32), '1x1', T),
    ('rayuela', rayuela, (64, 96), '1x3 (apiladas)', (32, 48)), ('manta', manta, (64, 32), '1x1', T),
    ('jardinera', jardinera, (64, 48), '1x1', (32, 30)), ('mesa-sillas', mesa_sillas, (64, 64), '1x1', (32, 46)),
    ('mesa-larga', mesa_larga, (128, 80), '2x1', (64, 54)), ('bancas-l', bancas_l, (128, 96), '2x2', (64, 62)),
    ('carrito', carrito, (96, 96), '2x1', (48, 70)), ('bicicletero', bicicletero, (96, 64), '2x1', (48, 38)),
    ('graderia', graderia, (128, 64), '2x1', (64, 38)), ('arco-cancha', arco_cancha, (64, 64), '1x1', (32, 46)),
    ('pizarra', pizarra, (48, 80), '1x1', (24, 62)), ('andamio', andamio, (128, 128), '2x1', (64, 102)),
    ('tarros', tarros, (32, 32), 'menos de 1', (16, 26)),
    ('pergola', pergola, (192, 160), '3x2', (96, 118)), ('carpa', carpa, (192, 176), '3x3', (96, 126)),
    ('sala-cerrada', lambda: sala(False), (320, 240), '2x5', (160, 182)), ('sala-abierta', lambda: sala(True), (320, 240), '2x5', (160, 182)),
    ('arco-entrada', arco_entrada, (128, 144), '1x2', (64, 118)),
    ('seto', seto, (64, 64), '1x1', (32, 46)), ('reja', reja, (64, 64), '1x1', (32, 46)),
    ('guirnalda', guirnalda, (128, 32), '-', (0, 4)),
    ('perro-1', lambda: perro(0), (32, 32), 'menos de 1', (18, 28)), ('perro-2', lambda: perro(1), (32, 32), 'menos de 1', (18, 28)),
    ('pelota', pelota, (16, 16), 'menos de 1', (8, 13)),
    ('arbol-primer-plano', arbol_primer_plano, (192, 288), 'primer plano', (68, 282)), ('farol-primer-plano', farol_primer_plano, (64, 192), 'primer plano', (32, 184)),
    ('edificios', edificios, (640, 160), 'tira repetible', (0, 160)), ('arboleda', arboleda, (640, 128), 'tira repetible', (0, 128)),
]
def todo_nuevo(): return [guardar(f(), n) for n, f, *_ in NUEVAS]

def lamina_filas(nombres, archivo, k=3, ancho=1500, carpeta=None):
    """Hoja de revision en varias filas, piezas ampliadas sobre fondo noche."""
    ims = [up(Image.open(os.path.join(carpeta or NATIVO, n + '.png')).convert('RGBA'), k) for n in nombres]
    filas = [[]]; x = 16
    for i in ims:
        if x + i.width + 16 > ancho and filas[-1]: filas.append([]); x = 16
        filas[-1].append(i); x += i.width + 16
    alto = sum(max(i.height for i in f) + 16 for f in filas) + 16
    out = Image.new('RGBA', (ancho, alto), NOCHE); y = 16
    for f in filas:
        hh = max(i.height for i in f); x = 16
        for i in f: out.alpha_composite(i, (x, y + hh - i.height)); x += i.width + 16
        y += hh + 16
    out.save(archivo)

# ---------- Composicion de prueba (solo para revisar el teselado; no es el mapa del sitio) ----------
ANCLAS_VIEJAS = {'arbol': (48, 134), 'farol-encendido': (16, 92), 'banca': (40, 54), 'fuente-1': (64, 74), 'quiosco': (60, 148)}
def prueba_composicion(archivo, n=12, solo_suelo=False):
    cache = {}
    def img(k):
        if k not in cache: cache[k] = Image.open(os.path.join(SALIDA, k + '.png')).convert('RGBA')
        return cache[k]
    anclas = dict(ANCLAS_VIEJAS); anclas.update({nm: an for nm, _, _, _, an in NUEVAS})
    W = n*64 + 64; Hh = n*32 + 230; X0 = W//2; Y0 = 190
    out = Image.new('RGBA', (W, Hh), NOCHE)
    hh = lambda x, y: ((x*73856093) ^ (y*19349663)) & 0xffff
    def tipo(x, y):
        if not (0 <= x < n and 0 <= y < n): return 'pasto'
        dd = max(abs(x-4), abs(y-4))
        if dd <= 1: return 'ado3'
        if dd == 2: return 'ado'
        if dd == 3 or (x, y) in ((5, 8), (6, 8), (6, 9)): return 'losa'
        if (y == 4 and x >= 8) or (x == 4 and y >= 8): return 'grav'
        if x >= 9 and y <= 2: return 'mad'
        if x >= 10 and 6 <= y <= 7: return 'agua'
        if x >= 8 and y >= 8: return 'prado'
        return 'pasto'
    duro = ('ado3', 'ado', 'losa', 'agua')
    for s in range(2*n - 1):
        for x in range(n):
            y = s - x
            if not 0 <= y < n: continue
            t = tipo(x, y); h = hh(x, y); px = (X0 + (x-y)*32 - 32, Y0 + (x+y)*16)
            k = {'ado3': 'adoquin-3', 'ado': 'adoquin-%d' % (1 + h % 2), 'losa': 'baldosa-%d' % (1 if h % 7 < 4 else 2 if h % 7 < 6 else 3),
                 'grav': 'gravilla-%d' % (1 + h % 2), 'mad': 'madera-%d' % (1 + h % 2), 'agua': 'agua-1',
                 'prado': ('pasto-flores-1', 'pasto-flores-2', 'pasto-flores-3', 'pasto-1', 'pasto-alto-1', 'pasto-1')[h % 6],
                 'pasto': ('pasto-1', 'pasto-1', 'pasto-2', 'pasto-alto-1', 'pasto-1')[h % 5]}[t]
            out.alpha_composite(img(k), px)
            if t in ('pasto', 'prado'):
                L = {l for l, (dx, dy) in (('se', (1, 0)), ('no', (-1, 0)), ('so', (0, 1)), ('ne', (0, -1))) if tipo(x+dx, y+dy) in duro}
                for esq, par in (('n', {'ne', 'no'}), ('s', {'se', 'so'}), ('e', {'ne', 'se'}), ('o', {'no', 'so'})):
                    if par <= L: out.alpha_composite(img('solera-esquina-' + esq), px); L -= par
                for l in L: out.alpha_composite(img('solera-' + l), px)
    def pon(k, tx, ty, ancla=None):
        ax, ay = ancla or anclas[k]; im = img(k)
        out.alpha_composite(im, (int(X0 + (tx-ty)*32 - ax), int(Y0 + (tx+ty)*16 - ay)))
    if solo_suelo: out.save(archivo); return
    pon('rayuela', 6.5, 6.5); pon('manta', 9.5, 9.5)
    cosas = [('fuente-1', 4.5, 4.5), ('farol-encendido', 6.5, 9.5), ('farol-encendido', 8.5, 7.5), ('arbol', .5, .5), ('arbol', .5, 6.5), ('arbol', 11.5, 8.5),
             ('jardinera', 1.5, 1.5), ('jardinera', 3.5, 7.5), ('bancas-l', 7, 2), ('banca', 2.5, 5.5), ('mesa-sillas', 9.5, 1.5), ('mesa-sillas', 10.5, .5),
             ('mesa-larga', 11, 2.5), ('carrito', 2, 3.5), ('bicicletero', 2, 7.5), ('pizarra', 6.5, 3.5), ('tarros', 5.5, 2.5), ('arco-cancha', 8.5, 10.5),
             ('graderia', 10, 11.5), ('arco-entrada', 9.5, 4), ('perro-1', 10.4, 9.6), ('pelota', 10.9, 10.3)]
    cosas += [('seto', x + .5, .5) for x in range(4, 7)] + [('seto', .5, y + .5) for y in range(2, 4)] + [('reja', x + .5, 11.5) for x in range(0, 4)]
    for k, tx, ty in sorted(cosas, key=lambda c: c[1] + c[2]): pon(k, tx, ty)
    g = img('guirnalda'); out.alpha_composite(g, (X0 - 96, Y0 + 16*16 - 92 + 2))
    out.save(archivo)

def verificar():
    """Comprobaciones por programa: tamano, nativo = mitad, transparencia, sin negro puro, tiras que calzan."""
    malas = []
    for n, f, tam, *_ in NUEVAS:
        a = Image.open(os.path.join(SALIDA, n + '.png')).convert('RGBA'); b = Image.open(os.path.join(NATIVO, n + '.png')).convert('RGBA')
        if a.size != tam: malas.append((n, 'tamano', a.size, tam))
        if (b.width*2, b.height*2) != a.size or up(b).tobytes() != a.tobytes(): malas.append((n, 'nativo no es la mitad'))
        px = list(b.get_flattened_data())
        if not any(q[3] == 0 for q in px): malas.append((n, 'sin transparencia'))
        if any(q[3] and q[:3] == (0, 0, 0) for q in px): malas.append((n, 'negro puro'))
    for n in ('edificios', 'arboleda'):
        b = Image.open(os.path.join(NATIVO, n + '.png')).convert('RGBA'); w, h = b.size
        tope = [next((y for y in range(h) if b.getpixel((x, y))[3]), h) for x in range(w)]
        salto = abs(tope[0] - tope[-1]); mayor = max(abs(tope[i] - tope[i+1]) for i in range(w-1))
        if any(b.getpixel((x, h-1))[3] == 0 for x in range(w)): malas.append((n, 'base con huecos'))
        if salto > mayor: malas.append((n, 'la costura salta mas que el interior', salto, mayor))
        print('  tira', n, '- salto en la costura:', salto, 'px nativos; mayor salto interior:', mayor)
    print('verificacion:', 'todo bien' if not malas else malas)
    return malas

if __name__ == '__main__':
    print(len(todo()) + len(todo_nuevo()), 'imagenes en', os.path.normpath(SALIDA), 'y', os.path.normpath(NATIVO))
    lamina_filas([n for n, *_ in NUEVAS], os.path.join(AQUI, 'lamina-piezas-nuevas.png'))
    prueba_composicion(os.path.join(AQUI, 'prueba-composicion.png'))
    if os.environ.get('TG_SUELO'): prueba_composicion(os.environ['TG_SUELO'], solo_suelo=True)
    verificar()
