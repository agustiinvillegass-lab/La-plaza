<div align="center">

<img src="assets/marca/isotipo.png" alt="Logo de Touchgrass" width="160">

# Touchgrass

**La feria de proyectos de la comunidad.**

Muestra lo que estás construyendo, recibe opiniones firmadas y llega a postular con la prueba hecha. Verificable en Stellar.

[![CI](https://github.com/agustiinvillegass-lab/Touchgrass/actions/workflows/ci.yml/badge.svg)](https://github.com/agustiinvillegass-lab/Touchgrass/actions/workflows/ci.yml)
[![Stellar testnet](https://img.shields.io/badge/Stellar-testnet-7D00FF)](#el-contrato)
[![Soroban](https://img.shields.io/badge/Soroban-SDK%2030-black)](https://developers.stellar.org/docs/build/smart-contracts/overview)
![Mobile first](https://img.shields.io/badge/dise%C3%B1o-mobile%20first-2ea44f)

**[▶ Ver la portada](https://touchgrass-chile.vercel.app)** · **[Entrar a la plaza](https://touchgrass-chile.vercel.app/jugar/)**

[El problema](#el-problema) · [La solución](#la-solución) · [Por qué en Stellar](#por-qué-en-stellar) · [Contrato](#el-contrato) · [Estado](#estado-del-proyecto) · [Hoja de ruta](#hoja-de-ruta)

</div>

---

> **English summary.** Touchgrass is a project fair for the Stellar Chile community, set in a mobile-first pixel-art plaza. Everyone who is building something gets a booth for their idea or demo, at whatever stage it is. People walk by, try it and leave signed feedback. Once a week there is a fair night: the plaza lights up at a fixed time, three projects go on stage and everyone present votes. Every piece of feedback and every vote is signed once by a real account on a Soroban contract, so builders can't fake support, nobody can edit a vote, and anyone can verify a builder's track record without trusting Touchgrass. Everything runs on Stellar testnet.

## El problema

Quien empieza a construir algo en la comunidad se topa con cinco problemas:

1. **Se construye a ciegas.** Se pasan semanas en una idea sin saber si sirve, porque no hay dónde mostrarla temprano.
2. **El feedback se pierde.** Se da en un pasillo o en un chat y al día siguiente nadie lo recuerda.
3. **La participación activa no se puede demostrar.** Programas como Instawards piden mostrar avances y recibir feedback con regularidad. Hoy eso se acredita con la palabra del Chapter Lead, y quien decide no estuvo ahí.
4. **Dar buen feedback no tiene premio.** Quien ayuda a otros con una buena opinión no se lleva nada a cambio.
5. **El que llega nuevo no tiene por dónde entrar.** No sabe qué se está construyendo ni con quién hablar.

## La solución

Touchgrass es una feria de proyectos en una plaza que se recorre desde el celular.

| | |
| --- | --- |
| 🏪 **Un puesto por proyecto** | Cada persona que construye algo tiene un puesto con su idea o su demo, en el estado en que esté. Puede abrirlo el primer día, antes de escribir código. |
| 💬 **Opiniones que no se pierden** | La gente pasa, prueba y deja su opinión firmada. Queda pegada al proyecto, con quién y cuándo, y el builder marca qué hizo con ella. |
| 📜 **Un historial para postular** | Cuántas veces mostraste, cuántas personas opinaron, qué cambiaste. Sirve al que postula y al que evalúa. |
| ⭐ **Reputación por ayudar** | Subes de nivel cuando el builder marca tu opinión como útil, no por publicar ni por asistir. La reputación la gana el que ayuda. |
| 🎤 **Noche de feria** | Una vez a la semana la plaza se prende a una hora fija, tres proyectos suben al escenario y todos los presentes votan. |
| 🤝 **Una forma natural de entrar** | La plaza muestra todos los proyectos en curso y quién busca equipo. Opinar en un puesto es la forma natural de empezar a conversar: conoces gente por lo que construye. |

### Qué gana cada uno

- **Quien construye**, desde el primer día: saber si su idea sirve antes de gastar semanas (diez opiniones en una noche, de gente que sabe, incluidos quienes después deciden), un historial verificable para postular y gente para su equipo.
- **Quien no construye**: ver qué se está cocinando en la comunidad y opinar.
- **Quien evalúa**: un registro de avances y opiniones que puede comprobar por su cuenta.

## Por qué en Stellar

Cada opinión y cada voto los firma una persona real con su cuenta, una sola vez. Por eso:

- **Cada apoyo queda firmado y se puede auditar.** Cada opinión viene de otra cuenta, una vez por puesto, y queda en la red. Las cuentas falsas son un riesgo declarado: ver [Privacidad y límites conocidos](#privacidad-y-límites-conocidos).
- **Nadie puede retocar una votación.** Un voto por cuenta y por feria, dentro del horario.
- **Cualquiera puede comprobarlo sin confiar en Touchgrass**, incluido quien evalúa una postulación. Hoy la participación activa se acredita con "créeme, yo fui".

Las comisiones de Stellar son tan bajas que Touchgrass puede pagarlas por cada opinión, y las smart accounts con passkey permiten opinar sin frase semilla ni extensión.

### Lo que no resuelve

- No garantiza que las opiniones sean buenas: solo premia las que el builder marca como útiles.
- No registra asistencia a eventos. Eso es terreno de Stellar Passport.
- No entrega fondos ni decide quién los recibe.
- No es un verificador de usuarios: nadie fiscaliza a otro. Cada builder expone lo suyo porque quiere.

## Cómo vamos a medirlo

Todo sale del contrato o del explorador de testnet:

| Métrica | De dónde sale | Meta del primer mes |
| --- | --- | --- |
| Puestos abiertos | `abrir_puesto` | ≥ 8 |
| Opiniones firmadas | `opinar` | ≥ 40, de ≥ 15 cuentas distintas |
| Builders que muestran avances con regularidad | `mostrar_avance` | ≥ 5 con 2 o más avances |
| Votos en una noche de feria real | `votar` | ≥ 15 |
| Tasa de opiniones marcadas útiles | `marcar_util` / `opinar` | Se mide y se publica (meta orientativa ≥ 25%) |

## Demo

**https://touchgrass-chile.vercel.app** es la portada; la plaza jugable está en **https://touchgrass-chile.vercel.app/jugar/**. Pensada primero para celular. Se publica en Vercel con cada push a `main` y cada pull request recibe su propio link de prueba.

En la plaza, las acciones conectadas mandan **transacciones reales a Stellar testnet** y el panel *En la red* muestra el enlace de cada una en el explorador. La cuenta es de prueba: se crea en el navegador y la financia Friendbot. Los puestos y la noche de feria ya están en la demo y leen del contrato.

| | Celular | Computador |
| --- | --- | --- |
| Caminar | Joystick abajo a la izquierda, o tocar el suelo | W A S D / flechas, o clic en el suelo |
| Zoom | Pellizcar, o botón Acercar/Alejar | Botón Acercar/Alejar |
| Interactuar | Tocar a una persona o un objeto | Clic en una persona o un objeto |
| Ir lejos | Tocar el minimapa | Clic en el minimapa |

## Cómo funciona

```mermaid
sequenceDiagram
    actor B as Builder
    actor P as Persona que pasa
    participant A as App Touchgrass (celular)
    participant C as Contrato Touchgrass (Soroban)

    B->>A: Abre su puesto (idea o demo)
    A->>C: abrir_puesto
    B->>A: Muestra un avance
    A->>C: mostrar_avance
    P->>A: Prueba y deja su opinión
    A->>C: opinar (una vez por cuenta y avance)
    B->>A: Marca la opinión como útil y anota qué hizo
    A->>C: marcar_util → sube la reputación de P
    Note over A,C: Noche de feria
    A->>C: crear_feria (hora fija, tres proyectos)
    P->>A: Vota
    A->>C: votar (una vez por cuenta y feria)
```

## El contrato

Contrato Soroban en `contracts/touchgrass`, desplegado en testnet.

<!-- Si se vuelve a desplegar, este es el único lugar del README con el ID del contrato. -->
**ID actual:** [`CA7QDUSVXIT5Z4X5GAYWZMBTEDUWTRMLTYFZ62BCJRCNPKCAEGCL3EPP`](https://stellar.expert/explorer/testnet/contract/CA7QDUSVXIT5Z4X5GAYWZMBTEDUWTRMLTYFZ62BCJRCNPKCAEGCL3EPP)

Cada función que escribe tiene una transacción que se puede abrir en el explorador, listada en [`testnet/DESPLIEGUE.md`](testnet/DESPLIEGUE.md).

**La feria (desplegada en testnet):**

| Función | Qué hace |
| --- | --- |
| `abrir_puesto` | El builder abre su puesto con su idea o su demo |
| `mostrar_avance` | Registra un avance del proyecto |
| `opinar` | Una persona deja su opinión firmada, una vez por puesto; no en el suyo |
| `marcar_util` | El dueño del puesto marca una opinión como útil y anota qué hizo con ella |
| `crear_feria` | Crea una noche de feria con hora fija y tres proyectos en el escenario |
| `votar` | Un voto por cuenta y por feria, solo dentro del horario |
| `reputacion` | La reputación de una persona, ganada con opiniones marcadas útiles |

**Lo que ya existe y se reutiliza:** la plaza, el escenario, los personajes, las salas (`crear_sala`, `puede_entrar`), las conexiones firmadas (`proponer_conexion`) y el mural (`pintar`), con sus pruebas en CI.

## Estructura del repositorio

| Carpeta | Contenido |
| --- | --- |
| `contracts/touchgrass` | Contrato Soroban y sus pruebas |
| `demo/` | Portada (`index.html`), juego (`jugar/`), sistema de marca (`marca/`) y conexión a testnet (`js/red.js`) |
| `testnet/` | Script de despliegue y [`DESPLIEGUE.md`](testnet/DESPLIEGUE.md), con el ID del contrato y un hash por función |
| `assets/` | Arte: personajes pixel art por piezas, láminas y referencias |
| `.github/workflows/` | `ci.yml` (pruebas y compilación) y `testnet.yml` (despliegue en testnet) |

## Desarrollo

**Requisitos:** Rust estable con el target `wasm32v1-none` y [stellar-cli](https://developers.stellar.org/docs/tools/cli) v30 o superior.

```bash
cargo test                 # pruebas del contrato
stellar contract build     # compila el contrato a Wasm
```

**Demo local:** sirve la carpeta `demo/` con cualquier servidor estático. La conexión a testnet lee `testnet.json`, así que no funciona abriendo el archivo directo.

**Despliegue en testnet:** `.github/workflows/testnet.yml` compila, despliega y ejecuta una transacción por función. Se vuelve a correr con cada cambio del contrato, o desde *Actions → Desplegar en testnet → Run workflow* (por ejemplo, después de un reinicio de testnet). Después de un nuevo despliegue, actualiza el ID en la sección [El contrato](#el-contrato).

**Sprites:** `demo/sprites.js` lleva embebidas las piezas de `assets/personajes/piezas` y `assets/personajes/senales`. Si cambian las piezas, hay que regenerarlo.

## Estado del proyecto

| | Estado |
| --- | --- |
| Plaza jugable para celular, con escenario, personajes y salas | ✅ Listo |
| Contrato con conexiones firmadas, salas y mural, desplegado en testnet con CI | ✅ Listo |
| Demo conectada a testnet | ✅ Listo, con cuenta de prueba |
| Puestos, opiniones, marcar útil, noche de feria y votación en el contrato | ✅ Listo, desplegado en testnet |
| Puestos y noche de feria en la demo | ✅ Listo, conectado a testnet |
| Entrada con passkey y comisiones pagadas por el relayer | 📋 Planificado |
| Historial público del builder y página de métricas | 📋 Planificado |
| Primera noche de feria en un evento de Stellar Chile | 📋 Planificado |

## Privacidad y límites conocidos

Preferimos decir lo que falta antes que prometer de más:

- **Lo que se firma es público.** Las opiniones y los votos quedan en la red asociados a una cuenta. Quien abre un puesto o opina lo hace sabiendo que queda registrado.
- **Cuentas falsas.** Crear cuentas es fácil, y hoy `votar` acepta cualquier cuenta dentro del horario. La reputación no sube por opinar, sino cuando el builder marca la opinión como útil. Lo que sigue: que solo vote quien hizo check-in con el QR de la sala, y un tope de opiniones útiles por cuenta para frenar la colusión. Todo irá en un modelo de amenazas.
- **Costo con muchas opiniones.** Falta medir en testnet la lectura de un puesto con muchas opiniones; si pasa los límites de Soroban, se paginan.
- **Multijugador.** En la demo pública cada persona ve personajes de ejemplo. Ver moverse a otras personas en tiempo real requiere un servidor de presencia, fuera del alcance actual.
- **Juegos de la plaza.** Viven en el navegador de cada persona; no se comparten ni van a la red.
- **Solo testnet.** No hay despliegue en mainnet, tokens ni premios con valor económico. Ganar una votación no entrega nada y la reputación no se puede transferir.

## Hoja de ruta

1. **La feria en el contrato**: puestos, avances, opiniones, marcar útil, noche de feria, votación y reputación, con pruebas y un hash por función.
2. **Entrada con passkey**: Smart Account Kit y OpenZeppelin Relayer en lugar de la cuenta de prueba.
3. **Puestos en la plaza e historial del builder**, con enlace propio para adjuntarlo a una postulación.
4. **Noche de feria**: pantalla para organizar, votación en vivo y primera feria en un evento real del Chapter.
5. **Reputación, métricas públicas y modelo de amenazas.**
6. **Después**: ferias en otros Chapters con el mismo contrato y multijugador en tiempo real.

## Relación con Stellar Passport

Son cosas distintas: Stellar Passport, de Tellus, registra que asististe a un evento; Touchgrass registra qué mostraste y qué te dijeron. Touchgrass no depende de Passport ni se integra con él.

## Créditos

Nació de una idea del Chapter de Stellar Chile: un juego social de salas para la comunidad. Convertir esa plaza en una feria de proyectos con opiniones verificadas en la red es el aporte de este proyecto.

Construido en Chile para la comunidad de Stellar 🇨🇱
