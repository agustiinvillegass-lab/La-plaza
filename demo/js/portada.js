/* Portada de la plaza.
   - Un lienzo fijo (sticky) detrás de toda la historia; la cámara se mueve con el avance del scroll.
   - El scroll es nativo: aquí solo se lee su posición, nunca se intercepta.
   - Pixel art en múltiplos enteros: el lienzo se dibuja a baja resolución y el navegador lo
     amplía por un factor entero de píxeles del dispositivo (image-rendering: pixelated).
   - Los colores se leen una sola vez de las variables de marca.css.
   - El bucle se pausa fuera de pantalla y con la pestaña oculta. En reposo dibuja 12 veces por segundo.
   - Con movimiento reducido: un cuadro quieto por escena y fundidos simples. */
(function () {
  "use strict";
  var raiz = document.documentElement;
  var caja = document.querySelector(".lienzo");
  var cv = caja && caja.querySelector("canvas");
  var g = cv && cv.getContext && cv.getContext("2d", { alpha: false });
  if (!g) return;
  var quieto = matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------- Colores: una sola lectura de marca.css ---------- */
  var css = getComputedStyle(raiz);
  function v(n) { return css.getPropertyValue("--" + n).trim(); }
  var C = { fondo: v("fondo"), tinta: v("tinta"), texto: v("texto"), texto2: v("texto-2"), farol: v("farol"), p3: v("piedra-3"), p4: v("piedra-4") };
  function canales(hex) { var n = parseInt(hex.slice(1), 16); return [n >> 16 & 255, n >> 8 & 255, n & 255]; }
  var tema = document.createElement("meta"); tema.name = "theme-color"; tema.content = C.fondo; document.head.appendChild(tema);

  /* ---------- Imágenes: primero solo lo de la escena 1 ---------- */
  var img = {};
  var PRIMERAS = ["escenario/farol-encendido", "escenario/farol-apagado", "escenario/cordillera-lejana", "escenario/cordillera-cercana", "escenario/ciudad-luces",
    "escenario/baldosa-1", "escenario/baldosa-2", "escenario/baldosa-3", "escenario/pasto-1", "escenario/pasto-2"];
  var RESTO = ["escenario/fuente-1", "escenario/fuente-2", "escenario/fuente-3", "escenario/banca", "escenario/arbol", "escenario/quiosco", "escenario/puerta",
    "escenario/escenario-apagado", "escenario/escenario-vivo", "senales/sombra", "personajes/camila-hoja", "personajes/diego-hoja", "personajes/valentina-hoja", "personajes/matias-hoja"];
  function cargar(lista, fin) {
    var n = lista.length;
    lista.forEach(function (k) {
      var im = new Image(); img[k] = im;
      im.onload = im.onerror = function () { n--; if (n === 0) fin(); else marcar(); };
      im.src = "img/" + k + ".png";
    });
  }
  function hay(k) { var im = img[k]; return !!im && im.complete && im.naturalWidth > 0; }
  var restoPedido = false;
  function pedirResto() { if (restoPedido) return; restoPedido = true; cargar(RESTO, marcar); }

  /* ---------- Medidas ---------- */
  var W = 0, H = 0, Hs = 0, u = 1;          // lienzo en píxeles propios; u = px de CSS por píxel del lienzo
  var borde0 = 0, paso = 64, PW = 352, PH = 500, anclaY = 0, cima = 0;
  var listo = false;                        // ya están las imágenes de la escena 1 y las medidas
  function par(n) { return Math.round(n / 2) * 2; }
  function medir() {
    var aw = caja.clientWidth, ah = caja.clientHeight; if (!aw || !ah) return false;
    var dpr = window.devicePixelRatio || 1;
    var zoom = Math.max(1, Math.min(4, Math.floor(Math.min(aw / 360, ah / 380))));
    var k = Math.max(1, Math.round(dpr * zoom));       // píxeles del dispositivo por píxel del lienzo: siempre entero
    u = k / dpr;
    W = Math.ceil(aw / u); H = Math.ceil(ah / u); W += W & 1; H += H & 1;
    cv.width = W; cv.height = H; cv.style.width = W * u + "px"; cv.style.height = H * u + "px";
    g.imageSmoothingEnabled = false;
    var s = caja.querySelector(".medida-svh"); s = s && s.offsetHeight ? s.offsetHeight : ah;
    Hs = Math.min(H, Math.round(s / u));
    borde0 = par(Hs - (Hs < 520 ? 60 : 84));           // dónde queda el borde de la plaza en la escena 1
    paso = 64 * Math.max(1, Math.floor(W * 0.8 / 256)); // separación entre los cinco faroles
    PW = Math.max(352, 2 * paso + 96);
    anclaY = par(H * 0.56);
    cima = borde0 - 168;                               // hasta dónde llegan las cumbres en la escena 1
    return true;
  }

  /* ---------- El mundo: coordenadas de plaza. x = 0 al centro, y = 0 en el borde del fondo ---------- */
  var FAROLES_DENTRO = [[-232, 404], [184, 286], [56, 448]];
  var JARDINES = [[-340, 370], [318, 258]];
  var FIJOS = [                                         // k, x, y de la base, ancla dentro de la imagen
    { k: "escenario/quiosco", x: -276, y: 256, ax: 60, ay: 148 },
    { k: "escenario/arbol", x: -340, y: 370, ax: 48, ay: 134 },
    { k: "escenario/arbol", x: 318, y: 258, ax: 48, ay: 134 },
    { k: "escenario/arbol", x: -12, y: 532, ax: 48, ay: 134 },
    { k: "escenario/banca", x: -122, y: 262, ax: 40, ay: 54 },
    { k: "escenario/banca", x: 122, y: 262, ax: 40, ay: 54, voltea: true },
    { k: "escenario/puerta", x: -150, y: 316, ax: 60, ay: 152 }
  ];
  var FOCOS = [null, [-100, 336], [30, 350], [20, 322], [20, 322], [10, 292], [0, 276]];  // a dónde mira la cámara en cada escena
  var CAMINO = { x: -252, y: 460, n: 26 };              // Camila: 26 pasos de (8,-4) hasta el QR, luego 5 más hasta la fuente
  var GENTE = [{ k: "personajes/diego-hoja", x: 62, y: 346, voltea: true }, { k: "personajes/valentina-hoja", x: 112, y: 306 }, { k: "personajes/matias-hoja", x: -96, y: 444 }];
  var QR = { x: -104, y: 252, n: 14 };                  // dónde queda el marco del QR de la puerta (módulos de 2 px)

  var suelo = null, gx0 = 0, faroles = [];
  function esPiedra(x, y) {
    if (Math.abs(x) > PW || y > PH) return false;
    for (var i = 0; i < JARDINES.length; i++) if (Math.abs(x - JARDINES[i][0]) / 64 + Math.abs(y - JARDINES[i][1]) / 32 < 1.2) return false;
    return true;
  }
  function construirSuelo() {
    var GW = Math.ceil((W + 440) / 64) * 64 + 64, GH = Math.ceil((H * 0.5 + 480) / 16) * 16;
    gx0 = -GW / 2;
    suelo = document.createElement("canvas"); suelo.width = GW; suelo.height = GH + 32;
    var s = suelo.getContext("2d"); s.imageSmoothingEnabled = false;
    for (var r = 0; r * 16 < GH; r++) {
      for (var c = Math.floor(gx0 / 64) - 1; c * 64 < -gx0 + 64; c++) {
        var x = c * 64 + (r & 1) * 32, y = r * 16 + 16, h = ((c * 73856093) ^ (r * 19349663)) >>> 0, k;
        if (esPiedra(x, y)) k = "escenario/baldosa-" + (h % 7 < 4 ? 1 : h % 7 < 6 ? 2 : 3);
        else k = "escenario/pasto-" + (h % 5 === 0 ? 2 : 1);
        s.drawImage(img[k], x - 32 - gx0, r * 16);
      }
    }
  }

  /* Luz de farol tramada (damero, sin degradados): se dibuja a resolución nativa y se amplía ×2 */
  function tramado(rx, ry, a1, a2, a3) {
    var c = document.createElement("canvas"); c.width = rx * 2; c.height = ry * 2;
    var x2 = c.getContext("2d"), im = x2.createImageData(rx * 2, ry * 2), d = im.data, col = canales(C.farol);
    for (var y = 0; y < ry * 2; y++) for (var x = 0; x < rx * 2; x++) {
      var dd = Math.pow((x + 0.5 - rx) / rx, 2) + Math.pow((y + 0.5 - ry) / ry, 2), a = 0, dam = (x + y) % 2 === 0;
      if (dd < 0.3) a = a1; else if (dd < 0.38) a = dam ? a1 : a2; else if (dd < 0.65) a = a2; else if (dd < 0.74) a = dam ? a2 : a3; else if (dd < 0.9) a = a3; else if (dd < 1) a = dam ? a3 : 0;
      var i = (y * rx * 2 + x) * 4; d[i] = col[0]; d[i + 1] = col[1]; d[i + 2] = col[2]; d[i + 3] = Math.round(a * 255);
    }
    x2.putImageData(im, 0, 0);
    var o = document.createElement("canvas"); o.width = rx * 4; o.height = ry * 4;
    var x4 = o.getContext("2d"); x4.imageSmoothingEnabled = false; x4.drawImage(c, 0, 0, rx * 4, ry * 4);
    return o;
  }
  var luzSuelo, luzSueloG, halo, haloG;
  function sobreSuelo(luz, x, y) {                       // recorta la luz al suelo que hay debajo
    var c = document.createElement("canvas"); c.width = luz.width; c.height = luz.height;
    var x2 = c.getContext("2d"); x2.drawImage(suelo, -(x - luz.width / 2 - gx0), -(y - luz.height / 2));
    x2.globalCompositeOperation = "source-in"; x2.drawImage(luz, 0, 0);
    return c;
  }
  function construirFaroles() {
    faroles = [];
    var i;
    for (i = 0; i < 5; i++) faroles.push({ x: (i - 2) * paso, y: 20, entrada: i });
    for (i = 0; i < FAROLES_DENTRO.length; i++) faroles.push({ x: FAROLES_DENTRO[i][0], y: FAROLES_DENTRO[i][1], entrada: -1 });
    faroles.forEach(function (f, n) {
      f.luz = sobreSuelo(luzSuelo, f.x, f.y - 4); f.luzG = sobreSuelo(luzSueloG, f.x, f.y - 4);
      f.baja = 0; f.cerca = 0; f.fase = (n * 37) % 11;
    });
  }

  /* ---------- Cielo: estrellas y constelaciones (en el lienzo, no como imagen) ---------- */
  function azar(sem) { return function () { sem |= 0; sem = sem + 0x6D2B79F5 | 0; var t = Math.imul(sem ^ sem >>> 15, 1 | sem); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  // Constelaciones inventadas, salvo la Cruz del Sur. Puntos en píxeles de arte; [x, y, grande]
  var FIGURAS = [
    { p: [[0, 10, 0], [6, 17, 1], [12, 7, 0], [18, 15, 0], [23, 3, 1]], l: [[0, 1], [1, 2], [2, 3], [3, 4]] },
    { p: [[3, 12, 1], [11, 2, 0], [21, 10, 0], [13, 19, 1], [23, 20, 0]], l: [[0, 1], [1, 2], [2, 3], [3, 0], [3, 4]] },
    { p: [[10, 0, 1], [11, 22, 1], [2, 9, 0], [20, 11, 1], [15, 14, 0]], l: [[0, 1], [2, 3]] },                      // Cruz del Sur
    { p: [[2, 9, 0], [12, 1, 1], [22, 9, 0], [18, 19, 0], [6, 19, 1]], l: [[0, 1], [1, 2], [2, 3], [3, 4], [4, 0]] },
    { p: [[0, 16, 1], [7, 8, 0], [15, 5, 1], [23, 10, 0], [14, 15, 0]], l: [[0, 1], [1, 2], [2, 3], [2, 4]] }
  ];
  var estrellas = [], figuras = [];
  function sembrarCielo() {
    var r = azar(11), t = document.querySelector(".entrada__texto"), txt = null, i;
    if (t) {                                             // zona del texto de la escena 1: sin estrellas detrás
      var hijos = t.children, x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9, base = caja.getBoundingClientRect();
      for (i = 0; i < hijos.length; i++) { var b = hijos[i].getBoundingClientRect(); x0 = Math.min(x0, b.left); x1 = Math.max(x1, b.right); y0 = Math.min(y0, b.top); y1 = Math.max(y1, b.bottom); }
      txt = { x0: (x0 - base.left) / u - 6, x1: (x1 - base.left) / u + 6, y0: (y0 - base.top) / u - 6, y1: (y1 - base.top) / u + 8 };
    }
    estrellas = [];
    var n = Math.round(W * borde0 / 2600);
    for (i = 0; i < n; i++) {
      var e = { x: par(r() * W), y: par(r() * (borde0 - 30)), tipo: r() < 0.62 ? 0 : r() < 0.8 ? 1 : 2, fase: Math.floor(r() * 60), ciclo: 26 + Math.floor(r() * 50) };
      if (txt && e.x > txt.x0 && e.x < txt.x1 && e.y > txt.y0 && e.y < txt.y1) { if (e.tipo === 2) continue; e.tipo = 0; e.tenue = true; }
      estrellas.push(e);
    }
    figuras = [];
    // Tamaño y filas de las constelaciones (son puntos, no imágenes: se pueden separar más o menos)
    var arriba = Math.round(64 / u) + 8, abajo = cima - 10, esc = 2, dosFilas = false;
    if (paso < 128) {                                    // faroles juntos: dos filas alternadas si caben, o una fila chica
      var banda = txt ? Math.max(abajo - txt.y1, txt.y0 - arriba) : abajo - arriba, cabe = (banda - 8) / 2 / 46;
      dosFilas = cabe >= 1.25; esc = dosFilas ? Math.min(1.5, Math.floor(cabe * 4) / 4) : 1;
    }
    var lugares = [], apretado = false, cx, alto, y0s, y1s, libre;
    for (i = 0; i < 5; i++) {
      cx = W / 2 + (i - 2) * paso; alto = 46 * esc; y0s = arriba; y1s = abajo;
      if (txt && cx + 24 * esc > txt.x0 && cx - 24 * esc < txt.x1) { if (abajo - txt.y1 >= txt.y0 - arriba) y0s = txt.y1; else y1s = txt.y0; }
      libre = y1s - y0s - alto; if (libre < 0) apretado = true;
      lugares.push({ x: cx, y: dosFilas ? (i % 2 ? y0s : y1s - alto) : libre > 0 ? y0s + Math.min(libre, 90) * (i % 2 ? 0.15 : 0.85) + Math.max(0, libre - 90) * 0.6 : y0s + libre / 2, col: i });
    }
    if (apretado && txt && paso >= 128) {                // pantalla ancha y baja: las constelaciones van a los lados del texto
      var zi = [8, txt.x0 - 8], zd = [txt.x1 + 8, W - 8]; esc = (zd[1] - zd[0]) / 3 >= 76 ? 1.5 : 1; alto = 46 * esc; libre = Math.max(0, abajo - arriba - alto);
      [[0, zi, 2, 0], [1, zi, 2, 1], [2, zd, 3, 0], [3, zd, 3, 1], [4, zd, 3, 2]].forEach(function (q) {
        var x = q[1][0] + (q[3] + 0.5) * (q[1][1] - q[1][0]) / q[2];
        lugares[q[0]] = { x: x, y: arriba + libre * (q[0] % 2 ? 0.85 : 0.1), col: Math.max(0, Math.min(4, Math.round((x - W / 2) / paso) + 2)) };
      });
    }
    lugares.forEach(function (L, n) {
      var F = FIGURAS[n];
      figuras.push({ p: F.p.map(function (q) { return [Math.round(q[0] * esc), Math.round(q[1] * esc), q[2]]; }), l: F.l, x: par(L.x - 24 * esc), y: par(L.y), col: L.col });
    });
  }
  function punto(x, y, t) { g.fillRect(x, y, t, t); }
  function linea(x0, y0, x1, y1) {                       // punteada, en píxeles de arte
    var dx = Math.abs(x1 - x0), dy = Math.abs(y1 - y0), sx = x0 < x1 ? 1 : -1, sy = y0 < y1 ? 1 : -1, err = dx - dy, n = 0, largo = Math.max(dx, dy);
    for (;;) {
      if (n > 2 && n < largo - 2 && n % 2 === 0) g.fillRect(x0 * 2, y0 * 2, 2, 2);
      if (x0 === x1 && y0 === y1) break;
      var e2 = 2 * err; if (e2 > -dy) { err -= dy; x0 += sx; } if (e2 < dx) { err += dx; y0 += sy; } n++;
    }
  }
  function dibujarCielo(t, sy) {
    var i, e;
    for (i = 0; i < estrellas.length; i++) {
      e = estrellas[i]; var y = e.y - sy; if (y < -4 || y > H) continue;
      var f = (tic + e.fase) % e.ciclo, baja = !quieto && f < 2;
      if (e.tipo === 0) { if (baja && !e.tenue) continue; g.fillStyle = e.tenue ? C.p3 : C.p4; punto(e.x, y, 2); }
      else if (e.tipo === 1) { g.fillStyle = baja ? C.p4 : C.texto2; punto(e.x, y, 2); }
      else { g.fillStyle = C.texto; punto(e.x, y, 2); if (!baja) { g.fillStyle = C.texto2; punto(e.x - 2, y, 2); punto(e.x + 2, y, 2); punto(e.x, y - 2, 2); punto(e.x, y + 2, 2); g.fillStyle = C.texto; punto(e.x, y, 2); } }
    }
    for (i = 0; i < figuras.length; i++) {
      var fg = figuras[i], F = fg, t1 = t - (INICIO + fg.col * CADA + 140), j, ox = fg.x, oy = fg.y - sy;
      if (t1 < 0 || oy > H || oy < -60) continue;
      var visibles = Math.min(F.p.length, 1 + Math.floor(t1 / 70));
      if (visibles === F.p.length) {
        var tramos = Math.min(F.l.length, 1 + Math.floor((t1 - F.p.length * 70) / 70));
        g.fillStyle = C.p4;
        for (j = 0; j < tramos; j++) { var a = F.p[F.l[j][0]], b = F.p[F.l[j][1]]; linea(ox / 2 + a[0], oy / 2 + a[1], ox / 2 + b[0], oy / 2 + b[1]); }
      }
      for (j = 0; j < visibles; j++) {
        var p = F.p[j], px = ox + p[0] * 2, py = oy + p[1] * 2, titila = !quieto && (tic + i * 7 + j * 13) % 47 < 2;
        g.fillStyle = titila ? C.texto2 : C.texto; punto(px, py, 2);
        if (p[2] && !titila) { punto(px - 2, py, 2); punto(px + 2, py, 2); punto(px, py - 2, 2); punto(px, py + 2, 2); }
      }
    }
  }
  /* Estrella fugaz ocasional */
  var fugaz = null, proximaFugaz = 0;
  function dibujarFugaz(ahora, sy) {
    if (!fugaz) return;
    var n = Math.floor((ahora - fugaz.t) / 36);
    if (n > 15) { fugaz = null; return; }
    for (var k = 0; k < 6; k++) {
      var m = n - k; if (m < 0 || m > 10) continue;
      g.globalAlpha = [1, 0.7, 0.45, 0.3, 0.18, 0.1][k]; g.fillStyle = k ? C.texto2 : C.texto;
      punto(fugaz.x + m * 8 * fugaz.d, fugaz.y + m * 4 - sy, k < 2 ? 4 : 2);
    }
    g.globalAlpha = 1;
  }

  /* ---------- Escena 1: el encendido ---------- */
  var INICIO = 300, CADA = 220, CRECE = 70, ABRE = INICIO + 4 * CADA + 4 * CRECE + 100, FIN = ABRE + 260;
  var t0 = -1, intro = !quieto;                          // intro: todavía corre la entrada
  var mask = null, mctx = null, mdata = null, mw = 0, mh = 0, mfirma = "";
  function encendido(f, t) { return f.entrada < 0 || !intro || t >= INICIO + f.entrada * CADA; }
  function dibujarMascara(t, cam) {
    var firma = "", lam = [], i;
    var abre = t >= ABRE ? [1.7, 2.8, 6][Math.min(2, Math.floor((t - ABRE) / 80))] : 1;
    for (i = 0; i < 5; i++) {
      var t1 = t - (INICIO + i * CADA); if (t1 < 0) continue;
      var pr = [0.3, 0.55, 0.8, 1][Math.min(3, Math.floor(t1 / CRECE))] * abre;
      var lx = W / 2 + faroles[i].x - cam.x, ly = cam.by + faroles[i].y - 80;
      lam.push([lx / 4, ly / 4, paso * 0.74 * pr / 4, (ly + 30) * pr / 4, 110 * pr / 4]); firma += i + ":" + pr + ";";
    }
    firma += cam.x + "," + cam.by;
    if (firma !== mfirma) {
      mfirma = firma;
      if (!mask || mw !== Math.ceil(W / 4) || mh !== Math.ceil(H / 4)) {
        mw = Math.ceil(W / 4); mh = Math.ceil(H / 4); mask = document.createElement("canvas"); mask.width = mw; mask.height = mh;
        mctx = mask.getContext("2d"); mdata = mctx.createImageData(mw, mh);
        var col = canales(C.tinta), d0 = mdata.data; for (i = 0; i < d0.length; i += 4) { d0[i] = col[0]; d0[i + 1] = col[1]; d0[i + 2] = col[2]; }
      }
      var d = mdata.data, n = lam.length;
      for (var y = 0; y < mh; y++) for (var x = 0; x < mw; x++) {
        var m = 9;
        for (i = 0; i < n; i++) { var L = lam[i], dx = (x + 0.5 - L[0]) / L[2], dy = y + 0.5 - L[1]; dy = dy < 0 ? dy / L[3] : dy / L[4]; var dd = dx * dx + dy * dy; if (dd < m) m = dd; }
        d[(y * mw + x) * 4 + 3] = m < 0.7 ? 0 : m < 1 ? ((x + y) & 1 ? 255 : 0) : 255;
      }
      mctx.putImageData(mdata, 0, 0);
    }
    g.drawImage(mask, 0, 0, mw * 4, mh * 4);
  }

  /* ---------- Avance del scroll: de la posición a "escena + avance 0–1" ---------- */
  var secciones = [].slice.call(document.querySelectorAll("[data-escena]")), tramos = [];
  var T = 0.5, Tq = 0.5, scrollSucio = true, cabecera = document.querySelector(".cabecera");
  function medirEscenas() {
    var sy = window.scrollY || window.pageYOffset || 0;
    tramos = secciones.map(function (s) { var b = s.getBoundingClientRect(); return { el: s, y: b.top + sy, h: b.height, p: -1 }; });
    scrollSucio = true;
  }
  function leerScroll() {
    scrollSucio = false;
    var sy = window.scrollY || window.pageYOffset || 0, vh = window.innerHeight, medio = sy + vh / 2, n = tramos.length, i;
    if (cabecera) cabecera.classList.toggle("arriba", sy < 8);
    if (!n) return;
    var nuevo = n - 0.5;
    for (i = 0; i < n; i++) if (medio < tramos[i].y + tramos[i].h) { nuevo = i + Math.max(0, (medio - tramos[i].y) / tramos[i].h); break; }
    T = Math.min(nuevo, n - 0.5);
    for (i = 0; i < n; i++) {                            // avance propio de cada escena (0 al asomar, 1 al irse), también en CSS como --p
      var tr = tramos[i], p = Math.max(0, Math.min(1, (sy + vh - tr.y) / (tr.h + vh)));
      p = Math.round(p * 500) / 500; if (p !== tr.p) { tr.p = p; tr.el.style.setProperty("--p", p); }
    }
    if (sy > 4) pedirResto();
    if (quieto) {
      var q = Math.floor(T) + 0.5;
      if (q !== Tq) { caja.classList.add("cambia"); setTimeout(function () { Tq = q; caja.classList.remove("cambia"); dibujar(performance.now()); }, 200); }
    }
  }
  function pose(i) {
    if (i <= 0) return { x: 0, by: borde0 };
    var f = FOCOS[Math.min(i, FOCOS.length - 1)], esc = Math.max(0.25, Math.min(1, (700 - W) / 340));
    return { x: f[0] * esc, by: anclaY - f[1] };
  }
  function camara(t) {
    var i = Math.floor(t), f = t - i, a, b, m;
    if (f < 0.3) { a = pose(i - 1); b = pose(i); m = (f + 0.3) / 0.6; }
    else if (f > 0.7) { a = pose(i); b = pose(i + 1); m = (f - 0.7) / 0.6; }
    else { a = b = pose(i); m = 0; }
    m = m * m * (3 - 2 * m);
    return { x: par(a.x + (b.x - a.x) * m), by: par(a.by + (b.by - a.by) * m) };
  }

  /* ---------- Dibujo de un cuadro ---------- */
  var tic = 0, lista = [], volteadas = {};
  function volteada(k) {
    if (!volteadas[k]) {
      var im = img[k], c = document.createElement("canvas"); c.width = im.naturalWidth; c.height = im.naturalHeight;
      var x = c.getContext("2d"); x.translate(c.width, 0); x.scale(-1, 1); x.drawImage(im, 0, 0); volteadas[k] = c;
    }
    return volteadas[k];
  }
  function capa(k, f, x0, y, cam, d) {                   // capa repetible con paralaje f
    var im = img[k], w = im.naturalWidth, x = Math.round((x0 - cam.x * f) / 2) * 2 % w; if (x > 0) x -= w;
    y = par(y - d * f);
    if (y > H || y + im.naturalHeight < 0) return;
    for (; x < W; x += w) g.drawImage(im, x, y);
  }
  function persona(k, x, y, col, fila, voltea) {         // un cuadro de la hoja (64×128), con su sombra
    if (!hay(k)) return;
    if (hay("senales/sombra")) lista.push({ im: img["senales/sombra"], x: x - 32, y: y - 124, z: y - 0.5 });
    lista.push({ im: voltea ? volteada(k) : img[k], sx: (voltea ? 7 - col : col) * 64, sy: fila * 128, sw: 64, sh: 128, x: x - 32, y: y - 124, z: y });
  }
  function dibujar(ahora) {
    if (!listo) { g.fillStyle = C.tinta; g.fillRect(0, 0, W, H); return; }
    if (t0 < 0) t0 = ahora;
    var t = ahora - t0, Tv = quieto ? Tq : T, cam = camara(Tv), d = borde0 - cam.by, i, f, o;
    if (intro && t > FIN) intro = false;
    var ox = W / 2 - cam.x;

    g.fillStyle = C.fondo; g.fillRect(0, 0, W, H);
    if (cam.by > -40) {                                  // cielo, cordillera y ciudad: solo si se ven
      var sy = par(d * 0.45);
      dibujarCielo(intro ? t : 1e9, sy);
      if (!quieto) dibujarFugaz(ahora, sy);
      capa("escenario/cordillera-lejana", 0.8, W / 2 - 250, borde0 - 36 - 128, cam, d);
      capa("escenario/cordillera-cercana", 0.9, W / 2 - 120, borde0 - 18 - 80, cam, d);
      capa("escenario/ciudad-luces", 0.96, W / 2, borde0 + 16 - 48, cam, d);
    }
    g.drawImage(suelo, ox + gx0, cam.by);

    // luz de los faroles sobre el suelo
    for (i = 0; i < faroles.length; i++) {
      f = faroles[i]; f.on = encendido(f, t);
      var fy = cam.by + f.y; if (!f.on || fy < -60 || fy - 100 > H) continue;
      var nuevo = intro && f.entrada >= 0 && t - (INICIO + f.entrada * CADA) < 110;
      g.globalAlpha = f.baja ? 0.72 : 1; g.drawImage(f.luz, ox + f.x - f.luz.width / 2, fy - 4 - f.luz.height / 2);
      if (nuevo || f.cerca) { g.globalAlpha = nuevo ? 1 : f.cerca / 3; g.drawImage(f.luzG, ox + f.x - f.luzG.width / 2, fy - 4 - f.luzG.height / 2); }
      g.globalAlpha = 1;
    }

    // objetos ordenados por profundidad
    lista.length = 0;
    for (i = 0; i < faroles.length; i++) { f = faroles[i]; lista.push({ farol: f, im: img[f.on ? "escenario/farol-encendido" : "escenario/farol-apagado"], x: f.x - 16, y: f.y - 92, z: f.y }); }
    {
      for (i = 0; i < FIJOS.length; i++) { o = FIJOS[i]; if (hay(o.k)) lista.push({ qr: o.k === "escenario/puerta", im: o.voltea ? volteada(o.k) : img[o.k], x: o.x - (o.voltea ? img[o.k].naturalWidth - o.ax : o.ax), y: o.y - o.ay, z: o.y }); }
      var kf = "escenario/fuente-" + (quieto ? 1 : 1 + Math.floor(tic / 2) % 3);
      if (hay(kf)) lista.push({ im: img[kf], x: -64, y: 248 - 104, z: 248 });
      var ke = Tv >= 2.5 && hay("escenario/escenario-vivo") ? "escenario/escenario-vivo" : "escenario/escenario-apagado";
      if (hay(ke)) lista.push({ im: img[ke], x: 190 - 104, y: 470 - 212, z: 470 });
      // Camila camina por cuadros: cada paso avanza 8 px y cambia de cuadro
      var a = Math.max(0, Math.min(1, (Tv - 1.2) / 0.5)), b = Math.max(0, Math.min(1, (Tv - 2.8) / 0.45));
      var n1 = Math.round(a * CAMINO.n), n2 = Math.round(b * 5), n = n1 + n2, anda = (n1 > 0 && n1 < CAMINO.n) || (n2 > 0 && n2 < 5);
      if (n2 >= 5) persona("personajes/camila-hoja", CAMINO.x + n * 8, CAMINO.y - n * 4, 0, 0, false);
      else persona("personajes/camila-hoja", CAMINO.x + n * 8, CAMINO.y - n * 4, anda ? 1 + n % 4 : 0, 1, true);
      if (Tv >= 3.3) for (i = 0; i < GENTE.length; i++) persona(GENTE[i].k, GENTE[i].x, GENTE[i].y, 0, 0, GENTE[i].voltea);
    }
    lista.sort(function (p, q) { return p.z - q.z; });
    for (i = 0; i < lista.length; i++) {
      o = lista[i]; var x = ox + o.x, y = cam.by + o.y;
      if (o.farol && o.farol.on) {                       // halo tramado alrededor del farol
        f = o.farol; var fuerte = f.cerca || (intro && f.entrada >= 0 && t - (INICIO + f.entrada * CADA) < 110);
        g.globalAlpha = f.baja ? 0.7 : 1; g.drawImage(fuerte ? haloG : halo, x + 16 - (fuerte ? 36 : 24), y + 16 - (fuerte ? 36 : 24)); g.globalAlpha = 1;
      }
      if (o.sw) g.drawImage(o.im, o.sx, o.sy, o.sw, o.sh, x, y, o.sw, o.sh); else g.drawImage(o.im, x, y);
      if (o.qr) dibujarQR(ox, cam.by, Tv);
    }
    if (intro) dibujarMascara(t, cam);
  }

  /* El QR de la puerta se dibuja módulo a módulo con el avance de la escena 3. Es un dibujo: no se puede escanear. */
  var modulos = null;
  function dibujarQR(ox, by, Tv) {
    var n = QR.n, i, k;
    if (!modulos) {
      var r = azar(30), m = [];
      for (i = 0; i < n * n; i++) {
        var x = i % n, y = Math.floor(i / n), ex = x < 5 ? x : x >= n - 5 ? n - 1 - x : -1, ey = y < 5 ? y : y >= n - 5 ? n - 1 - y : -1, esq = ex >= 0 && ey >= 0 && !(x >= n - 5 && y >= n - 5);
        if (esq ? (ex === 0 || ey === 0 || ex === 4 || ey === 4 || (ex === 2 && ey === 2)) && ex < 5 && ey < 5 : r() < 0.48) m.push(i);
      }
      modulos = m;
    }
    k = Math.round(Math.max(0, Math.min(1, (Tv - 2.22) / 0.4)) * modulos.length / 6) * 6;
    g.fillStyle = C.tinta;
    for (i = 0; i < k && i < modulos.length; i++) g.fillRect(ox + QR.x + (modulos[i] % n) * 2, by + QR.y + Math.floor(modulos[i] / n) * 2, 2, 2);
  }

  /* ---------- Faroles que brillan más cerca del cursor o del dedo ---------- */
  var punt = { x: 0, y: 0, hay: false, cambio: false, fin: 0 };
  function apuntar(e) { punt.x = e.clientX; punt.y = e.clientY; punt.hay = true; punt.cambio = true; clearTimeout(punt.fin); if (e.pointerType !== "mouse") punt.fin = setTimeout(soltar, 900); }
  function soltar() { punt.hay = false; punt.cambio = true; }
  function cercania() {
    punt.cambio = false;
    var b = caja.getBoundingClientRect(), cam = camara(quieto ? Tq : T), px = (punt.x - b.left) / u, py = (punt.y - b.top) / u, cambio = false;
    faroles.forEach(function (f) {
      var c = 0;
      if (punt.hay && f.on) { var dist = Math.hypot(px - (W / 2 - cam.x + f.x), py - (cam.by + f.y - 76)) * u; c = Math.max(0, Math.ceil(3 * (1 - dist / 150))); }
      if (c !== f.cerca) { f.cerca = c; cambio = true; }
    });
    return cambio;
  }

  /* ---------- Bucle ---------- */
  var pedido = 0, enPantalla = true, sucio = true, ultimoTic = 0;
  function marcar() { sucio = true; pedir(); }
  function pedir() { if (!pedido && enPantalla && !document.hidden) pedido = requestAnimationFrame(cuadro); }
  function cuadro(ahora) {
    pedido = 0;
    if (scrollSucio) { leerScroll(); sucio = true; }
    if (listo && punt.cambio && cercania()) sucio = true;
    if (quieto) { if (sucio) { sucio = false; dibujar(ahora); } return; }   // sin bucle: solo cuando algo cambia
    if (ahora - ultimoTic >= 83) {                       // reloj de ambiente: 12 veces por segundo
      ultimoTic = ahora; tic++; sucio = true;
      for (var i = 0; i < faroles.length; i++) { var f = faroles[i]; if (f.baja) f.baja--; else if ((tic * 7 + f.fase * 13) % 97 === 0 || Math.random() < 0.012) f.baja = 1 + (tic % 2); }
      if (!fugaz && !intro && listo && T < 1 && ahora > proximaFugaz) {
        if (proximaFugaz) { var izq = Math.random() < 0.5; fugaz = { t: ahora, x: par(W * (izq ? 0.1 + Math.random() * 0.3 : 0.9 - Math.random() * 0.3)), y: par(Math.round(64 / u) + 10 + Math.random() * Math.max(10, cima * 0.35)), d: izq ? 1 : -1 }; }
        proximaFugaz = ahora + (proximaFugaz ? 7000 + Math.random() * 6000 : 2600);
      }
    }
    if (sucio || intro || fugaz) { sucio = false; dibujar(ahora); }
    pedir();
  }

  /* ---------- Título que se arma bloque a bloque ---------- */
  function armarTitulo() {
    var h = document.querySelector(".titulo"), s = h && h.querySelector("[data-marca]");
    if (!s || quieto) return;
    var txt = s.textContent, l = 0; h.setAttribute("aria-label", txt); s.setAttribute("aria-hidden", "true"); s.textContent = "";
    txt.split("").forEach(function (ch) {
      if (ch === " ") { s.appendChild(document.createTextNode(" ")); return; }
      var e = document.createElement("span"), b = document.createElement("b"); e.className = "letra"; e.style.setProperty("--l", l++); b.textContent = ch; e.appendChild(b);
      for (var k = 0; k < 4; k++) { var p = document.createElement("i"); p.style.setProperty("--b", k); p.textContent = ch; e.appendChild(p); }
      s.appendChild(e);
    });
  }

  /* ---------- Arranque ---------- */
  function armar() {
    if (!medir()) return;
    medirEscenas();
    if (!PRIMERAS.every(hay)) { dibujar(0); return; }
    construirSuelo();
    luzSuelo = luzSuelo || tramado(30, 15, 0.42, 0.22, 0.1); luzSueloG = luzSueloG || tramado(48, 24, 0.3, 0.16, 0.08);
    halo = halo || tramado(12, 12, 0.3, 0.2, 0.12); haloG = haloG || tramado(18, 18, 0.34, 0.22, 0.12);
    construirFaroles(); sembrarCielo(); mfirma = "";
    listo = true; marcar();
  }
  function iniciar() {
    armarTitulo();
    medir(); g.fillStyle = C.tinta; g.fillRect(0, 0, W, H);
    cargar(PRIMERAS, armar);
    var pend = 0, ancho = caja.clientWidth, alto = caja.clientHeight;
    function reArmar() { pend = 0; var cambia = caja.clientWidth !== ancho || caja.clientHeight !== alto; ancho = caja.clientWidth; alto = caja.clientHeight; if (cambia) armar(); else { medirEscenas(); marcar(); } }
    addEventListener("resize", function () { if (!pend) pend = requestAnimationFrame(reArmar); });
    addEventListener("load", function () { medirEscenas(); if (listo) { sembrarCielo(); } marcar(); });
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { medirEscenas(); if (listo) sembrarCielo(); marcar(); });
    addEventListener("scroll", function () { scrollSucio = true; pedir(); }, { passive: true });
    addEventListener("pointermove", function (e) { apuntar(e); pedir(); }, { passive: true });
    addEventListener("pointerdown", function (e) { apuntar(e); pedir(); }, { passive: true });
    raiz.addEventListener("pointerleave", soltar);
    document.addEventListener("visibilitychange", function () { if (!document.hidden) marcar(); });
    if ("IntersectionObserver" in window) new IntersectionObserver(function (es) { enPantalla = es[es.length - 1].isIntersecting; if (enPantalla) marcar(); }).observe(caja);
    setTimeout(pedirResto, quieto ? 300 : FIN + 900);    // el resto del arte se carga después de la entrada (o al bajar)
    pedir();
  }
  // Los scripts con defer corren antes de DOMContentLoaded: se espera a que config.js escriba el nombre.
  var iniciado = false;
  function unaVez() { if (iniciado) return; iniciado = true; iniciar(); }
  if (document.readyState === "complete") unaVez(); else { document.addEventListener("DOMContentLoaded", unaVez); addEventListener("load", unaVez); }
})();
