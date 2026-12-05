# Piezas de escenario: tamaños y anclas

Grilla isométrica 2:1. +x baja a la derecha (lado SE), +y baja a la izquierda (lado SO). Vértices del rombo: N arriba, E derecha, S abajo, O izquierda. Baldosa exportada 64 × 32.
El ancla es el píxel (de la imagen exportada ×2) que corresponde al centro de la huella o de la baldosa. En objetos isométricos: (ancho/2, alto − 2 − 8 × (a + b)) para una huella de a × b baldosas.
Las baldosas se solapan una línea con la vecina; el suelo se pinta de atrás hacia adelante.

| Archivo (en demo/img/escenario/, .png) | Tamaño | Baldosas | Ancla (x, y) | Nota |
|---|---|---|---|---|
| baldosa-1..3, adoquin-1..3, gravilla-1..2, madera-1..2, pasto-1..2, pasto-flores-1..3, pasto-alto-1, agua-1..2 | 64 × 32 | 1 × 1 | (32, 16) | adoquin-3 es el claro (anillos de la fuente); madera con tablas a lo largo del eje x; agua con dos cuadros |
| solera-ne, -no, -se, -so | 64 × 32 | 1 × 1 | (32, 16) | capa transparente SOBRE la baldosa de pasto, en el lado que toca la losa; se apilan |
| solera-esquina-n, -s, -e, -o | 64 × 32 | 1 × 1 | (32, 16) | los dos lados que se juntan en ese vértice |
| rayuela | 64 × 96 | 3 en diagonal | (32, 48) | cubre (x,y), (x+1,y+1), (x+2,y+2) |
| manta | 64 × 32 | 1 × 1 | (32, 16) | |
| jardinera | 64 × 48 | 1 × 1 | (32, 30) | |
| mesa-sillas | 64 × 64 | 1 × 1 | (32, 46) | |
| mesa-larga | 128 × 80 | 2 × 1 | (64, 54) | largo en eje x; pantallas miran al SO |
| bancas-l | 128 × 96 | 2 × 2 | (64, 62) | macetero en la esquina N |
| banca | (existente) | 1 × 1 | ver portada.js | |
| carrito | 96 × 96 | 2 × 1 | (48, 70) | largo en eje x |
| bicicletero | 96 × 64 | 2 × 1 | (48, 38) | largo en eje x |
| graderia | 128 × 64 | 2 × 1 | (64, 38) | largo en eje x; peldaños miran al SO |
| arco-cancha | 64 × 64 | 1 × 1 | (32, 46) | boca mira al SE; voltear para el otro arco |
| pizarra | 48 × 80 | 1 × 1 | (24, 62) | mira al SE |
| andamio | 128 × 128 | 2 × 1 | (64, 102) | largo en eje x |
| tarros | 32 × 32 | <1 | (16, 26) | |
| pergola | 192 × 160 | 3 × 2 | (96, 118) | 3 en x, 2 en y; una sola capa (nadie pasa por debajo) |
| carpa | 192 × 176 | 3 × 3 | (96, 126) | una sola capa |
| sala-cerrada, sala-abierta | 320 × 240 | 5 × 2 | (160, 182) | 2 en x y 5 en y; fachada larga mira al SE |
| arco-entrada | 128 × 144 | 2 × 1 | (64, 118) | largo en eje y; frente al SE; marco del QR vacío en x=96, y=44, 28 × 28 |
| seto | 64 × 64 | 1 × 1 | (32, 46) | |
| reja | 64 × 64 | 1 × 1 | (32, 46) | corre por el eje x; se encadena |
| guirnalda | 128 × 32 | — | extremos (0,4) y (127,4) | entre dos faroles a 128 px |
| perro-1, perro-2 | 32 × 32 | <1 | (18, 28) | dos cuadros (cola) |
| pelota | 16 × 16 | <1 | (8, 13) | |
| arbol-primer-plano | 192 × 288 | primer plano | (68, 282) base del tronco | copa hacia la derecha; voltear para el otro lado |
| farol-primer-plano | 64 × 192 | primer plano | (32, 184) | |
| edificios | 640 × 160 | tira repetible | borde inferior | fondo |
| arboleda | 640 × 128 | tira repetible | borde inferior | fondo |
| existentes: cordillera-lejana, cordillera-cercana, ciudad-luces, farol-encendido, farol-apagado, fuente-1..3, quiosco, arbol, banca, escenario-apagado, escenario-vivo, puerta | | | ver portada.js (FIJOS) | la fuente ahora usa los azules de agua |
