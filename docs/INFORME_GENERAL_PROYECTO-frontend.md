# Informe general del proyecto Cine Paradiso Web

## 1. Resumen ejecutivo

**Cine Paradiso Web** es la interfaz web de un sistema de cine. Permite que una persona consulte la cartelera, elija una función y sus butacas, agregue productos de Candy o estacionamiento, revise el total, simule un pago y obtenga sus entradas. Además, incluye un panel de administración para gestionar películas, funciones, salas y servicios, consultar estadísticas y validar entradas.

Este repositorio contiene el **frontend web**, desarrollado con Flask. No contiene la base de datos ni la implementación de las reglas de negocio persistentes: Flask consume una **API REST externa** mediante HTTP. Por eso, el backend es la fuente de verdad para usuarios, películas, funciones, reservas, compras, disponibilidad y entradas.

La aplicación utiliza principalmente **renderizado del lado del servidor**: Flask consulta la API, prepara los datos y genera HTML con Jinja. JavaScript se usa solamente donde aporta comportamiento dinámico, por ejemplo para actualizar butacas, mostrar temporizadores, consultar el estado de un pago y manejar diálogos.

## 2. Objetivo y actores

El objetivo funcional es cubrir el recorrido completo de una compra de cine y parte de la operación interna del establecimiento.

### Actores

- **Visitante:** puede consultar cartelera, películas, funciones, Candy, sucursales y páginas informativas.
- **Cliente autenticado:** además puede retener butacas, comprar, consultar sus compras y cancelar una compra cuando el backend lo permite.
- **Administrador:** gestiona el catálogo y la operación del cine, ve estadísticas y valida entradas.
- **API backend:** autentica, autoriza, persiste datos y aplica las reglas de negocio.
- **Catálogo externo:** se accede indirectamente a través del backend para buscar películas que se incorporarán al sistema.
- **Pasarela de pago simulada:** representa la aprobación o cancelación de un pago sin efectuar cargos reales.

## 3. Alcance funcional

### Área pública y de clientes

- Registro, inicio y cierre de sesión.
- Perfil del usuario.
- Cartelera con filtros por sede, formato, idioma y categoría.
- Detalle de película y funciones disponibles durante los próximos siete días.
- Selección de butacas con actualización periódica de disponibilidad.
- Retención temporal de butacas durante cinco minutos.
- Selección opcional de productos de Candy y estacionamiento.
- Resumen y cálculo del total de la compra.
- Inicio y resolución de un pago ficticio.
- Confirmación de compra y visualización de entradas con código QR.
- Historial de compras y solicitud de cancelación.
- Recuperación de una reserva o pago activo al volver a la cartelera.

### Área administrativa

- Alta, edición, búsqueda y desactivación de películas.
- Consulta de un catálogo externo e incorporación de películas.
- Alta y modificación de funciones; publicación o cancelación de su estado.
- Alta y consulta de salas.
- Alta, edición, borrado y activación/desactivación de servicios.
- Estadísticas de ventas y ocupación.
- Validación de una entrada mediante código QR e identificador de función.

## 4. Tecnologías utilizadas y por qué

| Tecnología | Uso en el proyecto | Motivo de uso |
|---|---|---|
| Python 3.12 | Lenguaje principal | Sintaxis clara, buen ecosistema web y adecuada velocidad de desarrollo. |
| Flask | Servidor web y rutas | Es liviano y permite organizar una aplicación pequeña o mediana sin imponer una estructura compleja. |
| Blueprints de Flask | Separación de rutas de cliente, autenticación y administración | Reduce el acoplamiento y facilita ubicar cada responsabilidad. |
| Jinja | Generación de HTML | Permite renderizar vistas en el servidor, reutilizar una plantilla base y escapar contenido por defecto. |
| Requests | Comunicación servidor a servidor con la API | Centraliza las llamadas HTTP y permite enviar JSON, parámetros, JWT y claves de idempotencia. |
| HTML5 y CSS propio | Estructura y presentación | Evita depender de un framework visual y permite adaptar la identidad del cine. |
| JavaScript sin framework | Polling, temporizadores, modales y pequeñas interacciones | La mayor parte de la aplicación no necesita una SPA; se mantiene pequeño el código del navegador. |
| Sesiones de Flask | Estado de navegación y autenticación | Conservan el token, el usuario y el contexto temporal del checkout entre solicitudes. |
| `python-dotenv` | Variables locales desde `.env` | Separa configuración y secretos del código fuente. |
| `zoneinfo` y `tzdata` | Horarios de funciones | Permiten emitir fechas con la zona `America/Argentina/Buenos_Aires`. |
| Gunicorn | Servidor de producción | Es más adecuado para producción que el servidor de desarrollo de Flask. |
| Docker | Empaquetado reproducible | Define Python 3.12, instala dependencias y ejecuta la aplicación como usuario no privilegiado. |
| Pytest | Pruebas automatizadas | Verifica rutas, HTML, sesiones y contratos con la API mediante mocks. |
| Vercel | Opción adicional de despliegue | `pyproject.toml` declara `run:app` como punto de entrada. |

No se utiliza React, Vue, Angular, ORM ni una base de datos en este repositorio. Tampoco se llama normalmente a la API de negocio desde el navegador: Flask actúa como intermediario.

## 5. Arquitectura

La solución puede describirse como un **frontend renderizado en servidor con una capa BFF** (*Backend for Frontend*):

```text
Navegador
   │  HTTP: páginas, formularios y algunos sondeos AJAX
   ▼
Flask Web — puerto 5001
   ├── routes/auth.py       autenticación y perfil
   ├── routes/cliente.py    cartelera, reserva, pago y postventa
   ├── routes/admin.py      backoffice
   ├── templates/           HTML Jinja
   ├── static/              CSS, JavaScript e imágenes
   └── services/api_client.py
             │  HTTP/JSON + Bearer token
             ▼
API REST — por defecto, puerto 5000
   └── persistencia, autorización y reglas de negocio
```

### Capas y archivos principales

- `run.py`: crea la aplicación y expone el objeto `app`.
- `app/__init__.py`: implementa el patrón **Application Factory**, carga configuración y registra los blueprints.
- `app/config.py`: obtiene `DEBUG`, `SECRET_KEY` y `API_BASE_URL` desde el entorno.
- `app/services/api_client.py`: construye la URL del backend, fija un timeout de diez segundos y ofrece funciones GET, POST, PATCH y DELETE.
- `app/routes/`: funciona como controlador y adaptador entre formularios/plantillas y contratos JSON.
- `app/templates/`: vistas Jinja organizadas por autenticación, cliente y administrador.
- `app/static/`: presentación y comportamiento del navegador.
- `tests/`: pruebas de integración liviana de las rutas, reemplazando la API real por mocks.

### Responsabilidad de cada lado

**Flask Web:** navegación, formularios, adaptación de datos, mensajes al usuario, renderizado y estado temporal de interfaz.

**API backend:** identidad, permisos definitivos, disponibilidad real, bloqueo concurrente de butacas, vencimiento de reservas, persistencia, cálculo/confirmación de compras y emisión/validación de entradas.

Esta separación permite cambiar la interfaz sin modificar la lógica central y reutilizar la misma API desde otros clientes. Como costo, el frontend depende de la disponibilidad y del contrato de la API.

### Patrones y criterios de diseño reconocibles

- **MVC adaptado:** las rutas actúan como controladores, Jinja como vista y la API remota ocupa el lugar del modelo/fuente de datos.
- **BFF:** Flask ofrece al navegador rutas y datos pensados específicamente para esta interfaz, ocultando la URL y detalles internos de la API.
- **Application Factory:** `create_app()` concentra la construcción y configuración de Flask, lo que facilita pruebas y diferentes entornos.
- **Blueprints:** agrupan casos de uso por responsabilidad funcional.
- **Adapter/Facade:** `api_client.py` ofrece una interfaz pequeña y uniforme sobre Requests.
- **Decorator:** `admin_required` encapsula el control de acceso común al panel.
- **Post/Redirect/Get:** después de varias operaciones POST se redirige, reduciendo reenvíos accidentales del formulario.
- **Fuente única de verdad:** la sesión recuerda navegación, pero cada estado crítico se vuelve a validar en la API.

### Modelo de dominio conceptual

Aunque las clases y tablas pertenecen al backend, los contratos permiten reconocer estas entidades y relaciones:

```text
Local 1 ── N Sala 1 ── N Butaca
                   │
Película 1 ── N Función ── N Reserva
   │                 │            │
   N                 │            ├── butacas retenidas
Categoría            │            └── vencimiento/estado
                     │
Usuario 1 ── N Compra ── N Entrada ── 1 Butaca
                 │             └── código QR
                 └── N detalles de Servicio
```

Una compra nace de una reserva confirmada. La función vincula película, sala, fecha, formato, idioma y precio. Cada entrada emitida identifica una butaca y contiene un código QR único.

## 6. Flujo principal de compra

```text
Cartelera
  → Detalle de película
  → Elección de función
  → Selección de butacas
  → Reserva temporal
  → Candy / estacionamiento
  → Resumen
  → Pago pendiente
  ├─ aprobado  → compra confirmada → entradas/QR
  └─ cancelado o vencido → liberación de butacas
```

### Paso a paso

1. **Cartelera:** Flask solicita `GET /cartelera`, aplica los filtros enviados en la URL y renderiza las películas.
2. **Detalle:** solicita `GET /cartelera/{pelicula_id}` y muestra funciones publicadas. El frontend limita la vista a los próximos siete días.
3. **Butacas:** obtiene el contexto de la función, la película y `GET /funciones/{id}/butacas`. Agrupa las butacas por fila para dibujar el mapa.
4. **Actualización visual:** el navegador consulta cada ocho segundos una ruta de Flask, que a su vez consulta al backend. Esto mantiene la vista razonablemente actualizada.
5. **Retención:** al continuar, Flask exige sesión y envía `POST /funciones/{id}/reservas` con los identificadores de butaca. La API decide si todavía están disponibles.
6. **Servicios:** se consulta `GET /servicios`. Candy es opcional; el estacionamiento se trata por separado y se valida contra su disponibilidad.
7. **Resumen:** Flask vuelve a consultar la reserva y los precios actuales, calcula subtotales y genera un `checkout_id` aleatorio.
8. **Inicio del pago:** envía `POST /reservas/{id}/pagos`, el JWT y el encabezado `Idempotency-Key`. La respuesta normal deja la reserva en `pago_en_proceso`.
9. **Pago simulado:** el usuario elige aprobar o cancelar. Se llama a `POST /reservas/{id}/pagos/simular`.
10. **Confirmación:** si se aprueba, el backend crea la compra y las entradas. Flask recupera `GET /compras/{id}` y muestra el comprobante y los QR.

### Estados conceptuales de una reserva

```text
retenida ──→ pago_en_proceso ──→ vendida
   │                 │
   ├─ vence          ├─ vence
   └─ se cancela     └─ pago_rechazado/cancelado
          └──────────────→ butacas disponibles nuevamente
```

El backend es la autoridad sobre estos estados. El temporizador del navegador solo informa; no decide si una reserva sigue vigente.

## 7. Concurrencia, vencimientos e idempotencia

Este es uno de los aspectos más importantes para explicar en una defensa:

- La disponibilidad mostrada puede quedar obsoleta entre dos actualizaciones. Por eso la reserva se valida otra vez en el backend.
- Si otra persona retuvo la misma butaca, la API puede responder `409 Conflict`; el usuario debe elegir nuevamente.
- La reserva dura cinco minutos y la fecha de vencimiento la calcula el backend.
- Un `410 Gone` representa una reserva o pago vencido.
- Las pantallas de compra envían `Cache-Control: no-store` para evitar restaurar un checkout viejo desde la caché del navegador.
- `checkout_id` evita confirmar dos veces el mismo formulario dentro de la sesión.
- `Idempotency-Key` permite que el backend reconozca reintentos del mismo inicio de pago.
- La pantalla de pago consulta su estado cada cinco segundos y el mapa de butacas cada ocho segundos.
- Si existe una reserva activa, la cartelera ofrece “Continuar con la compra”.

En síntesis: **el polling mejora la experiencia, pero la consistencia se garantiza en el backend**.

## 8. Autenticación, autorización y sesión

1. El formulario envía email y contraseña a Flask.
2. Flask llama a `POST /auth/login`.
3. La API devuelve un token y los datos del usuario.
4. Flask guarda `access_token` y `usuario` en la sesión.
5. En operaciones protegidas, reenvía el token como `Authorization: Bearer ...`.
6. Según el rol, redirige al área de cliente o administración.

El decorador `admin_required` comprueba que haya token y que el usuario de sesión tenga rol `administrador`. La API debe volver a autorizar cada operación; nunca se debe depender únicamente de ocultar enlaces o de una validación del frontend.

### Datos temporales de sesión

- `access_token`: credencial recibida de la API.
- `usuario`: nombre, rol y otros datos básicos.
- `reserva_activa`: identificador y etapa para reanudar el checkout.
- `checkout_id`: identificador de una confirmación de resumen.
- `ultimo_pago`: evita reiniciar el mismo pago.
- `ultima_compra`: evita recrear una compra al volver atrás.
- `servicios_preseleccionados`: conserva Candy elegido antes de seleccionar una función.

Flask usa por defecto una cookie de sesión **firmada, no cifrada**. La firma impide modificarla sin conocer `SECRET_KEY`, pero su contenido no debe considerarse secreto. En una versión productiva sería preferible guardar la sesión del lado servidor, especialmente porque contiene el JWT.

## 9. Flujos administrativos

### Películas

El administrador puede buscar películas propias, incluir inactivas, consultar un catálogo externo, precargar sus datos, crear, editar o desactivar. El frontend valida tipos básicos y la API valida definitivamente el contrato y las reglas.

### Funciones

El formulario combina película, sala, fecha, horario, precio, formato e idioma. Flask convierte la fecha a ISO 8601 con zona horaria argentina. Una función puede crearse, editarse, publicarse como `programada` o cancelarse.

### Salas y servicios

Las salas se crean indicando sede, nombre, filas y butacas por fila. Los servicios admiten alta, edición, borrado y cambio de estado. Candy y estacionamiento utilizan este catálogo.

### Estadísticas

Se consume `GET /admin/estadisticas` y se presentan ventas por género, ocupación por película y función, franjas horarias y cancelaciones. Parte de la sección de cancelaciones todavía usa contenido demostrativo en la plantilla.

### Validación de entradas

El administrador ingresa el QR y el ID de función. Flask valida el formato mínimo y llama a `POST /admin/entradas/validar`. La API comprueba existencia, función y estado de uso de la entrada.

## 10. Contratos HTTP más importantes

| Área | Endpoints consumidos |
|---|---|
| Autenticación | `/auth/login`, `/auth/register`, `/auth/perfil` |
| Cartelera | `/cartelera`, `/cartelera/{pelicula_id}`, `/peliculas/{id}` |
| Funciones y butacas | `/funciones`, `/funciones/{id}`, `/funciones/{id}/butacas` |
| Reservas | `/funciones/{id}/reservas`, `/reservas/activa`, `/reservas/{id}` |
| Pagos | `/reservas/{id}/pagos`, `/reservas/{id}/pagos/simular` |
| Compras y entradas | `/compras`, `/compras/{id}`, `/entradas/{id}` |
| Servicios | `/servicios`, `/servicios/{id}` |
| Administración | `/admin/peliculas`, `/admin/peliculas/externas`, `/admin/estadisticas`, `/admin/entradas/validar` |

Los métodos expresan la intención: GET consulta, POST crea o ejecuta una acción, PATCH modifica parcialmente y DELETE cancela/elimina.

## 11. Manejo de errores

Las rutas contemplan errores de red, JSON inválido y respuestas HTTP relevantes:

- `401 Unauthorized`: se limpia la sesión y se solicita iniciar sesión de nuevo.
- `403 Forbidden`: operación no permitida.
- `404 Not Found`: película, función, reserva o entrada inexistente.
- `409 Conflict`: recurso que cambió concurrentemente, especialmente una butaca.
- `410 Gone`: reserva o pago vencido.
- `5xx`: problema de la API; se muestra un mensaje general y se registra el error.

El timeout de diez segundos evita que una llamada a la API deje una solicitud web esperando indefinidamente. Las funciones `_mensaje_error_api` y `obtener_errores_api` adaptan el contrato de errores del backend a mensajes legibles.

## 12. Pruebas y calidad

El repositorio contiene **45 pruebas** distribuidas principalmente en:

- construcción de URLs del cliente HTTP;
- carga y acciones sobre películas administrativas;
- renderizado de páginas;
- selección y concurrencia de butacas;
- autenticación y sesión;
- Candy, estacionamiento y totales;
- prevención de compras duplicadas;
- pago simulado, vencimiento, cancelación y confirmación.

Las pruebas utilizan el cliente de Flask y reemplazan las llamadas HTTP por mocks. Esto las hace rápidas y evita depender de una API real, aunque no reemplaza pruebas de integración entre frontend y backend ni pruebas end-to-end en navegador.

Al relevar el proyecto, el código compiló correctamente con Python 3.12. La suite no pudo ejecutarse en el entorno inspeccionado porque `pytest` no estaba instalado, aunque sí figura en `requirements.txt` y `pyproject.toml`.

## 13. Despliegue y configuración

Variables esperadas:

- `FLASK_DEBUG`: activa o desactiva el modo de depuración.
- `SECRET_KEY`: firma la sesión; debe ser larga, aleatoria y privada.
- `API_BASE_URL`: URL del backend, por defecto `http://127.0.0.1:5000`.

En desarrollo se ejecuta `python run.py` y se abre el puerto 5001. En Docker se instala `requirements.txt`, se crea un usuario no privilegiado y Gunicorn publica `run:app` en `0.0.0.0:5001`.

## 14. Estado actual y limitaciones

### Aspectos sólidos

- Separación clara entre autenticación, cliente y administración.
- API centralizada y timeout definido.
- Backend tratado como fuente de verdad.
- Manejo explícito de conflictos y vencimientos.
- Reanudación de reservas activas.
- Idempotencia para disminuir compras duplicadas.
- Renderizado accesible con etiquetas semánticas y mensajes de estado.
- Cobertura de pruebas sobre los recorridos críticos.
- Contenedor ejecutado sin privilegios de root.

### Funciones parciales o demostrativas

- La pasarela de pago es intencionalmente ficticia.
- Las sucursales están definidas en memoria porque no existe aún un endpoint público acordado.
- “Mis entradas”, “Películas vistas” y configuración de perfil son principalmente vistas incompletas o estáticas.
- Parte de estadísticas y algunos controles visuales de Candy todavía son de maqueta.
- La lista local de sedes usada como filtro también está codificada en el frontend.

### Riesgos y mejoras recomendadas

1. **Eliminar el registro de contraseñas en consola** de `login.js` y `registro.js`.
2. **Agregar protección CSRF** a los formularios que modifican estado.
3. **Eliminar el cierre de sesión por GET** y conservar solamente POST.
4. **Usar sesiones del lado servidor** para no colocar el JWT en la cookie firmada del navegador.
5. **Aplicar `admin_required` también a las rutas POST de películas** como defensa en profundidad, aunque la API igualmente debe autorizar.
6. **Validar al iniciar que `SECRET_KEY` exista** y mantener `DEBUG=false` en producción.
7. **Unificar sedes y sucursales con datos de la API**, evitando listas duplicadas y nombres inconsistentes.
8. **Completar vistas estáticas y estadísticas demostrativas**.
9. **Agregar pruebas integradas y end-to-end** para verificar el contrato real, cookies, navegación y concurrencia.
10. **Mejorar consistencia del manejo de errores** en salas y servicios, donde hoy se pierden algunos mensajes específicos.

## 15. Decisiones que conviene defender oralmente

- **¿Por qué Flask y no una SPA?** Porque predomina el contenido generado desde formularios y API; el SSR reduce complejidad y JavaScript sin impedir interacciones puntuales.
- **¿Por qué una API separada?** Centraliza reglas y persistencia, permite otros clientes y evita que la interfaz sea la autoridad del negocio.
- **¿Por qué actualizar butacas si igual se validan al reservar?** El sondeo mejora la experiencia; la validación atómica del backend resuelve la concurrencia real.
- **¿Por qué retener butacas?** Evita vender una misma butaca mientras el cliente completa los pasos restantes, sin bloquearla indefinidamente.
- **¿Por qué idempotencia?** Un doble clic, reintento de red o formulario reenviado no debería generar dos pagos o compras.
- **¿Por qué `no-store`?** Un checkout restaurado desde caché puede mostrar una reserva vencida o ya vendida.
- **¿Dónde está la seguridad real?** En la autorización del backend. Las verificaciones de Flask mejoran navegación y defensa en profundidad, pero no sustituyen al backend.
- **¿Qué parte es simulada?** La decisión de pago. Reservas, estados y compras igualmente se modelan como un flujo real para poder reemplazar luego la simulación por una pasarela.

## 16. Guion breve para presentar el proyecto

> Cine Paradiso Web es el frontend en Flask de un sistema de gestión y venta de entradas de cine. Está organizado en tres blueprints: autenticación, cliente y administración. Renderiza HTML con Jinja y consume una API REST mediante Requests; por lo tanto, la base de datos y las reglas definitivas viven en el backend. El flujo principal va desde cartelera y selección de función hasta la retención de butacas, Candy, resumen, pago simulado y emisión de entradas. Los problemas críticos de concurrencia se resuelven considerando al backend como fuente de verdad, usando reservas temporales, conflictos HTTP, vencimientos e idempotencia. El panel administrativo permite operar películas, funciones, salas y servicios, consultar estadísticas y validar QR. La aplicación se puede ejecutar con Gunicorn dentro de Docker y cuenta con pruebas Pytest de los recorridos más importantes.

