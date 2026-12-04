# Personajes de Touchgrass

Estilo "Noche de faroles": se dibuja a 32 × 64 y se exporta al doble, **64 × 128 px**, PNG con fondo transparente. Los pies quedan en la fila 122 de la imagen; ese es el punto que se apoya en el centro de la baldosa.

## Carpetas

| Carpeta | Contenido |
| --- | --- |
| `camila/`, `diego/`, `valentina/`, `matias/` | Personajes de ejemplo ya armados: un PNG por cuadro y una hoja con todos |
| `piezas/` | Piezas combinables, una hoja por pieza |
| `senales/` | Globo de texto, "conectado contigo", "no visible", silueta anónima y sombra |

## Hojas

Cada hoja mide 512 × 256: 8 columnas de 64 px y 2 filas de 128 px.

- Columnas: quieto, camina-1, camina-2, camina-3, camina-4, saluda-1, saluda-2, sentado.
- Filas: frente (mira abajo a la derecha) y espalda (mira arriba a la izquierda).

## Orden de las capas

De abajo hacia arriba: sombra, cuerpo, inferior, superior, estampado, mochila, pelo, y al final gorro, lentes o audífonos.

Las prendas superiores e inferiores existen en tres contexturas (`delgado`, `medio`, `ancho`) y deben coincidir con la del cuerpo. Pelo y accesorios sirven para todas.

## Reflejo

Las vistas que miran a la izquierda se obtienen reflejando la imagen. La única excepción es el estampado de las poleras (BTC, XLM): se refleja todo menos esa capa y encima se dibuja `estampado-…-izq.png` sin reflejar. Los personajes de ejemplo con polera ya traen sus cuadros `-frente-izq` listos.

## Generar más

`generar-personajes.py <carpeta>` vuelve a crear todo. Las combinaciones de ejemplo están en `EJEMPLOS`; los colores, en las tablas del inicio del archivo. Requiere Python con Pillow.
