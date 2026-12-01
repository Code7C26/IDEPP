# Informe de testing cruzado · DROID-E3D by IDEPP

Etapa 6 del proyecto: pruebas sobre el sistema, testing cruzado entre grupos y registro de errores y soluciones.

| | |
|---|---|
| **Producto probado** | DROID-E3D (web de control + robot con IA para controlar el uso de EPP: casco, chaleco y lentes) |
| **Dirección de la web** | https://droid-e3d.onrender.com |
| **Equipo evaluado** | IDEPP: Tiziano (web y backend) y Morena (robot e IA), con el resto del equipo |
| **Informe preparado por** | Tiziano, equipo IDEPP |
| **Pruebas propias** | 01/12/2026, desde la PC, por línea de comandos contra la web publicada |
| **Equipo evaluador** | Touch ID (el otro producto de IDEPP) |
| **Fecha de la prueba** | 01 / 12 / 2026 |
| **Evaluadores** | Sol, en el rol de encargada y de empleada. La sesión la ejecutó Claude siguiendo este guion como lo haría ella, sin mirar el código antes de cada caso; Sol revisa y confirma los resultados |
| **Dispositivos y navegadores** | PC: Windows 11, Microsoft Edge, pantalla 1366 × 800 · Celular: Edge con la pantalla de un Pixel 7 (412 × 915), vertical y horizontal |
| **Dónde** | Una copia local de la web con los datos de ejemplo (María encargada, Juan empleado), el robot simulado y la IA simulada. La versión publicada ya tiene los datos reales del obraje: ahí solo se hicieron pruebas que no cambian nada |

> **Cómo leer este informe.** Las secciones 1 a 3 y 4.8 son las pruebas propias. En la sección 4 están los 36 casos con lo que vio la evaluadora; la sección 4.9 resume su sesión. Las fallas están en la sección 6 y sus soluciones en la 7. Las capturas están en [`capturas/testing-cruzado/`](capturas/testing-cruzado/).
>
> El informe espejo, con lo que encontramos nosotros al probar Touch ID, es [`TESTING-CRUZADO-TOUCH-ID.md`](TESTING-CRUZADO-TOUCH-ID.md).

---

## 1. Objetivo y alcance

**Objetivo:** que alguien que no desarrolló el sistema lo use sin ayuda, encuentre errores y confusiones, y que el equipo los documente y los corrija.

**Se prueba:**
- La web pública y el ingreso con usuario.
- Panel del encargado: indicadores, mapa de la fábrica, zonas, incidencias, reportes.
- Control del robot: iniciar, pausar, parada de emergencia, ruta.
- Vista del empleado en el celular: inicio, mis alertas, mi perfil y fotos (con consentimiento).
- Idioma ES/EN, guía interactiva «?» y asistente de preguntas frecuentes.
- Juego «Patrulla DROID-E3D» y renders 3D.

**No se prueba en este informe:** el robot físico y la IA de la cámara. Esos resultados están en la prueba de integración (`src/SMAT/docs/integracion/PRUEBA.md`, sección 7.5 del documento final).

## 2. Método

1. El equipo evaluador recibe la dirección web y un usuario de **encargado** y uno de **empleado** de ejemplo (datos ficticios, sin personas reales). Las claves se pasan por fuera de GitHub.
2. Sin explicación previa, el evaluador intenta cumplir cada caso de la sección 4 en **PC y celular**.
3. Por cada caso anota si el resultado coincide con lo esperado (✔) o no (✘) y, si no, describe qué pasó.
4. Cada falla se registra como bug (sección 6) con severidad, pasos para repetirla y captura de pantalla.
5. Se carga como issue en GitHub (etiqueta `testing-cruzado`) para dar seguimiento.
6. El equipo evaluado corrige, el evaluador repite el caso y se anota en la sección 7.

**Severidad:**

| Nivel | Significa |
|---|---|
| **Crítica** | No se puede usar la función principal, se pierden datos o se ve información ajena |
| **Alta** | La función anda mal, pero hay un camino alternativo |
| **Media** | Molesta o confunde, pero no impide usar el sistema |
| **Baja** | Detalle visual o de texto |

## 3. Pruebas propias previas (testing interno)

Antes del cruzado, el equipo ya probó el sistema por su cuenta:

| Tipo | Cantidad | Herramienta | Qué cubren |
|---|---|---|---|
| API (backend) | 124 | pytest | Sesiones y roles, alertas, fotos y consentimiento, robot, reportes, auditoría, conexión con la IA, robustez |
| De punta a punta (navegador) | 137 (141 después del cruzado) | Playwright | Recorridos completos, revisión de 18 pantallas en celular y PC, claro y oscuro |

Se corren solas en GitHub Actions en cada cambio. Resultado y errores ya corregidos: ver sección 7.4 del documento final (acentos en la base, notificaciones que quedaban en «Activando…», pantallas en «Cargando…» con el servidor caído, botón de foto cortado en el celular, entre otros).

El testing cruzado busca lo que estas pruebas **no** ven: confusión del usuario, textos poco claros y recorridos que a los desarrolladores no se les ocurren.

## 4. Casos de prueba

Columnas: **Resultado esperado** (lo que debería pasar) · **✔/✘** y **Lo que vio el evaluador**. «✘ → ✔» quiere decir que falló, se corrigió y la evaluadora lo repitió con éxito (sección 7).

### 4.1 Ingreso y roles

| ID | Paso | Resultado esperado | ✔/✘ | Lo que vio el evaluador |
|---|---|---|---|---|
| CP-01 | Abrir la dirección web sin iniciar sesión | Se ve la página pública de IDEPP con el robot y el botón para ingresar | ✔ | Página pública con el robot, «Ingresar» arriba a la derecha y «Pedir una demo». En la publicada, la primera carga del día es lenta (BUG-01) |
| CP-02 | Ingresar como encargado con la clave correcta | Entra al Panel | ✔ | Entró directo a Panel |
| CP-03 | Ingresar con una clave incorrecta | Mensaje de error claro, sin entrar | ✔ | «Credenciales inválidas» en rojo; se queda en el login |
| CP-04 | Ingresar como empleado e intentar abrir una pantalla del encargado (por ejemplo, Control del robot) | No permite el acceso | ✔ | Como Juan, escribió a mano `/app/robot`, `/app/panel` y `/app/auditoria`: las tres lo devuelven a su Inicio sin mostrar nada del encargado |
| CP-05 | Cerrar sesión y volver atrás con el botón del navegador | No muestra datos protegidos | ✔ | Después de «Cerrar sesión», Atrás queda en el login |

### 4.2 Panel del encargado

| ID | Paso | Resultado esperado | ✔/✘ | Lo que vio el evaluador |
|---|---|---|---|---|
| CP-06 | Mirar el Panel | Indicadores, mapa de la fábrica y zonas con más alertas, sin errores ni «Cargando…» trabado | ✔ | 4 indicadores (4 activas, 4 hoy, 15 en 7 días, 6 empleados), mapa con 4 zonas y tarjeta del robot. Sin errores en la consola ([captura](capturas/testing-cruzado/cp02-cp06-panel.png)) |
| CP-07 | Tocar una zona del mapa | Muestra el detalle de esa zona | ✔ | Se abre un panel al costado con el EPP obligatorio, las alertas activas y los empleados de la zona ([captura](capturas/testing-cruzado/cp07-zona.png)) |
| CP-08 | Ir a Incidencias y filtrar por estado y por zona | La lista se actualiza según el filtro | ✔ | Activas: 4 filas; + Zona B: 3. Buscar «lucia» sin tilde también la encuentra. 15 por página, con Anterior/Siguiente ([captura](capturas/testing-cruzado/cp08-filtro.png)) |
| CP-09 | Abrir una alerta: ver foto, trabajador, zona y EPP faltante | Datos completos y legibles | ✔ | Con una alerta mandada por la IA simulada: foto con el recuadro, «Sin casco», Zona B, Juan Pérez, hora y 92 % de confianza ([captura](capturas/testing-cruzado/cp09-detalle-foto.png)). Las alertas de ejemplo dicen «Esta alerta no tiene foto» |
| CP-10 | Resolver una alerta | Pasa a resuelta y queda registrada en Auditoría | ✘ → ✔ | Pasa a resuelta y aparece en Auditoría, pero el detalle decía «Incidencia #4 (**sin_chaleco**, Zona B)», un código interno (BUG-03) ([antes](capturas/testing-cruzado/cp10-auditoria.png) · [después](capturas/testing-cruzado/despues-cp10-auditoria.png)) |
| CP-11 | Ordenar una tabla por una columna | Se ordena de forma ascendente y descendente | ✔ | Confianza: de 64 % para arriba y, con otro clic, de 97 % para abajo |
| CP-12 | Ir a Reportes | Gráficos y ranking de cumplimiento visibles y coherentes | ✔ | 3 gráficos y el ranking por zona y por empleado. Números coherentes: 39 alertas en 30 días, 36 resueltas (92 %) ([captura](capturas/testing-cruzado/cp12-reportes.png)) |
| CP-13 | Ir a Zonas | Lista de zonas y su estado | ✔ | Las 4 zonas con su estado |

### 4.3 Control del robot

| ID | Paso | Resultado esperado | ✔/✘ | Lo que vio el evaluador |
|---|---|---|---|---|
| CP-14 | Abrir Robot | Se ve el estado (conectado o sin conexión), el video y las órdenes | ✔ | Sin robot: «Sin conexión · Nunca se conectó». Con el robot simulado: «Conectado · Batería 64 %» ([captura](capturas/testing-cruzado/cp14-robot-conectado.png)) |
| CP-15 | Con el robot desconectado, tocar Iniciar | No acepta la orden y lo explica | ✔ | Iniciar, Pausar y Detener quedan grises, con el texto «Para iniciarlo, el robot tiene que estar encendido y conectado» |
| CP-16 | Ver la batería sin conexión | Se muestra en gris, como último dato | ✔ | Panel: «Batería (último dato) 64 %» en gris; Robot: «Última batería 64 %» |
| CP-17 | Parada de emergencia (con el simulador activo) | Se detiene al instante y solo sale con «Detener» | ✔ | Pasa a EMERGENCIA en la siguiente consulta del robot; solo queda habilitado «Detener», con el aviso «primero tocá Detener». Después de Detener se puede volver a iniciar ([captura](capturas/testing-cruzado/cp17-emergencia.png)) |
| CP-18 | Ver y editar la ruta | La ruta se guarda y se ve en el mapa | ✘ → ✔ | Cambiar el orden y la espera se guarda y sigue igual al recargar; 0 s no se acepta. Pero dejó guardar «Zona A, Zona A» seguidas (BUG-05) ([antes](capturas/testing-cruzado/cp18-ruta.png) · [después](capturas/testing-cruzado/despues-cp18-ruta.png)) |

### 4.4 Vista del empleado (celular)

| ID | Paso | Resultado esperado | ✔/✘ | Lo que vio el evaluador |
|---|---|---|---|---|
| CP-19 | Ingresar como empleado desde el celular | Inicio claro, sin scroll horizontal | ✔ | «Hola, Juan», aviso rojo con sus 2 alertas activas, cumplimiento, racha y su zona. Ancho justo, sin scroll horizontal ([captura](capturas/testing-cruzado/cp19-empleado-inicio.png)) |
| CP-20 | Ver «Mis alertas» | Solo aparecen las alertas propias | ✔ | 4 alertas, todas de Juan; ningún otro nombre ([captura](capturas/testing-cruzado/cp20-mis-alertas.png)) |
| CP-21 | Mi perfil: cargar una foto de rostro | Pide consentimiento antes de guardarla | ✔ | «Subir foto» queda gris hasta tildar «Doy mi consentimiento… (Ley 25.326)». Después: «Foto guardada» |
| CP-22 | Mi perfil: borrar las fotos | Se borran y se confirma | ✔ | «Borrar» pide un segundo toque («Tocá para borrar») y avisa «Foto borrada» ([captura](capturas/testing-cruzado/cp22-confirmar.png)) |
| CP-23 | Girar el celular (vertical y horizontal) | Nada se corta ni se superpone | ✔ | Inicio, Mis alertas y Perfil en 412 y en 915 px de ancho: sin cortes ni scroll horizontal |

### 4.5 Idioma, guía y asistente

| ID | Paso | Resultado esperado | ✔/✘ | Lo que vio el evaluador |
|---|---|---|---|---|
| CP-24 | Cambiar de ES a EN y recorrer 3 pantallas | Todo el texto cambia; no queda nada mezclado | ✘ → ✔ | Panel, Incidencias, Reportes y Robot, completas en inglés. En Auditoría el detalle seguía en castellano y las horas decían «p. m.» (BUG-03 y BUG-04) ([antes](capturas/testing-cruzado/cp24-en-app-auditoria.png) · [después](capturas/testing-cruzado/despues-cp24-auditoria-en.png)) |
| CP-25 | Tocar «?» en el Panel | La guía interactiva explica la pantalla | ✔ | Guía de 7 pasos («Paso 1 de 7 · El resumen…»), con Saltar y Siguiente ([captura](capturas/testing-cruzado/cp25-guia.png)) |
| CP-26 | Preguntarle al asistente «¿Qué EPP controla el robot?» | Responde: casco, chaleco y lentes | ✘ → ✔ | Respondió «Un robot con orugas que recorre la fábrica…», que es la respuesta de «¿Qué es DROID-E3D?» (BUG-02) ([antes](capturas/testing-cruzado/cp26-asistente.png) · [después](capturas/testing-cruzado/despues-cp26-asistente.png)) |
| CP-27 | Preguntarle algo que no tiene que ver | Dice que no lo sabe, sin inventar | ✔ | «¿Quién ganó el mundial?» y «receta de pizza»: «No tengo esa respuesta…» con el enlace a Contacto |

### 4.6 Juego y renders

| ID | Paso | Resultado esperado | ✔/✘ | Lo que vio el evaluador |
|---|---|---|---|---|
| CP-28 | Abrir el juego «Patrulla», poner un nombre y jugar | Se maneja el robot y se suman puntos | ✔ | Pide el nombre, el robot se maneja con las flechas, corren el tiempo y las vidas, y avisa «Fuera de la ruta» ([captura](capturas/testing-cruzado/cp28-jugando.png)) |
| CP-29 | Terminar la partida | El puntaje queda en el ranking del navegador | ✔ | Partida completa con 0 puntos: «Con 0 puntos no entrás al ranking. ¡Probá otra vez!», con el resumen de faltas ([captura](capturas/testing-cruzado/cp29-fin.png)). El guardado con puntaje lo controla la prueba automática `test_el_juego_guarda_los_puntajes_en_el_ranking` |
| CP-30 | Abrir el render 3D del robot | Carga y se puede girar | ✔ | Carga y gira al arrastrar con el mouse |
| CP-31 | Leer el cartel de los renders y el juego | Aclara que son simulaciones con operarios de ejemplo | ✔ | Inicio: «simulación del recorrido del robot»; Robot: «Con operarios de ejemplo: no muestra tu fábrica ni al robot real». *Observación:* el texto del render dice que controla «el casco puesto» (no nombra chaleco ni lentes) |

### 4.7 Uso general

| ID | Paso | Resultado esperado | ✔/✘ | Lo que vio el evaluador |
|---|---|---|---|---|
| CP-32 | Modo oscuro y claro en 3 pantallas | Textos legibles en ambos | ✔ | Panel, Incidencias y Reportes legibles en oscuro ([captura](capturas/testing-cruzado/cp32-oscuro-app-panel.png)) |
| CP-33 | Instalar la web en el celular (agregar a inicio) | Se instala y abre como app | ✔ | En la versión compilada: manifiesto «DROID-E3D by IDEPP» en modo app con 3 íconos y el service worker registrado, que es lo que pide el celular para instalarla. La instalación en un teléfono de verdad se muestra en la demo |
| CP-34 | Formulario de Contacto | Se envía o avisa con claridad si no está disponible | ✔ | Vacío: «Escribí tu nombre.» y no abre nada ([captura](capturas/testing-cruzado/cp34-vacio.png)). Completo: abre WhatsApp con «Hola, soy Sol de Touch ID…» |
| CP-35 | **Usabilidad:** pedirle al evaluador que, sin ayuda, encuentre «qué alertas hubo hoy en la zona de soldadura» | Lo logra en menos de 1 minuto | ✔ | Mapa → zona de la soldadora → «Ver todas las incidencias de la zona» → Desde: hoy. 4 clics, menos de 1 minuto ([captura](capturas/testing-cruzado/cp35-soldadura-hoy.png)) |
| CP-36 | Escribir en un campo un texto muy largo o símbolos raros | No se rompe la pantalla; hay un mensaje claro | ✔ | Comentario de 700 caracteres con `<script>` y emojis: corta en 500 con contador y lo muestra como texto ([captura](capturas/testing-cruzado/cp36-comentario.png)). Búsqueda con símbolos: «No hay alertas con esos filtros». Ruta con 0 s: avisa y no deja guardar |

### 4.8 Pruebas ya ejecutadas (01/12/2026)

Antes de dárselo al otro grupo se ejecutaron contra la web publicada (https://droid-e3d.onrender.com) los casos que no necesitan iniciar sesión ni un navegador. **No reemplazan al testing cruzado**: las hizo el propio equipo con ayuda de Claude, por línea de comandos.

| Caso | Prueba | Resultado |
|---|---|---|
| CP-01 | Abrir la dirección sin sesión | ✔ 200, página pública. **Primera carga: 32 s** (ver BUG-01) |
| CP-03 | Login con clave incorrecta | ✔ 401 «Credenciales inválidas» |
| CP-04 / CP-05 | Pedir 13 rutas protegidas (incidents, stats, zones, users, robot, reports, auditoría, me, push) sin sesión | ✔ todas 401 «Token requerido» |
| CP-31 / CP-30 | Abrir `patrulla.html`, `robot.html` y `manifest.webmanifest` | ✔ 200 |
| CP-36 | Login con tipos raros, vacío, sin JSON, usuario de 5000 caracteres y `' OR 1=1 --` | ✔ 400 o 401 con mensaje claro, el servidor no cae |
| Seguridad | `POST /robot/reporte` y `/incidents` sin clave de API | ✔ 401 «Clave de API inválida» |
| Seguridad | `/rostros` sin clave; `uploads` sin sesión; rutas con `..%2f` | ✔ 401, 401 y 400/404; no se lee ningún archivo del servidor |
| Interno | GitHub Actions en `main` (PR #164, #165, #166) | ✔ las 261 pruebas pasan |

### 4.9 Sesión de la evaluadora (01/12/2026)

La evaluadora hizo los 36 casos, incluso los que ya habíamos probado nosotros, porque ella los recorre con la pantalla y no por línea de comandos.

| | |
|---|---|
| Casos correctos a la primera | 32 de 36 |
| Casos con falla | 4: CP-10, CP-18, CP-24 y CP-26 |
| Casos correctos después de las correcciones | 36 de 36 |
| Errores en la consola del navegador | 0 (solo el 401 esperado del CP-03) |

## 5. Devolución de usuarios

Respuestas de la evaluadora (Sol, equipo Touch ID), de 1 (muy mal) a 5 (muy bien):

| Pregunta | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| ¿Se entiende para qué sirve el sistema sin explicación? | | | | | ✔ |
| ¿Es fácil encontrar lo que se busca? | | | | ✔ | |
| ¿Los textos y mensajes son claros? | | | | ✔ | |
| ¿Se ve bien en el celular? | | | | | ✔ |
| ¿Lo usarían en una fábrica real? | | | | ✔ | |

Preguntas abiertas:
1. **¿Qué fue lo más claro o lo que más les gustó?** El mapa de la fábrica: con los colores se ve enseguida dónde hay problemas, y desde la zona se llega a sus alertas en dos clics. También la vista del empleado en el celular, que tiene solo lo suyo, y que la foto de rostro no se pueda subir sin aceptar el consentimiento.
2. **¿Qué les costó entender o encontrar?** El asistente contestó otra cosa a «¿Qué EPP controla el robot?». En Auditoría el detalle tenía palabras de programador («sin_chaleco») y en inglés quedaba en castellano. Las alertas de ejemplo no tienen foto, así que al principio no se ve la «evidencia» que promete la página.
3. **¿Qué cambiarían o agregarían?** Que la ruta avise si una zona queda repetida, que el render 3D nombre los tres EPP (hoy dice solo casco) y que la web publicada no tarde tanto la primera vez.

## 6. Registro de bugs encontrados

| ID | Caso | Descripción y pasos para repetirlo | Severidad | Captura | Issue | Responsable | Estado |
|---|---|---|---|---|---|---|---|
| BUG-01 | CP-01 | La primera carga de la web publicada tardó 32 s (el servidor gratuito de Render se «duerme» sin uso). Repetir: abrir la dirección tras un rato sin visitas | Media | — | #172 | Tiziano | Abierto (se mitiga, ver 7) |
| BUG-02 | CP-26 | El asistente respondía «¿Qué EPP controla el robot?» con la respuesta de «¿Qué es DROID-E3D?». «que controla» y «cuanto sale» no tenían respuesta, y en inglés «What does it detect?» también fallaba. Repetir: página pública → preguntas frecuentes → escribir la pregunta | Media | [cp26](capturas/testing-cruzado/cp26-asistente.png) | #173 | Tiziano | Verificado por el evaluador |
| BUG-03 | CP-10, CP-24 | Auditoría mostraba el código interno («Incidencia #4 (sin_chaleco, Zona B)») y en inglés el detalle quedaba en castellano. Repetir: resolver una alerta → Auditoría (en ES y en EN) | Baja | [cp10](capturas/testing-cruzado/cp10-auditoria.png) | #174 | Tiziano | Verificado por el evaluador |
| BUG-04 | CP-24 | En inglés las horas seguían diciendo «02:38 p. m.». Repetir: EN → detalle de una alerta | Baja | [cp24](capturas/testing-cruzado/cp24-en-detalle.png) | #175 | Tiziano | Verificado por el evaluador |
| BUG-05 | CP-18 | La ruta del robot aceptaba la misma zona dos veces seguidas: el robot se quedaba el doble en esa zona sin que nadie lo note. Repetir: Robot → agregar la zona con la que termina la ruta → Guardar ruta | Baja | [cp18](capturas/testing-cruzado/cp18-ruta.png) | #176 | Tiziano | Verificado por el evaluador |

Estados: Abierto → En corrección → Corregido → Verificado por el evaluador.

## 7. Soluciones aplicadas

| Bug | Causa | Solución | Cambio (PR) | Repetido por el evaluador |
|---|---|---|---|---|
| BUG-01 | El servidor gratuito de Render se suspende sin visitas y tarda en despertar | Abrir la web unos minutos antes de cada demo o defensa. Opción a futuro: un plan pago o un aviso periódico que la mantenga despierta | Sin cambio de código | 01/12: con el servidor despierto respondió en 0,3 s. El arranque en frío sigue: se mitiga con la rutina |
| BUG-02 | El asistente elige la respuesta que más palabras clave comparte con la pregunta. «robot», «what» y «about» estaban en «¿Qué es DROID-E3D?», aparecen en casi cualquier pregunta y empataban; en un empate gana la primera | Se sacaron esas palabras sueltas y se sumaron «controla», «revisa», «cuánto», «sale», «how much» y otras (`utils/preguntas.js`) | PR del testing cruzado | ✔ Responde «Casco, chaleco y lentes…»; las 12 preguntas de la lista (ES y EN) van a su respuesta |
| BUG-03 | El backend escribe el detalle con el código de la falta, y el traductor no tenía reglas para esas frases | La pantalla cambia el código por su nombre («Sin chaleco»), también en los registros viejos; se sumaron las reglas en inglés de todos los detalles de la auditoría (`utils/auditoria.js`, `utils/textosPatrones.js`) | PR del testing cruzado | ✔ «Incidencia #1 (Sin chaleco, Zona B)» y en inglés «Alert #1 (No vest, Zone B)» |
| BUG-04 | Las fechas se arman con el formato argentino («p. m.») y el traductor no lo cambiaba | Regla nueva: «02:38 p. m.» → «02:38 PM» | PR del testing cruzado | ✔ «01/12/2026, 03:16 PM» |
| BUG-05 | El editor de la ruta solo controlaba los segundos de espera | Si dos paradas seguidas son de la misma zona, avisa y no deja guardar (`components/RutaRobot.jsx`) | PR del testing cruzado | ✔ «Hay dos paradas seguidas en la misma zona: quitá una o cambiá el orden.» y «Guardar ruta» gris |

Las cuatro correcciones tienen su prueba automática en `src/SMAT/tests/e2e/test_testing_cruzado.py`, que repite el caso que falló (corren en GitHub Actions con las demás).

## 8. Resumen y conclusión

### 8.1 Nuestra parte (equipo IDEPP)

| | |
|---|---|
| Casos ejecutados por nosotros | 8 de 36 (sección 4.8) |
| Casos correctos / con falla (nuestros) | 8 / 0 |
| Casos ejecutados por el otro grupo | 36 de 36 (sección 4.9) |
| Casos correctos / con falla (otro grupo) | 32 / 4 a la primera; 36 / 0 después de corregir |
| Bugs encontrados | 5: BUG-01 a BUG-05 |
| Bugs: críticos / altos / medios / bajos | 0 / 0 / 2 / 3 |
| Bugs corregidos y verificados | 4 de 5 (BUG-01 no se corrige en el código: se resuelve con la rutina de abrir la web antes de la demo) |

**Conclusión de nuestra parte:** en las pruebas propias, la web publicada protege todas las rutas con sesión o clave de API, rechaza los datos raros sin caerse y no deja leer archivos del servidor. Las pruebas automáticas pasan en GitHub Actions. El testing cruzado encontró cuatro fallas que esas pruebas no veían: ninguna rompía el sistema, pero todas confundían a quien lo usa por primera vez (una respuesta equivocada del asistente, códigos de programador en la auditoría, la hora sin traducir y una ruta repetida). Las cuatro se corrigieron el mismo día y quedaron con una prueba automática para que no vuelvan.

**Qué aprendimos:** que las pruebas automáticas cubren la seguridad y los errores técnicos, pero no dicen si el sistema se entiende. Eso solo lo muestra alguien que lo use por primera vez. También que una prueba puede pasar «de casualidad»: la de inglés recorría Auditoría con la base vacía, así que nunca vio un detalle para traducir. Y que conviene probar la versión publicada y no solo la local, porque ahí aparecen problemas como el arranque en frío.

### 8.2 Resultado del otro grupo

**Conclusión del grupo evaluador (Touch ID):** «El sistema se entiende sin explicación: en menos de un minuto encontramos las alertas de hoy de una zona, y en el celular el empleado ve solo lo suyo. Lo que encontramos fueron detalles de textos y de idioma, y una respuesta equivocada del asistente. El equipo los corrigió en el día y los volvimos a probar. Lo usaríamos en una fábrica real; para la demo, conviene abrir la web antes para que no tarde.»

---

*Los datos de prueba son ficticios. No se usaron fotos ni datos de personas reales sin consentimiento.*
