# Informe de testing cruzado · DROID-E3D by IDEPP

Etapa 6 del proyecto: pruebas sobre el sistema, testing cruzado entre grupos y registro de errores y soluciones.

| | |
|---|---|
| **Producto probado** | DROID-E3D (web de control + robot con IA para controlar el uso de EPP: casco, chaleco y lentes) |
| **Dirección de la web** | https://droid-e3d.onrender.com |
| **Equipo evaluado** | IDEPP: Tiziano (web y backend) y Morena (robot e IA), con el resto del equipo |
| **Informe preparado por** | Tiziano, equipo IDEPP |
| **Pruebas propias** | 01/12/2026, desde la PC, por línea de comandos contra la web publicada |
| **Equipo evaluador** | ______________________ *(a completar con el grupo que pruebe)* |
| **Fecha de la prueba** | ____ / ____ / 2026 |
| **Evaluadores** | ______________________ |
| **Dispositivos y navegadores** | PC: ________ · Celular: ________ |

> **Cómo usar este informe.** Lo de nuestra parte (secciones 1 a 3, 4.8, el BUG-01 y la conclusión 8.1) ya está completo. El otro grupo ejecuta los casos de la sección 4 y anota ✔ / ✘ y lo que vio. Cada falla va a la sección 6 (registro de bugs) y, una vez corregida, a la sección 7. La sección 8 se completa al final.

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
| De punta a punta (navegador) | 137 | Playwright | Recorridos completos, revisión de 18 pantallas en celular y PC, claro y oscuro |

Se corren solas en GitHub Actions en cada cambio. Resultado y errores ya corregidos: ver sección 7.4 del documento final (acentos en la base, notificaciones que quedaban en «Activando…», pantallas en «Cargando…» con el servidor caído, botón de foto cortado en el celular, entre otros).

El testing cruzado busca lo que estas pruebas **no** ven: confusión del usuario, textos poco claros y recorridos que a los desarrolladores no se les ocurren.

## 4. Casos de prueba

Columnas: **Resultado esperado** (lo que debería pasar) · **✔/✘** y **Lo que vio el evaluador** (se completan en la prueba).

### 4.1 Ingreso y roles

| ID | Paso | Resultado esperado | ✔/✘ | Lo que vio el evaluador |
|---|---|---|---|---|
| CP-01 | Abrir la dirección web sin iniciar sesión | Se ve la página pública de IDEPP con el robot y el botón para ingresar | | |
| CP-02 | Ingresar como encargado con la clave correcta | Entra al Panel | | |
| CP-03 | Ingresar con una clave incorrecta | Mensaje de error claro, sin entrar | | |
| CP-04 | Ingresar como empleado e intentar abrir una pantalla del encargado (por ejemplo, Control del robot) | No permite el acceso | | |
| CP-05 | Cerrar sesión y volver atrás con el botón del navegador | No muestra datos protegidos | | |

### 4.2 Panel del encargado

| ID | Paso | Resultado esperado | ✔/✘ | Lo que vio el evaluador |
|---|---|---|---|---|
| CP-06 | Mirar el Panel | Indicadores, mapa de la fábrica y zonas con más alertas, sin errores ni «Cargando…» trabado | | |
| CP-07 | Tocar una zona del mapa | Muestra el detalle de esa zona | | |
| CP-08 | Ir a Incidencias y filtrar por estado y por zona | La lista se actualiza según el filtro | | |
| CP-09 | Abrir una alerta: ver foto, trabajador, zona y EPP faltante | Datos completos y legibles | | |
| CP-10 | Resolver una alerta | Pasa a resuelta y queda registrada en Auditoría | | |
| CP-11 | Ordenar una tabla por una columna | Se ordena de forma ascendente y descendente | | |
| CP-12 | Ir a Reportes | Gráficos y ranking de cumplimiento visibles y coherentes | | |
| CP-13 | Ir a Zonas | Lista de zonas y su estado | | |

### 4.3 Control del robot

| ID | Paso | Resultado esperado | ✔/✘ | Lo que vio el evaluador |
|---|---|---|---|---|
| CP-14 | Abrir Robot | Se ve el estado (conectado o sin conexión), el video y las órdenes | | |
| CP-15 | Con el robot desconectado, tocar Iniciar | No acepta la orden y lo explica | | |
| CP-16 | Ver la batería sin conexión | Se muestra en gris, como último dato | | |
| CP-17 | Parada de emergencia (con el simulador activo) | Se detiene al instante y solo sale con «Detener» | | |
| CP-18 | Ver y editar la ruta | La ruta se guarda y se ve en el mapa | | |

### 4.4 Vista del empleado (celular)

| ID | Paso | Resultado esperado | ✔/✘ | Lo que vio el evaluador |
|---|---|---|---|---|
| CP-19 | Ingresar como empleado desde el celular | Inicio claro, sin scroll horizontal | | |
| CP-20 | Ver «Mis alertas» | Solo aparecen las alertas propias | | |
| CP-21 | Mi perfil: cargar una foto de rostro | Pide consentimiento antes de guardarla | | |
| CP-22 | Mi perfil: borrar las fotos | Se borran y se confirma | | |
| CP-23 | Girar el celular (vertical y horizontal) | Nada se corta ni se superpone | | |

### 4.5 Idioma, guía y asistente

| ID | Paso | Resultado esperado | ✔/✘ | Lo que vio el evaluador |
|---|---|---|---|---|
| CP-24 | Cambiar de ES a EN y recorrer 3 pantallas | Todo el texto cambia; no queda nada mezclado | | |
| CP-25 | Tocar «?» en el Panel | La guía interactiva explica la pantalla | | |
| CP-26 | Preguntarle al asistente «¿Qué EPP controla el robot?» | Responde: casco, chaleco y lentes | | |
| CP-27 | Preguntarle algo que no tiene que ver | Dice que no lo sabe, sin inventar | | |

### 4.6 Juego y renders

| ID | Paso | Resultado esperado | ✔/✘ | Lo que vio el evaluador |
|---|---|---|---|---|
| CP-28 | Abrir el juego «Patrulla», poner un nombre y jugar | Se maneja el robot y se suman puntos | | |
| CP-29 | Terminar la partida | El puntaje queda en el ranking del navegador | | |
| CP-30 | Abrir el render 3D del robot | Carga y se puede girar | | |
| CP-31 | Leer el cartel de los renders y el juego | Aclara que son simulaciones con operarios de ejemplo | | |

### 4.7 Uso general

| ID | Paso | Resultado esperado | ✔/✘ | Lo que vio el evaluador |
|---|---|---|---|---|
| CP-32 | Modo oscuro y claro en 3 pantallas | Textos legibles en ambos | | |
| CP-33 | Instalar la web en el celular (agregar a inicio) | Se instala y abre como app | | |
| CP-34 | Formulario de Contacto | Se envía o avisa con claridad si no está disponible | | |
| CP-35 | **Usabilidad:** pedirle al evaluador que, sin ayuda, encuentre «qué alertas hubo hoy en la zona de soldadura» | Lo logra en menos de 1 minuto | | |
| CP-36 | Escribir en un campo un texto muy largo o símbolos raros | No se rompe la pantalla; hay un mensaje claro | | |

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

**Quedan para el otro grupo** (necesitan sesión o ojos humanos): CP-02, CP-06 a CP-30, CP-32 a CP-35 y la encuesta de la sección 5.

## 5. Devolución de usuarios (a completar al terminar)

Preguntas para cada evaluador, de 1 (muy mal) a 5 (muy bien):

| Pregunta | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| ¿Se entiende para qué sirve el sistema sin explicación? | | | | | |
| ¿Es fácil encontrar lo que se busca? | | | | | |
| ¿Los textos y mensajes son claros? | | | | | |
| ¿Se ve bien en el celular? | | | | | |
| ¿Lo usarían en una fábrica real? | | | | | |

Preguntas abiertas:
1. ¿Qué fue lo más claro o lo que más les gustó?
2. ¿Qué les costó entender o encontrar?
3. ¿Qué cambiarían o agregarían?

## 6. Registro de bugs encontrados

| ID | Caso | Descripción y pasos para repetirlo | Severidad | Captura | Issue | Responsable | Estado |
|---|---|---|---|---|---|---|---|
| BUG-01 | CP-01 | La primera carga de la web publicada tardó 32 s (el servidor gratuito de Render se «duerme» sin uso). Repetir: abrir la dirección tras un rato sin visitas | Media | pendiente | # | Tiziano | Abierto |
| BUG-02 | | | | | # | | Abierto |
| BUG-03 | | | | | # | | Abierto |

Estados: Abierto → En corrección → Corregido → Verificado por el evaluador.

## 7. Soluciones aplicadas

| Bug | Causa | Solución | Cambio (PR) | Repetido por el evaluador |
|---|---|---|---|---|
| BUG-01 | El servidor gratuito de Render se suspende sin visitas y tarda en despertar | Abrir la web unos minutos antes de cada demo o defensa. Opción a futuro: un plan pago o un aviso periódico que la mantenga despierta | Sin cambio de código | Pendiente de repetir por el evaluador |

## 8. Resumen y conclusión

### 8.1 Nuestra parte (equipo IDEPP)

| | |
|---|---|
| Casos ejecutados por nosotros | 8 de 36 (sección 4.8) |
| Casos correctos / con falla (nuestros) | 8 / 0 |
| Casos ejecutados por el otro grupo | ____ de 28 |
| Casos correctos / con falla (otro grupo) | ____ / ____ |
| Bugs encontrados hasta ahora | 1 (media): BUG-01 |
| Bugs: críticos / altos / medios / bajos | 0 / 0 / 1 / 0 |
| Bugs corregidos y verificados | 0 de 1 (se resuelve con la rutina de abrir la web antes de la demo) |

**Conclusión de nuestra parte:** en las pruebas propias, la web publicada protege todas las rutas con sesión o clave de API, rechaza los datos raros sin caerse y no deja leer archivos del servidor. Las 261 pruebas automáticas pasan en GitHub Actions. El único problema encontrado hasta ahora es el arranque lento del servidor gratuito (BUG-01). Falta que otro grupo pruebe los recorridos con sesión y el uso en el celular, que son los que más aportan al testing cruzado.

**Qué aprendimos:** que las pruebas automáticas cubren la seguridad y los errores técnicos, pero no dicen si el sistema se entiende. Eso solo lo muestra alguien que lo use por primera vez. También que conviene probar la versión publicada y no solo la local, porque ahí aparecen problemas como el arranque en frío.

### 8.2 Resultado del otro grupo

**Conclusión del grupo evaluador:** ____________________________________________

---

*Los datos de prueba son ficticios. No se usaron fotos ni datos de personas reales sin consentimiento.*
