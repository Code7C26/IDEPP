# Documento final · Secciones de Tiziano (borrador para pegar)

> Borrador de las partes técnicas del documento final que le tocan a Tiziano: **5 · Diseño**,
> **6 · Desarrollo (software)**, **7 · Pruebas** y **11 · Anexos (capturas)**. Para pasarlo al
> documento en línea (link en [`README.md`](README.md)): copiar cada sección debajo de su título y
> después aplicar el formato APA en Google Docs. Lo que falta está marcado **[COMPLETAR]**.
> Datos al 20/11/2026.

---

## 5. Diseño

### 5.1 Arquitectura general

DROID-E3D tiene cuatro partes que se comunican por la red WiFi de la planta:

| Parte | Qué hace | Tecnología | Responsable |
|---|---|---|---|
| **Robot** (con orugas) | Recorre las zonas de la fábrica con una cámara. Si hay una falta, se detiene, muestra el signo de peligro y hace sonar la alarma | ESP32-S3 y ESP32-CAM | Morena |
| **Servidor de IA** | Detecta si falta el casco, el chaleco o los lentes, y reconoce la cara del trabajador | Python, YOLO, OpenCV | Morena |
| **Backend** | Recibe las alertas, las guarda, avisa a las personas y da las órdenes al robot | Python, Flask, MySQL | Tiziano |
| **Aplicación web** | Muestra las alertas, el mapa, el robot y los reportes al encargado y a cada empleado | React | Tiziano |

Así funciona el recorrido de una alerta:

1. La cámara del robot filma la zona en la que está.
2. El servidor de IA detecta una falta de equipo de protección personal (EPP) y reconoce al trabajador.
3. La IA le avisa al robot, que se detiene en la zona, muestra el signo de peligro y hace sonar la alarma durante 10 segundos. Las máquinas de la fábrica no se tocan (decisión 010).
4. Al mismo tiempo, la IA envía la alerta al backend (`POST /api/incidents`), con la foto del momento, el tipo de falta y la confianza de la detección.
5. El backend guarda la alerta en MySQL y envía una notificación push al encargado y al empleado.
6. El encargado ve la alerta en la web y la resuelve. El ESP32 del robot consulta cada 1 o 2 segundos si tiene una orden pendiente (iniciar, pausar, detener o parada de emergencia).

El contrato entre las partes (qué datos envía cada una y qué recibe) está documentado en
`src/SMAT/docs/API.md`. Gracias a ese documento, hardware y software pudieron avanzar en paralelo:
mientras el robot no estaba listo, el backend se probó con **simuladores** del ESP32 y de la IA.

### 5.2 Tecnologías elegidas y por qué

Cada decisión importante quedó registrada en `src/SMAT/docs/decisiones/`, con el contexto, las opciones consideradas y el motivo de la elección.

| Decisión | Elegimos | Descartamos | Motivo |
|---|---|---|---|
| 001 · Backend y base de datos | Flask + MySQL | Node + MongoDB, Firebase | El equipo ya conocía Python y MySQL. Es simple de explicar y funciona en PythonAnywhere |
| 002 · Comunicación con el ESP32 | HTTP con consulta periódica | MQTT | No necesita otro servidor (broker), anda igual en la red local y en internet, y se prueba con el navegador |
| 003 · Diseño visual | Tailwind CSS | CSS propio, librerías de componentes | Interfaz coherente en celular y PC, con modo oscuro, sin escribir CSS a mano |
| 004 · Avisos al celular | Web instalable (PWA) + notificaciones push | WebSockets, app nativa | Las alertas llegan aunque la web esté cerrada, sin publicar una app en las tiendas |
| 007 · Publicación | Render (API y web) + Supabase (base y fotos) | PythonAnywhere, que dejó de ofrecer MySQL gratis, y SQLite | Gratis, y usa servicios que se emplean en la industria |
| 006 · Medida de cumplimiento | Días sin alertas sobre los días del período | Alertas por persona | Se explica en una frase y es justo entre zonas que el robot visita con distinta frecuencia |
| 008 · Renders 3D y juego | Los archivos originales dentro de la web, en iframes | Reescribirlos como componentes de React | Se ven exactamente igual y se actualizan copiándolos. Desde el 20/11, el juego se edita en la web para sumarle el nombre del jugador y el ranking |
| 009 · Nombre de la empresa | IDEPP, con dos productos: Touch ID y DROID-E3D | Seguir como SMAT | Las dos empresas se unieron en una |
| 010 · Qué hace el robot ante una falta | Se detiene y da la alarma en la zona | Cortar la máquina con un relé | Cortar la energía de la máquina de un cliente necesita un electricista y es un riesgo si se hace mal; la alarma alcanza para que la persona se ponga el equipo |

### 5.3 Base de datos

Usamos 9 tablas. En la PC y en la demo local están en MySQL (MariaDB de XAMPP); en la versión de internet, en Postgres (Supabase). El mismo código funciona con los dos motores:

| Tabla | Guarda |
|---|---|
| `zonas` | Zonas de la planta, su máquina o puesto, el EPP obligatorio y su lugar en el mapa |
| `usuarios` | Empleados y encargados: rol, legajo, zona y contraseña cifrada |
| `incidencias` | Cada alerta: tipo de falta, zona, empleado, confianza, foto, estado y quién la resolvió |
| `fotos_rostro` | Fotos de la cara para el reconocimiento facial (solo con consentimiento) |
| `comentarios` | Conversación entre el encargado y el empleado sobre una alerta |
| `suscripciones_push` | Dispositivos que reciben notificaciones |
| `auditoria` | Quién hizo qué y cuándo (altas, bajas, alertas, órdenes al robot, descargas) |
| `robot` | Estado del robot: conexión, batería, zona actual y orden pendiente |
| `puntos_ruta` | Orden en que el robot recorre las zonas y cuánto espera en cada una |

### 5.4 Mapa del sitio y roles

| Quién | Pantallas |
|---|---|
| **Público** (sin cuenta) | Inicio, Cómo funciona, Juego, Planes, Nosotros, Contacto e Ingresar. En español o en inglés, con un asistente de preguntas frecuentes |
| **Empleado** (pensado para el celular) | Inicio (su zona, el EPP obligatorio, su cumplimiento y dónde está el robot), Mis alertas y Mi perfil (con sus fotos de rostro) |
| **Encargado** (celular y PC) | Panel, Incidencias, Robot, Zonas, Empleados, Reportes y Auditoría |

Cada persona ve solo lo que le corresponde: un empleado no puede entrar a las pantallas del
encargado y solo ve sus propias alertas. Esto se controla también en el backend, no solo en la web.

### 5.5 Diseño de la interfaz

- **Pensado primero para el celular:** el empleado y el encargado la usan en la planta. En el celular hay una barra de navegación abajo; en la PC, una barra lateral fija.
- **Colores con significado:** verde para «en orden» y rojo para «alerta activa». El naranja de la caja del robot (`#f7931e`) es el color de la marca, con fondo crema y la tipografía Montserrat.
- **Modo claro y oscuro** en todas las pantallas.
- **Español e inglés:** un botón ES/EN cambia el idioma de las frases principales, y la web lo recuerda.
- **Guía interactiva:** el botón «?» recorre la pantalla paso a paso y explica para qué sirve cada parte.
- **Mapa de la fábrica:** cada zona se muestra con su máquina o puesto, el EPP obligatorio, sus alertas y la posición del robot.
- **Avisos inmediatos:** cuando llega una alerta aparecen un cartel y un sonido, y llega una notificación aunque la web esté cerrada.

### 5.6 Seguridad y datos personales

- Las contraseñas se guardan **cifradas** (PBKDF2-SHA256), nunca en texto plano.
- Las sesiones usan **tokens JWT**. Si a alguien se le da de baja o se le cambia el rol, su sesión se corta al instante.
- El robot y la IA se identifican con **claves propias** (`X-API-KEY`), distintas de las de las personas.
- Las fotos de rostro y de evidencia **no son públicas**: solo se ven con una sesión iniciada.
- Antes de subir una foto de rostro hay que **dar el consentimiento** expreso (Ley 25.326). Cada persona puede borrar sus fotos cuando quiera.
- Todas las acciones importantes quedan en la **auditoría**.
- Las descargas en CSV están protegidas para que Excel no ejecute fórmulas escondidas en los datos.
- En internet, las fotos están en un almacenamiento privado (Supabase Storage) y las tablas tienen activada la seguridad por fila (RLS), para que solo el backend pueda leerlas.

---

## 6. Desarrollo (software)

### 6.1 Forma de trabajo

- **Planificación por fases:** el trabajo se dividió en fases y tareas en `src/SMAT/docs/PLAN.md`. Cada tarea se marca cuando está terminada.
- **GitHub:** repositorio `Code7C26/IDEPP` y tablero Kanban «Kanban TOUCH-ID». Cada tarea tiene un issue con su etiqueta (`smat:web`, `smat:hardware`, `smat:empresa`, `smat:profe`…). Hasta el 20/11 hubo **55 issues** de DROID-E3D (**37 cerrados**).
- **Ramas y Pull Requests:** cada socio trabaja en su rama (`SMAT-web`, `SMAT-hardware`, `SMAT-empresa`) o en una rama por tarea (por ejemplo, `SMAT-juego` o `docs-actas`), y los cambios entran a `main` solo con un Pull Request. Hasta el 20/11 se integraron **65 Pull Requests** de DROID-E3D y **157 commits**.
- **Pruebas automáticas en cada cambio:** GitHub Actions corre todas las pruebas antes de aceptar un Pull Request (ver sección 7). Hasta el 20/11 corrió **109 veces**.
- **Registro:** una bitácora semanal (`docs/BITACORA.md`) y las decisiones técnicas por escrito (`docs/decisiones/`).
- **Herramientas:** Visual Studio Code, Git y GitHub, XAMPP (MySQL) y **Claude Code**, un asistente de programación con inteligencia artificial que usamos para escribir y revisar código, pruebas y documentación. Cada cambio se revisó y se probó antes de integrarlo.

### 6.2 Etapas del desarrollo

| Fase | Fecha | Qué se hizo |
|---|---|---|
| 0 · Arranque | 05/10 | Entorno (Python, Node, MySQL, GitHub CLI), etiquetas, plantillas de issues y Pull Requests |
| 1 · Backend | 05/10 | API con Flask, base de datos, sesiones y contrato con el hardware (`API.md`) |
| 2 y 3 · Base de la web y empleado | 06/10 | React + Tailwind, modo oscuro, menú por rol y pantallas del empleado |
| 4 · Encargado | 06/10 | Mapa de la fábrica, panel, incidencias, empleados y zonas |
| 5 · Robot | 06/10 | Órdenes al robot, parada de emergencia, ruta, video en vivo y simulador del ESP32. También el corte automático de la máquina, que se sacó el 18/11 (decisión 010) |
| T · Pruebas | 07/10 | Pruebas automáticas del backend y de la web, corriendo en GitHub Actions |
| R · Rediseño | 07/10 | Estilo de aplicación profesional: barra lateral, avisos flotantes, tablas ordenables y mapa con íconos |
| 6 · IA y reconocimiento facial | 07 y 08/10 | Foto de evidencia, fotos de rostro con consentimiento y conexión con el servidor de IA de Morena |
| L · Página pública | 08/10 | Página de IDEPP con capturas reales y planes |
| 7 · Tiempo real | 08/10 | Cartel y sonido de alertas, web instalable y notificaciones push |
| 8 · Reportes | 09/10 | Gráficos, ranking de cumplimiento, descargas en CSV y PDF mensual para la ART, comentarios y auditoría |
| 9 · Pulido y publicación | 15 al 22/10 | Revisión de todas las pantallas, guía de la demo local y preparación de la versión de internet en Render + Supabase |
| M · Mejoras | 03 al 20/11 | Corrección de errores graves, demo sin hardware con un solo comando, resolver varias alertas a la vez, renders 3D y juego en la web (03/11); cambio a IDEPP (10 y 11/11); sin corte de máquina (18/11); juego con nombre del jugador y ranking, web bilingüe, guía interactiva y asistente de preguntas frecuentes (20/11) |

### 6.3 Funcionalidades principales

**Encargado** (capturas 2 a 6 del anexo):
- **Panel** con las alertas activas, la comparación con el día y la semana anterior, el mapa de la fábrica, el estado del robot y las zonas con más alertas.
- **Incidencias:** lista con filtros, foto de evidencia, resolución de alertas (de a una o varias a la vez) y comentarios con el empleado.
- **Robot:** iniciar, pausar, detener y parada de emergencia, ruta editable, video en vivo y su zona en el mapa. Sin conexión no se puede iniciar, para que nunca arranque solo al volver.
- **Zonas:** nombre, máquina o puesto, EPP obligatorio y ubicación en el mapa.
- **Empleados:** altas, bajas, cambios de zona y fotos de rostro.
- **Reportes:** alertas por día, por tipo de EPP y por zona, y ranking de cumplimiento. Se descargan en CSV y en un PDF mensual con firmas, para la ART.
- **Auditoría:** quién hizo qué y cuándo, con filtros.

**Empleado** (capturas 7 y 8 del anexo):
- **Inicio:** estado de su zona, el EPP que tiene que usar, su porcentaje de cumplimiento, su racha de días sin alertas y en qué zona está el robot.
- **Mis alertas:** su historial, con la foto de cada alerta y la posibilidad de comentar.
- **Mi perfil:** sus datos, el tema de la pantalla, sus fotos de rostro (con consentimiento) y las notificaciones.

**Público** (captura 1 del anexo): página de IDEPP que presenta el producto, cómo funciona, el juego, los planes y el contacto. Está en español y en inglés, y tiene un **asistente de preguntas frecuentes** (qué es, qué detecta, qué pasa si falta el equipo, precios, fotos de la cara y cómo pedir una demo) que responde sin inteligencia artificial ni internet.

**En todas las pantallas:** botón ES/EN para el idioma y botón «?» con la guía interactiva.

**Renders 3D y juego:** la web incluye tres páginas hechas por el equipo: «Robot DROID-E3D 3D» (el modelo del robot), «DROID-E3D en la fábrica» (una simulación del recorrido) y el juego «Patrulla DROID-E3D», donde se maneja el robot por la planta para encontrar a quien le falta su equipo de protección; pide el nombre del jugador y guarda un ranking en el navegador. Andan sin internet. Son simulaciones con operarios de ejemplo: en la aplicación llevan un cartel que lo aclara, y la posición real del robot se muestra aparte, en el mapa.

### 6.4 Integración con el hardware y la IA

- El servidor de IA de Morena (`src/SMAT/servidor_ia/`) se conectó con el backend mediante `conexion_droid.py`. Cada alerta llega a la web con la foto, el nombre del trabajador reconocido y la zona donde está el robot. Al mismo tiempo, la IA le avisa al robot, que se detiene y da la alarma.
- Las direcciones de la cámara, del robot y del backend se configuran en un archivo `.env`. Así, si cambia la red, no hace falta tocar el código.
- Para trabajar sin el hardware armamos dos simuladores: `simular_esp32.py` (un robot que recorre las zonas) y `simular_yolo.py` (envía alertas con foto). `demo_en_vivo.py` lanza los dos con un solo comando, así se puede hacer la demo completa aunque falte una pieza.
- La web muestra en qué zona está el robot a partir de lo que él informa; la posición se conoce por zona, no al centímetro. El robot actual (orugas y ESP32-S3) todavía no informa su zona a la web: la conexión escrita para el robot anterior (Pull Request borrador #96) hay que adaptarla antes de la prueba real.
- El 15/11 se probó el robot con todo junto (sección 7.5). **[COMPLETAR]** Resultado de la prueba con la web: robot conectado, órdenes desde el celular y alertas con foto (tarea 6.5, `docs/integracion/PRUEBA.md`).

### 6.5 Publicación

- **Demo en la red local:** la notebook hace de servidor y los celulares, el robot y la IA se conectan por WiFi. La guía paso a paso (IP, firewall, configuración de cada pieza y problemas comunes) está en `src/SMAT/docs/DEMO-LOCAL.md`.
- **Versión en internet:** Render sirve la API y la web en la misma dirección; Supabase guarda la base y las fotos (`docs/DESPLIEGUE.md`). El backend se adaptó para funcionar con Postgres además de MySQL. **[COMPLETAR]** Dirección final cuando se publique.

---

## 7. Pruebas

### 7.1 Pruebas automáticas

El proyecto tiene **261 pruebas automáticas** que corren solas en GitHub Actions cada vez que se propone un cambio. Si alguna falla, el cambio no se integra.

| Tipo | Cantidad | Herramienta | Qué prueban |
|---|---|---|---|
| **De la API** (backend) | 124 | pytest | Sesiones y roles, alertas, fotos y consentimiento, robot, reportes, comentarios, auditoría, notificaciones, conexión con la IA, robustez y que los renders y el juego anden sin internet. Corren dos veces: contra MySQL y contra Postgres, el motor de la versión de internet |
| **De punta a punta** (navegador real) | 137 | Playwright | Recorridos completos como lo haría una persona: entrar, ver y resolver alertas, manejar el robot, reportes, web instalable, notificaciones, el juego y su ranking, el cambio de idioma, la guía, el asistente y la revisión visual |

Las pruebas usan **bases de datos propias** (`robot_db_test` y `robot_db_e2e`): nunca tocan los datos reales.

En GitHub Actions se saltean 3 de punta a punta: dos dibujan los renders 3D, que tardan demasiado porque ese servidor no tiene placa de video, y una necesita el servicio de notificaciones de Edge. Esas se corren en una computadora con Edge y placa de video.

### 7.2 Revisión de todas las pantallas (tarea 9.1)

Una prueba recorre automáticamente las **18 pantallas** en **celular (360 px) y PC**, en **modo claro y oscuro**: son 72 combinaciones. En cada una controla que:
- no haya errores de la página,
- no aparezca scroll horizontal,
- ningún texto se salga de su tarjeta,
- el nombre del logo entre en un renglón,
- no quede un «Cargando…» trabado,
- el tema se aplique bien,
- no haya imágenes rotas.

Además, revisa que cada pantalla **avise si el servidor no responde**, en lugar de quedar en blanco (10 casos más).

### 7.3 Pruebas de seguridad y robustez

- Datos raros o mal formados (textos enormes, tipos equivocados, campos vacíos) no hacen caer el servidor: responden con un error claro.
- Un empleado no puede ver alertas de otro ni entrar a las pantallas del encargado.
- No se puede leer ningún archivo fuera de la carpeta de la web.
- Sin la clave correcta, nadie puede hacerse pasar por el robot o por la IA.

### 7.4 Errores encontrados y cómo los corregimos

| Error | Cómo se detectó | Solución |
|---|---|---|
| Los acentos se guardaban mal al cargar la base desde la consola de Windows | Al ver los nombres en la web | `SET NAMES utf8mb4` en `schema.sql` |
| Edge y Chrome se quedaban en «Activando…» al activar las notificaciones desde el Panel | Prueba de notificaciones push | La animación del mapa no dejaba terminar la suscripción: se pausa mientras tanto, con un límite de 20 s |
| Empleados y Zonas quedaban en «Cargando…» si el servidor no respondía | Revisión automática con el servidor caído | Se muestra el error y el mensaje correcto |
| En el celular, el botón para elegir la foto cortaba su texto | Capturas de la revisión visual | Botón propio que muestra el nombre del archivo |
| En la página pública, una imagen del celular se veía como una barra negra hasta cargar | Capturas de la revisión visual | Se reserva el tamaño de la imagen antes de cargarla |
| El comando para cargar la base no andaba en PowerShell | Al escribir la guía de la demo | Se usa `cmd /c` |
| Si un dato del `.env` de la IA quedaba vacío, se perdía la dirección del backend | Al revisar la configuración | Se usa el valor por defecto |
| En Postgres, las alertas cargadas con SQL directo quedaban sin estado | Al correr las pruebas contra Postgres | Se copiaron a los modelos los valores por defecto de `schema.sql` |
| PythonAnywhere dejó de ofrecer MySQL en el plan gratis | Al crear la cuenta | Se cambió a Render + Supabase (decisión 007) |
| El mapa de Zonas decía «Todo en orden» aunque hubiera alertas activas | Revisión de las pantallas | El mapa recibe las alertas y espera a tenerlas antes de dibujarse |
| Si se tocaba Iniciar con el robot desconectado, habría arrancado solo al volver, aunque fuera días después | Revisión del código | Sin conexión no se acepta Iniciar, y una orden sin tomar se descarta. Las órdenes de parada sí se guardan |
| Sin conexión, la batería se veía en verde, como si fuera un dato actual | Revisión de las pantallas | Se muestra en gris, como último dato |
| «Cumplimiento» se salía de su tarjeta en el celular | Revisión de las pantallas | Tarjeta compacta, y la prueba automática ahora busca textos desbordados |
| Sin placa de video, el render 3D dejaba lenta toda la página | GitHub Actions | En la pantalla con la parada de emergencia se carga recién al tocar un botón, y fuera de la pantalla se pausa |
| Las fuentes se pedían a Google: sin internet, la web cambiaba de letra | Prueba de los renders sin conexión | Las tipografías se guardan en la web |
| Los renders seguían mostrando que el robot para la máquina, después de la decisión 010 | Revisión contra la decisión | `copiar_renders.py` lo corrige al copiarlos, y una prueba controla que no vuelva |
| En el juego, escanear entre dos operarios daba falsa alarma aunque uno tuviera la falta | Revisión del juego | Elige a quien tiene la falta |
| Una prueba con el render 3D fallaba de a ratos | Pruebas de punta a punta en la PC | Con el 3D por software, las consultas cada 3 s no dejaban la red quieta: esas pruebas esperan lo que necesitan (el dibujo, un botón) |
| En el celular, con los botones de idioma y guía, el nombre del logo se partía en dos renglones | Capturas para este documento | Botones un poco más chicos, y la revisión automática controla el logo |

### 7.5 Prueba real con el hardware

**15/11/2026 · Primera prueba con todo junto** (Morena, con el robot armado): pantalla, alarma, joystick en el celular, cámara e IA.

- **Resultado:** cuando la IA ve a alguien sin casco, el robot frena, muestra el signo de peligro y suena durante 10 segundos.
- **Problemas que aparecieron y cómo se resolvieron:** la alerta tardaba hasta 4 s (ahora 0,1 s); la cámara se recalentaba (se limitó a 5 fotos por segundo); la IA guardaba una sola falta (ahora guarda cada una).
- **Pendiente:** el modelo de IA detecta bien solo el casco (entre 40 y 60 % de confianza): se están sacando fotos para reentrenarlo.

**[COMPLETAR]** con la planilla de `docs/integracion/PRUEBA.md` el día de la prueba con la web: robot conectado (estado, órdenes y parada de emergencia desde el celular) y cámara con IA (detección, reconocimiento y alerta con foto en la web). Fecha, participantes y resultados.

### 7.6 Pruebas con usuarios

**Testing cruzado (01/12/2026), con el equipo de Touch ID.** Las dos partes de IDEPP probaron el producto de la otra y se devolvieron lo que encontraron, con la misma escala de severidad y un issue por falla (etiqueta `testing-cruzado`).

**Touch ID probó DROID-E3D.** Sol recorrió los 36 casos del guion en la PC y en el celular, como encargada y como empleada, con los datos de ejemplo. 32 salieron bien a la primera y 4 tuvieron fallas, todas de comprensión y ninguna grave:

| Falla | Severidad | Solución |
|---|---|---|
| El asistente respondía «¿Qué EPP controla el robot?» con la respuesta de «¿Qué es DROID-E3D?» | Media | Se ajustaron las palabras con las que elige la respuesta |
| La Auditoría mostraba códigos internos («sin_chaleco») y en inglés quedaba en castellano | Baja | La pantalla muestra el nombre («Sin chaleco») y se tradujeron todos los detalles |
| En inglés, las horas decían «p. m.» | Baja | Pasan a «PM» |
| La ruta del robot aceptaba la misma zona dos veces seguidas | Baja | Avisa y no deja guardar |

Las cuatro se corrigieron el mismo día, Sol las volvió a probar y quedaron con una prueba automática. Sigue el arranque lento de la web gratuita (BUG-01): se abre unos minutos antes de cada demo. **Devolución:** puntajes de 4 y 5 sobre 5; lo más claro fue el mapa de la fábrica y la vista del empleado en el celular, y en menos de un minuto encontró las alertas de hoy de una zona sin ayuda.

**DROID-E3D probó Touch ID.** Sin el equipo armado, compilamos su firmware para la placa y lo ejecutamos sin cambios en un simulador (pantalla, teclado y sensor de mentira), y corrimos su programa de la notebook con lo que el equipo manda por el cable. De 25 casos, 14 salieron bien: marca con huella, pasa al PIN cuando el sensor falla y protege el alta con un PIN de encargado. Encontramos 9 fallas (1 crítica, 3 altas, 3 medias y 2 bajas); la más grave es que la notebook no anota ninguna marca porque equipo y programa no usan el mismo formato ni la misma velocidad. También que el manual describe otra versión del equipo, que el alta borra una huella ya cargada sin avisar y que los PIN están escritos en el código público.

Los informes completos están en el repositorio: `docs/SMAT/documentacion-final/TESTING-CRUZADO.md` y `TESTING-CRUZADO-TOUCH-ID.md`.

---

## 11. Anexos · Capturas

### 11.1 Capturas de la aplicación

Están en la carpeta `capturas/`, junto a este archivo. Se sacaron el 20/11/2026 con `src/SMAT/tests/e2e/test_capturas_documento.py`, con **datos de prueba**: los empleados son ficticios y no aparecen fotos de personas reales.

| N.º | Archivo | Qué muestra |
|---|---|---|
| 1 | `01-pagina-publica.png` | Página pública de IDEPP (PC), con la simulación del robot en la fábrica |
| 2 | `02-panel-encargado.png` | Panel del encargado: indicadores, mapa de la fábrica, robot y zonas con más alertas |
| 3 | `03-incidencias.png` | Lista de incidencias con filtros |
| 4 | `04-control-robot.png` | Control del robot: video, órdenes, ruta y su zona en el mapa |
| 5 | `05-reportes.png` | Reportes: gráficos y ranking de cumplimiento |
| 6 | `06-zonas-modo-oscuro.png` | Zonas de la planta, en modo oscuro |
| 7 | `07-empleado-celular.png` | Inicio del empleado en el celular |
| 8 | `08-mis-alertas-celular-oscuro.png` | Mis alertas en el celular, en modo oscuro |

### 11.2 Capturas de GitHub

**[COMPLETAR]** Hay que sacarlas a mano desde el navegador (con la sesión de GitHub iniciada):

| Qué | Dónde |
|---|---|
| Tablero Kanban con las tareas | https://github.com/orgs/Code7C26/projects/36 |
| Pull Requests integrados | https://github.com/Code7C26/IDEPP/pulls?q=is%3Apr+is%3Amerged+head%3ASMAT |
| Pruebas automáticas en verde | https://github.com/Code7C26/IDEPP/actions/workflows/smat-ci.yml |
| Issues de IDEPP | https://github.com/Code7C26/IDEPP/issues?q=label%3Asmat%3Aweb |
| Historial de commits | https://github.com/Code7C26/IDEPP/commits/main/src/SMAT |
