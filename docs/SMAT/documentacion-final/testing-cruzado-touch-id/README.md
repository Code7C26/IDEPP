# Pruebas de Touch ID sin el equipo armado

Lo usamos en el testing cruzado del 01/12/2026 ([informe](../TESTING-CRUZADO-TOUCH-ID.md)). Sirve para repetir los casos cuando el equipo de Touch ID corrija su código.

| Archivo | Qué es |
|---|---|
| `sim.cpp` y `mocks/` | Simulador: compila `src/TOUCH-ID/prueba_sensor.ino` **sin cambios** en la PC, con una pantalla, un teclado, un sensor de huella y un reloj de mentira |
| `guiones/TC-*.txt` | Un caso por archivo: teclas, dedos y esperas |
| `salidas/TC-*.log` | Lo que pasó en cada caso: pantalla (`LCD`), cable a la notebook (`SERIAL`), teclas y dedos, con el tiempo |
| `probar_programa.py` | Corre `src/TOUCH-ID/prueba main code` sin cambios, con un puerto serie de mentira que le pasa lo que mandó el equipo en el simulador |
| `salidas/programa-notebook.txt` | Resultado de `probar_programa.py` (casos TP-01 a TP-06) |
| `salidas/compilacion-esp32.txt` | Resultado de compilar el firmware para la placa ESP32 |

## Cómo se corre

Hace falta un compilador de C++ (por ejemplo [zig](https://ziglang.org/download/) 0.13, que es un solo archivo: `zig c++`) y Python 3. Desde esta carpeta:

```
zig c++ -std=c++17 -Imocks -I../../../../src/TOUCH-ID sim.cpp -o sim.exe
sim.exe guiones/TC-03-ingreso-huella.txt          # un caso
python probar_programa.py                        # el programa de la notebook
```

## Cómo se escribe un guion

Una orden por línea (las que empiezan con `#` no cuentan):

| Orden | Qué simula |
|---|---|
| `sensor 1` o `sensor 0` | El sensor de huella responde o no al encender |
| `huella 1 lucia` | Huella ya guardada: el número 1 es de Lucía |
| `tecla A` | Se aprieta una tecla |
| `dedo lucia` | Lucía apoya el dedo (`dedo error`: falla la comunicación; `dedo mala`: imagen mala) |
| `quitar` | Retira el dedo, después de que el sensor lo leyó |
| `esperar 600000` | Pasan 600 000 ms (10 minutos) sin que nadie toque nada |

El simulador termina solo cuando no quedan órdenes y muestra la pantalla final.
