<div align="center">

# Touchgrass

**La plaza de la comunidad. Se prende cuando hay evento.**

La red de contactos que se arma en los eventos reales de la comunidad, verificada en Stellar.

[![CI](https://github.com/agustiinvillegass-lab/Touchgrass/actions/workflows/ci.yml/badge.svg)](https://github.com/agustiinvillegass-lab/Touchgrass/actions/workflows/ci.yml)
[![Stellar testnet](https://img.shields.io/badge/Stellar-testnet-7D00FF)](https://stellar.expert/explorer/testnet/contract/CB7X6WMMALJA47MX4AXQZ5ND3LWZYY42IZFQJ4I3NRWBTRTAKURQXTAG)
[![Soroban](https://img.shields.io/badge/Soroban-SDK%2030-black)](https://developers.stellar.org/docs/build/smart-contracts/overview)
![Mobile first](https://img.shields.io/badge/dise%C3%B1o-mobile%20first-2ea44f)

**[▶ Jugar la demo](https://touchgrass-chile.vercel.app)**

[Demo](#demo) · [Cómo funciona](#cómo-funciona) · [Impacto](#impacto) · [Contrato](#el-contrato) · [Estado](#estado-del-proyecto) · [Hoja de ruta](#hoja-de-ruta)

</div>

---

> **English summary.** Touchgrass is a mobile-first pixel-art plaza for the Stellar Chile community. People sign in with a passkey (no seed phrase), check in at real events by scanning a rotating door QR, see who is there with them, and make mutual connections that are recorded on a Soroban contract. Their level grows with real attendance and real connections, not with clicks. The contract is live on Stellar testnet with a verifiable transaction for every function.

## El problema

*Touch grass* ("toca pasto") es lo que se le dice en internet a quien pasa demasiado tiempo en línea: sal, desconéctate y conoce gente en persona. Eso es justo lo que pasa en los eventos de Stellar Chile, y lo más valioso son las conversaciones entre charla y charla. Pero se pierde igual de rápido:

- **Quien llega por primera vez no sabe con quién hablar.** No hay forma de ver quién está en la sala, en qué trabaja o qué busca.
- **Las conexiones no quedan en ninguna parte.** Al día siguiente nadie recuerda a quién conoció ni cómo contactarlo.
- **Los organizadores no pueden mostrar resultados.** Saben cuántas personas se inscribieron, pero no cuántas fueron, cuántas vuelven ni cuántas se conectaron entre sí.
- **Entrar a Web3 en un meetup es difícil.** Pedir que alguien instale una wallet y guarde una frase semilla en medio de un evento es una barrera que casi nadie supera.

## La solución

Touchgrass convierte cada evento en una plaza que se puede recorrer desde el celular:

| | |
| --- | --- |
| 🔑 **Entrada sin fricción** | Cuenta con passkey (huella o cara), sin frase semilla ni extensión. Las comisiones las paga Touchgrass. |
| 🚪 **Check-in que no se puede falsificar** | En la puerta hay un QR firmado que cambia cada 30 segundos. Una foto reenviada por WhatsApp deja de servir enseguida. |
| 👥 **Quién está aquí, ahora** | Ves a las personas que están en el evento y eligieron ser visibles, con en qué trabajan, qué buscan y qué ofrecen. |
| 🤝 **Conexiones mutuas verificadas** | Una conexión existe solo si ambas personas la aceptan, y cuenta para el nivel solo si se hizo en un evento al que ambas fueron. |
| 📈 **Reputación ganada en persona** | Cinco niveles, de Recién llegado a Referente, que suben por asistir, conectar y aportar (charlas, proyectos, ayuda). |
| 🏛️ **Salas y mural colectivo** | Espacios que se abren por nivel o por asistencia, y un mural en el que pinta toda la comunidad. |

### Por qué en Stellar

La asistencia, las conexiones y los niveles son la parte que tiene que ser creíble, así que viven en un contrato Soroban público y no en una base de datos que controla una sola persona:

- **Verificable por cualquiera.** Organizadores, sponsors u otras apps pueden comprobar en el explorador que un evento tuvo 40 asistentes y 25 conexiones, sin tener que confiar en Touchgrass.
- **Portable.** El progreso pertenece a la cuenta de la persona. Otra app del ecosistema puede leerlo directamente desde el contrato.
- **Barato y rápido.** Las comisiones de Stellar permiten que el proyecto pague cada check-in y cada conexión, y las smart accounts con passkey eliminan la frase semilla.

El perfil (nombre, qué busca, qué ofrece) queda **fuera de la cadena**, a propósito: la persona puede cambiarlo o borrarlo cuando quiera.

## Impacto

### Para quienes asisten

- Llegar a un evento y saber con quién hablar desde el primer minuto.
- Un registro de las personas que conocieron y dónde, que no depende de recordar nombres.
- Una reputación que refleja participación real en la comunidad y que pueden mostrar.
- Primer contacto con Stellar sin tocar una frase semilla: muchas personas van a crear su primera cuenta así, sin darse cuenta de que es una wallet.

### Para quienes organizan

- Asistencia real y no solo inscripciones: quién fue, quién volvió y cuántas conexiones se hicieron.
- Datos verificables para mostrar a sponsors, a la fundación y a otros Chapters.
- Una forma de reconocer en la red a quien da una charla, presenta un proyecto o ayuda.

### Para el ecosistema Stellar

- **Onboarding real**: cada asistente que hace check-in tiene una smart account en Stellar.
- **Un caso de uso de passkeys y relayer** en producción comunitaria, siguiendo el patrón del tutorial oficial *Build a Passkey Powered Guestbook Dapp*.
- **Un bien público reutilizable**: cualquier Chapter de Stellar puede desplegar su propia plaza con el mismo contrato.

### Cómo vamos a medirlo

Todas estas métricas se pueden leer desde el contrato o desde el explorador:

| Métrica | De dónde sale | Meta del piloto |
| --- | --- | --- |
| Check-ins en un evento real del Chapter | `contar(evento)` y transacciones `check_in` | ≥ 10 |
| Cuentas nuevas creadas con passkey | Smart accounts creadas desde la app | ≥ 10 |
| Conexiones mutuas hechas en el evento | Eventos `Conectados` | ≥ 10 |
| Personas que suben de nivel | Eventos `SubioDeNivel` | ≥ 3 |
| Asistentes que vuelven a un segundo evento | `progreso(persona).eventos` | Se mide después del piloto |

## Demo

**https://touchgrass-chile.vercel.app** · pensada primero para celular. Se publica en Vercel con cada push a `main` y cada pull request recibe su propio link de prueba.

En el evento demo, *Taller IA + Raven*, el check-in, las conexiones, el cambio de visibilidad y el mural mandan **transacciones reales a Stellar testnet**. El panel *En la red* muestra el enlace de cada una en el explorador. La cuenta es de prueba: se crea en el navegador y la financia Friendbot.

| | Celular | Computador |
| --- | --- | --- |
| Caminar | Joystick abajo a la izquierda, o tocar el suelo | W A S D / flechas, o clic en el suelo |
| Zoom | Pellizcar, o botón Acercar/Alejar | Botón Acercar/Alejar |
| Conectar | Tocar a una persona | Clic en una persona |
| Ir lejos | Tocar el minimapa | Clic en el minimapa |

En la plaza también hay juegos locales (cancha con pelota, estrellas para juntar y rayuela) y un editor de personaje en *Mi perfil*.

## Cómo funciona

```mermaid
sequenceDiagram
    actor P as Persona
    participant A as App Touchgrass (celular)
    participant R as OpenZeppelin Relayer
    participant C as Contrato Touchgrass (Soroban)
    participant Q as Pantalla de la puerta

    P->>A: Crea cuenta con huella o cara (passkey)
    Q-->>P: QR firmado (evento, ventana de 30 s)
    P->>A: Escanea el QR
    A->>R: check_in firmado con la passkey
    R->>C: Envía la transacción y paga la comisión
    C->>C: Verifica la firma de la puerta y la ventana
    C-->>A: Llegada (solo si es visible)
    P->>A: Conecta con otra persona del evento
    A->>R: proponer_conexion
    R->>C: Conectados cuando ambos aceptan → SubioDeNivel
```

1. **Cuenta con passkey.** Smart Account Kit con los contratos Smart Account de OpenZeppelin. Las comisiones las paga Touchgrass con el OpenZeppelin Relayer.
2. **Perfil fuera de la cadena.** Nombre, en qué trabaja, qué busca y qué ofrece. Se puede cambiar o borrar.
3. **QR de la puerta.** Al crear el evento, el organizador registra una llave de puerta (clave pública ed25519). La pantalla de la entrada firma `(evento, ventana de 30 s)` y lo muestra como QR. El contrato verifica la firma y que el QR tenga menos de unos 2 minutos.
4. **Conexiones y niveles.** El contrato registra la conexión cuando ambos la piden, la cuenta para el nivel si ambos hicieron check-in en ese evento y emite `SubioDeNivel` cuando corresponde.

### Niveles

| Nivel | Qué pide |
| --- | --- |
| 0 · Recién llegado | Nada |
| 1 · Visitante | 1 evento |
| 2 · Vecino | 3 eventos y 5 conexiones hechas en eventos |
| 3 · Constructor | Vecino y 1 aporte reconocido |
| 4 · Referente | 8 eventos, 15 conexiones en eventos y 3 aportes |

Solo cuentan las conexiones hechas en un evento al que ambas personas fueron, para que no se pueda subir de nivel con cuentas falsas desde la casa. Los aportes los reconoce el organizador del evento, una vez por tipo y evento.

## El contrato

Contrato Soroban en `contracts/touchgrass`, desplegado en testnet:
[`CB7X6WMMALJA47MX4AXQZ5ND3LWZYY42IZFQJ4I3NRWBTRTAKURQXTAG`](https://stellar.expert/explorer/testnet/contract/CB7X6WMMALJA47MX4AXQZ5ND3LWZYY42IZFQJ4I3NRWBTRTAKURQXTAG).
Cada función que escribe tiene una transacción que se puede abrir en el explorador, listada en [`testnet/DESPLIEGUE.md`](testnet/DESPLIEGUE.md).

| Función | Qué hace |
| --- | --- |
| `autorizar_organizador(organizador, permitido)` | El admin habilita o quita a un organizador |
| `crear_evento(organizador, nombre, inicio, fin, puerta)` | Crea un evento con horario y llave de puerta |
| `mensaje_puerta(evento, ventana)` | Los bytes que firma la pantalla de la puerta |
| `check_in(persona, evento, visible, ventana, firma)` | Check-in con el QR, solo mientras el evento ocurre |
| `juntos_ahora(evento)` | Quiénes están ahora y eligieron ser visibles |
| `contar(evento)` | Cuántos están ahora: visibles y en privado |
| `salir`, `cambiar_visibilidad` | La persona sale o cambia si aparece |
| `proponer_conexion(de, para, evento)` | Conecta solo cuando ambos lo pidieron |
| `reconocer(organizador, persona, evento, aporte)` | El organizador reconoce una charla, un proyecto o una ayuda |
| `progreso(persona)`, `nivel(persona)` | Lo acumulado y el nivel que da |
| `crear_sala`, `puede_entrar` | Salas libres, por evento o por nivel |
| `pintar(persona, x, y, color)` | Pinta una baldosa del mural colectivo |

Eventos que emite: `EventoCreado`, `Llegada` (solo si es visible), `Conectados`, `Reconocido`, `SubioDeNivel` y `Pintada`.

## Estructura del repositorio

| Carpeta | Contenido |
| --- | --- |
| `contracts/touchgrass` | Contrato Soroban y sus 24 pruebas |
| `demo/` | Portada (`index.html`), juego (`jugar/`), sistema de marca (`marca/`) y conexión a testnet (`js/red.js`) |
| `testnet/` | Script de despliegue y [`DESPLIEGUE.md`](testnet/DESPLIEGUE.md), con el ID del contrato y un hash por función |
| `assets/` | Arte: personajes pixel art por piezas, láminas y referencias |
| `.github/workflows/` | `ci.yml` (pruebas y compilación) y `testnet.yml` (despliegue en testnet) |

## Desarrollo

**Requisitos:** Rust estable con el target `wasm32v1-none` y [stellar-cli](https://developers.stellar.org/docs/tools/cli) v30 o superior.

```bash
cargo test                 # 24 pruebas del contrato
stellar contract build     # compila el contrato a Wasm
```

Las pruebas cubren quién crea eventos, el horario del check-in, QR vencidos, con otra llave o de otro evento, visibles y privados, salir y volver, conexiones mutuas y falsas, qué conexiones suman, niveles, reglas de los aportes, salas por evento y por nivel, el mural y las firmas.

**Demo local:** sirve la carpeta `demo/` con cualquier servidor estático. La conexión a testnet lee `testnet.json`, así que no funciona abriendo el archivo directo.

**Despliegue en testnet:** `.github/workflows/testnet.yml` compila, despliega, crea un evento demo, hace check-in con la firma del QR, conecta personas, reconoce un aporte, crea una sala y pinta el mural. Se vuelve a correr con cada cambio del contrato, o desde *Actions → Desplegar en testnet → Run workflow* (por ejemplo, después de un reinicio de testnet).

**Sprites:** `demo/sprites.js` lleva embebidas las piezas de `assets/personajes/piezas` y `assets/personajes/senales`. Si cambian las piezas, hay que regenerarlo.

## Estado del proyecto

| | Estado |
| --- | --- |
| Contrato con eventos, QR de puerta, conexiones, niveles, aportes, salas y mural | ✅ Listo, 24 pruebas en CI |
| Despliegue en Stellar testnet con un hash por función | ✅ Listo |
| Demo jugable para celular, conectada a testnet | ✅ Listo, con cuenta de prueba |
| Entrada con passkey y comisiones pagadas por el relayer | 🚧 En desarrollo |
| Pantalla de la puerta para organizadores | 🚧 En desarrollo |
| Perfiles fuera de la cadena (busco / ofrezco) con opción de borrar | 🚧 En desarrollo |
| Bot de Discord para el Chapter | 📋 Planificado |
| Piloto en un evento de Stellar Chile | 📋 Planificado |

## Privacidad y límites conocidos

Preferimos decir lo que falta antes que prometer de más:

- **Privacidad del check-in.** "No visible" oculta a la persona en la app, pero la transacción de check-in queda en la red como cualquier otra. Se documentará en un modelo de amenazas.
- **Llave de la puerta.** La pantalla de la entrada guarda una clave privada. Si alguien la copia, puede generar QR válidos para ese evento hasta que termine. Mitigación: una llave nueva por evento, que vive solo en el equipo del organizador.
- **Costo con muchos asistentes.** `juntos_ahora` y `contar` recorren la lista del evento (hasta 300 personas). Falta medirlo en testnet con un evento lleno; si pasa los límites de Soroban, se paginan las lecturas.
- **Multijugador.** En la demo pública cada persona ve a personajes de ejemplo simulados. "Quién está aquí" se lee del contrato; ver moverse a otras personas en tiempo real requiere un servidor de presencia, que está fuera del alcance actual.
- **Juegos de la plaza.** Viven en el navegador de cada persona; no se comparten ni van a la red.
- **Solo testnet.** No hay despliegue en mainnet, tokens ni recompensas con valor económico. Los niveles no se pueden transferir.

## Hoja de ruta

1. **Entrada con passkey**: Smart Account Kit y OpenZeppelin Relayer en lugar de la cuenta de prueba.
2. **Pantalla de la puerta**: el organizador crea el evento, genera la llave y muestra el QR que cambia.
3. **Perfil y networking**: busco / ofrezco, filtro "quién está aquí que ofrece X" y nivel leído del contrato.
4. **Bot de Discord**: publica llegadas, conexiones y subidas de nivel, con los comandos `/touchgrass`, `/ofrece` y `/nivel`.
5. **Piloto** en un evento de Stellar Chile, con todos los hashes publicados.
6. **Después**: multijugador en tiempo real, plazas para otros Chapters e importación de sellos de Stellar Passport si Tellus abre su contrato.

## Relación con Stellar Passport

Touchgrass no reemplaza a Stellar Passport: lo complementa. Passport registra la asistencia a eventos del ecosistema; Touchgrass se enfoca en lo que pasa *dentro* del evento: quién está, a quién conociste y cómo crece tu participación. Si más adelante Tellus abre su contrato de sellos, Touchgrass podrá importarlos como aportes reconocidos.

## Créditos

Nació de una idea del Chapter de Stellar Chile: un juego social de salas para la comunidad. Mostrar quién está junto en cada evento, con progreso y conexiones verificadas en la red, es el aporte de este proyecto.

Construido en Chile para la comunidad de Stellar 🇨🇱
