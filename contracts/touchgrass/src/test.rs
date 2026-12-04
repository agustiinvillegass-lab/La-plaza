#![cfg(test)]
extern crate std;

use super::*;
use ed25519_dalek::{Signer, SigningKey};
use soroban_sdk::{
    testutils::{Address as _, Ledger},
    Address, BytesN, Env, String,
};

/// Taller de prueba: de las 18:30 a las 21:30 de un día cualquiera.
const INICIO: u64 = 1_796_074_200;
const FIN: u64 = INICIO + 3 * 3600;

struct Ctx<'a> {
    env: Env,
    c: TouchgrassClient<'a>,
    org: Address,
    puerta: SigningKey,
    taller: u32,
}

fn montar<'a>() -> Ctx<'a> {
    let env = Env::default();
    env.mock_all_auths();
    env.ledger().set_timestamp(INICIO + 600);
    let admin = Address::generate(&env);
    let org = Address::generate(&env);
    let id = env.register(Touchgrass, (admin,));
    let c = TouchgrassClient::new(&env, &id);
    c.autorizar_organizador(&org, &true);
    let puerta = SigningKey::from_bytes(&[7u8; 32]);
    let taller = c.crear_evento(
        &org,
        &String::from_str(&env, "Taller IA + Raven"),
        &INICIO,
        &FIN,
        &publica(&env, &puerta),
    );
    Ctx {
        env,
        c,
        org,
        puerta,
        taller,
    }
}

fn publica(env: &Env, llave: &SigningKey) -> BytesN<32> {
    BytesN::from_array(env, &llave.verifying_key().to_bytes())
}

fn persona(c: &Ctx) -> Address {
    Address::generate(&c.env)
}

/// Lo que mostraría el QR de la puerta para `ventana`.
fn qr_en(c: &Ctx, llave: &SigningKey, evento: u32, ventana: u64) -> (u64, BytesN<64>) {
    let mut m: std::vec::Vec<u8> = PREFIJO_PUERTA.to_vec();
    m.extend_from_slice(&evento.to_be_bytes());
    m.extend_from_slice(&ventana.to_be_bytes());
    (ventana, BytesN::from_array(&c.env, &llave.sign(&m).to_bytes()))
}

/// El QR de este momento.
fn qr(c: &Ctx, evento: u32) -> (u64, BytesN<64>) {
    let ventana = c.env.ledger().timestamp() / VENTANA_SEG;
    qr_en(c, &c.puerta, evento, ventana)
}

fn entrar(c: &Ctx, p: &Address, evento: u32, visible: bool) {
    let (v, f) = qr(c, evento);
    c.c.check_in(p, &evento, &visible, &v, &f);
}

/// Un evento extra del mismo organizador, ocurriendo ahora.
fn otro_evento(c: &Ctx, nombre: &str) -> u32 {
    c.c.crear_evento(
        &c.org,
        &String::from_str(&c.env, nombre),
        &INICIO,
        &FIN,
        &publica(&c.env, &c.puerta),
    )
}

fn conectar_en(c: &Ctx, a: &Address, b: &Address, evento: u32) {
    c.c.proponer_conexion(a, b, &evento);
    c.c.proponer_conexion(b, a, &evento);
}

// ------------------------------------------------------------- eventos

#[test]
fn solo_un_organizador_crea_eventos() {
    let c = montar();
    let intruso = persona(&c);
    assert_eq!(
        c.c.try_crear_evento(
            &intruso,
            &String::from_str(&c.env, "Falso"),
            &INICIO,
            &FIN,
            &publica(&c.env, &c.puerta)
        ),
        Err(Ok(Error::NoAutorizado))
    );
    assert_eq!(c.c.evento(&c.taller).organizador, c.org);
}

#[test]
fn rechaza_un_evento_que_termina_antes_de_empezar() {
    let c = montar();
    assert_eq!(
        c.c.try_crear_evento(
            &c.org,
            &String::from_str(&c.env, "Al revés"),
            &FIN,
            &INICIO,
            &publica(&c.env, &c.puerta)
        ),
        Err(Ok(Error::FechasInvalidas))
    );
}

#[test]
fn check_in_solo_mientras_ocurre_el_evento() {
    let c = montar();
    let ana = persona(&c);
    c.env.ledger().set_timestamp(INICIO - 1);
    let (v, f) = qr(&c, c.taller);
    assert_eq!(c.c.try_check_in(&ana, &c.taller, &true, &v, &f), Err(Ok(Error::FueraDeHorario)));
    c.env.ledger().set_timestamp(FIN + 1);
    let (v, f) = qr(&c, c.taller);
    assert_eq!(c.c.try_check_in(&ana, &c.taller, &true, &v, &f), Err(Ok(Error::FueraDeHorario)));
    c.env.ledger().set_timestamp(FIN);
    entrar(&c, &ana, c.taller, true);
    assert!(c.c.asistio(&ana, &c.taller));
}

#[test]
fn check_in_en_un_evento_que_no_existe() {
    let c = montar();
    let (v, f) = qr(&c, 99);
    assert_eq!(
        c.c.try_check_in(&persona(&c), &99, &true, &v, &f),
        Err(Ok(Error::EventoNoExiste))
    );
}

// ------------------------------------------------------ QR de la puerta

#[test]
fn un_qr_viejo_ya_no_sirve() {
    let c = montar();
    let ana = persona(&c);
    let ahora = c.env.ledger().timestamp() / VENTANA_SEG;
    // Hace 3 ventanas (~90 s) todavía sirve.
    let (v, f) = qr_en(&c, &c.puerta, c.taller, ahora - VENTANAS_ATRAS);
    c.c.check_in(&ana, &c.taller, &true, &v, &f);
    // Hace 4 ventanas, no.
    let beto = persona(&c);
    let (v, f) = qr_en(&c, &c.puerta, c.taller, ahora - VENTANAS_ATRAS - 1);
    assert_eq!(c.c.try_check_in(&beto, &c.taller, &true, &v, &f), Err(Ok(Error::QrVencido)));
    // Uno del futuro lejano tampoco.
    let (v, f) = qr_en(&c, &c.puerta, c.taller, ahora + 2);
    assert_eq!(c.c.try_check_in(&beto, &c.taller, &true, &v, &f), Err(Ok(Error::QrVencido)));
}

#[test]
fn un_qr_firmado_por_otra_llave_no_sirve() {
    let c = montar();
    let ana = persona(&c);
    let falsa = SigningKey::from_bytes(&[9u8; 32]);
    let ventana = c.env.ledger().timestamp() / VENTANA_SEG;
    let (v, f) = qr_en(&c, &falsa, c.taller, ventana);
    assert!(c.c.try_check_in(&ana, &c.taller, &true, &v, &f).is_err());
    assert!(!c.c.asistio(&ana, &c.taller));
}

#[test]
fn el_qr_de_un_evento_no_abre_otro() {
    let c = montar();
    let hack = otro_evento(&c, "Hackathon");
    let ana = persona(&c);
    let (v, f) = qr(&c, c.taller);
    assert!(c.c.try_check_in(&ana, &hack, &true, &v, &f).is_err());
}

// ------------------------------------------------------ juntos ahora

#[test]
fn juntos_ahora_muestra_solo_a_los_visibles() {
    let c = montar();
    let (ana, beto, caro) = (persona(&c), persona(&c), persona(&c));
    entrar(&c, &ana, c.taller, true);
    entrar(&c, &beto, c.taller, true);
    entrar(&c, &caro, c.taller, false);
    let juntos = c.c.juntos_ahora(&c.taller);
    assert_eq!(juntos.len(), 2);
    assert!(juntos.contains(&ana) && juntos.contains(&beto));
    assert!(!juntos.contains(&caro));
    assert_eq!(c.c.contar(&c.taller), (2, 1));
}

#[test]
fn quien_sale_deja_de_aparecer_pero_sigue_contando_como_asistente() {
    let c = montar();
    let ana = persona(&c);
    entrar(&c, &ana, c.taller, true);
    c.c.salir(&ana, &c.taller);
    assert_eq!(c.c.juntos_ahora(&c.taller).len(), 0);
    assert_eq!(c.c.contar(&c.taller), (0, 0));
    assert!(c.c.asistio(&ana, &c.taller));
    // Volver la marca presente otra vez, sin duplicarla ni sumar otro evento.
    entrar(&c, &ana, c.taller, true);
    assert_eq!(c.c.contar(&c.taller), (1, 0));
    assert_eq!(c.c.progreso(&ana).eventos, 1);
}

#[test]
fn cambiar_visibilidad_sin_salir() {
    let c = montar();
    let ana = persona(&c);
    entrar(&c, &ana, c.taller, true);
    c.c.cambiar_visibilidad(&ana, &c.taller, &false);
    assert_eq!(c.c.contar(&c.taller), (0, 1));
    assert_eq!(
        c.c.try_cambiar_visibilidad(&persona(&c), &c.taller, &false),
        Err(Ok(Error::NoEstaEnEvento))
    );
}

#[test]
fn repetir_check_in_conserva_la_hora_de_llegada() {
    let c = montar();
    let ana = persona(&c);
    entrar(&c, &ana, c.taller, true);
    let llegada = c.c.asistencia(&c.taller, &ana).unwrap().llegada;
    c.env.ledger().set_timestamp(INICIO + 3000);
    entrar(&c, &ana, c.taller, false);
    let a = c.c.asistencia(&c.taller, &ana).unwrap();
    assert_eq!(a.llegada, llegada);
    assert!(!a.visible);
}

// -------------------------------------------------------- conexiones

#[test]
fn una_conexion_necesita_que_ambos_la_pidan() {
    let c = montar();
    let (ana, beto) = (persona(&c), persona(&c));
    entrar(&c, &ana, c.taller, true);
    entrar(&c, &beto, c.taller, true);
    assert!(!c.c.proponer_conexion(&ana, &beto, &c.taller));
    assert!(!c.c.conectados(&ana, &beto));
    assert!(c.c.proponer_conexion(&beto, &ana, &c.taller));
    assert!(c.c.conectados(&ana, &beto) && c.c.conectados(&beto, &ana));
    let k = c.c.conexiones(&ana);
    assert_eq!(k.len(), 1);
    assert_eq!(k.get(0).unwrap().con, beto);
    assert_eq!(k.get(0).unwrap().evento, c.taller);
}

#[test]
fn no_se_puede_decir_que_se_conocieron_en_un_evento_al_que_no_fueron() {
    let c = montar();
    let (ana, beto) = (persona(&c), persona(&c));
    entrar(&c, &ana, c.taller, true);
    assert_eq!(
        c.c.try_proponer_conexion(&ana, &beto, &c.taller),
        Err(Ok(Error::NoAsistieron))
    );
    // Fuera de un evento (0) sí se puede.
    assert!(!c.c.proponer_conexion(&ana, &beto, &0));
}

#[test]
fn nadie_se_conecta_consigo_mismo_ni_dos_veces() {
    let c = montar();
    let (ana, beto) = (persona(&c), persona(&c));
    assert_eq!(c.c.try_proponer_conexion(&ana, &ana, &0), Err(Ok(Error::ConsigoMismo)));
    c.c.proponer_conexion(&ana, &beto, &0);
    c.c.proponer_conexion(&beto, &ana, &0);
    assert_eq!(c.c.try_proponer_conexion(&ana, &beto, &0), Err(Ok(Error::YaConectados)));
}

// ---------------------------------------------------------- progreso

#[test]
fn asistir_sube_a_visitante() {
    let c = montar();
    let ana = persona(&c);
    assert_eq!(c.c.nivel(&ana), 0);
    entrar(&c, &ana, c.taller, false);
    assert_eq!(c.c.progreso(&ana).eventos, 1);
    assert_eq!(c.c.nivel(&ana), 1);
}

#[test]
fn solo_las_conexiones_hechas_en_un_evento_suman() {
    let c = montar();
    let (ana, beto, caro) = (persona(&c), persona(&c), persona(&c));
    entrar(&c, &ana, c.taller, true);
    entrar(&c, &beto, c.taller, true);
    conectar_en(&c, &ana, &beto, c.taller);
    conectar_en(&c, &ana, &caro, 0);
    assert_eq!(c.c.progreso(&ana).conexiones, 1);
    assert_eq!(c.c.progreso(&beto).conexiones, 1);
    assert_eq!(c.c.progreso(&caro).conexiones, 0);
}

#[test]
fn si_cada_uno_dice_un_evento_distinto_no_cuenta_como_evento() {
    let c = montar();
    let hack = otro_evento(&c, "Hackathon");
    let (ana, beto) = (persona(&c), persona(&c));
    for e in [c.taller, hack] {
        entrar(&c, &ana, e, true);
        entrar(&c, &beto, e, true);
    }
    c.c.proponer_conexion(&ana, &beto, &c.taller);
    c.c.proponer_conexion(&beto, &ana, &hack);
    assert_eq!(c.c.conexiones(&ana).get(0).unwrap().evento, 0);
    assert_eq!(c.c.progreso(&ana).conexiones, 0);
}

#[test]
fn de_visitante_a_vecino_y_constructor() {
    let c = montar();
    let ana = persona(&c);
    let eventos = [c.taller, otro_evento(&c, "Meetup"), otro_evento(&c, "Coffee")];
    for e in eventos {
        entrar(&c, &ana, e, true);
    }
    for _ in 0..VECINO_CONEXIONES {
        let otra = persona(&c);
        entrar(&c, &otra, c.taller, true);
        conectar_en(&c, &ana, &otra, c.taller);
    }
    assert_eq!(c.c.nivel(&ana), 2);
    c.c.reconocer(&c.org, &ana, &c.taller, &Aporte::Charla);
    assert_eq!(c.c.progreso(&ana).charlas, 1);
    assert_eq!(c.c.nivel(&ana), 3);
}

#[test]
fn reconocer_tiene_reglas() {
    let c = montar();
    let (ana, beto) = (persona(&c), persona(&c));
    entrar(&c, &ana, c.taller, true);
    // Solo el organizador de ese evento.
    assert_eq!(
        c.c.try_reconocer(&beto, &ana, &c.taller, &Aporte::Proyecto),
        Err(Ok(Error::NoAutorizado))
    );
    // Solo a quien asistió.
    assert_eq!(
        c.c.try_reconocer(&c.org, &beto, &c.taller, &Aporte::Proyecto),
        Err(Ok(Error::NoEstaEnEvento))
    );
    // Una vez por tipo de aporte y evento.
    c.c.reconocer(&c.org, &ana, &c.taller, &Aporte::Proyecto);
    assert_eq!(
        c.c.try_reconocer(&c.org, &ana, &c.taller, &Aporte::Proyecto),
        Err(Ok(Error::YaReconocido))
    );
    c.c.reconocer(&c.org, &ana, &c.taller, &Aporte::Ayuda);
    assert_eq!(c.c.progreso(&ana).aportes(), 2);
}

#[test]
fn niveles_sin_contrato() {
    let mut p = Progreso::default();
    assert_eq!(p.nivel(), 0);
    p.eventos = REFERENTE_EVENTOS;
    p.conexiones = REFERENTE_CONEXIONES;
    assert_eq!(p.nivel(), 2);
    p.charlas = 1;
    assert_eq!(p.nivel(), 3);
    p.proyectos = 1;
    p.ayudas = 1;
    assert_eq!(p.nivel(), 4);
}

// ------------------------------------------------------------- salas

#[test]
fn una_sala_con_requisito_de_evento_solo_abre_a_quienes_asistieron() {
    let c = montar();
    let (ana, beto) = (persona(&c), persona(&c));
    entrar(&c, &ana, c.taller, false);
    let sala = c.c.crear_sala(
        &ana,
        &String::from_str(&c.env, "Builders"),
        &Requisito::Evento(c.taller),
    );
    assert!(c.c.puede_entrar(&sala, &ana));
    assert!(!c.c.puede_entrar(&sala, &beto));
    let abierta = c.c.crear_sala(&beto, &String::from_str(&c.env, "Abierta"), &Requisito::Libre);
    assert!(c.c.puede_entrar(&abierta, &beto));
    assert_eq!(c.c.try_puede_entrar(&77, &ana), Err(Ok(Error::SalaNoExiste)));
    assert_eq!(
        c.c.try_crear_sala(&ana, &String::from_str(&c.env, "Mala"), &Requisito::Evento(42)),
        Err(Ok(Error::EventoNoExiste))
    );
}

#[test]
fn una_sala_por_nivel() {
    let c = montar();
    let (ana, beto) = (persona(&c), persona(&c));
    entrar(&c, &ana, c.taller, true);
    let sala = c.c.crear_sala(&ana, &String::from_str(&c.env, "Visitantes"), &Requisito::Nivel(1));
    assert!(c.c.puede_entrar(&sala, &ana));
    assert!(!c.c.puede_entrar(&sala, &beto));
    assert_eq!(
        c.c.try_crear_sala(&ana, &String::from_str(&c.env, "Mala"), &Requisito::Nivel(NIVEL_MAX + 1)),
        Err(Ok(Error::NivelInvalido))
    );
}

// ------------------------------------------------------------- mural

#[test]
fn pintar_el_mural() {
    let c = montar();
    let ana = persona(&c);
    c.c.pintar(&ana, &3, &4, &2);
    assert_eq!(c.c.baldosa(&3, &4), Some(Baldosa { autor: ana.clone(), color: 2 }));
    assert_eq!(c.c.try_pintar(&ana, &LADO_MURAL, &0, &1), Err(Ok(Error::FueraDelMural)));
    assert_eq!(c.c.try_pintar(&ana, &0, &0, &COLORES), Err(Ok(Error::ColorInvalido)));
}

// ------------------------------------------------------------- firmas

#[test]
fn check_in_pide_solo_la_firma_de_la_persona() {
    let c = montar();
    let ana = persona(&c);
    entrar(&c, &ana, c.taller, true);
    let auths = c.env.auths();
    assert_eq!(auths.len(), 1);
    assert_eq!(auths[0].0, ana);
}
