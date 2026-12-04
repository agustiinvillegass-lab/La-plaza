/* Único lugar donde vive el nombre del proyecto. El nombre del proyecto es "Hallway":
   si cambia, se cambia aquí. Lo que no puede leer este archivo (porque lo leen
   robots sin JavaScript) está listado abajo para cambiarlo a mano:
     - <meta property="og:title"> y <meta name="description"> de cada página
     - img/marca/compartir.png y manifest.webmanifest (cuando existan) */
window.PLAZA = {
  nombre: "Hallway",
  lema: "La plaza de la comunidad de Stellar Chile. Se prende cuando hay evento.",
  origen: "Para la comunidad de Stellar Chile · proyecto independiente",
  demo: true,
  niveles: ["Recién llegado", "Visitante", "Vecino", "Constructor", "Referente"]
};
document.documentElement.classList.add("js");
document.addEventListener("DOMContentLoaded", function () {
  var P = window.PLAZA;
  document.querySelectorAll("[data-marca]").forEach(function (el) { if (P[el.dataset.marca] != null) el.textContent = P[el.dataset.marca]; });
  document.title = document.title.replace("{nombre}", P.nombre);
});
