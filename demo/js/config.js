/* Único lugar donde vive el nombre del proyecto. El nombre del proyecto es "Touchgrass":
   si cambia, se cambia aquí. Lo que no puede leer este archivo (porque lo leen
   robots sin JavaScript) está listado abajo para cambiarlo a mano:
     - <meta property="og:title"> y <meta name="description"> de cada página
     - img/marca/compartir.png y manifest.webmanifest (cuando existan) */
window.TOUCHGRASS = {
  nombre: "Touchgrass",
  lema: "La plaza de la comunidad. Se prende cuando hay evento.",
  origen: "Para comunidades que se juntan en persona · proyecto independiente",
  red: "Funciona sobre la red Stellar (testnet)",
  demo: true,
  niveles: ["Recién llegado", "Visitante", "Vecino", "Constructor", "Referente"],
  /* Base de datos (Supabase, proyecto "touchgrass", región sa-east-1).
     La clave publicable es pública por diseño: la seguridad va en las políticas RLS de cada tabla. */
  supabase: {
    url: "https://ssxezsxlzqhquqogvfqa.supabase.co",
    clave: "sb_publishable_bfnW0CZBpei4ABP5WuBahg_4t5kJ6JC"
  }
};
document.documentElement.classList.add("js");
document.addEventListener("DOMContentLoaded", function () {
  var P = window.TOUCHGRASS;
  document.querySelectorAll("[data-marca]").forEach(function (el) { if (P[el.dataset.marca] != null) el.textContent = P[el.dataset.marca]; });
  document.title = document.title.replace("{nombre}", P.nombre);
});
