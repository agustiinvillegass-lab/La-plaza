//! Touchgrass: presencia en eventos, progreso, conexiones verificadas y salas
//! para la comunidad de Stellar.
//!
//! - Un organizador autorizado crea un evento con horario y una "llave de
//!   puerta" (clave pública ed25519). La pantalla de la puerta muestra un QR
//!   que cambia cada `VENTANA_SEG` segundos: es la firma de esa llave sobre
//!   (evento, ventana). Sin estar frente al QR no hay check-in, y una foto
//!   reenviada deja de servir en un par de minutos.
//! - La persona hace check-in mientras el evento ocurre y elige si aparece
//!   en la lista pública de "juntos ahora" o solo suma al conteo privado.
//! - Dos personas quedan conectadas solo si ambas lo piden. Si dicen que se
//!   conocieron en un evento, el contrato revisa que ambas hicieron check-in.
//! - Progreso: cada persona acumula eventos, conexiones hechas en eventos y
//!   aportes que reconoce el organizador (charla, proyecto, ayuda). De eso
//!   sale su nivel. Las conexiones fuera de eventos no suben de nivel, para
//!   que no se pueda inflar con cuentas falsas desde la casa.
//! - Una sala puede pedir haber asistido a un evento o tener un nivel.
//! - El mural es una grilla que cualquiera puede pintar.
//!
//! Lo personal (nombre, en qué trabaja, qué busca y qué ofrece) no se guarda
//! aquí: vive fuera de la cadena para que la persona lo pueda cambiar o borrar.
//!
//! Privacidad: "no visible" oculta a la persona de las listas de la app, pero
//! la transacción de check-in queda en la red como cualquier transacción.
#![no_std]
use soroban_sdk::{
    contract, contracterror, contractevent, contractimpl, contracttype, Address, Bytes, BytesN,
    Env, String, Vec,
};

const DIA_EN_LEDGERS: u32 = 17_280;
const TTL_UMBRAL: u32 = 30 * DIA_EN_LEDGERS;
const TTL_EXTENDER: u32 = 120 * DIA_EN_LEDGERS;

/// Máximo de personas distintas por evento.
pub const MAX_ASISTENTES: u32 = 300;
/// El mural es de LADO × LADO baldosas.
pub const LADO_MURAL: u32 = 32;
/// Colores posibles del mural (índices de una paleta que define la app).
pub const COLORES: u32 = 8;

/// Cada cuántos segundos cambia el QR de la puerta.
pub const VENTANA_SEG: u64 = 30;
/// Cuántas ventanas hacia atrás se aceptan (el QR escaneado puede tardar en
/// llegar a la red). Con 30 s y 3 ventanas, un QR sirve hasta ~2 minutos.
pub const VENTANAS_ATRAS: u64 = 3;
/// Prefijo del mensaje que firma la llave de puerta.
pub const PREFIJO_PUERTA: &[u8] = b"touchgrass:puerta:";

/// Niveles: 0 Recién llegado, 1 Visitante, 2 Vecino, 3 Constructor,
/// 4 Referente. Los nombres los pone la app.
pub const NIVEL_MAX: u32 = 4;
/// Vecino: eventos y conexiones en eventos.
pub const VECINO_EVENTOS: u32 = 3;
pub const VECINO_CONEXIONES: u32 = 5;
/// Constructor: lo de Vecino más al menos un aporte reconocido.
pub const CONSTRUCTOR_APORTES: u32 = 1;
/// Referente.
pub const REFERENTE_EVENTOS: u32 = 8;
pub const REFERENTE_CONEXIONES: u32 = 15;
pub const REFERENTE_APORTES: u32 = 3;

#[contracterror]
#[derive(Copy, Clone, Debug, Eq, PartialEq)]
#[repr(u32)]
pub enum Error {
    /// Quien llama no tiene permiso para esto.
    NoAutorizado = 1,
    /// No existe un evento con ese número.
    EventoNoExiste = 2,
    /// El evento no está ocurriendo en este momento.
    FueraDeHorario = 3,
    /// El evento termina antes de empezar.
    FechasInvalidas = 4,
    /// El evento llegó al máximo de asistentes.
    EventoLleno = 5,
    /// La persona no hizo check-in en ese evento.
    NoEstaEnEvento = 6,
    /// Nadie se conecta consigo mismo.
    ConsigoMismo = 7,
    /// Alguno de los dos no estuvo en el evento que dicen.
    NoAsistieron = 8,
    /// Ya estaban conectados.
    YaConectados = 9,
    /// No existe una sala con ese número.
    SalaNoExiste = 10,
    /// La baldosa está fuera del mural.
    FueraDelMural = 11,
    /// Ese color no existe en la paleta.
    ColorInvalido = 12,
    /// Ese aporte ya se le reconoció a esa persona en ese evento.
    YaReconocido = 13,
    /// El QR de la puerta es de otro momento.
    QrVencido = 14,
    /// No existe ese nivel.
    NivelInvalido = 15,
}

#[contracttype]
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct Evento {
    pub id: u32,
    pub organizador: Address,
    pub nombre: String,
    pub inicio: u64,
    pub fin: u64,
    /// Clave pública ed25519 que firma el QR de la puerta.
    pub puerta: BytesN<32>,
}

#[contracttype]
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct Asistencia {
    /// Sigue en el evento (no ha salido).
    pub presente: bool,
    /// Aparece con su dirección en las listas públicas.
    pub visible: bool,
    /// Momento del primer check-in.
    pub llegada: u64,
}

#[contracttype]
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct Conexion {
    pub con: Address,
    /// Evento donde se conocieron; 0 si fue fuera de un evento.
    pub evento: u32,
    pub fecha: u64,
}

/// Lo que una persona ha hecho en la comunidad.
#[contracttype]
#[derive(Clone, Debug, Default, Eq, PartialEq)]
pub struct Progreso {
    /// Eventos distintos con check-in.
    pub eventos: u32,
    /// Conexiones mutuas hechas en un evento al que ambos fueron.
    pub conexiones: u32,
    pub charlas: u32,
    pub proyectos: u32,
    pub ayudas: u32,
}

impl Progreso {
    pub fn aportes(&self) -> u32 {
        self.charlas + self.proyectos + self.ayudas
    }

    pub fn nivel(&self) -> u32 {
        if self.eventos >= REFERENTE_EVENTOS
            && self.conexiones >= REFERENTE_CONEXIONES
            && self.aportes() >= REFERENTE_APORTES
        {
            4
        } else if self.eventos >= VECINO_EVENTOS && self.conexiones >= VECINO_CONEXIONES {
            if self.aportes() >= CONSTRUCTOR_APORTES {
                3
            } else {
                2
            }
        } else if self.eventos >= 1 {
            1
        } else {
            0
        }
    }
}

/// Aporte que el organizador de un evento reconoce a quien asistió.
#[contracttype]
#[derive(Copy, Clone, Debug, Eq, PartialEq)]
pub enum Aporte {
    /// Dio una charla o taller.
    Charla,
    /// Mostró su proyecto.
    Proyecto,
    /// Ayudó a organizar.
    Ayuda,
}

/// Qué pide una sala para entrar.
#[contracttype]
#[derive(Clone, Debug, Eq, PartialEq)]
pub enum Requisito {
    Libre,
    /// Haber hecho check-in en ese evento.
    Evento(u32),
    /// Tener al menos ese nivel.
    Nivel(u32),
}

#[contracttype]
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct Sala {
    pub id: u32,
    pub dueno: Address,
    pub nombre: String,
    pub requisito: Requisito,
}

#[contracttype]
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct Baldosa {
    pub autor: Address,
    pub color: u32,
}

#[contracttype]
#[derive(Clone)]
enum Clave {
    Admin,
    Organizador(Address),
    SigEvento,
    Evento(u32),
    Asistencia(u32, Address),
    Asistentes(u32),
    SigSala,
    Sala(u32),
    Propuesta(Address, Address),
    Conexion(Address, Address),
    Conexiones(Address),
    Progreso(Address),
    Reconocimiento(u32, Address, Aporte),
    Mural(u32, u32),
}

#[contractevent]
pub struct EventoCreado {
    #[topic]
    pub id: u32,
    pub nombre: String,
    pub inicio: u64,
    pub fin: u64,
}

/// Se publica solo cuando la persona eligió ser visible.
#[contractevent]
pub struct Llegada {
    #[topic]
    pub evento: u32,
    pub persona: Address,
}

#[contractevent]
pub struct Conectados {
    #[topic]
    pub evento: u32,
    pub a: Address,
    pub b: Address,
}

#[contractevent]
pub struct Reconocido {
    #[topic]
    pub evento: u32,
    pub persona: Address,
    pub aporte: Aporte,
}

#[contractevent]
pub struct SubioDeNivel {
    #[topic]
    pub persona: Address,
    pub nivel: u32,
}

#[contractevent]
pub struct Pintada {
    pub x: u32,
    pub y: u32,
    pub color: u32,
}

#[contract]
pub struct Touchgrass;

#[contractimpl]
impl Touchgrass {
    pub fn __constructor(env: Env, admin: Address) {
        let s = env.storage().instance();
        s.set(&Clave::Admin, &admin);
        s.set(&Clave::SigEvento, &1u32);
        s.set(&Clave::SigSala, &1u32);
    }

    // ------------------------------------------------------------ eventos

    /// El administrador autoriza o quita a un organizador de eventos.
    pub fn autorizar_organizador(env: Env, organizador: Address, permitido: bool) {
        Self::admin(env.clone()).require_auth();
        let clave = Clave::Organizador(organizador);
        if permitido {
            env.storage().persistent().set(&clave, &true);
            Self::extender(&env, &clave);
        } else {
            env.storage().persistent().remove(&clave);
        }
        Self::extender_instancia(&env);
    }

    /// `puerta` es la clave pública ed25519 con la que la pantalla de la
    /// entrada firma el QR. Su clave privada vive solo en esa pantalla.
    pub fn crear_evento(
        env: Env,
        organizador: Address,
        nombre: String,
        inicio: u64,
        fin: u64,
        puerta: BytesN<32>,
    ) -> Result<u32, Error> {
        organizador.require_auth();
        if !Self::es_organizador(env.clone(), organizador.clone()) {
            return Err(Error::NoAutorizado);
        }
        if fin <= inicio {
            return Err(Error::FechasInvalidas);
        }
        let id: u32 = env.storage().instance().get(&Clave::SigEvento).unwrap();
        let evento = Evento {
            id,
            organizador,
            nombre: nombre.clone(),
            inicio,
            fin,
            puerta,
        };
        let clave = Clave::Evento(id);
        env.storage().persistent().set(&clave, &evento);
        Self::extender(&env, &clave);
        env.storage().instance().set(&Clave::SigEvento, &(id + 1));
        Self::extender_instancia(&env);
        EventoCreado {
            id,
            nombre,
            inicio,
            fin,
        }
        .publish(&env);
        Ok(id)
    }

    /// El mensaje que la llave de puerta firma para una ventana de tiempo:
    /// `PREFIJO_PUERTA || evento (u32, big endian) || ventana (u64, big endian)`.
    pub fn mensaje_puerta(env: Env, evento: u32, ventana: u64) -> Bytes {
        let mut m = Bytes::from_slice(&env, PREFIJO_PUERTA);
        m.extend_from_array(&evento.to_be_bytes());
        m.extend_from_array(&ventana.to_be_bytes());
        m
    }

    /// Check-in con el QR de la puerta, mientras el evento ocurre.
    /// `ventana` y `firma` vienen del QR. Repetirlo actualiza la visibilidad
    /// y vuelve a marcar presente a quien había salido.
    pub fn check_in(
        env: Env,
        persona: Address,
        evento: u32,
        visible: bool,
        ventana: u64,
        firma: BytesN<64>,
    ) -> Result<(), Error> {
        persona.require_auth();
        let ev = Self::leer_evento(&env, evento)?;
        let ahora = env.ledger().timestamp();
        if ahora < ev.inicio || ahora > ev.fin {
            return Err(Error::FueraDeHorario);
        }
        let actual = ahora / VENTANA_SEG;
        if ventana > actual.saturating_add(1) || ventana.saturating_add(VENTANAS_ATRAS) < actual {
            return Err(Error::QrVencido);
        }
        // Si la firma no es de la llave de puerta, la red rechaza la llamada.
        env.crypto().ed25519_verify(
            &ev.puerta,
            &Self::mensaje_puerta(env.clone(), evento, ventana),
            &firma,
        );

        let clave = Clave::Asistencia(evento, persona.clone());
        let previa: Option<Asistencia> = env.storage().persistent().get(&clave);
        let llegada = match previa {
            Some(a) => a.llegada,
            None => {
                let lista_clave = Clave::Asistentes(evento);
                let mut lista: Vec<Address> = env
                    .storage()
                    .persistent()
                    .get(&lista_clave)
                    .unwrap_or(Vec::new(&env));
                if lista.len() >= MAX_ASISTENTES {
                    return Err(Error::EventoLleno);
                }
                lista.push_back(persona.clone());
                env.storage().persistent().set(&lista_clave, &lista);
                Self::extender(&env, &lista_clave);
                Self::sumar(&env, &persona, |p| p.eventos += 1);
                ahora
            }
        };
        env.storage().persistent().set(
            &clave,
            &Asistencia {
                presente: true,
                visible,
                llegada,
            },
        );
        Self::extender(&env, &clave);
        if visible {
            Llegada { evento, persona }.publish(&env);
        }
        Ok(())
    }

    pub fn salir(env: Env, persona: Address, evento: u32) -> Result<(), Error> {
        persona.require_auth();
        let clave = Clave::Asistencia(evento, persona);
        let mut a: Asistencia = env
            .storage()
            .persistent()
            .get(&clave)
            .ok_or(Error::NoEstaEnEvento)?;
        a.presente = false;
        env.storage().persistent().set(&clave, &a);
        Self::extender(&env, &clave);
        Ok(())
    }

    pub fn cambiar_visibilidad(
        env: Env,
        persona: Address,
        evento: u32,
        visible: bool,
    ) -> Result<(), Error> {
        persona.require_auth();
        let clave = Clave::Asistencia(evento, persona);
        let mut a: Asistencia = env
            .storage()
            .persistent()
            .get(&clave)
            .ok_or(Error::NoEstaEnEvento)?;
        a.visible = visible;
        env.storage().persistent().set(&clave, &a);
        Self::extender(&env, &clave);
        Ok(())
    }

    /// Quienes están ahora en el evento y eligieron ser visibles.
    pub fn juntos_ahora(env: Env, evento: u32) -> Vec<Address> {
        let mut salida = Vec::new(&env);
        for p in Self::asistentes(&env, evento).iter() {
            if let Some(a) = Self::asistencia(env.clone(), evento, p.clone()) {
                if a.presente && a.visible {
                    salida.push_back(p);
                }
            }
        }
        salida
    }

    /// (visibles, en privado) presentes ahora en el evento.
    pub fn contar(env: Env, evento: u32) -> (u32, u32) {
        let (mut visibles, mut privados) = (0u32, 0u32);
        for p in Self::asistentes(&env, evento).iter() {
            if let Some(a) = Self::asistencia(env.clone(), evento, p) {
                if a.presente {
                    if a.visible {
                        visibles += 1;
                    } else {
                        privados += 1;
                    }
                }
            }
        }
        (visibles, privados)
    }

    /// Hizo check-in alguna vez en el evento.
    pub fn asistio(env: Env, persona: Address, evento: u32) -> bool {
        env.storage()
            .persistent()
            .has(&Clave::Asistencia(evento, persona))
    }

    pub fn asistencia(env: Env, evento: u32, persona: Address) -> Option<Asistencia> {
        env.storage()
            .persistent()
            .get(&Clave::Asistencia(evento, persona))
    }

    pub fn evento(env: Env, evento: u32) -> Result<Evento, Error> {
        Self::leer_evento(&env, evento)
    }

    // --------------------------------------------------------- conexiones

    /// Pide conectar con `para`. Si `para` ya lo había pedido, quedan
    /// conectados y devuelve `true`. `evento` es donde se conocieron (0 si
    /// no fue en un evento); si no es 0, ambos deben haber hecho check-in, y
    /// la conexión suma al progreso de los dos.
    pub fn proponer_conexion(
        env: Env,
        de: Address,
        para: Address,
        evento: u32,
    ) -> Result<bool, Error> {
        de.require_auth();
        if de == para {
            return Err(Error::ConsigoMismo);
        }
        if Self::conectados(env.clone(), de.clone(), para.clone()) {
            return Err(Error::YaConectados);
        }
        if evento != 0 {
            Self::leer_evento(&env, evento)?;
            if !Self::asistio(env.clone(), de.clone(), evento)
                || !Self::asistio(env.clone(), para.clone(), evento)
            {
                return Err(Error::NoAsistieron);
            }
        }
        let inversa = Clave::Propuesta(para.clone(), de.clone());
        if let Some(evento_inverso) = env.storage().persistent().get::<_, u32>(&inversa) {
            env.storage().persistent().remove(&inversa);
            // Solo cuenta como "en un evento" si los dos dijeron el mismo.
            let evento = if evento_inverso == evento { evento } else { 0 };
            let fecha = env.ledger().timestamp();
            Self::guardar_conexion(&env, &de, &para, evento, fecha);
            Self::guardar_conexion(&env, &para, &de, evento, fecha);
            if evento != 0 {
                Self::sumar(&env, &de, |p| p.conexiones += 1);
                Self::sumar(&env, &para, |p| p.conexiones += 1);
            }
            Conectados {
                evento,
                a: para,
                b: de,
            }
            .publish(&env);
            return Ok(true);
        }
        let clave = Clave::Propuesta(de, para);
        env.storage().persistent().set(&clave, &evento);
        Self::extender(&env, &clave);
        Ok(false)
    }

    pub fn conectados(env: Env, a: Address, b: Address) -> bool {
        env.storage().persistent().has(&Clave::Conexion(a, b))
    }

    pub fn conexiones(env: Env, persona: Address) -> Vec<Conexion> {
        env.storage()
            .persistent()
            .get(&Clave::Conexiones(persona))
            .unwrap_or(Vec::new(&env))
    }

    // ----------------------------------------------------------- progreso

    /// El organizador de un evento reconoce un aporte de alguien que asistió.
    /// Cada tipo de aporte se reconoce una vez por persona y evento.
    pub fn reconocer(
        env: Env,
        organizador: Address,
        persona: Address,
        evento: u32,
        aporte: Aporte,
    ) -> Result<(), Error> {
        organizador.require_auth();
        let ev = Self::leer_evento(&env, evento)?;
        if ev.organizador != organizador {
            return Err(Error::NoAutorizado);
        }
        if !Self::asistio(env.clone(), persona.clone(), evento) {
            return Err(Error::NoEstaEnEvento);
        }
        let clave = Clave::Reconocimiento(evento, persona.clone(), aporte);
        if env.storage().persistent().has(&clave) {
            return Err(Error::YaReconocido);
        }
        env.storage().persistent().set(&clave, &true);
        Self::extender(&env, &clave);
        Self::sumar(&env, &persona, |p| match aporte {
            Aporte::Charla => p.charlas += 1,
            Aporte::Proyecto => p.proyectos += 1,
            Aporte::Ayuda => p.ayudas += 1,
        });
        Reconocido {
            evento,
            persona,
            aporte,
        }
        .publish(&env);
        Ok(())
    }

    pub fn progreso(env: Env, persona: Address) -> Progreso {
        env.storage()
            .persistent()
            .get(&Clave::Progreso(persona))
            .unwrap_or_default()
    }

    pub fn nivel(env: Env, persona: Address) -> u32 {
        Self::progreso(env, persona).nivel()
    }

    // -------------------------------------------------------------- salas

    pub fn crear_sala(
        env: Env,
        dueno: Address,
        nombre: String,
        requisito: Requisito,
    ) -> Result<u32, Error> {
        dueno.require_auth();
        match requisito {
            Requisito::Libre => {}
            Requisito::Evento(e) => {
                Self::leer_evento(&env, e)?;
            }
            Requisito::Nivel(n) => {
                if n > NIVEL_MAX {
                    return Err(Error::NivelInvalido);
                }
            }
        }
        let id: u32 = env.storage().instance().get(&Clave::SigSala).unwrap();
        let clave = Clave::Sala(id);
        env.storage().persistent().set(
            &clave,
            &Sala {
                id,
                dueno,
                nombre,
                requisito,
            },
        );
        Self::extender(&env, &clave);
        env.storage().instance().set(&Clave::SigSala, &(id + 1));
        Self::extender_instancia(&env);
        Ok(id)
    }

    pub fn sala(env: Env, sala: u32) -> Result<Sala, Error> {
        env.storage()
            .persistent()
            .get(&Clave::Sala(sala))
            .ok_or(Error::SalaNoExiste)
    }

    pub fn puede_entrar(env: Env, sala: u32, persona: Address) -> Result<bool, Error> {
        let s = Self::sala(env.clone(), sala)?;
        Ok(match s.requisito {
            Requisito::Libre => true,
            Requisito::Evento(e) => Self::asistio(env, persona, e),
            Requisito::Nivel(n) => Self::nivel(env, persona) >= n,
        })
    }

    // -------------------------------------------------------------- mural

    pub fn pintar(env: Env, persona: Address, x: u32, y: u32, color: u32) -> Result<(), Error> {
        persona.require_auth();
        if x >= LADO_MURAL || y >= LADO_MURAL {
            return Err(Error::FueraDelMural);
        }
        if color >= COLORES {
            return Err(Error::ColorInvalido);
        }
        let clave = Clave::Mural(x, y);
        env.storage().persistent().set(
            &clave,
            &Baldosa {
                autor: persona,
                color,
            },
        );
        Self::extender(&env, &clave);
        Pintada { x, y, color }.publish(&env);
        Ok(())
    }

    pub fn baldosa(env: Env, x: u32, y: u32) -> Option<Baldosa> {
        env.storage().persistent().get(&Clave::Mural(x, y))
    }

    // -------------------------------------------------------------- otros

    pub fn admin(env: Env) -> Address {
        env.storage().instance().get(&Clave::Admin).unwrap()
    }

    pub fn es_organizador(env: Env, persona: Address) -> bool {
        env.storage()
            .persistent()
            .get(&Clave::Organizador(persona))
            .unwrap_or(false)
    }

    fn leer_evento(env: &Env, id: u32) -> Result<Evento, Error> {
        env.storage()
            .persistent()
            .get(&Clave::Evento(id))
            .ok_or(Error::EventoNoExiste)
    }

    fn asistentes(env: &Env, evento: u32) -> Vec<Address> {
        env.storage()
            .persistent()
            .get(&Clave::Asistentes(evento))
            .unwrap_or(Vec::new(env))
    }

    /// Cambia el progreso de alguien y avisa si subió de nivel.
    fn sumar(env: &Env, persona: &Address, cambio: impl FnOnce(&mut Progreso)) {
        let clave = Clave::Progreso(persona.clone());
        let mut p: Progreso = env.storage().persistent().get(&clave).unwrap_or_default();
        let antes = p.nivel();
        cambio(&mut p);
        let despues = p.nivel();
        env.storage().persistent().set(&clave, &p);
        Self::extender(env, &clave);
        if despues > antes {
            SubioDeNivel {
                persona: persona.clone(),
                nivel: despues,
            }
            .publish(env);
        }
    }

    fn guardar_conexion(env: &Env, de: &Address, con: &Address, evento: u32, fecha: u64) {
        let par = Clave::Conexion(de.clone(), con.clone());
        env.storage().persistent().set(&par, &true);
        Self::extender(env, &par);
        let lista_clave = Clave::Conexiones(de.clone());
        let mut lista: Vec<Conexion> = env
            .storage()
            .persistent()
            .get(&lista_clave)
            .unwrap_or(Vec::new(env));
        lista.push_back(Conexion {
            con: con.clone(),
            evento,
            fecha,
        });
        env.storage().persistent().set(&lista_clave, &lista);
        Self::extender(env, &lista_clave);
    }

    fn extender(env: &Env, clave: &Clave) {
        env.storage()
            .persistent()
            .extend_ttl(clave, TTL_UMBRAL, TTL_EXTENDER);
    }

    fn extender_instancia(env: &Env) {
        env.storage()
            .instance()
            .extend_ttl(TTL_UMBRAL, TTL_EXTENDER);
    }
}

mod test;
