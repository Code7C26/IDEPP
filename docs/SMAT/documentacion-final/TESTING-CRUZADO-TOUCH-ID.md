# Informe de testing cruzado · Touch ID (evaluado por DROID-E3D)

Etapa 6 del proyecto: el equipo de DROID-E3D prueba el producto del otro equipo de IDEPP y le devuelve lo que encontró. El informe espejo, con lo que el equipo de Touch ID encontró en DROID-E3D, es [`TESTING-CRUZADO.md`](TESTING-CRUZADO.md).

| | |
|---|---|
| **Producto probado** | Touch ID: control de asistencia por huella. Un equipo con ESP32, sensor de huella, teclado 4 × 4 y pantalla de 2 líneas, y un programa en la notebook que anota las marcas en `asistencia.csv` |
| **Versión probada** | `src/TOUCH-ID/prueba_sensor.ino` (equipo) y `src/TOUCH-ID/prueba main code` (notebook) de `main` al 01/12/2026, y el *Manual de usuario* v1.0 del 12/11/2026 (`docs/TOUCH-ID/manual_de_usuario_touchid.pdf`) |
| **Equipo evaluado** | Touch ID: Alexandra, Sol y Lola |
| **Equipo evaluador** | DROID-E3D: Tiziano y Morena |
| **Fecha de la prueba** | 01 / 12 / 2026 |
| **Cómo se probó** | Con ayuda de Claude: el firmware se compiló para la placa y se ejecutó **sin cambios** en un simulador; el programa de la notebook se corrió con un puerto serie simulado. No tuvimos el equipo armado en la mano (ver 1) |

---

## 1. Objetivo y alcance

**Objetivo:** usar Touch ID como lo usaría un comercio (empleados que marcan y un encargado que da de alta y mira las horas), encontrar errores y confusiones, y devolvérselos al equipo con pasos para repetirlos.

**Se prueba:**
- Que el firmware compile para la placa ESP32 con sus librerías.
- Lo que hace el equipo con cada tecla, huella y PIN: marcar ingreso y egreso, huella desconocida, plan B con PIN, bloqueo, cancelar, alta de huellas, sensor desconectado o con error, test del teclado.
- Que el programa de la notebook anote bien lo que manda el equipo.
- Que el manual de usuario cuente lo que el equipo hace de verdad.

**No se pudo probar** (necesita el equipo armado): la lectura real del dedo (cuánto tarda, si falla con el dedo húmedo), que la pantalla se lea bien, el teclado físico, la caja, el cargador y qué pasa si se corta la luz. Quedan como casos para hacer con el equipo en la defensa (sección 3.4).

## 2. Método

1. **Compilación:** `arduino-cli` con la placa ESP32 3.3.12 y las librerías LiquidCrystal I2C, Keypad y Adafruit Fingerprint ([resultado](testing-cruzado-touch-id/salidas/compilacion-esp32.txt)).
2. **Simulador del equipo** ([`testing-cruzado-touch-id/`](testing-cruzado-touch-id/)): el archivo `prueba_sensor.ino` se compila en la PC tal cual, con una pantalla, un teclado y un sensor de huella de mentira. Cada caso es un guion («aprieta A», «Lucía apoya el dedo», «pasan 10 minutos») y el simulador anota, con la hora, lo que muestra la pantalla y lo que el equipo manda por el cable.
3. **Programa de la notebook:** se corre `prueba main code` sin cambios, con un puerto serie de mentira que le pasa **exactamente** lo que el equipo mandó en el simulador.
4. **Manual:** se compara cada pantalla y cada paso del manual con lo que hizo el equipo.
5. Cada falla va a la sección 5 con severidad (la misma escala que en nuestro informe) y como issue en GitHub con la etiqueta `testing-cruzado`.

## 3. Casos de prueba

### 3.1 Compilación

| ID | Prueba | Resultado esperado | ✔/✘ | Lo que vimos |
|---|---|---|---|---|
| TC-00 | Compilar `prueba_sensor.ino` para ESP32 | Compila sin errores | ✔ | Compila: usa el 23 % de la memoria de programa y el 7 % de la RAM. Ninguna advertencia del código de Touch ID (solo de una librería) |

### 3.2 El equipo (simulador)

| ID | Prueba | Resultado esperado | ✔/✘ | Lo que vimos |
|---|---|---|---|---|
| TC-01 | Encender con el sensor conectado | Arranca y queda listo | ✔ | «Huella: OK / Sistema listo» y después el menú «A:IN B:OUT / C:Alta D:Test» |
| TC-02 | Encender sin sensor y marcar con PIN | Avisa y deja usar el plan B | ✔ | «Huella: ERROR / Revise cables»; con A pasa a «Use PIN» y con 1111 # marca «INGRESO OK / Empleado 1» |
| TC-03 | A + huella de Lucía | Marca el ingreso con su nombre y la hora | ✔ (con observaciones) | «INGRESO OK / Empleado 1». Muestra el nombre fijo del código, no «Lucía», y por el cable dice «Tiempo: 3 segundos» (desde que se prendió), no la hora (T-BUG-09) |
| TC-04 | B + huella de Lucía | Marca el egreso | ✔ | «EGRESO OK / Empleado 1» |
| TC-05 | Una persona sin huella cargada intenta 3 veces | No la deja marcar | ✘ | «No reconocida 1/3, 2/3, 3/3» → «Ingrese PIN». Con el PIN de Martín (2222) marcó «INGRESO OK / Empleado 2»: marcó por otro (T-BUG-04) |
| TC-06 | 3 PIN incorrectos y volver a probar | Bloquea un rato largo | ✘ | «ACCESO BLOQ. / Intente despues» dura 3 s; al volver a probar, 3333 entró como «Empleado 3» (T-BUG-04) |
| TC-07 | A y después D | Cancela | ✔ | Vuelve al menú |
| TC-08 | Apretar A, irse, y 10 minutos después Martín marca su salida | El equipo vuelve solo al menú y Martín marca bien | ✘ | Quedó «INGRESO / Apoye huella» los 10 minutos y a Martín lo anotó como **INGRESO** (T-BUG-05) |
| TC-09 | Alta con un PIN de encargado incorrecto | No deja dar de alta | ✔ | «PIN ADMIN / Incorrecto» |
| TC-10 | Alta de otra persona con el número 1, que ya es de Lucía | Avisa que el número está ocupado | ✘ | «Huella guardada / ID 1», sin aviso. Después Lucía sale «No reconocida»: perdió su huella (T-BUG-03) |
| TC-11 | Alta con el número 200 y con el número vacío | Lo rechaza | ✔ | «ID invalido / 1 a 127» en los dos casos |
| TC-12 | Alta con el número 4 (sin nombre cargado) y marcar | Marca, aunque sea sin nombre | ✔ en el equipo, ✘ en la notebook | Pantalla: «INGRESO OK / ID 4». La notebook no la anota (TP-04, T-BUG-07) |
| TC-13 | Alta apoyando dos dedos distintos | No la guarda | ✔ | «No coinciden / Intente de nuevo» |
| TC-14 | Falla de comunicación con el sensor al leer | Pasa al plan B | ✔ | «Error sensor / Pasando a PIN» y con el PIN marca |
| TC-15 | Lucía marca A dos veces seguidas | Avisa que ya marcó el ingreso | ✘ | Dos «INGRESO OK» seguidos, sin aviso (T-BUG-06) |
| TC-16 | D: test del teclado | Muestra cada tecla y sale con # | ✔ | «Tecla detectada 5», «B», y # vuelve al menú |
| TC-17 | PIN: borrar con * y escribir más de 8 cifras | * borra; no acepta un PIN de más | ✔ | * borra lo escrito; con 10 cifras toma 8 y dice «PIN incorrecto» |
| TC-18 | PIN vacío (# sin escribir nada) | Lo rechaza | ✔ | «PIN incorrecto / Intento 1/3» |

Los guiones están en [`testing-cruzado-touch-id/guiones/`](testing-cruzado-touch-id/guiones/) y lo que pasó, paso a paso, en [`testing-cruzado-touch-id/salidas/`](testing-cruzado-touch-id/salidas/).

### 3.3 Programa de la notebook

| ID | Prueba | Resultado esperado | ✔/✘ | Lo que vimos |
|---|---|---|---|---|
| TP-01 | Pasarle lo que manda el equipo real (ingreso y egreso de Lucía) | Dos filas en `asistencia.csv` | ✘ | «Huella no registrada (ID  1).» dos veces; no crea `asistencia.csv`. El equipo manda `ID: 1` (con espacio) a 115200 baudios y el programa espera `ID:1` a 9600 (T-BUG-01) |
| TP-02 | Mismo caso, con el formato que espera el programa (`ID:1`) | Dos filas | ✔ | `1,Lucia Gomez,2026-12-01,15:15:41,entrada` y `…,salida`: el resto del programa anda |
| TP-03 | Tres marcas seguidas de Lucía | Que respete lo que se marcó | ✘ | Anota entrada, salida, entrada: decide solo y no sabe si en el equipo se apretó A o B (T-BUG-06) |
| TP-04 | Marca del número 4, que no está en `empleados.json` | Fila como «Desconocido» (lo que dice el manual) | ✘ | «Huella no registrada (ID 4).» y no anota nada (T-BUG-07) |
| TP-05 | Sin `empleados.json` | Mensaje claro | ✘ | Se cierra con `FileNotFoundError` (el archivo no está en el repositorio) (T-BUG-08) |
| TP-06 | El equipo en otro puerto (no COM3) | Mensaje claro o elegir el puerto | ✘ | Se cierra con `could not open port 'COM3'` (T-BUG-08) |

Resultado completo: [`testing-cruzado-touch-id/salidas/programa-notebook.txt`](testing-cruzado-touch-id/salidas/programa-notebook.txt).

### 3.4 Para hacer con el equipo armado (en la defensa)

| ID | Prueba | Resultado esperado |
|---|---|---|
| TH-01 | Marcar 10 veces con el dedo bien apoyado | Reconoce en menos de 1 segundo, como dice el manual |
| TH-02 | Marcar con el dedo húmedo o de costado | Pide repetir; después de 3, ofrece el PIN |
| TH-03 | Leer la pantalla a 50 cm con luz de local | Se lee sin acercarse |
| TH-04 | Desenchufar y volver a enchufar | Las huellas siguen guardadas |
| TH-05 | Equipo + notebook: marcar un ingreso | Aparece la fila en `asistencia.csv` (hoy falla por T-BUG-01) |

### 3.5 El manual comparado con el equipo

| El manual dice | El equipo hace |
|---|---|
| La pantalla muestra «INGRESE HUELLA / HORA 08:29» | Muestra «A:IN B:OUT / C:Alta D:Test» y no tiene hora |
| «No tiene que elegir entre entrada y salida» | Hay que apretar A (ingreso) o B (egreso) antes de apoyar el dedo |
| «ENTRADA OK 08:29 / LUCIA GOMEZ» | «INGRESO OK / Empleado 1» (los nombres están fijos en el código) |
| Plan B: escribir el **número de empleado** y # | Pide un **PIN** secreto («PIN + #») |
| Mensajes «NO SE PUDO LEER» y «HUELLA NO REGISTRADA» | «No reconocida / Intento 1/3» y «Error sensor / Pasando a PIN» |
| El alta se hace con un programa en la notebook («Listo para registrar una nueva huella») | El alta se hace en el equipo: C, PIN de encargado y número. Ese programa no está en el repositorio |
| Sin nombre en `empleados.json`, la marca queda como «Desconocido» | La notebook no la anota (TP-04) |
| «Nadie puede marcar por otro» | Con el PIN de otro, sí (TC-05) |
| Hasta 127 empleados | ✔ Coincide: acepta del 1 al 127 |
| Espera unos 3 segundos entre marcas | ✔ Coincide: 2,5 s |

## 4. Devolución del equipo evaluador

Respuestas del equipo de DROID-E3D, de 1 (muy mal) a 5 (muy bien):

| Pregunta | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| ¿Se entiende para qué sirve sin explicación? | | | | | ✔ |
| ¿Es fácil de usar para marcar? | | | | ✔ | |
| ¿Los textos y mensajes son claros? | | | ✔ | | |
| ¿El manual ayuda a usarlo? | | ✔ | | | |
| ¿Lo usarían en un comercio real? | | | ✔ | | |

Preguntas abiertas:
1. **¿Qué fue lo más claro o lo que más les gustó?** Marcar con la huella es rápido y el equipo nunca deja a nadie sin poder marcar: si el sensor falla o no lo reconoce, pasa solo al PIN. El alta pide el PIN de encargado, rechaza números fuera de rango y avisa cuando los dos dedos no coinciden. El manual está muy bien hecho (dibujos, preguntas frecuentes, qué hacer si algo falla).
2. **¿Qué les costó entender?** Que el manual y el equipo no cuentan lo mismo: el manual dice que no hay que elegir entrada o salida y el equipo pide A o B; el manual habla del número de empleado y el equipo pide un PIN. El menú mezcla inglés y castellano («A:IN B:OUT C:Alta D:Test») y deja a la vista de todos las funciones del encargado.
3. **¿Qué cambiarían o agregarían?** Primero, que la notebook anote las marcas (T-BUG-01): hoy el equipo marca pero la planilla queda vacía. Después, que el alta no borre huellas, que el equipo vuelva solo al menú y sacar los PIN del código.

## 5. Registro de bugs encontrados

| ID | Caso | Descripción | Severidad | Issue | Responsable | Estado |
|---|---|---|---|---|---|---|
| T-BUG-01 | TP-01 | La notebook no anota ninguna marca con el firmware actual: formato `ID: 1` contra `ID:1` y 115200 contra 9600 baudios | Crítica | #177 | Equipo Touch ID | Abierto |
| T-BUG-02 | 3.5 | El manual describe otro equipo (pantalla, entrada/salida, plan B, mensajes, alta) | Alta | #178 | Equipo Touch ID | Abierto |
| T-BUG-03 | TC-10 | Dar de alta con un número ocupado borra la huella anterior sin avisar | Alta | #179 | Equipo Touch ID | Abierto |
| T-BUG-04 | TC-05, TC-06 | Los PIN están en el código público, el bloqueo dura 3 s y se puede marcar por otro con su PIN | Alta (seguridad) | #180 | Equipo Touch ID | Abierto |
| T-BUG-05 | TC-08 | Si alguien aprieta A o B y se va, el equipo espera para siempre y anota mal a la persona siguiente | Media | #181 | Equipo Touch ID | Abierto |
| T-BUG-06 | TC-15, TP-03 | Deja marcar dos ingresos seguidos, y la notebook ignora A/B y alterna sola: la planilla puede decir lo contrario de la pantalla | Media | #182 | Equipo Touch ID | Abierto |
| T-BUG-07 | TC-12, TP-04 | Una huella sin nombre no queda anotada (el manual dice «Desconocido»); los nombres están en dos lugares | Media | #183 | Equipo Touch ID | Abierto |
| T-BUG-08 | TP-05, TP-06 | El programa se cierra con un error técnico si falta `empleados.json` o el equipo no está en COM3 | Baja | #184 | Equipo Touch ID | Abierto |
| T-BUG-09 | TC-03 | El equipo no tiene hora: manda «Tiempo: N segundos» desde que se prendió y la pantalla no muestra la hora del manual | Baja | #185 | Equipo Touch ID | Abierto |

Cada issue tiene los pasos para repetirlo, lo esperado, lo que pasó y una sugerencia.

## 6. Sugerencias de solución

Las correcciones las hace el equipo de Touch ID en su código; nosotros no tocamos `src/TOUCH-ID`. Cuando corrijan, repetimos los casos con el mismo simulador (los guiones sirven igual) y completamos la última columna.

| Bug | Sugerencia | Repetido por nosotros |
|---|---|---|
| T-BUG-01 | En el programa: `BAUDIOS = 115200` y `id_empleado = linea[3:].strip()`. Mejor todavía: que el equipo mande una línea propia para la notebook, por ejemplo `ID:1;INGRESO;HUELLA` | Pendiente |
| T-BUG-02 | Actualizar el manual al equipo actual: menú A/B/C/D, PIN en vez de número de empleado, mensajes de la pantalla, alta desde el teclado | Pendiente |
| T-BUG-03 | Antes de `storeModel(id)`, probar `finger.loadModel(id)`: si da `FINGERPRINT_OK`, el número está ocupado y se pide confirmación | Pendiente |
| T-BUG-04 | Sacar los PIN del código (que los cargue el encargado y se guarden en la placa), bloqueo que crezca (30 s, 1 min, 5 min) y marcar en la planilla las marcas hechas con PIN | Pendiente |
| T-BUG-05 | Un tiempo máximo de 15 a 20 s en `autenticar()` y `leerDigitos()` | Pendiente |
| T-BUG-06 | Un solo criterio: si quedan A y B, que la notebook use lo que manda el equipo y que el equipo avise «Ya marcaste el ingreso» | Pendiente |
| T-BUG-07 | Anotar igual, con nombre «Desconocido», y tener una sola lista de nombres | Pendiente |
| T-BUG-08 | Mensajes claros en castellano, elegir o detectar el puerto y subir un `empleados.json` de ejemplo | Pendiente |
| T-BUG-09 | Aclararlo en el manual, o sumar un reloj (módulo RTC DS3231, o la hora de internet si el ESP32 usa WiFi) | Pendiente |

## 7. Resumen y conclusión

| | |
|---|---|
| Casos ejecutados | 25: compilación, 18 del equipo y 6 del programa de la notebook, más la revisión del manual |
| Correctos / con falla | 14 / 11 (TC-12 anda en el equipo pero falla en la notebook: cuenta como falla) |
| Casos que necesitan el equipo armado | 5 (sección 3.4) |
| Bugs encontrados | 9: T-BUG-01 a T-BUG-09 |
| Bugs: críticos / altos / medios / bajos | 1 / 3 / 3 / 2 |

**Conclusión:** el equipo de Touch ID funciona bien por su cuenta: compila, marca ingresos y egresos con huella, ofrece el PIN cuando el sensor falla y protege el alta con un PIN de encargado. Los problemas están en las uniones: entre el equipo y la notebook (hoy la planilla queda vacía), y entre el equipo y el manual (cuentan dos versiones distintas). Lo más urgente para la defensa es T-BUG-01, que es un cambio de dos líneas, y alinear el manual; después, que el alta no borre huellas y que los PIN no estén en el código público.

**Qué aprendimos al probar un producto con hardware:** que sin el equipo en la mano igual se puede probar mucho si se separa el programa del hardware: el mismo `prueba_sensor.ino` corrió en la PC con una pantalla, un teclado y un sensor simulados, y así encontramos fallas que con el equipo hubieran costado horas de repetir (como esperar 10 minutos frente a la pantalla). Y que la falla más grave no estaba en ninguna de las dos partes, sino en cómo se hablan.

---

*Las personas de los guiones (Lucía, Martín, Pablo, Sofía) son de ejemplo, igual que en el manual. No se usaron huellas reales.*
