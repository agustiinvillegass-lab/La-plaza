# La Plaza (nombre de trabajo)

Una plaza isométrica para la comunidad de Stellar Chile. Entras con tu huella
o la cara del celular (passkey), escaneas el QR de la puerta en los eventos,
ves quién está ahí contigo, muestras en qué trabajas, conectas con otras
personas y subes de nivel mientras más participas.

Idea original: un juego social de salas del Chapter (propuesta en Stellar
Chile). Mostrar públicamente quién está junto en cada evento, con progreso y
networking verificados en la red, es el aporte de este proyecto.

## Qué hay aquí

| Carpeta | Qué es |
| --- | --- |
| `contracts/plaza` | Contrato Soroban: eventos con QR de puerta, check-in con visibilidad, "juntos ahora", conexiones mutuas, progreso y niveles, aportes reconocidos, salas con requisito y mural |
| `demo/` | Demo jugable en el navegador, pensada primero para celular (`index.html` + `sprites.js`). Las acciones en la red están simuladas |
| `assets/` | Arte: personajes pixel art por piezas, láminas y referencias |

## Jugar la demo

- **En línea:** https://agustiinvillegass-lab.github.io/La-plaza/ (GitHub Pages).
- **En tu computador:** abre `demo/index.html` en el navegador. No necesita
  instalar nada.

Cómo se juega:

| | Celular | Computador |
| --- | --- | --- |
| Caminar | Joystick abajo a la izquierda, o tocar el suelo | W A S D / flechas, o clic en el suelo |
| Zoom | Pellizcar o botón Acercar/Alejar | Botón Acercar/Alejar |
| Conectar | Tocar a una persona | Clic en una persona |
| Moverse lejos | Tocar el minimapa | Clic en el minimapa |

Juegos de la plaza (locales, cada uno en su navegador): cancha con pelota,
estrellas para juntar y rayuela. Tu personaje se arma en "Mi perfil".

### Publicar la demo

`.github/workflows/pages.yml` publica la carpeta `demo/` en cada cambio a
`main`. Hay que activarlo una vez en **Settings → Pages → Source: GitHub
Actions**.

### Regenerar los sprites

`demo/sprites.js` lleva las piezas de `assets/personajes/piezas` y
`assets/personajes/senales` como imágenes embebidas, para que la demo funcione
también abierta como archivo. Si cambias las piezas, hay que volver a generarlo.

## Cómo entra una persona

1. **Cuenta con passkey.** Huella o cara del celular, sin frase semilla ni
   extensión. Se usa Smart Account Kit con los contratos Smart Account de
   OpenZeppelin, como en el tutorial oficial "Build a Passkey Powered
   Guestbook Dapp" de Stellar. Las comisiones las paga La Plaza con el
   OpenZeppelin Relayer.
2. **Perfil fuera de la cadena.** Nombre, en qué trabaja, qué busca y qué
   ofrece. La persona lo cambia o lo borra cuando quiera; no queda en la red.
3. **QR de la puerta.** Al crear el evento, el organizador registra una llave
   de puerta (clave pública ed25519). La pantalla de la entrada firma
   `(evento, ventana de 30 s)` y lo muestra como QR. El contrato verifica la
   firma y que el QR sea de hace menos de ~2 minutos. Una foto reenviada por
   WhatsApp deja de servir enseguida.

## Niveles

| Nivel | Qué pide |
| --- | --- |
| 0 Recién llegado | Nada |
| 1 Visitante | 1 evento |
| 2 Vecino | 3 eventos y 5 conexiones hechas en eventos |
| 3 Constructor | Vecino y 1 aporte reconocido |
| 4 Referente | 8 eventos, 15 conexiones en eventos y 3 aportes |

Solo cuentan las conexiones hechas en un evento al que ambos fueron (y en el
que ambos dicen haberse conocido), para que no se pueda subir de nivel con
cuentas falsas desde la casa. Los aportes (charla, proyecto, ayuda) los
reconoce el organizador del evento, una vez por tipo y evento.

## El contrato

| Función | Qué hace |
| --- | --- |
| `crear_evento(organizador, nombre, inicio, fin, puerta)` | Un organizador autorizado crea un evento con horario y llave de puerta |
| `mensaje_puerta(evento, ventana)` | Los bytes que firma la pantalla de la puerta |
| `check_in(persona, evento, visible, ventana, firma)` | Check-in con el QR. Solo mientras el evento ocurre |
| `juntos_ahora(evento)` | Quienes están ahora y eligieron ser visibles |
| `contar(evento)` | Cuántos están ahora: visibles y en privado |
| `salir`, `cambiar_visibilidad` | La persona sale o cambia si aparece |
| `proponer_conexion(de, para, evento)` | Conecta solo cuando ambos lo pidieron. Si dicen que se conocieron en un evento, ambos tienen que haber hecho check-in |
| `reconocer(organizador, persona, evento, aporte)` | El organizador reconoce una charla, proyecto o ayuda |
| `progreso(persona)`, `nivel(persona)` | Lo acumulado y el nivel que da |
| `crear_sala`, `puede_entrar` | Una sala puede ser libre, exigir un evento o un nivel |
| `pintar(persona, x, y, color)` | Pinta una baldosa del mural colectivo |

Eventos que publica: `EventoCreado`, `Llegada` (solo si es visible),
`Conectados`, `Reconocido`, `SubioDeNivel`, `Pintada`.

## Pruebas

```bash
cargo test
```

24 pruebas: quién crea eventos, horario del check-in, QR vencido, QR con otra
llave o de otro evento, visibles y privados, salir y volver, conexiones
mutuas y falsas, qué conexiones suman, niveles, reglas de los aportes, salas
por evento y por nivel, mural y firmas.

## Lo que no está verificado

- **No se ha compilado esta versión.** El equipo donde se escribió no tiene
  Rust. La CI la compila y corre las pruebas en el primer push.
- **Passkeys y relayer.** Todavía no están conectados; la demo los simula.
- **La pantalla de la puerta** guarda una clave privada. Si alguien la copia
  puede generar QR válidos para ese evento hasta que termine. Mitigación:
  una llave nueva por evento y que viva solo en el equipo del organizador.
- **Privacidad.** "No visible" oculta a la persona de las listas de la app,
  pero la transacción de check-in queda en la red como cualquier otra.
- **Multijugador de la demo.** En GitHub Pages cada persona juega sola con las
  personas de ejemplo, que son simuladas. Ver a otras personas reales en la
  plaza solo funciona cuando la demo corre como artifact de claude.ai; fuera
  de ahí haría falta un servidor de presencia propio.
- **Juegos.** La pelota, las estrellas y la rayuela viven en el navegador de
  cada persona; no se comparten ni van a la red.
- **Stellar Passport.** No es requisito. Si más adelante Tellus abre su
  contrato de sellos, se podría importar sellos de Passport como aportes.

## Próximos pasos

1. Revisar que la CI compile el contrato y desplegarlo en testnet.
2. Pantalla de puerta para organizadores (genera la llave y muestra el QR).
3. Conectar la demo al contrato con Smart Account Kit y el relayer.
4. Guardar perfiles fuera de la cadena (busco / ofrezco) con opción de borrar.
