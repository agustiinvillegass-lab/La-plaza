/* Portada de la plaza.
   - Un lienzo fijo (sticky) detrás de toda la historia; la cámara se mueve con el avance del scroll.
   - El scroll es nativo: aquí solo se lee su posición, nunca se intercepta.
   - Pixel art en múltiplos enteros: el lienzo se dibuja a baja resolución y el navegador lo
     amplía por un factor entero de píxeles del dispositivo (image-rendering: pixelated).
   - Los colores se leen una sola vez de las variables de marca.css.
   - La plaza es la del plano aprobado, en versión compacta de 24 × 24 baldosas (misma disposición).
     El suelo, las soleras, la arboleda de borde, los setos y las rejas se dibujan UNA vez en un lienzo
     aparte; en cada cuadro solo se pintan ese lienzo, las luces y los objetos que están a la vista.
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
  var C = { fondo: v("fondo"), tinta: v("tinta"), texto: v("texto"), texto2: v("texto-2"), farol: v("farol"), vivo: v("vivo"), coral: v("coral"),
    p1: v("piedra-1"), p2: v("piedra-2"), p3: v("piedra-3"), p4: v("piedra-4"), calido: v("calido-1"), pasto3: v("pasto-3"), agua2: v("agua-2"),
    zTaller: v("zona-taller"), zHack: v("zona-hackathon"), zMural: v("zona-mural"), zSala: v("zona-sala"), zCancha: v("zona-cancha") };
  function canales(hex) { var n = parseInt(hex.slice(1), 16); return [n >> 16 & 255, n >> 8 & 255, n & 255]; }
  var tema = document.createElement("meta"); tema.name = "theme-color"; tema.content = C.fondo; document.head.appendChild(tema);

  /* ---------- Imágenes: primero solo lo de la escena 1 (fondo, suelo, faroles, escenario apagado) ---------- */
  var img = {}, E = "escenario/";
  var PRIMERAS = ["farol-encendido", "farol-apagado", "cordillera-lejana", "cordillera-cercana", "edificios", "arboleda", "arbol", "escenario-apagado",
    "baldosa-1", "baldosa-2", "baldosa-3", "pasto-1", "pasto-2", "pasto-alto-1", "pasto-flores-1", "pasto-flores-2", "pasto-flores-3", "gravilla-1", "gravilla-2",
    "solera-ne", "solera-no", "solera-se", "solera-so", "solera-esquina-n", "solera-esquina-s", "solera-esquina-e", "solera-esquina-o"];
  var SUELO_ANCHO = ["adoquin-1", "adoquin-2", "adoquin-3", "madera-1", "madera-2", "agua-1"];   // en pantallas anchas la escena 1 alcanza a ver la fuente
  var RESTO = ["agua-2", "escenario-vivo", "fuente-1", "fuente-2", "fuente-3", "banca", "bancas-l", "quiosco", "carrito", "mesa-sillas", "mesa-larga", "jardinera",
    "pergola", "carpa", "pizarra", "graderia", "arco-cancha", "andamio", "tarros", "sala-cerrada", "sala-abierta", "arco-entrada", "bicicletero", "seto", "reja",
    "guirnalda", "manta", "rayuela", "perro-1", "perro-2", "pelota", "arbol-primer-plano", "farol-primer-plano"].map(function (k) { return E + k; })
    .concat(["senales/sombra", "senales/conectado", "personajes/camila-hoja", "personajes/diego-hoja", "personajes/valentina-hoja", "personajes/matias-hoja"]);
  function cargar(lista, fin) {
    var n = lista.length; if (!n) { fin(); return; }
    lista.forEach(function (k) {
      if (img[k]) { n--; if (n === 0) fin(); return; }
      var im = new Image(); img[k] = im;
      im.onload = im.onerror = function () { n--; if (n === 0) fin(); else marcar(); };
      im.src = "img/" + k + ".png";
    });
  }
  function hay(k) { var im = img[k]; return !!im && im.complete && im.naturalWidth > 0; }
  var restoPedido = false, restoListo = false;
  function pedirResto() {
    if (restoPedido) return; restoPedido = true;
    cargar(SUELO_ANCHO.map(function (k) { return E + k; }).concat(RESTO), function () { restoListo = true; if (listo) { construirSuelo(); } marcar(); });
  }

  /* ---------- Medidas ---------- */
  var W = 0, H = 0, Hs = 0, u = 1;          // lienzo en píxeles propios; u = px de CSS por píxel del lienzo
  var modo = 0;                             // 0 celular, 1 tableta, 2 escritorio (el cartel cambia de lugar con las mismas medidas en portada.css)
  var borde0 = 0, paso = 64, cima = 0, finTexto = 0, altoCierre = 300;
  var listo = false;                        // ya están las imágenes de la escena 1 y las medidas
  function par(n) { return Math.round(n / 2) * 2; }
  function medir() {
    var aw = caja.clientWidth, ah = caja.clientHeight; if (!aw || !ah) return false;
    var dpr = window.devicePixelRatio || 1;
    var zoom = Math.max(1, Math.min(4, Math.floor(Math.min(aw / 1100, ah / 800))));   // la plaza entera cabe en un escritorio corriente
    var k = Math.max(1, Math.round(dpr * zoom));       // píxeles del dispositivo por píxel del lienzo: siempre entero
    u = k / dpr;
    W = Math.ceil(aw / u); H = Math.ceil(ah / u); W += W & 1; H += H & 1;
    cv.width = W; cv.height = H; cv.style.width = W * u + "px"; cv.style.height = H * u + "px";
    g.imageSmoothingEnabled = false;
    var s = caja.querySelector(".medida-svh"); s = s && s.offsetHeight ? s.offsetHeight : ah;
    Hs = Math.min(H, Math.round(s / u));
    modo = aw < 600 ? 0 : aw < 1100 ? 1 : 2;
    var t = document.querySelector(".entrada__texto"), base = caja.getBoundingClientRect();
    finTexto = t && t.lastElementChild ? Math.round((t.lastElementChild.getBoundingClientRect().bottom - base.top) / u) : Math.round(Hs * 0.45);
    var cc = document.querySelector(".cartel--cierre"); altoCierre = cc ? Math.round(cc.offsetHeight / u) : 300;
    var franja = modo === 0 ? 200 : Math.min(400, Math.round(Hs * 0.4));     // cuánta plaza se ve bajo el horizonte en la escena 1
    borde0 = par(Math.min(Hs - 170, Math.max(Hs - franja, finTexto + 170)));
    paso = 64 * Math.max(1, Math.floor(W * 0.8 / 256));   // columnas de las constelaciones
    cima = borde0 - 214;                                  // hasta dónde llegan las cumbres en la escena 1
    return true;
  }

  /* ---------- El mundo ----------
     Baldosas (x, y) en grilla isométrica 2:1: +x baja a la derecha, +y baja a la izquierda.
     En píxeles: X = (x − y) · 32, Y = (x + y) · 16. El horizonte corta el mundo en Y = Y0. */
  var N = 24, Y0 = 48, MARGEN = 160;
  function PX(x, y) { return (x - y) * 32; }
  function PY(x, y) { return (x + y) * 16; }
  function dentro(x, a, b) { return x >= a && x <= b; }
  function azar(sem) { return function () { sem |= 0; sem = sem + 0x6D2B79F5 | 0; var t = Math.imul(sem ^ sem >>> 15, 1 | sem); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  function mezcla(x, y) { var h = Math.imul(x + 40, 0x9E3779B1) ^ Math.imul(y + 91, 0x85EBCA77); h ^= h >>> 15; h = Math.imul(h, 0x2C1B3C6D); h ^= h >>> 12; h = Math.imul(h, 0x297A2D39); h ^= h >>> 15; return h >>> 0; }

  // Qué hay en cada baldosa: b bosque, s seto, r reja, l losa, q adoquín, g gravilla, m madera, k cancha, w agua, f prado con flores, p pasto, c calle
  function tipo(x, y) {
    if (x >= 22 || y >= 22) {
      var e = Math.max(x, y);
      if (e === 22) { if (y === 22 && (x === 11 || x === 12)) return "q"; if (x < 2 || y < 2) return "b"; return x === 22 ? "s" : (x < 5 || x === 9 || x === 10 || x === 13 || x === 14 || x > 18 ? "s" : "r"); }
      if (y >= 22 && y < 29 && (x === 11 || x === 12)) return "q";
      return e < 25 ? "l" : e < 28 ? "c" : e < 29 ? "l" : "b";
    }
    if (x < 2 || y < 2) return "b";
    if (dentro(x, 8, 15) && dentro(y, 8, 15)) return "q";
    if ((x === 11 || x === 12) && y >= 3) return "l";
    if ((y === 11 || y === 12) && x >= 3) return "l";
    if (x === 2 || y === 2) return "g";
    if (dentro(x, 4, 7) && dentro(y, 4, 7)) return "l";                      // escenario
    if (dentro(x, 8, 10) && dentro(y, 4, 7)) return "l";                     // platea
    if (dentro(x, 14, 16) && dentro(y, 3, 5)) return "m";                    // mesas largas
    if (dentro(x, 18, 20) && dentro(y, 3, 5)) return "g";                    // carpa
    if ((x === 13 || x === 17) && y === 4) return "g";
    if (dentro(x, 17, 21) && dentro(y, 7, 10)) return "k";                   // cancha
    if (dentro(x, 8, 15) && dentro(y, 17, 19)) return "g";                   // rincón de comida
    if (dentro(x, 13, 15) && dentro(y, 20, 21)) return "g";
    if (dentro(x, 16, 20) && dentro(y, 20, 21)) return "m";                  // terraza de la sala
    if (dentro(x, 16, 20) && dentro(y, 18, 19)) return "l";                  // bajo la sala
    if (dentro(x, 3, 6) && dentro(y, 18, 21)) return "g";                    // frente al mural
    if (x === 7 && y === 18) return "g";
    if ((x === 16 && (y === 15 || y === 16)) || (x === 17 && y === 16)) return "w";   // espejo de agua junto a la pérgola
    if (dentro(x, 3, 7) && (dentro(y, 8, 10) || dentro(y, 13, 17))) return "f";      // el Prado
    return "p";
  }
  function duro(t) { return t === "l" || t === "q" || t === "g" || t === "m" || t === "w" || t === "c"; }
  function baldosa(x, y, t) {
    var h = mezcla(x, y), a = h % 20;
    if (t === "l") return "baldosa-" + (a < 11 ? 1 : a < 17 ? 2 : 3);
    if (t === "q") {
      if (x > 21) return "adoquin-" + (a < 12 ? 1 : 2);
      var d = Math.max(Math.abs(x - 11.5), Math.abs(y - 11.5));              // anillos alrededor de la fuente
      return d === 1.5 || d === 3.5 ? "adoquin-3" : "adoquin-" + (a < 12 ? 1 : 2);
    }
    if (t === "g" || t === "c") return "gravilla-" + (a < 13 ? 1 : 2);
    if (t === "m") return "madera-" + (a < 12 ? 1 : 2);
    if (t === "w") return "agua-1";
    if (t === "k") return "pasto-1";
    if (t === "f") return a < 5 ? "pasto-flores-1" : a < 9 ? "pasto-flores-2" : a < 12 ? "pasto-flores-3" : a < 17 ? "pasto-2" : "pasto-1";
    if (t === "b") return a < 6 ? "pasto-alto-1" : "pasto-1";
    return a < 2 ? "pasto-flores-" + (1 + h % 3) : a < 6 ? "pasto-alto-1" : a < 11 ? "pasto-2" : "pasto-1";
  }

  /* Tamaño y ancla de cada pieza (assets/escenario/PIEZAS.md): ancho, alto, ancla x, ancla y */
  var T = {
    farol: [32, 96, 16, 92], arbol: [96, 144, 48, 134], banca: [80, 64, 40, 54], quiosco: [128, 160, 60, 116], escenario: [224, 224, 104, 164], fuente: [128, 112, 64, 74],
    jardinera: [64, 48, 32, 30], "mesa-sillas": [64, 64, 32, 46], "mesa-larga": [128, 80, 64, 54], "bancas-l": [128, 96, 64, 62], carrito: [96, 96, 48, 70],
    bicicletero: [96, 64, 48, 38], graderia: [128, 64, 64, 38], "arco-cancha": [64, 64, 32, 46], pizarra: [48, 80, 24, 62], andamio: [128, 128, 64, 102], tarros: [32, 32, 16, 26],
    pergola: [192, 160, 96, 118], carpa: [192, 176, 96, 126], sala: [320, 240, 160, 182], "arco-entrada": [128, 144, 64, 118], seto: [64, 64, 32, 46], reja: [64, 64, 32, 46],
    perro: [32, 32, 18, 28], pelota: [16, 16, 8, 13], manta: [64, 32, 32, 16], rayuela: [64, 96, 32, 48], guirnalda: [128, 32, 0, 4], mural: [124, 150, 0, 86]
  };
  // Objetos fijos: pieza, x, y (centro de la huella, en baldosas), volteada, ajuste de profundidad
  var COSAS = [
    ["escenario", 5.5, 5.5], ["fuente", 12, 12],
    ["bancas-l", 9.1, 9.1], ["banca", 14.7, 13.4], ["jardinera", 15.4, 8.6], ["jardinera", 8.6, 15.4],
    ["banca", 8.5, 4.35], ["banca", 9.8, 4.35], ["jardinera", 10.5, 7.5],                                   // platea
    ["arbol", 3.4, 3.4], ["arbol", 13.5, 6.9], ["arbol", 3.4, 8.5], ["arbol", 3.5, 17.0], ["arbol", 7.5, 20.6], ["arbol", 21.4, 13.4], ["arbol", 21.5, 6.4], ["arbol", 13.5, 16.5],
    ["mesa-larga", 15.2, 3.7], ["mesa-larga", 15.2, 5.1], ["carpa", 19.5, 4.5], ["pizarra", 17.5, 4.6], ["pizarra", 21.2, 5.7],
    ["graderia", 18.3, 6.45], ["graderia", 20.4, 6.45], ["arco-cancha", 17.4, 9], ["arco-cancha", 21.5, 9], ["pelota", 19.5, 9.5],
    ["pergola", 19.2, 14.4], ["mesa-sillas", 18.6, 14.5], ["mesa-sillas", 19.9, 14.6], ["jardinera", 16.5, 13.5], ["jardinera", 21.4, 15.9], ["mesa-sillas", 20.4, 16.4],
    ["carrito", 9.0, 17.9], ["quiosco", 14.5, 18.1], ["mesa-sillas", 10.4, 17.7], ["mesa-sillas", 14.6, 19.6], ["jardinera", 8.5, 19.5], ["jardinera", 15.5, 16.5], ["jardinera", 8.5, 16.5],
    ["mural", 3.1, 18.2], ["andamio", 4.5, 18.75], ["tarros", 6.1, 19.0], ["tarros", 3.5, 19.6],
    ["sala", 18.5, 19, 1, -70], ["mesa-sillas", 19.8, 20.9], ["mesa-sillas", 20.6, 20.2], ["jardinera", 16.4, 21.5],
    ["arco-entrada", 11.8, 22, 1], ["bicicletero", 9.4, 23.6], ["bicicletero", 15.2, 23.6], ["jardinera", 10.5, 23.2], ["jardinera", 13.6, 23.2],
    ["perro", 5.9, 15.8], ["pelota", 6.5, 15.2]
  ];
  var PLANOS = [["rayuela", 9.5, 14.5], ["manta", 4.5, 9.5], ["manta", 4.6, 14.6], ["manta", 6.4, 16.5]];   // pintados sobre el suelo
  // Faroles: sobre los senderos. Los del paseo del fondo cambian con el ancho (los cinco primeros se encienden en la escena 1).
  var PASEO = [[[4.5, 2.5], [6, 2.5], [7.5, 2.5], [9, 2.5], [10.5, 2.5], [14.5, 2.5], [18.5, 2.5], [2.5, 6.5], [2.5, 12.5], [2.5, 18.5]],
    [[2.5, 10.5], [2.5, 6], [2.5, 2.5], [6, 2.5], [10.5, 2.5], [14.5, 2.5], [18.5, 2.5], [2.5, 14.5], [2.5, 18.5]]];
  // Los pares [a, b] a 128 px llevan guirnalda.
  var FAROLES = [[11, 7], [13, 5], [5, 13], [7, 11], [17, 13], [19, 11], [11, 21], [13, 19],
    [7.6, 7.7], [6.7, 20.7], [21.3, 20.6], [10.2, 22.9], [13.9, 22.9], [15.6, 16.4], [8.4, 16.4], [17.5, 6.3], [21.4, 10.6]];
  var GUIRNALDAS = [[0, 1], [2, 3], [4, 5], [6, 7]];
  // Gente: hoja, x, y, cuadro (0 quieto, 2 y 3 a medio paso, 5 saluda, 7 sentado), fila (0 frente, 1 espalda), volteada, desde qué escena aparece,
  // orden en "ves quién está", cuánto está elevada. Los personajes se dibujan a 32 × 64, igual que en el juego.
  var D = "diego", V = "valentina", M = "matias";
  var GENTE = [
    [V, 6.3, 5.7, 5, 0, 0, 0.82, 0, 34],                                                                             // quien habla en el escenario
    [D, 8.3, 4.9, 0, 1, 0], [V, 8.4, 5.8, 0, 1, 0], [M, 8.5, 6.7, 0, 1, 0], [M, 9.0, 5.3, 0, 1, 0], [D, 9.2, 6.2, 0, 1, 0], [V, 9.3, 7.1, 7, 1, 0],   // platea, mirando al escenario
    [V, 9.8, 4.8, 0, 1, 0], [M, 9.9, 5.8, 7, 1, 0], [D, 10.1, 6.8, 0, 1, 0],
    [D, 8.2, 7.5, 5, 1, 0, 5.75], [V, 9.5, 5.6, 0, 1, 0, 5.75], [M, 10.5, 6.3, 0, 1, 0, 5.75], [M, 7.5, 8.2, 0, 1, 0, 5.75], [D, 10.6, 7.5, 0, 1, 0, 5.75], [V, 10.5, 5.3, 0, 1, 0, 5.75],
    [V, 4.4, 9.5, 7, 0, 0], [M, 4.9, 9.2, 7, 0, 1], [D, 6.3, 9.7, 0, 0, 1], [V, 6.8, 9.3, 0, 0, 0], [M, 5.6, 8.6, 7, 1, 0, 5.75],                      // prado norte
    [D, 4.5, 14.6, 7, 0, 0], [V, 5.0, 14.3, 7, 0, 1], [M, 6.4, 16.6, 7, 1, 1], [D, 6.0, 16.2, 7, 0, 0], [V, 6.8, 14.7, 5, 0, 1], [M, 3.9, 16.2, 0, 0, 0], [D, 3.8, 13.9, 7, 1, 0],   // prado sur
    [V, 5.3, 16.8, 7, 0, 1, 5.75], [M, 7.1, 15.8, 0, 0, 1, 5.75], [D, 5.2, 13.5, 0, 0, 0, 5.75],
    [D, 9.2, 9.6, 7, 0, 0], [V, 9.6, 9.2, 7, 0, 1], [M, 10.6, 13.6, 0, 0, 0], [V, 11.1, 13.9, 0, 0, 1], [D, 14.2, 10.3, 0, 1, 1], [V, 14.6, 9.9, 0, 0, 1],   // fuente
    [M, 9.5, 14.4, 2, 1, 1], [D, 14.5, 13.5, 7, 0, 0], [M, 13.4, 9.3, 0, 0, 0, 5.75], [V, 13.2, 14.4, 0, 0, 1, 5.75], [D, 10.3, 10.7, 0, 0, 0, 5.75],
    [M, 9.1, 18.8, 0, 1, 1, 0, 2], [V, 9.2, 19.3, 0, 1, 1, 0, 3], [D, 9.3, 19.8, 0, 1, 1, 0, 4], [M, 9.4, 20.3, 0, 1, 1, 0, 5],                           // comida: fila del carrito
    [V, 10.7, 18.3, 7, 0, 0, 0, 1], [M, 13.5, 18.4, 0, 1, 0, 0, 7], [V, 13.8, 18.9, 0, 0, 1, 0, 8], [D, 14.9, 19.9, 7, 0, 1, 0, 9], [M, 11.2, 17.6, 0, 0, 1, 5.75],
    [V, 5.4, 18.9, 5, 1, 1], [D, 4.4, 20.2, 0, 1, 1], [M, 4.9, 20.5, 0, 0, 1], [V, 6.0, 20.7, 7, 1, 1],                                                 // mural: pintando y mirando
    [M, 18.5, 9.0, 2, 0, 0], [D, 19.7, 8.2, 3, 0, 1], [V, 20.4, 9.4, 2, 1, 0], [V, 18.4, 6.7, 7, 0, 1], [M, 18.9, 6.6, 7, 0, 0], [D, 20.5, 6.7, 7, 0, 1],   // cancha y gradería
    [D, 14.9, 4.25, 7, 1, 1], [V, 15.6, 4.25, 7, 1, 1], [M, 15.2, 5.65, 7, 1, 1], [V, 17.2, 5.0, 5, 0, 0], [D, 17.8, 5.5, 0, 1, 0], [M, 16.4, 5.6, 0, 1, 1, 5.75],   // hackathon
    [D, 21.0, 15.4, 0, 0, 1], [V, 20.6, 15.8, 0, 0, 0], [M, 20.0, 16.7, 7, 0, 0], [V, 17.4, 14.6, 0, 0, 1, 5.75],                                         // pérgola
    [V, 19.4, 21.2, 7, 0, 0], [D, 20.3, 21.4, 0, 0, 1], [M, 15.0, 21.2, 0, 0, 1, 5.75], [V, 11.6, 21.3, 0, 1, 1, 5.75]                                  // terraza de la sala y entrada
  ];
  var AMIGO = { k: D, x: 12.9, y: 19.8, orden: 6 };     // con quien se conecta Camila
  var CAMINO = { x: 12.3, y: 28.4, a: 40, b: 24, c: 46 }; // Camila: 40 pasos hasta el QR, 24 más hasta adentro, 46 hasta la puerta de la sala (un octavo de baldosa por paso)
  var QR = { n: 14 };                                     // marco del QR en arco-entrada volteado: x = 4, y = 44 (módulos de 2 px)
  var LUCES = [[4.2, 8.8], [6.1, 9.9], [3.6, 13.9], [5.5, 13.4], [6.8, 15.6], [4.1, 16.3], [5.6, 16.9], [7.2, 9.0], [3.4, 15.2]];   // luciérnagas del Prado
  // A dónde mira la cámara en cada escena (baldosas) y a qué altura de la pantalla queda ese punto, por tamaño
  var FOCOS = [null, [12.6, 25.0], [12.9, 22.6], [11.3, 20.3], [11.7, 20.5], [17.4, 20.2], [6.6, 6.2]];
  var ALTURA = [[0, 0.72, 0.72, 0.74, 0.72, 0.74], [0, 0.76, 0.74, 0.72, 0.72, 0.74], [0, 0, 0, 0, 0, 0]];

  /* ---------- Suelo prerenderizado: baldosas, soleras, cancha, bosque de borde, setos y rejas ---------- */
  var suelo = null, gx0 = 0, gx1 = 0, gy1 = 0, aguas = [], fijas = [], faroles = [], muralCv = null;
  function linea2a1(s, x, y, n, dx) {                    // línea isométrica por escalones de 4 × 2
    for (var i = 0; i < n; i++) s.fillRect(dx > 0 ? x + 4 * i : x - 4 * i - 4, y + 2 * i, 4, 2);
  }
  function construirSuelo() {
    var i, xs = [], ys = [];
    for (i = 0; i < 7; i++) { var p = pose(i); xs.push(p.x); ys.push(H - p.by + Y0); }
    gx0 = Math.floor((Math.min.apply(null, xs) - W / 2 - 96) / 64) * 64; gx1 = Math.ceil((Math.max.apply(null, xs) + W / 2 + 96) / 64) * 64;
    gy1 = Math.ceil((Math.max.apply(null, ys) + 64) / 16) * 16;
    suelo = document.createElement("canvas"); suelo.width = gx1 - gx0; suelo.height = gy1 - Y0 + MARGEN;
    var s = suelo.getContext("2d"), oy = MARGEN - Y0, r, c, x, y, t, k, X, Y; s.imageSmoothingEnabled = false;
    var r0 = Y0 / 16, r1 = gy1 / 16, c0 = Math.floor(gx0 / 32) - 1, c1 = Math.ceil(gx1 / 32) + 1, encima = [];
    function pon(k, X, Y, lejos) { if (hay(E + k)) s.drawImage(lejos ? oscura(E + k) : img[E + k], X - gx0, Y + oy); }
    aguas = [];
    for (r = r0; r <= r1; r++) for (c = c0; c <= c1; c++) {
      if ((r + c) & 1) continue;
      x = (r + c) / 2; y = (r - c) / 2; t = tipo(x, y); X = c * 32 - 32; Y = r * 16;
      var lejos = x < 0 || y < 0 || x > 28 || y > 28;       // fuera de la manzana: más oscuro, para que no compita con la plaza
      pon(baldosa(x, y, t === "s" || t === "r" ? "p" : t), X, Y, lejos);
      if (t === "w") aguas.push([X, Y]);
      if (!duro(t)) {                                     // solera en cada lado que toca pavimento
        var ne = duro(tipo(x, y - 1)), no = duro(tipo(x - 1, y)), se = duro(tipo(x + 1, y)), so = duro(tipo(x, y + 1));
        if (ne && no) { pon("solera-esquina-n", X, Y); ne = no = false; }
        if (se && so) { pon("solera-esquina-s", X, Y); se = so = false; }
        if (ne && se) { pon("solera-esquina-e", X, Y); ne = se = false; }
        if (no && so) { pon("solera-esquina-o", X, Y); no = so = false; }
        if (ne) pon("solera-ne", X, Y); if (no) pon("solera-no", X, Y); if (se) pon("solera-se", X, Y); if (so) pon("solera-so", X, Y);
      }
      var h = mezcla(x, y) >>> 3;
      if (t === "b") {                                    // arboleda: tupida al fondo, rala al frente y despejada donde llega Camila
        var frente = x >= 22 || y >= 22;
        if ((frente ? h % 4 === 0 && (x < 7 || x > 17) : lejos ? h % 9 < 4 : h % 9 < 6) && Y - Y0 > 36) encima.push({ k: "arbol", X: X + 32 + (h >> 4) % 17 - 8, Y: Y + 16 + (h >> 9) % 7 - 3, lejos: lejos });
      } else if (t === "s") encima.push({ k: "seto", X: X + 32, Y: Y + 16 });
      else if (t === "r") encima.push({ k: "reja", X: X + 32, Y: Y + 16 });
    }
    // cancha: líneas pintadas sobre el pasto
    s.fillStyle = C.texto2; s.globalAlpha = 0.55;
    var ax = PX(17.2, 7.2) - gx0, ay = PY(17.2, 7.2) + oy, largo = 4.6 * 8, anchoC = 3.6 * 8;
    linea2a1(s, ax, ay, largo, 1); linea2a1(s, ax - anchoC * 4, ay + anchoC * 2, largo, 1);
    linea2a1(s, ax, ay, anchoC, -1); linea2a1(s, ax + largo * 4, ay + largo * 2, anchoC, -1); linea2a1(s, ax + largo * 2, ay + largo, anchoC, -1);
    s.globalAlpha = 1;
    PLANOS.forEach(function (o) { var m = T[o[0]]; pon(o[0], PX(o[1], o[2]) - m[2], PY(o[1], o[2]) - m[3]); });
    // luz de los faroles sobre el suelo (la de los cinco de la escena 1 se pinta aparte, porque se encienden de a uno)
    faroles.forEach(function (f) { if (f.entrada < 0) s.drawImage(luzSuelo, f.x - 60 - gx0, f.y - 34 + oy); });
    // arboleda, setos y rejas, junto con todo objeto fijo que no se cruza con nada que cambie: de atrás hacia adelante
    hornear();
    fijas.forEach(function (o) { if (o.horno) encima.push(o); });
    encima.forEach(function (o) { if (o.k && !o.horno) { var m = T[o.k]; o.z = o.Y; o.x = o.X - m[2]; o.y = o.Y - m[3]; } });
    encima.sort(function (a, b) { return a.z - b.z; });
    encima.forEach(function (o) {
      if (!o.horno) pon(o.k, o.x, o.y, o.lejos);
      else if (o.f) s.drawImage(farolConHalo(), o.x - 8 - gx0, o.y - 8 + oy);
      else if (o.d === 5) s.drawImage(muralCv, o.x - gx0, o.y + oy);
      else if (o.gente) s.drawImage(chica(o.k, o.v), (o.v ? 7 - o.col : o.col) * 32, o.fila * 64, 32, 64, o.x - gx0, o.y + oy, 32, 64);
      else s.drawImage(o.v ? volteada(o.k) : img[o.k], o.x - gx0, o.y + oy);
    });
  }
  /* Decide qué objetos fijos se pueden pintar una sola vez en el lienzo del suelo: los que no se cruzan con nada que
     cambie (Camila y su recorrido, faroles, fuente, escenario, sala, perro, gente que aparece después) ni quedan
     delante de un objeto que no se horneó. Solo cuando ya está todo el arte. */
  function hornear() {
    var vivos = [], i, j, o, n, toca;
    fijas.forEach(function (o) { o.horno = false; if (o.f) o.f.horno = false; });
    if (!restoListo) return;
    function caja4(x0, y0, x1, y1) { vivos.push({ x: x0, y: y0, w: x1 - x0, h: y1 - y0, z: -1e9 }); }
    for (i = 0; i <= CAMINO.a + CAMINO.b; i += 4) caja4(PX(CAMINO.x, CAMINO.y - i / 8) - 34, PY(CAMINO.x, CAMINO.y - i / 8) - 92, PX(CAMINO.x, CAMINO.y - i / 8) + 34, PY(CAMINO.x, CAMINO.y - i / 8) + 6);
    for (i = 0; i <= CAMINO.c; i += 4) caja4(PX(CAMINO.x + i / 8, 20.4) - 34, PY(CAMINO.x + i / 8, 20.4) - 70, PX(CAMINO.x + i / 8, 20.4) + 34, PY(CAMINO.x + i / 8, 20.4) + 6);
    caja4(amigo.x - 12, amigo.y - 30, amigo.x + 44, amigo.y + 70);
    caja4(PX(8.6, 5.9) - 128, PY(8.6, 5.9) - 64, PX(8.6, 5.9) + 128, PY(8.6, 5.9) + 64);            // luz del escenario
    faroles.forEach(function (f) { if (f.entrada >= 0) caja4(f.x - 96, f.y - 52, f.x + 96, f.y + 44); });
    aguas.forEach(function (a) { caja4(a[0], a[1], a[0] + 64, a[1] + 32); });
    for (i = 0; i < fijas.length; i++) {                 // vienen ordenados de atrás hacia adelante
      o = fijas[i]; toca = !!(o.f && o.f.entrada >= 0 || o.d && o.d !== 5 || o.qr || o.desde || o.orden || o.alto) || (o.k && !hay(o.k));
      for (j = 0; !toca && j < vivos.length; j++) { n = vivos[j]; toca = n.z < o.z && n.x < o.x + o.w && n.x + n.w > o.x && n.y < o.y + o.h && n.y + n.h > o.y; }
      if (toca) vivos.push(o); else { o.horno = true; if (o.f) o.f.horno = true; }
    }
  }

  var oscuras = {};
  function oscura(k) {                                    // la misma imagen, apagada con tinta
    if (!oscuras[k]) {
      var im = img[k], c = document.createElement("canvas"); c.width = im.naturalWidth; c.height = im.naturalHeight;
      var x = c.getContext("2d"); x.drawImage(im, 0, 0); x.globalCompositeOperation = "source-atop"; x.globalAlpha = 0.52; x.fillStyle = C.tinta; x.fillRect(0, 0, c.width, c.height); oscuras[k] = c;
    }
    return oscuras[k];
  }

  /* Luz tramada (damero, sin degradados): se dibuja a resolución nativa y se amplía ×2 */
  function tramado(rx, ry, a1, a2, a3, color) {
    var c = document.createElement("canvas"); c.width = rx * 2; c.height = ry * 2;
    var x2 = c.getContext("2d"), im = x2.createImageData(rx * 2, ry * 2), d = im.data, col = canales(color || C.farol);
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
  var luzSuelo, luzSueloG, halo, haloG, luzVivo, anillo, anilloCoral;

  /* El mural de la comunidad: no hay imagen, se pinta por bloques con los colores de marca.
     Muro a lo largo del eje x; el tercio derecho todavía está sin pintar. */
  function pintarMural() {
    var c = document.createElement("canvas"); c.width = 124; c.height = 150;
    var m = c.getContext("2d"), col, f, y0, k;
    for (col = 0; col < 31; col++) {
      y0 = col * 2;
      for (f = 0; f < 21; f++) {
        if (f === 0) k = C.p4;
        else if (f === 20) k = C.p1;
        else if (col > 21 - f % 3) k = (col * 5 + f * 3) % 11 === 0 ? C.p4 : C.p3;                       // muro sin pintar, con trazos
        else {
          var sol = Math.pow(col - 15, 2) + Math.pow(f - 5, 2), cerro = Math.min(Math.abs(col - 5) + 5, Math.abs(col - 11) * 1.3 + 7);
          if (sol < 9) k = C.farol; else if (sol < 14 && (col + f) % 2 === 0) k = C.calido;
          else if (f >= 17) k = (col + f) % 4 === 0 ? C.calido : C.coral;
          else if (f >= 14) k = (col + (f % 2) * 2) % 4 < 2 ? C.zCancha : C.pasto3;
          else if (f >= cerro) k = f - cerro < 2 && col < 9 ? C.texto : C.zHack;
          else if (f === 11 || f === 9) k = (col + f) % 5 < 3 ? C.agua2 : C.zTaller;
          else k = C.zTaller;
        }
        m.fillStyle = k; m.fillRect(col * 4, y0 + f * 4, 4, 4);
      }
      m.fillStyle = C.tinta; m.fillRect(col * 4, y0 + 84, 4, 2);
    }
    m.fillStyle = C.tinta; m.fillRect(0, 0, 2, 86); m.fillRect(122, 60, 2, 86);
    return c;
  }

  /* Lista de objetos fijos, ya ordenada por profundidad. Cada uno: k, x, y (esquina en píxeles de mundo), z, w, h */
  function poblar() {
    fijas = []; faroles = [];
    FAROLES.concat(PASEO[modo ? 1 : 0]).forEach(function (f, n) {
      var o = { farol: true, x: PX(f[0], f[1]), y: PY(f[0], f[1]), entrada: n >= FAROLES.length && n < FAROLES.length + 5 ? n - FAROLES.length : -1, baja: 0, cerca: 0, on: true, fase: (n * 37) % 11 };
      o.z = o.y; faroles.push(o); fijas.push({ f: o, x: o.x - 16, y: o.y - 92, w: 32, h: 96, z: o.z });
    });
    GUIRNALDAS.forEach(function (p) {
      var a = faroles[p[0]], b = faroles[p[1]]; if (b.x < a.x) { var t = a; a = b; b = t; }
      fijas.push({ k: E + "guirnalda", x: a.x, y: a.y - 88, w: 128, h: 32, z: Math.max(a.z, b.z) + 1 });
    });
    COSAS.forEach(function (c) {
      var m = T[c[0]], X = PX(c[1], c[2]), Y = PY(c[1], c[2]), o = { x: X - (c[3] ? m[0] - m[2] : m[2]), y: Y - m[3], w: m[0], h: m[1], z: Y + (c[4] || 0), v: !!c[3] };
      if (c[0] === "escenario") o.d = 1; else if (c[0] === "sala") o.d = 2; else if (c[0] === "fuente") o.d = 3; else if (c[0] === "perro") o.d = 4; else if (c[0] === "mural") o.d = 5;
      else { o.k = E + c[0]; if (c[0] === "arco-entrada") o.qr = true; }
      fijas.push(o);
    });
    GENTE.forEach(function (p) {
      var X = PX(p[1], p[2]), Y = PY(p[1], p[2]);
      fijas.push({ k: "personajes/" + p[0] + "-hoja", gente: true, x: X - 16, y: Y - 61 - (p[8] || 0), w: 32, h: 64, z: Y, col: p[3], fila: p[4], v: !!p[5], desde: p[6] || 0, orden: p[7] || 0, alto: p[8] || 0 });
    });
    fijas.sort(function (a, b) { return a.z - b.z; });
  }

  /* ---------- Cielo: estrellas y constelaciones (en el lienzo, no como imagen) ---------- */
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
    if (paso < 128) {                                    // pantalla angosta: dos filas alternadas si caben, o una fila chica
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

  /* ---------- Escena 1: el encendido. Cada farol revela su parte del paisaje ---------- */
  var INICIO = 300, CADA = 220, CRECE = 70, ABRE = INICIO + 4 * CADA + 4 * CRECE + 100, FIN = ABRE + 260;
  var t0 = -1, intro = !quieto;                          // intro: todavía corre la entrada
  var mask = null, mctx = null, mdata = null, mw = 0, mh = 0, mfirma = "";
  function encendido(f, t) { return f.entrada < 0 || !intro || t >= INICIO + f.entrada * CADA; }
  function dibujarMascara(t, cam) {
    var firma = "", lam = [], i, radio = Math.max(64, W / 5) * 0.74;
    var abre = t >= ABRE ? [1.7, 2.8, 6][Math.min(2, Math.floor((t - ABRE) / 80))] : 1;
    for (i = 0; i < faroles.length; i++) {
      var f = faroles[i]; if (f.entrada < 0) continue;
      var t1 = t - (INICIO + f.entrada * CADA); if (t1 < 0) continue;
      var pr = [0.3, 0.55, 0.8, 1][Math.min(3, Math.floor(t1 / CRECE))] * abre;
      var lx = W / 2 + f.x - cam.x, ly = cam.by + f.y - Y0 - 80;
      lam.push([lx / 4, ly / 4, radio * pr / 4, (ly + 30) * pr / 4, 130 * pr / 4]); firma += i + ":" + pr + ";";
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
  var Tn = 0.5, Tq = 0.5, scrollSucio = true, cabecera = document.querySelector(".cabecera");
  function medirEscenas() {
    var sy = window.scrollY || window.pageYOffset || 0;
    tramos = secciones.map(function (s) { var b = s.getBoundingClientRect(); return { el: s, y: b.top + sy, h: b.height, p: -1, en: null }; });
    scrollSucio = true;
  }
  function leerScroll() {
    scrollSucio = false;
    var sy = window.scrollY || window.pageYOffset || 0, vh = window.innerHeight, medio = sy + vh / 2, n = tramos.length, i;
    if (cabecera) cabecera.classList.toggle("arriba", sy < 8);
    if (!n) return;
    var nuevo = n - 0.5;
    for (i = 0; i < n; i++) if (medio < tramos[i].y + tramos[i].h) { nuevo = i + Math.max(0, (medio - tramos[i].y) / tramos[i].h); break; }
    Tn = Math.min(nuevo, n - 0.5);
    for (i = 0; i < n; i++) {                            // avance propio de cada escena (0 al asomar, 1 al irse), también en CSS como --p
      var tr = tramos[i], p = Math.max(0, Math.min(1, (sy + vh - tr.y) / (tr.h + vh)));
      p = Math.round(p * 500) / 500; if (p !== tr.p) { tr.p = p; tr.el.style.setProperty("--p", p); }
      // El cartel solo se muestra con la cámara quieta en su escena: ya está fijo arriba y la cámara todavía no parte a la siguiente
      var f = nuevo - i, en = i > 0 && f >= 0 && (i === n - 1 ? tr.y - sy < vh * 0.2 : tr.y - sy < 30 && f < (quieto ? 0.9 : 0.74));
      if (en !== tr.en) { tr.en = en; tr.el.classList.toggle("en", en); }
    }
    if (sy > 4) pedirResto();
    if (quieto) {
      var q = Math.floor(Tn) + 0.5;
      if (q !== Tq) { caja.classList.add("cambia"); setTimeout(function () { Tq = q; caja.classList.remove("cambia"); dibujar(performance.now()); }, 200); }
    }
  }
  /* Encuadre de cada escena según el tamaño: en celular y tableta el cartel va arriba y la acción queda en la
     mitad de abajo; en escritorio el cartel va arriba a la izquierda y la plaza se corre a la derecha. */
  function pose(i) {
    if (i <= 0) return { x: modo === 0 ? PX(7.5, 2.5) : 0, by: borde0 };
    i = Math.min(i, FOCOS.length - 1);
    var f = FOCOS[i], fx = PX(f[0], f[1]), fy = PY(f[0], f[1]) - Y0, x, by;
    if (modo === 2) {
      x = -120 + fx * 0.14; by = [0, 250, 250, 268, 268, 244, 250][i];
      if (H < 860) by -= Math.min(90, 860 - H);
    } else if (i === 6) {                                // cierre: el escenario en vivo y su gente, bajo el cartel
      x = modo === 0 ? fx + 40 : -170; by = modo === 0 ? Math.min(H - 300, Math.round(70 / u) + altoCierre + 40) : Math.min(borde0, 270);
    } else {
      x = fx + (modo === 1 ? 40 : 0); by = Math.round(H * ALTURA[modo][i]) - fy;
      if (modo === 1) by = Math.min(by, 340);
    }
    return { x: x, by: Math.min(by, borde0) };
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
  var tic = 0, lista = [], volteadas = {}, primerPlano = [];
  function volteada(k) {
    if (!volteadas[k]) {
      var im = img[k], c = document.createElement("canvas"); c.width = im.naturalWidth || im.width; c.height = im.naturalHeight || im.height;
      var x = c.getContext("2d"); x.translate(c.width, 0); x.scale(-1, 1); x.drawImage(im, 0, 0); volteadas[k] = c;
    }
    return volteadas[k];
  }
  function capa(k, fx, x0, y, cam) {                     // tira de fondo repetible; fx = cuánto acompaña a la cámara
    var im = img[E + k]; if (!im || !im.complete || !im.naturalWidth) return;
    var w = im.naturalWidth, x = Math.round((x0 - cam.x * fx) / 2) * 2 % w; if (x > 0) x -= w;
    if (y > H || y + im.naturalHeight < 0) return;
    for (; x < W; x += w) g.drawImage(im, x, y);
  }
  function clamp01(n) { return n < 0 ? 0 : n > 1 ? 1 : n; }
  var camila = { k: "personajes/camila-hoja", gente: true, w: 32, h: 64, x: 0, y: 0, z: 0, col: 0, fila: 0, v: false, desde: 0, orden: 0 };
  var amigo = { k: "personajes/" + AMIGO.k + "-hoja", gente: true, w: 32, h: 64, x: PX(AMIGO.x, AMIGO.y) - 16, y: PY(AMIGO.x, AMIGO.y) - 61, z: PY(AMIGO.x, AMIGO.y), col: 0, fila: 0, v: true, desde: 0, orden: AMIGO.orden };
  var chicas = {};
  function chica(k, v) {                                 // hoja de personaje a la mitad (32 × 64 por cuadro), derecha o volteada, con la sombra ya puesta
    var id = k + (v ? "<" : "");
    if (!chicas[id]) {
      var im = img[k], c = document.createElement("canvas"), n; c.width = im.naturalWidth / 2; c.height = im.naturalHeight / 2;
      var x = c.getContext("2d"); x.imageSmoothingEnabled = false;
      if (hay("senales/sombra")) for (n = 0; n < 16; n++) x.drawImage(img["senales/sombra"], (n % 8) * 32, (n >> 3) * 64, 32, 64);
      if (v) { x.translate(c.width, 0); x.scale(-1, 1); } x.drawImage(im, 0, 0, c.width, c.height); chicas[id] = c;
    }
    return chicas[id];
  }
  var farolLuz = null;
  function farolConHalo() {                              // farol encendido con su halo, en una sola imagen
    if (!farolLuz) { farolLuz = document.createElement("canvas"); farolLuz.width = 48; farolLuz.height = 104; var x = farolLuz.getContext("2d"); x.drawImage(halo, 0, 0); x.drawImage(img[E + "farol-encendido"], 8, 8); }
    return farolLuz;
  }
  function armarPrimerPlano() {                          // árbol y farol grandes que enmarcan; se mueven un poco más que la plaza
    var F = 1.3, defs = modo === 2 ? [["arbol-primer-plano", 2, 70, 34, 0], ["farol-primer-plano", 2, W - 86, 20, 0]]
      : modo === 1 ? [["arbol-primer-plano", 2, 40, 40, 0], ["farol-primer-plano", 6, W - 60, 30, 0]]
      : [["farol-primer-plano", 3, W - 16, 26, 0], ["arbol-primer-plano", 6, 372, 96, 1]];
    primerPlano = defs.map(function (d) {                // pieza, escena de referencia, x en pantalla, cuánto baja del borde inferior, volteada
      var p = pose(d[1]);
      return { k: E + d[0], v: !!d[4], wx: p.x + (d[2] - W / 2) / F, wy: (H / 2 - p.by) + (H + d[3] - H / 2) / F, f: F, ax: d[0] === "arbol-primer-plano" ? (d[4] ? 124 : 68) : 32, ay: d[0] === "arbol-primer-plano" ? 282 : 184 };
    });
  }
  function dibujar(ahora) {
    if (!listo) { g.fillStyle = C.tinta; g.fillRect(0, 0, W, H); return; }
    if (t0 < 0) t0 = ahora;
    var t = ahora - t0, Tv = quieto ? Tq : Tn, cam = camara(Tv), d = borde0 - cam.by, i, f, o, im;
    if (intro && t > FIN) intro = false;
    var ox = W / 2 - cam.x, oy = cam.by - Y0, by = cam.by;

    g.fillStyle = C.fondo; g.fillRect(0, 0, W, H);
    if (by > -40) {                                      // cielo, cordillera, edificios y arboleda: solo si se ven
      var sy = par(d * 0.45);
      dibujarCielo(intro ? t : 1e9, sy);
      if (!quieto) dibujarFugaz(ahora, sy);
      capa("cordillera-lejana", 0.12, W / 2 - 250, by - 250, cam);
      capa("cordillera-cercana", 0.2, W / 2 - 120, by - 196, cam);
      capa("edificios", 0.34, W / 2 - 40, by - 184, cam);
      capa("arboleda", 0.6, W / 2, by - 92, cam);
    }
    g.drawImage(suelo, ox + gx0, by - MARGEN);
    if (!quieto && (tic >> 2) & 1 && hay(E + "agua-2")) for (i = 0; i < aguas.length; i++) g.drawImage(img[E + "agua-2"], ox + aguas[i][0], oy + aguas[i][1]);

    var vivoOn = Tv >= 0.82 && hay(E + "escenario-vivo"), salaOn = Tv >= 5.36 && hay(E + "sala-abierta");
    // luz sobre el suelo: faroles y, cuando hay evento, el escenario (lo más iluminado)
    for (i = 0; i < faroles.length; i++) {
      f = faroles[i]; f.on = encendido(f, t);
      if (f.horno && !f.cerca) continue;
      var fx = ox + f.x, fy = oy + f.y; if (!f.on || fy < -60 || fy - 100 > H || fx < -100 || fx > W + 100) continue;
      var nuevo = intro && f.entrada >= 0 && t - (INICIO + f.entrada * CADA) < 110;
      if (f.entrada >= 0) { g.globalAlpha = f.baja ? 0.72 : 1; g.drawImage(luzSuelo, fx - 60, fy - 4 - 30); }   // las demás ya están en el lienzo del suelo
      if (nuevo || f.cerca) { g.globalAlpha = nuevo ? 1 : f.cerca / 3; g.drawImage(luzSueloG, fx - 96, fy - 4 - 48); }
      g.globalAlpha = 1;
    }
    if (vivoOn) { g.globalAlpha = !quieto && tic % 9 === 0 ? 0.8 : 1; g.drawImage(luzVivo, ox + PX(8.6, 5.9) - 128, oy + PY(8.6, 5.9) - 64); g.globalAlpha = 1; }

    // Camila camina por cuadros: cada paso avanza un cuarto de baldosa y cambia de cuadro
    var a = clamp01((Tv - 1.2) / 0.5), b = clamp01((Tv - 2.8) / 0.45), c = clamp01((Tv - 4.82) / 0.48);
    var n1 = Math.round(a * CAMINO.a), n2 = Math.round(b * CAMINO.b), n3 = Math.round(c * CAMINO.c);
    var cx = CAMINO.x + n3 * 0.125, cy = CAMINO.y - (n1 + n2) * 0.125, saluda = Tv >= 4.24 && Tv < 4.8, mano = quieto ? 5 : 5 + (tic >> 1) % 2;
    camila.x = PX(cx, cy) - 16; camila.y = PY(cx, cy) - 61; camila.z = PY(cx, cy);
    if (n3 > 0 && n3 < CAMINO.c) { camila.col = 1 + n3 % 4; camila.fila = 0; camila.v = false; }
    else if (n3 >= CAMINO.c) { camila.col = 0; camila.fila = 1; camila.v = true; }
    else if (saluda) { camila.col = Tv < 4.44 ? mano : 0; camila.fila = 0; camila.v = false; }
    else { var anda = (n1 > 0 && n1 < CAMINO.a) || (n2 > 0 && n2 < CAMINO.b); camila.col = anda ? 1 + (n1 + n2) % 4 : 0; camila.fila = 1; camila.v = true; }
    amigo.col = saluda && Tv < 4.44 ? (quieto ? 5 : 11 - mano) : 0;
    var viendo = Tv >= 3.26 && Tv < 4.2 ? Math.floor((Tv - 3.26) / 0.02) + 1 : 0;     // "ves quién está": se marcan de a uno

    // objetos a la vista, ordenados por profundidad
    lista.length = 0;
    var x0 = -ox, x1 = W - ox, y0 = -oy, y1 = H - oy;
    for (i = 0; i < fijas.length; i++) { o = fijas[i]; if (!o.horno && o.x < x1 && o.x + o.w > x0 && o.y < y1 && o.y + o.h > y0 && !(o.desde > Tv)) lista.push(o); }
    lista.push(camila); lista.push(amigo);
    lista.sort(function (p, q) { return p.z - q.z; });
    for (i = 0; i < lista.length; i++) {
      o = lista[i]; var x = ox + o.x, y = oy + o.y, k = o.k;
      if (o.f) {                                         // farol, con su halo tramado
        f = o.f;
        if (!f.on) { g.drawImage(img[E + "farol-apagado"], x, y); continue; }
        var fuerte = f.cerca || (intro && f.entrada >= 0 && t - (INICIO + f.entrada * CADA) < 110);
        if (fuerte || f.baja) { g.globalAlpha = f.baja ? 0.7 : 1; g.drawImage(fuerte ? haloG : halo, x + 16 - (fuerte ? 36 : 24), y + 16 - (fuerte ? 36 : 24)); g.globalAlpha = 1; g.drawImage(img[E + "farol-encendido"], x, y); }
        else g.drawImage(farolConHalo(), x - 8, y - 8);
        continue;
      }
      if (o.gente) {
        if (!hay(k) || !hay("senales/sombra")) continue;
        if (o.orden && viendo >= o.orden) g.drawImage(anillo, x + 16 - 28, y + 61 - 14);
        if (o === camila || o === amigo) { if (Tv >= 4.44 && Tv < 4.8) g.drawImage(anilloCoral, x + 16 - 28, y + 61 - 14); else if (o === camila && viendo) g.drawImage(anillo, x + 16 - 28, y + 61 - 14); }
        g.drawImage(chica(k, o.v), (o.v ? 7 - o.col : o.col) * 32, o.fila * 64, 32, 64, x, y, 32, 64);
        continue;
      }
      if (o.d === 1) k = E + (vivoOn ? "escenario-vivo" : "escenario-apagado");
      else if (o.d === 2) k = E + (salaOn ? "sala-abierta" : "sala-cerrada");
      else if (o.d === 3) k = E + "fuente-" + (quieto ? 1 : 1 + Math.floor(tic / 2) % 3);
      else if (o.d === 4) k = E + "perro-" + (quieto ? 1 : 1 + (tic >> 2) % 2);
      else if (o.d === 5) { if (muralCv) g.drawImage(muralCv, x, y); continue; }
      if (!hay(k)) continue;
      g.drawImage(o.v ? volteada(k) : img[k], x, y);
      if (o.qr) dibujarQR(x + 4, y + 44, Tv);
    }
    for (i = 0; i < faroles.length; i++) { f = faroles[i]; if (f.horno && f.cerca) { g.globalAlpha = f.cerca / 3; g.drawImage(haloG, ox + f.x - 36, oy + f.y - 112); g.globalAlpha = 1; } }
    // conectados: la señal aparece entre los dos, por pasos
    if (Tv >= 4.44 && Tv < 4.8 && hay("senales/conectado")) g.drawImage(img["senales/conectado"], ox + par((camila.x + amigo.x) / 2) + 4, oy + Math.min(camila.y, amigo.y) - 24 - (quieto ? 0 : (tic >> 2) % 2 * 2));
    // luciérnagas del Prado: pocas, por pasos
    if (Tv >= 0.82 || !intro) {
      g.fillStyle = C.farol;
      for (i = 0; i < LUCES.length; i++) {
        var s = quieto ? i : Math.floor((tic + i * 5) / 6) + i * 3, lx = ox + PX(LUCES[i][0], LUCES[i][1]) + [0, 6, 10, 4, -4, -8][s % 6], ly = oy + PY(LUCES[i][0], LUCES[i][1]) - 26 - [0, 4, 10, 14, 8, 2][(s + i) % 6] - (i % 3) * 10;
        if (lx < 0 || lx > W || ly < 0 || ly > H || (!quieto && (tic + i * 7) % 17 < 4)) continue;
        lx = par(lx); ly = par(ly);
        g.globalAlpha = 0.35; g.fillRect(lx - 2, ly, 6, 2); g.fillRect(lx, ly - 2, 2, 6); g.globalAlpha = 1; g.fillRect(lx, ly, 2, 2);
      }
    }
    // primer plano
    for (i = 0; i < primerPlano.length; i++) {
      o = primerPlano[i]; if (!hay(o.k)) continue;
      var px = par(W / 2 + (o.wx - cam.x) * o.f) - o.ax, py = par(H / 2 + (o.wy - (H / 2 - by)) * o.f) - o.ay;
      im = img[o.k]; if (px > W || py > H || px + im.naturalWidth < 0 || py + im.naturalHeight < 0) continue;
      g.drawImage(o.v ? volteada(o.k) : im, px, py);
    }
    if (intro) dibujarMascara(t, cam);
  }

  /* El QR de la puerta se dibuja módulo a módulo con el avance de la escena 3. Es un dibujo: no se puede escanear. */
  var modulos = null;
  function dibujarQR(qx, qy, Tv) {
    var n = QR.n, i, k;
    if (!modulos) {
      var r = azar(30), m = [];
      for (i = 0; i < n * n; i++) {
        var x = i % n, y = Math.floor(i / n), ex = x < 5 ? x : x >= n - 5 ? n - 1 - x : -1, ey = y < 5 ? y : y >= n - 5 ? n - 1 - y : -1, esq = ex >= 0 && ey >= 0 && !(x >= n - 5 && y >= n - 5);
        if (esq ? (ex === 0 || ey === 0 || ex === 4 || ey === 4 || (ex === 2 && ey === 2)) && ex < 5 && ey < 5 : r() < 0.48) m.push(i);
      }
      modulos = m;
    }
    k = Math.round(clamp01((Tv - 2.22) / 0.4) * modulos.length / 6) * 6;
    g.fillStyle = C.tinta;
    for (i = 0; i < k && i < modulos.length; i++) g.fillRect(qx + (modulos[i] % n) * 2, qy + Math.floor(modulos[i] / n) * 2, 2, 2);
  }

  /* ---------- Faroles que brillan más cerca del cursor o del dedo ---------- */
  var punt = { x: 0, y: 0, hay: false, cambio: false, fin: 0 };
  function apuntar(e) { punt.x = e.clientX; punt.y = e.clientY; punt.hay = true; punt.cambio = true; clearTimeout(punt.fin); if (e.pointerType !== "mouse") punt.fin = setTimeout(soltar, 900); }
  function soltar() { punt.hay = false; punt.cambio = true; }
  function cercania() {
    punt.cambio = false;
    var b = caja.getBoundingClientRect(), cam = camara(quieto ? Tq : Tn), px = (punt.x - b.left) / u, py = (punt.y - b.top) / u, cambio = false;
    faroles.forEach(function (f) {
      var c = 0;
      if (punt.hay && f.on) { var dist = Math.hypot(px - (W / 2 - cam.x + f.x), py - (cam.by - Y0 + f.y - 76)) * u; c = Math.max(0, Math.ceil(3 * (1 - dist / 150))); }
      if (c !== f.cerca) { f.cerca = c; cambio = true; }
    });
    return cambio;
  }

  /* Lo que el scroll puede cambiar en el dibujo, en una sola cadena: si no cambia, ese cuadro no se vuelve a pintar */
  var ultimaFirma = "";
  function firmaEscena() {
    var Tv = quieto ? Tq : Tn, cam = camara(Tv);
    return cam.x + "," + cam.by + "," + Math.round(clamp01((Tv - 1.2) / 0.5) * CAMINO.a) + "," + Math.round(clamp01((Tv - 2.8) / 0.45) * CAMINO.b) + "," + Math.round(clamp01((Tv - 4.82) / 0.48) * CAMINO.c) +
      "," + Math.round(clamp01((Tv - 2.22) / 0.4) * 30) + "," + (Tv >= 3.26 && Tv < 4.2 ? Math.min(12, Math.floor((Tv - 3.26) / 0.02)) : -1) + (Tv >= 0.82) + (Tv >= 4.24) + (Tv >= 4.44) + (Tv >= 4.8) + (Tv >= 5.36) + (Tv >= 5.75);
  }

  /* ---------- Bucle ---------- */
  var pedido = 0, enPantalla = true, sucio = true, ultimoTic = 0;
  function marcar() { sucio = true; pedir(); }
  function pedir() { if (!pedido && enPantalla && !document.hidden) pedido = requestAnimationFrame(cuadro); }
  function cuadro(ahora) {
    pedido = 0;
    if (scrollSucio) { leerScroll(); var fm = firmaEscena(); if (fm !== ultimaFirma) { ultimaFirma = fm; sucio = true; } }
    if (listo && punt.cambio && cercania()) sucio = true;
    if (quieto) { if (sucio) { sucio = false; dibujar(ahora); } return; }   // sin bucle: solo cuando algo cambia
    if (ahora - ultimoTic >= 83) {                       // reloj de ambiente: 12 veces por segundo
      ultimoTic = ahora; tic++; sucio = true;
      for (var i = 0; i < faroles.length; i++) { var f = faroles[i]; if (f.baja) f.baja--; else if ((tic * 7 + f.fase * 13) % 97 === 0 || Math.random() < 0.012) f.baja = 1 + (tic % 2); }
      if (!fugaz && !intro && listo && Tn < 1 && ahora > proximaFugaz) {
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
  var primeras = [];
  function armar() {
    if (!medir()) return;
    medirEscenas();
    if (!primeras.every(hay)) { dibujar(0); return; }
    luzSuelo = luzSuelo || tramado(30, 15, 0.42, 0.22, 0.1); luzSueloG = luzSueloG || tramado(48, 24, 0.3, 0.16, 0.08);
    halo = halo || tramado(12, 12, 0.3, 0.2, 0.12); haloG = haloG || tramado(18, 18, 0.34, 0.22, 0.12);
    luzVivo = luzVivo || tramado(64, 32, 0.34, 0.2, 0.09, C.vivo); anillo = anillo || tramado(14, 7, 0.7, 0.42, 0.2); anilloCoral = anilloCoral || tramado(14, 7, 0.8, 0.5, 0.24, C.coral);
    muralCv = muralCv || pintarMural();
    poblar(); construirSuelo(); armarPrimerPlano(); sembrarCielo(); mfirma = "";
    listo = true; marcar();
    setTimeout(pedirResto, 80);                          // el resto del arte se pide recién cuando la escena 1 ya se pintó
  }
  function iniciar() {
    armarTitulo();
    medir(); g.fillStyle = C.tinta; g.fillRect(0, 0, W, H);
    primeras = PRIMERAS.concat(modo ? SUELO_ANCHO : []).map(function (k) { return E + k; });
    cargar(primeras, armar);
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
    pedir();
  }
  // Los scripts con defer corren antes de DOMContentLoaded: se espera a que config.js escriba el nombre.
  var iniciado = false;
  function unaVez() { if (iniciado) return; iniciado = true; iniciar(); }
  if (document.readyState === "complete") unaVez(); else { document.addEventListener("DOMContentLoaded", unaVez); addEventListener("load", unaVez); }
})();
