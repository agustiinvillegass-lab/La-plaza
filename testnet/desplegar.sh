#!/usr/bin/env bash
# Despliega Touchgrass en Stellar testnet y llama una vez a cada función que
# escribe en la red. Deja el ID del contrato y los hashes en
# demo/testnet.json (la demo lo lee) y en testnet/DESPLIEGUE.md.
# Lo corre .github/workflows/testnet.yml; necesita stellar-cli y python3 con pynacl.
set -euo pipefail
cd "$(dirname "$0")/.."

RED=testnet
WASM=target/wasm32v1-none/release/touchgrass.wasm
EXPLORADOR=https://stellar.expert/explorer/testnet
NOMBRE_EVENTO="Touchgrass demo · Stellar Chile"
declare -A HASH

# Si algo falla, el error queda como anotación pública del run.
falla() { echo "::error title=$1::$(tr '\n' ' ' < /tmp/err | tail -c 1500)"; exit 1; }

# Llama al contrato. $1 = etiqueta para la tabla, $2 = quién firma, resto = función y argumentos.
llamar() {
  local etiqueta=$1 firma=$2; shift 2
  stellar contract invoke --id "$CONTRATO" --source "$firma" --network $RED -- "$@" 2>/tmp/err >/tmp/out || falla "$etiqueta"
  local h; h=$(grep -oE '[0-9a-f]{64}' /tmp/err | tail -1 || true)
  if [ -n "$h" ] && [ -z "${HASH[$etiqueta]:-}" ]; then HASH[$etiqueta]=$h; fi
  echo "$etiqueta -> $(cat /tmp/out) ${h:-}"
}
leer() { stellar contract invoke --id "$CONTRATO" --source admin --network $RED --send=no -- "$@" 2>/tmp/err || falla "leer $1"; }
dir() { stellar keys public-key "$1"; }

for k in admin organizador ana beto carla diego; do
  stellar keys generate "$k" --network $RED --fund 2>/tmp/err || falla "cuenta $k"
done

CONTRATO=$(stellar contract deploy --wasm "$WASM" --source admin --network $RED -- --admin "$(dir admin)" 2>/tmp/err) || falla deploy
HASH[deploy]=$(grep -oE '[0-9a-f]{64}' /tmp/err | tail -1 || true)
echo "contrato $CONTRATO"

llamar autorizar_organizador admin autorizar_organizador --organizador "$(dir organizador)" --permitido true

# Evento demo: dura 90 días para que la demo pública siempre tenga uno en curso.
read -r SEMILLA PUERTA < <(python3 testnet/puerta.py nueva)
AHORA=$(date +%s)
llamar crear_evento organizador crear_evento --organizador "$(dir organizador)" \
  --nombre "$NOMBRE_EVENTO" --inicio $((AHORA - 300)) --fin $((AHORA + 90 * 86400)) --puerta "$PUERTA"
EVENTO=$(tr -d '"' < /tmp/out)

for p in ana beto carla diego; do
  visible=true
  if [ $p = carla ]; then visible=false; fi
  read -r VENTANA FIRMA < <(python3 testnet/puerta.py firmar "$SEMILLA" "$EVENTO")
  llamar "check_in_$p" $p check_in --persona "$(dir $p)" --evento "$EVENTO" --visible $visible --ventana "$VENTANA" --firma "$FIRMA"
done

llamar proponer_conexion ana proponer_conexion --de "$(dir ana)" --para "$(dir beto)" --evento "$EVENTO"
llamar aceptar_conexion beto proponer_conexion --de "$(dir beto)" --para "$(dir ana)" --evento "$EVENTO"
llamar proponer_conexion_2 diego proponer_conexion --de "$(dir diego)" --para "$(dir ana)" --evento "$EVENTO"
llamar aceptar_conexion_2 ana proponer_conexion --de "$(dir ana)" --para "$(dir diego)" --evento "$EVENTO"
llamar reconocer organizador reconocer --organizador "$(dir organizador)" --persona "$(dir ana)" --evento "$EVENTO" --aporte '"Charla"'
llamar cambiar_visibilidad carla cambiar_visibilidad --persona "$(dir carla)" --evento "$EVENTO" --visible false
llamar crear_sala ana crear_sala --dueno "$(dir ana)" --nombre "Constructores" --requisito "{\"Evento\":$EVENTO}"
SALA=$(tr -d '"' < /tmp/out)
i=0
for p in ana beto diego; do
  llamar "pintar_$p" $p pintar --persona "$(dir $p)" --x $((14 + i)) --y 16 --color $((i + 2))
  i=$((i + 1))
done

JUNTOS=$(leer juntos_ahora --evento "$EVENTO")
CONTAR=$(leer contar --evento "$EVENTO")
NIVEL_ANA=$(leer nivel --persona "$(dir ana)")
echo "juntos_ahora $JUNTOS | contar $CONTAR | nivel ana $NIVEL_ANA"

# Salidas: JSON para la demo y tabla para quien revise.
export CONTRATO EVENTO SALA SEMILLA NOMBRE_EVENTO JUNTOS CONTAR NIVEL_ANA
export PERSONAS HASHES
PERSONAS=$(for p in organizador ana beto carla diego; do echo "$p=$(dir $p)"; done)
HASHES=$(for k in "${!HASH[@]}"; do echo "$k=${HASH[$k]}"; done)
python3 - <<'PY'
import json, os, time
e = os.environ
datos = {
    "red": "testnet",
    "rpc": "https://soroban-testnet.stellar.org",
    "passphrase": "Test SDF Network ; September 2015",
    "explorador": "https://stellar.expert/explorer/testnet",
    "contrato": e["CONTRATO"],
    "evento": int(e["EVENTO"]),
    "nombre_evento": e["NOMBRE_EVENTO"],
    "sala": int(e["SALA"]),
    "_puerta_demo": "Solo para la demo en testnet: la llave de la puerta del evento demo es pública a propósito para que cualquiera pruebe el check-in. En un evento real vive solo en la pantalla de la entrada.",
    "puerta_semilla": e["SEMILLA"],
    "desplegado": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "commit": e.get("GITHUB_SHA", "local"),
    "personas": dict(l.split("=", 1) for l in e["PERSONAS"].splitlines()),
    "hashes": dict(sorted(l.split("=", 1) for l in e["HASHES"].splitlines())),
}
json.dump(datos, open("demo/testnet.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)

x = datos["explorador"]
filas = "\n".join(f"| `{k}` | [`{h[:16]}…`]({x}/tx/{h}) |" for k, h in datos["hashes"].items())
md = f"""# Despliegue en Stellar testnet

Generado por `.github/workflows/testnet.yml` el {datos['desplegado']} desde el commit `{datos['commit']}`.
Cada fila es una transacción real que se puede abrir en el explorador.

- Contrato: [`{datos['contrato']}`]({x}/contract/{datos['contrato']})
- Evento demo: {datos['evento']} ("{datos['nombre_evento']}") · sala: {datos['sala']}
- `juntos_ahora({datos['evento']})` = `{e['JUNTOS']}`
- `contar({datos['evento']})` = `{e['CONTAR']}` (visibles, en privado)
- `nivel(ana)` = `{e['NIVEL_ANA']}`

| Llamada | Transacción |
|---|---|
{filas}
"""
open("testnet/DESPLIEGUE.md", "w", encoding="utf-8").write(md)
PY
cat testnet/DESPLIEGUE.md
