/* Movimiento compartido por todo el sitio. Solo cambia transform y opacity.
   Reglas: entradas de 200 a 500 ms, rebote corto o pasos; una protagonista por escena;
   todo se pausa fuera de pantalla y con la pestaña oculta; con movimiento reducido
   quedan solo fundidos. */
(function () {
  var quieto = matchMedia("(prefers-reduced-motion: reduce)").matches;
  var raiz = document.documentElement;
  window.TOUCHGRASS_MOV = { quieto: quieto };

  // Pausa cuando la pestaña no se ve
  document.addEventListener("visibilitychange", function () { raiz.classList.toggle("pausa", document.hidden); });

  function listo() {
    // Entradas escalonadas: cada grupo [data-escalera] numera a sus hijos [data-entra]
    document.querySelectorAll("[data-escalera]").forEach(function (g) {
      g.querySelectorAll("[data-entra]").forEach(function (el, i) { el.style.setProperty("--i", i); });
    });
    var ver = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (e.target.hasAttribute("data-bucle")) e.target.classList.toggle("fuera", !e.isIntersecting);
        if (!e.isIntersecting) return;
        if (e.target.hasAttribute("data-entra")) e.target.classList.add("ya");
        if (e.target.hasAttribute("data-cuenta")) { contar(e.target); ver.unobserve(e.target); }
        if (e.target.hasAttribute("data-barra")) { e.target.style.setProperty("--p", e.target.dataset.barra); }
      });
    }, { threshold: 0.15 });
    document.querySelectorAll("[data-entra],[data-cuenta],[data-bucle],[data-barra]").forEach(function (el) { ver.observe(el); });

    // Personajes que saludan al tocarlos
    document.addEventListener("click", function (ev) {
      var s = ev.target.closest("[data-saluda]"); if (!s || quieto) return;
      s.classList.remove("sprite--saluda"); void s.offsetWidth; s.classList.add("sprite--saluda");
      s.addEventListener("animationend", function () { s.classList.remove("sprite--saluda"); }, { once: true });
    });

    // Faroles que brillan más cerca del cursor o del dedo
    var faroles = [].slice.call(document.querySelectorAll(".farol")), pend = false, px = 0, py = 0;
    function luz() {
      pend = false;
      faroles.forEach(function (f) {
        if (f.classList.contains("fuera")) return;
        var r = f.getBoundingClientRect(), d = Math.hypot(px - (r.left + r.width / 2), py - (r.top + 16));
        f.style.setProperty("--brillo", (0.55 + 0.45 * Math.max(0, 1 - d / 220)).toFixed(2));
      });
    }
    if (faroles.length) addEventListener("pointermove", function (e) { px = e.clientX; py = e.clientY; if (!pend) { pend = true; requestAnimationFrame(luz); } }, { passive: true });

    // Barrido entre páginas del mismo sitio
    var cubierta = crearBarrido();
    if (sessionStorage.getItem("touchgrass-barrido")) { sessionStorage.removeItem("touchgrass-barrido"); cubierta.classList.add("cubre"); requestAnimationFrame(function () { requestAnimationFrame(function () { cubierta.classList.remove("cubre"); }); }); }
    document.addEventListener("click", function (ev) {
      var a = ev.target.closest("a[href]"); if (!a || ev.defaultPrevented || ev.metaKey || ev.ctrlKey || a.target || a.hasAttribute("download")) return;
      var h = a.getAttribute("href"); if (!h || h.charAt(0) === "#" || /^(https?:|mailto:)/.test(h)) return;
      ev.preventDefault(); try { sessionStorage.setItem("touchgrass-barrido", "1"); } catch (e) {}
      cubierta.classList.add("cubre"); setTimeout(function () { location.href = a.href; }, quieto ? 200 : 380);
    });
    addEventListener("pageshow", function (e) { if (e.persisted) cubierta.classList.remove("cubre"); });
  }

  function crearBarrido() {
    var c = document.createElement("div"); c.className = "barrido"; c.setAttribute("aria-hidden", "true");
    var cols = innerWidth < 600 ? 6 : 12, lado = innerWidth / cols, filas = Math.ceil(innerHeight / lado) + 1;
    c.style.setProperty("--cols", cols); c.style.gridAutoRows = lado + "px";
    for (var f = 0; f < filas; f++) for (var k = 0; k < cols; k++) { var b = document.createElement("i"); b.style.setProperty("--d", (k + f) * 14); c.appendChild(b); }
    document.body.appendChild(c); return c;
  }

  // Números que cuentan hacia arriba. El HTML ya trae el valor final, por si no corre.
  function contar(el) {
    var fin = parseFloat(el.dataset.cuenta), dur = 600, t0 = null;
    if (quieto || isNaN(fin)) return;
    function paso(t) { if (t0 === null) t0 = t; var k = Math.min(1, (t - t0) / dur); el.textContent = Math.round(fin * (1 - Math.pow(1 - k, 3))); if (k < 1) requestAnimationFrame(paso); }
    el.textContent = "0"; requestAnimationFrame(paso);
  }
  window.TOUCHGRASS_MOV.contar = contar;
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", listo); else listo();
})();
