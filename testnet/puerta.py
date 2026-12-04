"""Llave de puerta de un evento: crea una llave ed25519 y firma el QR.

  python3 puerta.py nueva                   -> imprime "semilla_hex publica_hex"
  python3 puerta.py firmar SEMILLA EVENTO   -> imprime "ventana firma_hex"

El mensaje firmado es el mismo que arma el contrato en `mensaje_puerta`:
b"touchgrass:puerta:" || evento (u32 big endian) || ventana (u64 big endian),
con ventana = segundos unix // 30.
"""
import sys
import time

from nacl.signing import SigningKey

PREFIJO = b"touchgrass:puerta:"

if sys.argv[1] == "nueva":
    k = SigningKey.generate()
    print(bytes(k).hex(), bytes(k.verify_key).hex())
elif sys.argv[1] == "firmar":
    k = SigningKey(bytes.fromhex(sys.argv[2]))
    evento = int(sys.argv[3])
    ventana = int(time.time()) // 30
    msg = PREFIJO + evento.to_bytes(4, "big") + ventana.to_bytes(8, "big")
    print(ventana, k.sign(msg).signature.hex())
