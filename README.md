# Hallway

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
| `contracts/hallway` | Contrato Soroban: eventos con QR de puerta, check-in con visibilidad, "juntos ahora", conexiones mutuas, progreso y niveles, aportes reconocidos, salas con requisito y mural |
| `demo/` | Demo jugable, pensada primero para celular: portada (`index.html`), juego (`jugar/`) y sistema de marca (`marca/`). El evento demo escribe en el contrato real de testnet (`js/red.js`) |
| `testnet/` | Script de despliegue y [`DESPLIEGUE.md`](testnet/DESPLIEGUE.md): ID del contrato y un hash por función |
| `assets/` | Arte: personajes pixel art por piezas, láminas y referencias |

## En Stellar testnet

El contrato está desplegado en testnet y cada función que escribe tiene una
transacción que se puede abrir en el explorador: ver
[`testnet/DESPLIEGUE.md`](testnet/DESPLIEGUE.md). Lo genera
`.github/workflows/testnet.yml`, que compila, despliega, crea un evento demo,
hace check-in con la firma del QR, conecta personas, reconoce un aporte, crea
una sala y pinta el mural. Se vuelve a correr en cada cambio del contrato o
desde Actions → "Desplegar en testnet" → Run workflow (por ejemplo, después de
un reinicio de testnet).

En la demo, el evento "Taller IA + Raven" es el evento demo del contrato. El
check-in, las conexiones, el cambio de visibilidad y el mural mandan
transacciones reales a testnet; el panel "En la red" muestra el enlace de cada
una y los conteos leídos del contrato. La cuenta es de prueba: se crea en el
navegador y la financia Friendbot. La llave de la puerta del evento demo es
pública a propósito, solo en testnet, para que cualquiera pruebe el check-in.

## Jugar la demo

- **En línea:** publicada en Vercel en cada push a `main`.
- **En tu computador:** sirve la carpeta `demo/` con cualquier servidor
  estático (la conexión a testnet lee `testnet.json` y no funciona abriendo el
  archivo directo).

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

Vercel publica la carpeta `demo/` en cada push a `main`, y cada pull request
recibe su propio link de prueba. La configuración está en `vercel.json`: no
hay paso de compilación, solo se sirven los archivos de `demo/`.

### Regenerar los sprites

`demo/sprites.js` lleva las piezas de `assets/personajes/piezas` y
`assets/personajes/senales` como imágenes embebidas, para que la demo funcione
también abierta como archivo. Si cambias las piezas, hay que volver a generarlo.

## Cómo entra una persona

1. **Cuenta con passkey.** Huella o cara del celular, sin frase semilla ni
   extensión. Se usa Smart Account Kit con los contratos Smart Account de
   OpenZeppelin, como en el tutorial oficial "Build a Passkey Powered
   Guestbook Dapp" de Stellar. Las comisiones las paga Hallway con el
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

- **Passkeys y relayer.** Todavía no están conectados: la demo usa una cuenta
  de prueba en el navegador, financiada por Friendbot. Llegan en el entregable 2.
- **Costo con muchos asistentes.** `juntos_ahora` y `contar` recorren la lista
  del evento (hasta 300). Falta medirlo en testnet con un evento lleno.
- **La pantalla de la puerta** guarda una clave privada. Si alguien la copia
  puede generar QR válidos para ese evento hasta que termine. Mitigación:
  una llave nueva por evento y que viva solo en el equipo del organizador.
- **Privacidad.** "No visible" oculta a la persona de las listas de la app,
  pero la transacción de check-in queda en la red como cualquier otra.
- **Multijugador de la demo.** En Vercel cada persona juega sola con las
  personas de ejemplo, que son simuladas. Ver a otras personas reales en la
  plaza solo funciona cuando la demo corre como artifact de claude.ai; fuera
  de ahí haría falta un servidor de presencia propio.
- **Juegos.** La pelota, las estrellas y la rayuela viven en el navegador de
  cada persona; no se comparten ni van a la red.
- **Stellar Passport.** No es requisito. Si más adelante Tellus abre su
  contrato de sellos, se podría importar sellos de Passport como aportes.

## Próximos pasos

1. Pantalla de puerta para organizadores (genera la llave y muestra el QR).
2. Cambiar la cuenta de prueba por Smart Account Kit (passkey) y el relayer.
3. Guardar perfiles fuera de la cadena (busco / ofrezco) con opción de borrar.
