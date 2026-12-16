# Inventario técnico de modulo_noticias

**Versión 1.0 · Levantamiento: 16/12/2026 · Responsable: Juan Manuel Arenas Perdomo**

Documento de inventario técnico y documental de **modulo_noticias**, API de gestión y publicación de noticias institucionales de la Universidad Simón Bolívar (backend FastAPI). Sigue la estructura de la plantilla institucional (capítulos I a VIII) y añade anexos técnicos (A a E).

**Convenciones de marcado.** Sin marca: dato comprobado en el código, en los archivos del repositorio o por ejecución (se cita `ruta:línea` relativa a la raíz del proyecto). `(inf)`: inferencia razonada, no comprobada directamente. **PENDIENTE DE VALIDACIÓN**: dato que no se puede verificar desde el repositorio y requiere confirmación del responsable. Este documento no contiene valores de credenciales, tokens, cadenas de conexión ni datos personales: solo nombres de variables y ubicaciones.

## Tabla de contenido

- [I. Información general y datos del responsable](#i-información-general-y-datos-del-responsable)
- [II. Productos y servicios](#ii-productos-y-servicios)
- [III. Componentes operativos](#iii-componentes-operativos)
- [IV. Recursos tecnológicos y ambientes](#iv-recursos-tecnológicos-y-ambientes)
- [V. Bases de datos](#v-bases-de-datos)
- [VI. Estructura documental](#vi-estructura-documental)
- [VII. Accesos, roles y contactos](#vii-accesos-roles-y-contactos)
- [VIII. Elementos complementarios](#viii-elementos-complementarios)
- [Anexo A. Catálogo de endpoints (88)](#anexo-a-catálogo-de-endpoints-88)
- [Anexo B. Dependencias y versiones](#anexo-b-dependencias-y-versiones)
- [Anexo C. Pruebas y calidad](#anexo-c-pruebas-y-calidad)
- [Anexo D. Matriz de riesgos](#anexo-d-matriz-de-riesgos)
- [Anexo E. Continuidad operativa](#anexo-e-continuidad-operativa)
- [Pendientes de validación](#pendientes-de-validación)
- [Cobertura del inventario por capítulo](#cobertura-del-inventario-por-capítulo)
- [Fuentes](#fuentes)

---

## I. Información general y datos del responsable

### I.1 Datos del responsable

| Campo | Valor |
|---|---|
| Nombre del integrante del equipo | Juan Manuel Arenas Perdomo |
| Cargo / rol funcional | Profesional Junior de Investigación y Gestor de Metri-K |
| Área / dependencia interna | Vicerrectoría de Investigación, Extensión e Innovación, Universidad Simón Bolívar |
| Líder de área / supervisor directo | **PENDIENTE DE VALIDACIÓN** (no suministrado) |
| Fecha de diligenciamiento | 16/12/2026 |

### I.2 Descripción del proyecto

- **Nombre:** modulo_noticias (carpeta local `C:\Users\juan.arenas1\Desktop\modulo_noticias`). Título OpenAPI: «Noticias institucionales» (`app/main.py:20`).
- **Propósito (docstrings del código):** API para publicar noticias científicas con flujo editorial por estados, control de acceso por roles con alcance por dependencia (IAM), analítica de lecturas sin datos personales, consentimiento de cookies y dependencias institucionales (facultades, centros, programas) sincronizadas desde Metri-K. El frontend asociado se denomina «CRIS-UNISIMON» (comentario de `FRONTEND_URL` en `.env.example`); no está en este repositorio.
- **Usuarios:** lectores del portal público; editores, revisores, publicadores y administradores internos; lectores que envían eventos de analítica (`app/modules/analytics/presentation/routes.py:1-11`).
- **Estado:** funcional y con pruebas automáticas (128 casos pasan, ver Anexo C); sin pasos de despliegue documentados, sin README en la raíz, sin Dockerfile ni CI.
- **Repositorio:** remoto GitHub `JuanArenas2002/modulo_noticias`; rama única `main`; 2 commits (`0f27d58` del 18/11/2026 y `4921821` del 24/11/2026); un solo autor; 195 archivos rastreados; árbol limpio al levantamiento. `.env` y `news.db` están ignorados por git (`.gitignore:1` y `.gitignore:4`); `data/` y `.venv/` también (`.gitignore:6` y `:2`).
- **Pendientes explícitos en el código:** validación en PostgreSQL sin `TEST_DATABASE_URL` (`tests/postgres/test_postgres.py:9`); revisión jurídica de los textos de políticas versión 1 (docstring de `migrations/versions/0008_privacidad_consentimiento.py`); configuración completa de Microsoft (secreto y URL de retorno, comentarios de `.env.example`). No hay marcadores TODO/FIXME. Hay marcadores `ponytail:` (atajos deliberados, ver VIII.8).

### I.3 Métricas del levantamiento

| Métrica | Valor |
|---|---|
| Endpoints HTTP | 88 (auth 13, administración IAM 34, analítica 5, catálogos 5, noticias 15 incluida la de media, organización 5, privacidad 11), más `/docs` y `/openapi.json` automáticos de FastAPI (inf: no desactivados) |
| Tablas ORM | 37 (IAM 14, noticias 14, organización 4, analítica 2, privacidad 3) |
| Migraciones Alembic | 11 (0001 a 0011) |
| Pruebas | 114 funciones `test_*` (106 sin las de PostgreSQL); 128 casos ejecutados pasaron |
| Diagramas PlantUML | 10 (`uses_case/`) |
| Archivos del proyecto (sin `.venv`, `.git` ni `__pycache__`) | 197 |

### I.4 Método y evidencia

Levantamiento por lectura del código y de los archivos del repositorio el 16/12/2026, más una ejecución de las pruebas automáticas (Anexo C). No se ejecutó la aplicación, Alembic ni scripts del proyecto, no se leyeron valores del archivo `.env` y de `news.db` solo se consultó el esquema y los conteos en modo de solo lectura.

---

## II. Productos y servicios

La API expone 88 endpoints agrupados en ocho productos o servicios. Para todos: **frecuencia** = a demanda mientras el proceso `uvicorn` esté en ejecución (no hay cron, scheduler ni colas; las vigencias y la publicación programada se resuelven en cada consulta, `app/modules/news/presentation/routes/news_routes.py:100-103`). Los **tiempos** solo se citan cuando hay evidencia en el código; no se midió el tiempo de respuesta de ningún endpoint (la prueba de carga k6 existe en `tests/load/k6_lecturas.js` pero no se ejecutó).

### II.1 API de noticias (14 endpoints en `/api/news`)

- **Qué ofrece:** crear, listar, consultar, actualizar y archivar noticias; flujo editorial por estados (borrador, en revisión, aprobada, rechazada, programada, publicada, archivada) con permiso exigido por transición; destacadas; historial; subida de imagen principal y de contenido. Fuente: `app/modules/news/presentation/routes/news_routes.py:47-156`.
- **Frecuencia / tiempos:** a demanda.
- **Riesgos:** límite de imagen verificado solo con `Content-Length` antes de leer el cuerpo (`news_routes.py:117,133`); la lectura pública depende de que `start_at` y `end_at` se evalúen en cada consulta (sin tarea programada).
- **Controles existentes:** HTML del contenido saneado con `nh3` (`app/modules/news/application/validators/news_validators.py:4,14-15`); permisos por transición definidos en la tabla `news_status_transitions` (columna `required_permission`); historial de cambios de estado en `news_history`; restricción de vigencia `end_at >= start_at`; eliminación lógica (archivado).
- **Consideraciones:** `PATCH /api/news/{news_id}` exige `news.view` en la ruta y, dentro del caso de uso, `news.update` (borrador o rechazada) o `news.curate` (revisada o publicada) sobre todas las dependencias de la noticia (`app/modules/news/application/use_cases/update_news.py:40,47`).

### II.2 IAM y administración (34 endpoints en `/api`)

- **Qué ofrece:** gestión de usuarios (alta con contraseña temporal, edición, activación, desactivación, bloqueo, eliminación lógica, sesiones, identidades Microsoft), roles, permisos, asignaciones de rol con alcance y auditoría de solo lectura. Fuente: `app/modules/iam/presentation/routes/admin_routes.py:63-246`.
- **Frecuencia / tiempos:** a demanda; las listas están paginadas (`Page[...]`).
- **Riesgos:** los permisos de varios endpoints se dedujeron del nombre del caso de uso y están marcados `(inf)` en el Anexo A; `super_admin` recibe todos los permisos por datos, no por comodín en código.
- **Controles existentes:** sesión con CSRF obligatorio en métodos no seguros (`app/modules/iam/presentation/routes/dependencies.py:24,38-45`); permiso fino validado en cada caso de uso (`manage_users.py`, `manage_access.py`); no se puede quitar el permiso `permissions.manage` al último propietario (`app/modules/iam/application/use_cases/administration/base.py:11,38`); auditoría de solo agregar con trigger en PostgreSQL (migración 0001); baja lógica de usuarios y roles.
- **Consideraciones:** la contraseña temporal obliga a cambiarla antes de otra operación (`must_change`); el alta por administrador no verifica el correo (`manage_users.py:109`, marcador `ponytail`).

### II.3 Autenticación (13 endpoints en `/api/auth`)

- **Qué ofrece:** inicio y cierre de sesión con contraseña, inicio con Microsoft Entra ID (OIDC), renovación de sesión, invitación, verificación de correo, recuperación y cambio de contraseña (`app/modules/iam/presentation/routes/auth_routes.py:52-147`).
- **Frecuencia / tiempos:** a demanda. Tiempos con evidencia: inactividad de sesión 60 min y duración absoluta 12 h (`app/shared/config.py:123-124`); bloqueo de 15 min tras 5 fallos (`config.py:127-128`); tokens de un solo uso: verificación 24 h, recuperación 30 min, invitación 72 h (`config.py:131-133`); tiempo de espera de Entra 15 s (`entra_oidc_client.py:25,42`).
- **Riesgos:** con Microsoft sin configurar por completo el inicio responde 404; `SECRET_KEY` es aleatoria por proceso fuera de producción (`config.py:111`), de modo que los estados OAuth no sobreviven a un reinicio.
- **Controles existentes:** contraseñas con Argon2id (`argon2_password_hasher.py`), longitud 12 a 128; del token de sesión solo se guarda el SHA-256; rotación de token con detección de reutilización (`previous_token_hash`); respuesta genérica en recuperación de contraseña; validación del `id_token` (RS256, JWKS, audiencia, emisor y nonce); la identidad federada se resuelve por (proveedor, `tid`, `oid`) y nunca por correo; límite de intentos por IP; en `staging` o `production` la aplicación no arranca si la configuración es insegura (`config.py:148-158`).
- **Consideraciones:** cookies `__Host-session` y `__Host-csrf` en producción; `session` y `csrf_token` en desarrollo (`config.py:118`). La cookie de sesión es HttpOnly y la de CSRF es legible por el cliente (`dependencies.py:74,76`).

### II.4 Catálogos (5 endpoints en `/api/news`)

- **Qué ofrece:** lectura pública de catálogos para selectores (`statuses`, `relevance_levels`, `scope_types`, `person_types`, `relationship_types`, `categories`, `templates`; `app/modules/news/presentation/schemas/news_schemas.py:117-124`) y administración de categorías y plantillas (`catalog_routes.py:16-46`).
- **Frecuencia / tiempos:** a demanda.
- **Riesgos:** `news_categories` no tiene datos iniciales (se crean por API); la plantilla predeterminada no se puede eliminar.
- **Controles existentes:** permisos globales `news.manage_categories` y `news.manage_templates`; al eliminar una plantilla sus noticias pasan a la predeterminada.
- **Consideraciones:** los catálogos de estados, relevancia, tipos de persona y relación y tipos de unidad se cargan con la migración 0002.

### II.5 Organización (5 endpoints en `/api/organization`)

- **Qué ofrece:** lectura pública de facultades, centros de investigación y programas académicos, y sincronización desde la API de Metri-K (`app/modules/organization/presentation/routes/organization_routes.py:30-56`).
- **Frecuencia / tiempos:** la sincronización es manual (`POST /api/organization/sync`); tiempo de espera de la llamada a Metri-K: 20 s (`metrik_organization_source.py:7`).
- **Riesgos:** sin reintentos ni caché; si Metri-K falla la sincronización responde 502 (`organization_routes.py:36-37`) y las listas siguen leyendo la copia local (inf).
- **Controles existentes:** permiso global `organization.sync`; el origen es de solo lectura; marca de tiempo `synced_at` por registro.
- **Consideraciones:** los identificadores de facultades, centros y programas son los de Metri-K (sin autoincremento).

### II.6 Analítica (5 endpoints)

- **Qué ofrece:** recepción pública de eventos de lectura sin datos personales (`POST /api/news/lecturas`), panel de resumen, lectores en vivo, ranking y detalle por noticia (`app/modules/analytics/presentation/routes.py:69-144`).
- **Frecuencia / tiempos:** recepción a demanda con latidos del cliente; ventana de lectores en vivo de 45 s; caché de 30 s de noticias públicas (`app/modules/analytics/infrastructure/repository.py:105`); retención por defecto de 760 días con purga manual por CLI (`app/modules/analytics/presentation/cli.py`).
- **Riesgos:** sin tabla de agregados diarios (decisión de diseño documentada en `app/modules/analytics/infrastructure/tables.py:8`); lectores detrás de NAT comparten IP y límite; el límite de solicitudes es por proceso.
- **Controles existentes:** solo se acepta con cookie de consentimiento de analítica; límite de 240 eventos por minuto por IP y lotes de 1 a 20 (`routes.py:38,42`); seudónimo diario del visitante; solo se guarda el dominio de la procedencia; consultas administrativas filtradas por alcance y con rango máximo de 5 años (`routes.py:37,108`).
- **Consideraciones:** el día se calcula con la zona horaria de Bogotá (`app/modules/analytics/domain/rules.py:17`).

### II.7 Privacidad y consentimientos (11 endpoints)

- **Qué ofrece:** políticas versionadas, categorías de cookies, registro de consentimiento con prueba y resumen agregado para administración (`app/modules/privacy/presentation/routes.py:50-211`).
- **Frecuencia / tiempos:** a demanda; el consentimiento vence a los 365 días y la cookie `cris_consent` dura 365 días.
- **Riesgos:** revisión jurídica de los textos v1 pendiente; `POST /api/privacy/consents` con sesión activa y sin `X-CSRF-Token` devolvería 403 (inf, ver Anexo D).
- **Controles existentes:** límite de 30 decisiones por minuto por IP (`routes.py:38`); cada decisión es una fila nueva (prueba de autorización); HTML de políticas saneado con `nh3`; auditoría de cambios administrativos; el resumen nunca expone decisiones individuales; una política ya vigente no se puede modificar (409).
- **Consideraciones:** la versión que exige reconsentimiento se cachea por proceso (`app/modules/privacy/infrastructure/repository.py:14`).

### II.8 Media (1 endpoint, `GET /api/media/news/{name}`)

- **Qué ofrece:** sirve las imágenes de noticias; con `?w=` (320, 640, 960, 1280 o 1920) entrega una variante WebP generada una vez y guardada en disco (`news_routes.py:143`; `app/modules/news/infrastructure/repositories/local_media_storage.py:8-43`).
- **Frecuencia / tiempos:** a demanda; respuesta con caché de un año inmutable (el nombre incluye id y hash del contenido).
- **Riesgos:** las imágenes sustituidas quedan huérfanas en disco (`local_media_storage.py:21`, marcador `ponytail`); almacenamiento solo en disco local (sin CDN ni S3).
- **Controles existentes:** nombre de archivo validado por expresión regular (`NAME`, `local_media_storage.py:10`); anchos limitados a una lista fija; formato detectado por firma de bytes (JPG, PNG, WebP) en la subida (`upload_news_image.py:13-22,35-36`).
- **Consideraciones:** `image_url` se guarda como `/media/news/<nombre>` mientras la ruta de la API es `/api/media/news/{name}` (`news_routes.py:143`, prefijo `/api/media`); la equivalencia debe resolverla el proxy o el frontend (inf, **PENDIENTE DE VALIDACIÓN**). La imagen original se guarda tal cual; Pillow solo se usa para generar las variantes al servir.

---

## III. Componentes operativos

### III.1 Entradas, insumos y fuentes

- Peticiones HTTP del frontend CRIS-UNISIMON y de clientes autorizados (JSON; cuerpo binario crudo para imágenes).
- API de Metri-K (dependencias institucionales), Microsoft Entra ID (identidad) y servidor SMTP (correo).
- Variables de entorno y archivo `.env` local no versionado (VII.3: solo nombres).
- Base de datos (SQLite por defecto o PostgreSQL por `DATABASE_URL`) y carpeta de imágenes `MEDIA_DIR` (por defecto `data/media`).

### III.2 Flujo 1: publicación de una noticia

**Entradas:** sesión con CSRF; permisos `news.*` sobre las dependencias de la noticia; cuerpo `NewsCreateDTO` (`app/modules/news/application/dto/news_dto.py:59-78`).

1. **Crear (borrador).** `POST /api/news` exige `news.create` en todas las dependencias indicadas (`create_news.py:21`); el contenido se sanea con `nh3`, se genera el `slug` y se registra el historial.
2. **Editar y adjuntar imagen.** `PATCH /api/news/{id}` y `PUT /api/news/{id}/image` (flujo 6) mientras la noticia esté en borrador o rechazada.
3. **Enviar a revisión.** `POST .../submit` (`news.submit`): `draft` o `rejected` pasa a `in_review`. El revisor puede **rechazar** (`news.review`, motivo de al menos 5 caracteres: `rejected`) o **aprobar** (`news.approve`: `approved`).
4. **Publicar.** `POST .../publish` (`news.publish`): `approved` pasa a `published`; si `start_at` es futuro queda `scheduled`; también existe `POST .../schedule`. Toda transición se valida contra `news_status_transitions` (par acción y estado de origen únicos) y queda en `news_history`.
5. **Consulta pública y archivado.** `GET /api/news` solo muestra publicadas y vigentes (`start_at`, `end_at`); `DELETE /api/news/{id}` archiva (`news.archive`).

**Entregables:** noticia publicada visible en el portal e historial de estados con actor y motivo (`GET .../history`). Diagrama de estados: `diagrams/flujo_editorial.mmd` (embebido en VIII.9).

### III.3 Flujo 2: autenticación

**Entradas:** correo y contraseña (opción A) o cuenta Microsoft (opción B; requiere las variables `MICROSOFT_*`).

1. **Inicio.** Opción A: `POST /api/auth/login` verifica el límite por IP y el bloqueo (5 fallos, 15 min), valida con Argon2id y registra el intento en `login_attempts` (correo hasheado). Opción B: `GET /api/auth/microsoft/login` redirige (302) a Entra con código y PKCE y fija la cookie firmada `oidc_flow`.
2. **Validación federada.** `GET /api/auth/microsoft/callback` canjea el código, valida el `id_token` y resuelve la identidad por (proveedor, tenant, `oid`); aprovisiona al usuario solo si `MICROSOFT_AUTO_PROVISION` es verdadero (falso por defecto).
3. **Sesión.** Se crea una fila en `auth_sessions` con solo el hash SHA-256 del token; se fijan las cookies de sesión (HttpOnly) y CSRF; la respuesta incluye `csrf_token`.
4. **Uso y cierre.** Las peticiones no seguras llevan `X-CSRF-Token`; `POST /api/auth/refresh` rota el token; `POST /api/auth/logout` revoca la sesión y devuelve la URL de cierre federado cuando aplica.

**Entregables:** sesión autenticada y registro en auditoría (`audit_logs`). Diagrama: `diagrams/secuencia_autenticacion.mmd`.

### III.4 Flujo 3: gestión IAM

**Entradas:** sesión de administrador con `users.create`, `users.update`, `users.manage_roles`, `roles.manage`, etc.

1. **Alta.** `POST /api/users` crea el usuario con contraseña temporal; la invitación usa un token de 72 h enviado por correo en segundo plano.
2. **Rol con alcance.** `POST /api/users/{id}/roles` asigna el rol (alcance institucional o por unidad); exige `users.manage_roles` y cada permiso que concede el rol.
3. **Mantenimiento.** Activar, desactivar, bloquear, desbloquear, revocar sesiones, vincular o desvincular la identidad Microsoft y cambiar los permisos de un rol.
4. **Revocación y baja.** `DELETE .../roles/{assignment_id}` revoca con motivo opcional; `DELETE /api/users/{id}` es lógico y revoca sesiones y roles.

**Entregables:** usuarios, asignaciones y registros de auditoría consultables en `GET /api/audit` y `GET /api/users/{id}/activity`.

### III.5 Flujo 4: consentimiento y privacidad

**Entradas:** cookie `cris_consent` del navegador; decisión `accept_all`, `reject_optional` o `custom`.

1. **Información.** El portal consulta políticas vigentes, categorías de cookies y el estado (`GET /api/privacy/preferences`, sin caché).
2. **Decisión.** `POST /api/privacy/consents` guarda una fila nueva en `privacy_consents` (la anterior pasa a `superseded`, inf) y fija las cookies `cris_consent` (HttpOnly, 365 días) y `cris_consent_set`.
3. **Revocación.** `POST /api/privacy/consents/revoke` registra `method=revoke`.
4. **Administración.** Con `privacy.manage` se crean versiones nuevas de política (con `requires_reconsent`), se editan las aún no vigentes y se consulta el resumen agregado.

**Entregables:** prueba de autorización por decisión y resumen agregado sin datos individuales.

### III.6 Flujo 5: analítica

**Entradas:** eventos de lectura (vista, latido, compartir) en lotes de 1 a 20; cookie de consentimiento de analítica.

1. **Recepción.** `POST /api/news/lecturas` descarta en silencio si no hay consentimiento y aplica el límite de 240 eventos por minuto por IP.
2. **Clasificación.** Las reglas de `app/modules/analytics/domain/rules.py` determinan procedencia (directa, interna, búsqueda, social o externa), dispositivo, navegador, sistema y bots.
3. **Persistencia.** Una fila por lectura (noticia y sesión de pestaña) en `news_analytics_views` y una por compartido en `news_analytics_shares`; sin IP ni identificadores personales.
4. **Consulta y purga.** Resumen, en vivo y ranking con `news.analytics` filtrado por alcance; la purga es manual: `python -m app.modules.analytics.presentation.cli purge [--days N]`.

**Entregables:** indicadores por noticia y por periodo.

### III.7 Flujo 6: subida de imagen

**Entradas:** `PUT /api/news/{id}/image` o `.../content-image` con el archivo como cuerpo crudo (no multipart).

1. Se compara `Content-Length` con `MAX_IMAGE_MB` (5 por defecto) y se lee el cuerpo completo (`news_routes.py:117-119`).
2. El caso de uso verifica el permiso de edición sobre las dependencias, el tamaño y la firma de bytes (JPG, PNG o WebP).
3. Se guarda en `MEDIA_DIR/news` con nombre `<id>-<hash16>.<ext>`.
4. Se actualiza `news.image_url` (imagen principal) o se devuelve la URL (imagen de contenido).
5. Al pedir `GET /api/media/news/<nombre>?w=<ancho>` se genera y guarda la variante WebP en `_w/<ancho>/`.

**Entregables:** archivo en disco y URL pública.

### III.8 Dependencias entre componentes

El frontend CRIS-UNISIMON consume la API; la API depende de la base de datos, de Metri-K, de Microsoft Entra ID (opcional) y de SMTP (obligatorio en `staging` y `production`). Custodios y áreas de TI: **PENDIENTE DE VALIDACIÓN**.

---

## IV. Recursos tecnológicos y ambientes

### IV.1 Stack

| Componente | Versión | Evidencia |
|---|---|---|
| Python | 3.15.2 | `.venv/pyvenv.cfg` (`version = 3.15.2`) |
| FastAPI | 0.162.4 (mínimo `>=0.115`) | `.venv` (dist-info) y `requirements.txt` |
| Starlette | 1.10.0 | `.venv` (inf: dependencia de FastAPI) |
| Pydantic | 2.14.3 | `.venv` |
| SQLAlchemy | 2.1.8 (mínimo `>=2.0`) | `.venv` y `requirements.txt` |
| Alembic | 1.20.1 (mínimo `>=1.14`) | `.venv` y `requirements.txt` |
| uvicorn | 0.54.0 (mínimo `>=0.30`) | `.venv` y `requirements.txt` |
| psycopg (v3) | 3.3.8 (mínimo `>=3.2`) | `.venv` y `requirements.txt` |
| argon2-cffi | 25.1.0 (mínimo `>=23.1`) | `.venv` y `requirements.txt` |
| PyJWT | 2.15.1 (mínimo `>=2.10`) | `.venv` y `requirements.txt` |
| Pillow | 13.0.0 (mínimo `>=12`) | `.venv` y `requirements.txt` |
| nh3 | 0.3.7 (mínimo `>=0.2`) | `.venv` y `requirements.txt` |
| pytest | 9.2.0 (mínimo `>=8.3`) | salida de la ejecución |
| httpx | 0.28.1 (mínimo `>=0.27`) | `.venv` |
| PostgreSQL (servidor) | **PENDIENTE DE VALIDACIÓN** | solo hay soporte en el código |

Las versiones instaladas se leyeron de los metadatos de `.venv` (inf: reflejan el entorno local, no un despliegue).

### IV.2 Arquitectura y estructura de carpetas

Patrón de módulos por contexto (`analytics`, `iam`, `news`, `organization`, `privacy`) con capas `application` (casos de uso `*UseCase` con `execute()`, DTO, validadores), `domain` (entidades, repositorios abstractos, servicios), `infrastructure` (tablas, repositorios SQLAlchemy, mapeo clásico) y `presentation` (rutas, esquemas, CLI). La inyección de dependencias usa `Depends` de FastAPI (`app/modules/iam/presentation/routes/dependencies.py`). Diagrama: `diagrams/arquitectura.mmd` (embebido en VIII.9).

| Carpeta o archivo | Responsabilidad |
|---|---|
| `app/main.py` | Ensambla FastAPI, mapeadores, CORS (solo si `CORS_ORIGINS`) y routers (`app/main.py:20-40`) |
| `app/shared/` | `config.py` (Settings), `database.py` (engine y sesión), `exceptions.py`, `mailer.py`, `orcid.py`, `rate_limit.py`, `security.py`, `clock.py` |
| `app/modules/iam/` | Usuarios, sesiones, roles, permisos, auditoría, Microsoft Entra, CLI `create-admin` |
| `app/modules/news/` | Noticias, flujo editorial, catálogos, imágenes |
| `app/modules/organization/` | Facultades, centros, programas; cliente de Metri-K |
| `app/modules/analytics/` | Lecturas, panel, CLI de purga |
| `app/modules/privacy/` | Políticas, cookies, consentimientos |
| `migrations/` | `env.py` y `versions/0001` a `0011` |
| `tests/` | `integration/`, `unit/`, `security/`, `postgres/`, `load/` |
| `uses_case/` | 10 diagramas PlantUML, `_estilo.iuml` y `README.md` |
| `data/media/news/` | Imágenes (carpeta vacía; ignorada por git) |
| `news.db` | SQLite local (ignorada por git; desactualizada, ver V.7) |
| Raíz | `alembic.ini`, `pytest.ini`, `requirements.txt`, `requirements-dev.txt`, `.env.example`, `.gitignore` |

### IV.3 Ambientes

| Ambiente | Servidor / host | Ruta de acceso / IP |
|---|---|---|
| Desarrollo | Equipo local del responsable (inf: sin despliegue documentado) | Puerto de `uvicorn` no fijado en el repositorio (el script de carga usa 8006); base de datos por `DATABASE_URL` (valor no publicado) |
| Pruebas | **PENDIENTE DE VALIDACIÓN** (no hay evidencia de un ambiente de pruebas; las pruebas automáticas usan SQLite temporal y hay soporte para PostgreSQL con `TEST_DATABASE_URL`) | **PENDIENTE DE VALIDACIÓN** |
| Producción | **PENDIENTE DE VALIDACIÓN** (el código contempla `ENVIRONMENT=production` con validaciones de configuración segura; no hay Dockerfile, CI ni guía de despliegue) | **PENDIENTE DE VALIDACIÓN** |

Diagrama de despliegue: `diagrams/despliegue.mmd`.

### IV.4 Interfaces e integraciones

| Sistema | Uso | Detalle | Fuente |
|---|---|---|---|
| Microsoft Entra ID | Inicio de sesión OIDC con código y PKCE | Scope `openid profile email`; JWKS con caché de 3600 s; espera de 15 s; sin reintentos; variables `MICROSOFT_*` | `app/modules/iam/infrastructure/repositories/entra_oidc_client.py:17,25,41-66` |
| API Metri-K | Sincroniza facultades, centros y programas | `GET faculty`, `GET center`, `GET program/faculty/{id}`; URL base por `METRIK_API_URL` (valor por defecto institucional público); `urllib`, 20 s, sin reintentos; errores a 502 | `app/modules/organization/infrastructure/repositories/metrik_organization_source.py:7-36` |
| SMTP | Correos de invitación, verificación y recuperación | `smtplib` con STARTTLS; 15 s; en segundo plano; en desarrollo se imprimen en el log (`ConsoleMailer`) | `app/shared/mailer.py:13-31` |
| ORCID | Solo valida y normaliza el formato (suma de verificación) | Sin llamadas de red | `app/shared/orcid.py:8-20` |
| Frontend CRIS-UNISIMON | Consumidor de la API | `FRONTEND_URL` y `FRONTEND_LOGIN_PATH` para redirecciones y enlaces; CORS opcional por `CORS_ORIGINS` | `app/shared/config.py:112-113`, `app/main.py:22-26` |
| Disco local | Imágenes | `MEDIA_DIR`, sin CDN ni S3 | `local_media_storage.py` |

La API publica además la documentación automática de FastAPI en `/docs` y `/openapi.json` (inf: no hay evidencia de que estén desactivadas).

---

## V. Bases de datos

### V.1 Motores, conexión y finalidad

- **Variable de conexión:** `DATABASE_URL` (`app/shared/database.py:8`). Si no está definida, el valor por defecto es SQLite relativo al directorio de trabajo (`news.db`). El código y `.env.example` documentan PostgreSQL con el controlador psycopg 3 (esquema `postgresql+psycopg`); el servidor, su versión, el nombre de la base y las credenciales no se registran aquí: **PENDIENTE DE VALIDACIÓN**. Las credenciales viven en la variable `DATABASE_URL` del `.env` local no versionado.
- **SQLite:** `PRAGMA foreign_keys=ON` en cada conexión (`database.py:22-24`).
- **PostgreSQL:** pool de `DB_POOL_SIZE` (20) y `DB_MAX_OVERFLOW` (20) con `pool_pre_ping` (`database.py:10-13`).
- **ORM:** tablas SQLAlchemy Core declaradas en cinco archivos (`app/modules/iam/infrastructure/models/tables.py`, `news/infrastructure/models/tables.py`, `organization/infrastructure/models/tables.py`, `analytics/infrastructure/tables.py`, `privacy/infrastructure/tables.py`) con mapeo clásico (`start_mappers`, `app/main.py:14-16`).
- **Pruebas:** `TEST_DATABASE_URL` (solo PostgreSQL en `tests/postgres`) e `IAM_TEST_DATABASE_URL` (`tests/conftest.py:31-33`).
- **Finalidad:** persistir noticias y su flujo editorial, usuarios y control de acceso, copia local de las dependencias de Metri-K, analítica anónima de lecturas y consentimientos de privacidad.

### V.2 Resumen de las 37 tablas

| Dominio | Tablas | Archivo de modelos |
|---|---|---|
| IAM (14) | user_statuses, account_types, identity_providers, users, user_identities, password_credentials, auth_sessions, user_tokens, login_attempts, roles, permissions, role_permissions, user_role_assignments, audit_logs | `iam/infrastructure/models/tables.py` |
| Noticias (14) | news_statuses, news_status_transitions, news_relevance_levels, news_person_types, news_relationship_types, news_categories, news_templates, news, news_scopes, news_people, news_category_links, news_media, news_tags, news_history | `news/infrastructure/models/tables.py` |
| Organización (4) | org_unit_types, faculties, research_centers, academic_programs | `organization/infrastructure/models/tables.py` |
| Analítica (2) | news_analytics_views, news_analytics_shares | `analytics/infrastructure/tables.py` |
| Privacidad (3) | privacy_policies, privacy_cookie_categories, privacy_consents | `privacy/infrastructure/tables.py` |

### V.3 Diccionario de datos completo

Tipos según los modelos ORM (PostgreSQL; en SQLite los `BIGINT` de clave primaria son `INTEGER`). «No» en Nulable significa `NOT NULL`. Los valores por defecto se indican en la descripción. La columna PK/FK también recoge índices y restricciones de unicidad cuando aplican. Fuente: los cinco archivos de modelos de V.1. El diccionario cubre 37 tablas y 273 campos.

#### Dominio IAM (14 tablas)

| Tabla | Campo | Tipo | PK/FK | Nulable | Descripción |
|---|---|---|---|---|---|
| user_statuses | id | INTEGER | PK | No | catálogo |
| user_statuses | code | VARCHAR(30) | UNIQUE | No | invited, active, inactive, blocked |
| user_statuses | name | VARCHAR(100) | — | No | nombre |
| user_statuses | can_login | BOOLEAN | — | No | default de aplicación False; si puede iniciar sesión |
| account_types | id | INTEGER | PK | No | catálogo |
| account_types | code | VARCHAR(30) | UNIQUE | No | institutional, external |
| account_types | name | VARCHAR(100) | — | No | Nombre |
| identity_providers | id | INTEGER | PK | No | Identificador |
| identity_providers | code | VARCHAR(30) | UNIQUE | No | password, microsoft |
| identity_providers | name | VARCHAR(100) | — | No | Nombre |
| identity_providers | is_enabled | BOOLEAN | — | No | default de aplicación True |
| users | id | BIGINT (INTEGER SQLite) | PK autoincremental | No | Identificador |
| users | first_name | VARCHAR(100) | — | No | Nombres |
| users | last_name | VARCHAR(100) | — | No | Apellidos |
| users | email | VARCHAR(254) | — | No | siempre minúsculas; CHECK email = lower(email) (ck_users_email_lower); único entre activos vía índice parcial uq_users_email_alive WHERE deleted_at IS NULL |
| users | status_id | INTEGER | FK user_statuses.id | No | Estado actual |
| users | account_type_id | INTEGER | FK account_types.id | No | Referencia a account_types.id |
| users | email_verified_at | TIMESTAMPTZ | — | Sí | Fecha de verificación del correo |
| users | last_login_at | TIMESTAMPTZ | — | Sí | Fecha del último inicio de sesión |
| users | created_at | TIMESTAMPTZ | — | No | default de servidor now() |
| users | updated_at | TIMESTAMPTZ | — | No | default de servidor now() |
| users | deleted_at | TIMESTAMPTZ | — | Sí | eliminación lógica |
| user_identities | id | BIGINT | PK | No | Identificador |
| user_identities | user_id | BIGINT | FK users.id, index | No | Usuario asociado |
| user_identities | provider_id | INTEGER | FK identity_providers.id | No | Proveedor de identidad |
| user_identities | tenant_id | VARCHAR(64) | — | No | tid de Entra |
| user_identities | subject | VARCHAR(128) | — | No | oid estable; único (provider_id, tenant_id, subject) índice uq_user_identities_subject |
| user_identities | email_at_link | VARCHAR(254) | — | Sí | solo informativo |
| user_identities | linked_by | BIGINT | FK users.id | Sí | NULL = vínculo propio |
| user_identities | linked_at | TIMESTAMPTZ | — | No | default de servidor now() |
| user_identities | last_used_at | TIMESTAMPTZ | — | Sí | Fecha del último uso de la identidad |
| password_credentials | user_id | BIGINT | PK, FK users.id | No | 1:1 con users |
| password_credentials | password_hash | VARCHAR(255) | — | No | Argon2id |
| password_credentials | password_changed_at | TIMESTAMPTZ | — | No | default de servidor now() |
| password_credentials | failed_attempts | INTEGER | — | No | default de aplicación 0; CHECK >= 0 |
| password_credentials | locked_until | TIMESTAMPTZ | — | Sí | bloqueo temporal |
| password_credentials | must_change | BOOLEAN | — | No | default de aplicación False; contraseña temporal |
| auth_sessions | id | BIGINT | PK | No | Identificador |
| auth_sessions | user_id | BIGINT | FK users.id, index | No | Usuario asociado |
| auth_sessions | token_hash | VARCHAR(64) | UNIQUE | No | SHA-256 del token (nunca en claro) |
| auth_sessions | previous_token_hash | VARCHAR(64) | UNIQUE | Sí | tras rotar; detecta reutilización |
| auth_sessions | csrf_token_hash | VARCHAR(64) | — | No | SHA-256 del token CSRF de la sesión |
| auth_sessions | provider_id | INTEGER | FK identity_providers.id | No | método usado |
| auth_sessions | identity_id | BIGINT | FK user_identities.id | Sí | Identidad externa usada |
| auth_sessions | ip | VARCHAR(45) | — | Sí | Dirección IP de origen |
| auth_sessions | user_agent | VARCHAR(500) | — | Sí | Agente de usuario del cliente |
| auth_sessions | created_at | TIMESTAMPTZ | — | No | default de servidor now() |
| auth_sessions | last_seen_at | TIMESTAMPTZ | — | No | default de servidor now() |
| auth_sessions | idle_expires_at | TIMESTAMPTZ | — | No | CHECK idle_expires_at <= expires_at (ck_auth_sessions_expiry) |
| auth_sessions | expires_at | TIMESTAMPTZ | — | No | expiración absoluta |
| auth_sessions | revoked_at | TIMESTAMPTZ | — | Sí | Fecha de revocación de la sesión |
| auth_sessions | revoked_reason | VARCHAR(50) | — | Sí | Motivo de la revocación |
| user_tokens | id | BIGINT | PK | No | Identificador |
| user_tokens | user_id | BIGINT | FK users.id, index | No | Usuario asociado |
| user_tokens | purpose | VARCHAR(30) | — | No | CHECK IN (verify_email, reset_password, invitation, link_identity) |
| user_tokens | token_hash | VARCHAR(64) | UNIQUE | No | SHA-256 |
| user_tokens | context | JSON | — | Sí | datos no sensibles |
| user_tokens | created_by | BIGINT | FK users.id | Sí | Usuario creador |
| user_tokens | created_at | TIMESTAMPTZ | — | No | default de servidor now() |
| user_tokens | expires_at | TIMESTAMPTZ | — | No | Fecha de expiración |
| user_tokens | used_at | TIMESTAMPTZ | — | Sí | un solo uso |
| login_attempts | id | BIGINT | PK | No | Identificador |
| login_attempts | email_hash | VARCHAR(64) | — | No | correo hasheado; índice (email_hash, at) |
| login_attempts | ip | VARCHAR(45) | — | Sí | índice (ip, at) |
| login_attempts | success | BOOLEAN | — | No | Indica si el intento fue exitoso |
| login_attempts | at | TIMESTAMPTZ | — | No | default de servidor now() |
| roles | id | INTEGER | PK | No | Identificador |
| roles | code | VARCHAR(50) | UNIQUE | No | Código único |
| roles | name | VARCHAR(100) | — | No | Nombre |
| roles | description | TEXT | — | Sí | Descripción |
| roles | is_active | BOOLEAN | — | No | default de aplicación True |
| roles | created_at | TIMESTAMPTZ | — | No | default de servidor now() |
| roles | updated_at | TIMESTAMPTZ | — | No | default de servidor now() |
| permissions | id | INTEGER | PK | No | Identificador |
| permissions | code | VARCHAR(100) | UNIQUE | No | p.ej. news.publish; CHECK code = lower(code) |
| permissions | name | VARCHAR(150) | — | No | Nombre |
| permissions | description | TEXT | — | Sí | Descripción |
| permissions | module | VARCHAR(50) | — | No | Módulo del permiso |
| permissions | resource | VARCHAR(50) | — | No | Recurso del permiso |
| permissions | action | VARCHAR(50) | — | No | Acción |
| permissions | is_active | BOOLEAN | — | No | default de aplicación True |
| permissions | created_at | TIMESTAMPTZ | — | No | default de servidor now() |
| role_permissions | role_id | INTEGER | PK, FK roles.id ON DELETE CASCADE | No | Rol |
| role_permissions | permission_id | INTEGER | PK, FK permissions.id | No | Permiso |
| role_permissions | granted_at | TIMESTAMPTZ | — | No | default de servidor now() |
| user_role_assignments | id | BIGINT | PK | No | Identificador |
| user_role_assignments | user_id | BIGINT | FK users.id, index | No | Usuario asociado |
| user_role_assignments | role_id | INTEGER | FK roles.id | No | Rol |
| user_role_assignments | scope_type_id | INTEGER | FK org_unit_types.id | Sí | NULL = institucional; CHECK par con scope_id |
| user_role_assignments | scope_id | BIGINT | — | Sí | id de la unidad (validado contra source_table; sin FK) |
| user_role_assignments | assigned_by | BIGINT | FK users.id | Sí | Usuario que asignó |
| user_role_assignments | assigned_at | TIMESTAMPTZ | — | No | default de servidor now() |
| user_role_assignments | revoked_at | TIMESTAMPTZ | — | Sí | CHECK revoked_at NULL o revoked_by NOT NULL |
| user_role_assignments | revoked_by | BIGINT | FK users.id | Sí | Usuario que revocó |
| user_role_assignments | revoke_reason | TEXT | — | Sí | Motivo de la revocación |
| audit_logs | id | BIGINT | PK | No | solo-append (trigger PostgreSQL) |
| audit_logs | actor_user_id | BIGINT | FK users.id, index | Sí | NULL = anonimo o sistema |
| audit_logs | event_type | VARCHAR(60) | index | No | p.ej. auth.login.failed |
| audit_logs | resource_type | VARCHAR(60) | — | Sí | índice (resource_type, resource_id) |
| audit_logs | resource_id | VARCHAR(64) | — | Sí | Identificador del recurso afectado |
| audit_logs | result | VARCHAR(10) | — | No | CHECK IN (success, failure, denied) |
| audit_logs | ip | VARCHAR(45) | — | Sí | Dirección IP de origen |
| audit_logs | user_agent | VARCHAR(500) | — | Sí | Agente de usuario del cliente |
| audit_logs | context | JSON | — | Sí | nunca contraseñas ni tokens |
| audit_logs | at | TIMESTAMPTZ | index | No | default de servidor now() |

#### Dominio Noticias (14 tablas)

| Tabla | Campo | Tipo | PK/FK | Nulable | Descripción |
|---|---|---|---|---|---|
| news_statuses | id | INTEGER | PK | No | Identificador |
| news_statuses | code | VARCHAR(30) | UNIQUE | No | draft, in_review, approved, rejected, scheduled, published, archived |
| news_statuses | name | VARCHAR(100) | — | No | Nombre |
| news_statuses | is_initial | BOOLEAN | — | No | default de aplicación False |
| news_statuses | is_public | BOOLEAN | — | No | default de aplicación False; visible al público |
| news_statuses | is_editable | BOOLEAN | — | No | default de aplicación False |
| news_statuses | is_archived | BOOLEAN | — | No | default de aplicación False |
| news_status_transitions | id | INTEGER | PK | No | Identificador |
| news_status_transitions | action | VARCHAR(30) | index | No | submit, approve, reject, publish, schedule, archive |
| news_status_transitions | from_status_id | INTEGER | FK news_statuses.id | No | UNIQUE (action, from_status_id) |
| news_status_transitions | to_status_id | INTEGER | FK news_statuses.id | No | Estado de destino |
| news_status_transitions | required_permission | VARCHAR(100) | FK permissions.code | No | fk_transition_permission |
| news_status_transitions | requires_reason | BOOLEAN | — | No | default de aplicación False |
| news_relevance_levels | id | INTEGER | PK | No | Identificador |
| news_relevance_levels | code | VARCHAR(30) | UNIQUE | No | high, medium, low |
| news_relevance_levels | name | VARCHAR(100) | — | No | Nombre |
| news_relevance_levels | weight | INTEGER | — | No | default de aplicación 0 |
| news_person_types | id | INTEGER | PK | No | Identificador |
| news_person_types | code | VARCHAR(30) | UNIQUE | No | researcher, student, teacher, administrative, external |
| news_person_types | name | VARCHAR(100) | — | No | Nombre |
| news_person_types | source_table | VARCHAR(100) | — | Sí | Tabla de origen de las personas del tipo |
| news_relationship_types | id | INTEGER | PK | No | Identificador |
| news_relationship_types | code | VARCHAR(40) | UNIQUE | No | protagonist, researcher, student, interviewee, collaborator, featured_author, mentioned |
| news_relationship_types | name | VARCHAR(100) | — | No | Nombre |
| news_categories | id | INTEGER | PK | No | Identificador |
| news_categories | name | VARCHAR(100) | UNIQUE | No | (sin datos iniciales en 0002; se crean por API) |
| news_templates | id | INTEGER | PK | No | Identificador |
| news_templates | name | VARCHAR(100) | UNIQUE | No | Nombre |
| news_templates | layout | VARCHAR(20) | — | No | split, hero, overlay, compact, text |
| news_templates | image_size | VARCHAR(20) | — | No | small, medium, large, full |
| news_templates | image_ratio | VARCHAR(10) | — | No | 16:9, 4:3, 3:2, 1:1, 21:9 |
| news_templates | title_size | VARCHAR(10) | — | No | md, lg, xl |
| news_templates | is_default | BOOLEAN | — | No | default de aplicación False; la predeterminada no se puede eliminar |
| news_templates | created_at | TIMESTAMPTZ | — | No | Fecha de creación |
| news_templates | updated_at | TIMESTAMPTZ | — | No | Fecha de última actualización |
| news | id | INTEGER | PK | No | Identificador |
| news | title | VARCHAR(250) | — | No | Título |
| news | slug | VARCHAR(270) | UNIQUE | No | Identificador legible en la URL |
| news | summary | TEXT | — | No | Resumen |
| news | content | TEXT | — | No | HTML saneado con nh3 |
| news | image_url | VARCHAR(500) | — | Sí | ruta /media/news/... |
| news | image_caption | TEXT | — | Sí | Pie de la imagen principal |
| news | category_id | INTEGER | FK news_categories.id | No | categoría principal |
| news | author_id | BIGINT | FK users.id (fk_news_author) | No | Autor de la noticia |
| news | relevance_level_id | INTEGER | FK news_relevance_levels.id | No | Nivel de relevancia |
| news | priority | INTEGER | — | No | default de aplicación 0 |
| news | is_featured | BOOLEAN | — | No | default de aplicación False |
| news | is_pinned | BOOLEAN | — | No | default de aplicación False |
| news | start_at | TIMESTAMPTZ | — | Sí | vigencia desde |
| news | end_at | TIMESTAMPTZ | — | Sí | vigencia hasta; CHECK end_at >= start_at (ck_news_vigencia) |
| news | published_at | TIMESTAMPTZ | — | Sí | Fecha de publicación |
| news | created_at | TIMESTAMPTZ | — | No | Fecha de creación |
| news | updated_at | TIMESTAMPTZ | — | No | Fecha de última actualización |
| news | status_id | INTEGER | FK news_statuses.id, index | No | Estado actual |
| news | template_id | INTEGER | FK news_templates.id (fk_news_template) | Sí | NULL = predeterminada |
| news_scopes | id | INTEGER | PK | No | Identificador |
| news_scopes | news_id | INTEGER | FK news.id, index | No | Noticia asociada |
| news_scopes | scope_type_id | INTEGER | FK org_unit_types.id | No | Tipo de unidad de alcance |
| news_scopes | scope_id | BIGINT | — | No | polimórfico, sin FK (validado contra source_table); UNIQUE (news_id, scope_type_id, scope_id) |
| news_scopes | created_at | TIMESTAMPTZ | — | No | Fecha de creación |
| news_people | id | INTEGER | PK | No | Identificador |
| news_people | news_id | INTEGER | FK news.id, index | No | Noticia asociada |
| news_people | person_type_id | INTEGER | FK news_person_types.id | No | Tipo de persona |
| news_people | orcid | VARCHAR(19) | index | No | ORCID canonico 0000-0000-0000-000X; UNIQUE (news_id, person_type_id, orcid, relationship_type_id) |
| news_people | relationship_type_id | INTEGER | FK news_relationship_types.id | No | Tipo de relación con la noticia |
| news_people | created_at | TIMESTAMPTZ | — | No | Fecha de creación |
| news_category_links | news_id | INTEGER | PK, FK news.id | No | categorías adicionales (la principal también) |
| news_category_links | category_id | INTEGER | PK, FK news_categories.id, index | No | Categoría |
| news_category_links | position | INTEGER | — | No | default de aplicación 0 |
| news_media | id | INTEGER | PK | No | Identificador |
| news_media | news_id | INTEGER | FK news.id, index | No | Noticia asociada |
| news_media | kind | VARCHAR(10) | — | No | image, video, link ; UNIQUE (news_id, kind, url) |
| news_media | url | VARCHAR(1000) | — | No | /media/news/... o URL http(s) |
| news_media | title | VARCHAR(250) | — | Sí | Título |
| news_media | caption | TEXT | — | Sí | Pie o leyenda |
| news_media | provider | VARCHAR(20) | — | Sí | youtube, vimeo... |
| news_media | position | INTEGER | — | No | default de aplicación 0 |
| news_media | created_at | TIMESTAMPTZ | — | No | Fecha de creación |
| news_tags | news_id | INTEGER | PK, FK news.id | No | Noticia asociada |
| news_tags | tag | VARCHAR(60) | PK, index | No | Etiqueta |
| news_history | id | INTEGER | PK | No | Identificador |
| news_history | news_id | INTEGER | FK news.id, index | No | Noticia asociada |
| news_history | actor_id | BIGINT | FK users.id (fk_news_history_actor) | No | Usuario que ejecutó la acción |
| news_history | action | VARCHAR(30) | — | No | Acción |
| news_history | from_status_id | INTEGER | FK news_statuses.id | Sí | Estado de origen |
| news_history | to_status_id | INTEGER | FK news_statuses.id | No | Estado de destino |
| news_history | reason | TEXT | — | Sí | motivo (rechazo, etc.) |
| news_history | at | TIMESTAMPTZ | — | No | Fecha y hora del evento |

#### Dominio Organización (4 tablas)

| Tabla | Campo | Tipo | PK/FK | Nulable | Descripción |
|---|---|---|---|---|---|
| org_unit_types | id | INTEGER | PK | No | Identificador |
| org_unit_types | code | VARCHAR(30) | UNIQUE | No | institution, research_center, faculty, academic_program, research_group, research_seedbed |
| org_unit_types | name | VARCHAR(100) | — | No | Nombre |
| org_unit_types | source_table | VARCHAR(100) | — | Sí | tabla de origen del scope_id (p.ej. faculties) |
| org_unit_types | parent_type_id | INTEGER | FK org_unit_types.id (self) | Sí | CHECK par con parent_column |
| org_unit_types | parent_column | VARCHAR(100) | — | Sí | columna FK al padre (p.ej. faculty_id) |
| org_unit_types | is_institutional | BOOLEAN | — | No | default de aplicación False; default de servidor false; = toda la institución |
| faculties | id | INTEGER | PK (id de Metri-K, sin autoincrementalremento) | No | Identificador |
| faculties | name | VARCHAR(200) | — | No | Nombre |
| faculties | is_active | BOOLEAN | — | No | default de aplicación True |
| faculties | synced_at | TIMESTAMPTZ | — | No | última sincronización |
| research_centers | id | INTEGER | PK (Metri-K) | No | Identificador |
| research_centers | code | VARCHAR(30) | — | Sí | Código único |
| research_centers | name | VARCHAR(250) | — | No | Nombre |
| research_centers | acronym | VARCHAR(50) | — | Sí | Sigla |
| research_centers | is_active | BOOLEAN | — | No | default de aplicación True |
| research_centers | date_created | DATE | — | Sí | Fecha de creación de la unidad |
| research_centers | date_closed | DATE | — | Sí | Fecha de cierre de la unidad |
| research_centers | synced_at | TIMESTAMPTZ | — | No | Fecha de la última sincronización desde Metri-K |
| academic_programs | id | INTEGER | PK (Metri-K) | No | Identificador |
| academic_programs | name | VARCHAR(250) | — | No | Nombre |
| academic_programs | faculty_id | INTEGER | FK faculties.id, index | No | Facultad |
| academic_programs | code_snies | VARCHAR(20) | — | Sí | Código SNIES |
| academic_programs | level_academic | VARCHAR(50) | — | Sí | Nivel académico |
| academic_programs | level_education | VARCHAR(100) | — | Sí | Nivel de formación |
| academic_programs | modality | VARCHAR(50) | — | Sí | Modalidad |
| academic_programs | is_active | BOOLEAN | — | No | default de aplicación True |
| academic_programs | synced_at | TIMESTAMPTZ | — | No | Fecha de la última sincronización desde Metri-K |

#### Dominio Analítica (2 tablas)

| Tabla | Campo | Tipo | PK/FK | Nulable | Descripción |
|---|---|---|---|---|---|
| news_analytics_views | id | BIGINT | PK | No | una fila por lectura (noticia x sesión) |
| news_analytics_views | news_id | INTEGER | FK news.id ON DELETE CASCADE | No | Noticia asociada |
| news_analytics_views | session_id | VARCHAR(36) | — | No | UUID por pestaña; UNIQUE (news_id, session_id) uq_news_analytics_views_read |
| news_analytics_views | visitor_hash | VARCHAR(16) | — | No | seudónimo diario (rules.visitor_hash) |
| news_analytics_views | day | DATE | index (ix_..._day), index (news_id, day) | No | día local Bogotá |
| news_analytics_views | viewed_at | TIMESTAMPTZ | — | No | Fecha y hora de la primera lectura |
| news_analytics_views | last_seen_at | TIMESTAMPTZ | — | No | último latido acreditado |
| news_analytics_views | active_seconds | INTEGER | — | No | default de aplicación 0; CHECK 0..7200; tiempo activo |
| news_analytics_views | source | VARCHAR(10) | — | No | CHECK IN (direct, internal, search, social, external) |
| news_analytics_views | referrer_host | VARCHAR(255) | — | Sí | solo dominio |
| news_analytics_views | device | VARCHAR(10) | — | No | CHECK IN (desktop, tablet, mobile) |
| news_analytics_views | browser | VARCHAR(20) | — | No | Navegador clasificado |
| news_analytics_views | os | VARCHAR(20) | — | No | Sistema operativo clasificado |
| news_analytics_views | is_entry | BOOLEAN | — | No | primera página de la visita |
| news_analytics_views | from_news_id | INTEGER | — | Sí | noticia anterior (sin FK, histórico) |
| news_analytics_shares | id | BIGINT | PK | No | Identificador |
| news_analytics_shares | news_id | INTEGER | FK news.id ON DELETE CASCADE | No | index (news_id, day) |
| news_analytics_shares | session_id | VARCHAR(36) | — | No | UNIQUE (news_id, session_id, channel) |
| news_analytics_shares | channel | VARCHAR(12) | — | No | CHECK IN (whatsapp, facebook, x, linkedin, email, copy_link, native, other) |
| news_analytics_shares | day | DATE | index (ix_..._day) | No | Día de la lectura o compartido |
| news_analytics_shares | at | TIMESTAMPTZ | — | No | Fecha y hora del evento |

#### Dominio Privacidad (3 tablas)

| Tabla | Campo | Tipo | PK/FK | Nulable | Descripción |
|---|---|---|---|---|---|
| privacy_policies | id | INTEGER | PK | No | Identificador |
| privacy_policies | kind | VARCHAR(20) | — | No | CHECK IN (privacy_policy, cookie_policy, privacy_notice) |
| privacy_policies | version | INTEGER | UNIQUE (kind, version) | No | Número de versión de la política |
| privacy_policies | title | VARCHAR(200) | — | No | Título |
| privacy_policies | summary | TEXT | — | No | Resumen |
| privacy_policies | content | TEXT | — | No | HTML saneado |
| privacy_policies | effective_at | TIMESTAMPTZ | — | No | vigente desde; antes se puede corregir |
| privacy_policies | requires_reconsent | BOOLEAN | — | No | cambio sustancial |
| privacy_policies | created_at | TIMESTAMPTZ | — | No | Fecha de creación |
| privacy_policies | created_by | BIGINT | FK users.id (fk_privacy_policy_creator) | Sí | Usuario creador |
| privacy_policies | updated_at | TIMESTAMPTZ | — | No | Fecha de última actualización |
| privacy_cookie_categories | id | INTEGER | PK | No | Identificador |
| privacy_cookie_categories | code | VARCHAR(20) | UNIQUE | No | p.ej. necessary, functional, analytics, advertising (inf) |
| privacy_cookie_categories | name | VARCHAR(100) | — | No | Nombre |
| privacy_cookie_categories | description | TEXT | — | No | Descripción |
| privacy_cookie_categories | purpose | TEXT | — | No | Finalidad |
| privacy_cookie_categories | technologies | JSON | — | No | [{name,type,duration,provider,purpose}] |
| privacy_cookie_categories | retention | TEXT | — | No | Política de retención |
| privacy_cookie_categories | is_required | BOOLEAN | — | No | no se pueden apagar |
| privacy_cookie_categories | is_available | BOOLEAN | — | No | False = prevista sin uso (publicidad) |
| privacy_cookie_categories | sort | INTEGER | — | No | Orden de presentación |
| privacy_cookie_categories | updated_at | TIMESTAMPTZ | — | No | Fecha de última actualización |
| privacy_consents | id | BIGINT | PK | No | prueba de autorización; cada decisión es fila nueva |
| privacy_consents | subject_id | VARCHAR(36) | index (subject_id, status) | No | id aleatorio del navegador (cookie cris_consent) |
| privacy_consents | user_id | BIGINT | FK users.id (fk_privacy_consent_user) | Sí | si habia sesión |
| privacy_consents | policy_version | INTEGER | — | No | versión de la política decidida |
| privacy_consents | categories | JSON | — | No | {"functional": bool, "analytics": bool} |
| privacy_consents | method | VARCHAR(20) | — | No | CHECK IN (accept_all, reject_optional, custom, revoke) |
| privacy_consents | status | VARCHAR(12) | — | No | CHECK IN (active, superseded) |
| privacy_consents | decided_at | TIMESTAMPTZ | index | No | Fecha y hora de la decisión |
| privacy_consents | expires_at | TIMESTAMPTZ | — | No | 365 días |

**Nota:** el listado exacto de códigos de `privacy_cookie_categories.code` proviene de datos de las migraciones 0008 a 0010 y no se verificó línea a línea (inf: necessary, functional, analytics, advertising).

### V.4 Relaciones, índices y restricciones

**Relaciones y cardinalidades:**

- `users` 1 — 0..1 `password_credentials` (clave primaria compartida); 1 — N `user_identities`, `auth_sessions`, `user_tokens` y `user_role_assignments`; 1 — N `audit_logs` como actor (NULL si es anónimo o del sistema).
- `roles` N — M `permissions` mediante `role_permissions` (cascada desde `roles`).
- `user_role_assignments` N — 1 `roles`; N — 0..1 `org_unit_types` (tipo de alcance) más `scope_id` polimórfico sin clave foránea (se valida contra `source_table`); una asignación activa única por (usuario, rol, alcance), índice `uq_assignment_active`.
- `news` N — 1 `news_statuses`, `news_categories` (principal), `news_relevance_levels` y `users` (autor); 0..1 `news_templates`; N — M `news_categories` mediante `news_category_links`.
- `news` 1 — N `news_scopes`, `news_people` (por ORCID, sin clave foránea a una tabla de personas), `news_media`, `news_tags`, `news_history`, `news_analytics_views` y `news_analytics_shares` (estas dos con cascada).
- `news_status_transitions` N — 1 `news_statuses` (origen y destino) y N — 1 `permissions` (columna `required_permission` hacia `permissions.code`).
- `org_unit_types` 0..1 — N `org_unit_types` (jerarquía por `parent_type_id`); `faculties` 1 — N `academic_programs`.
- `privacy_policies.created_by` y `privacy_consents.user_id` hacia `users.id` (opcionales).

**Índices únicos:** `users.email` (parcial, solo no eliminados); (`provider_id`, `tenant_id`, `subject`) en `user_identities`; `auth_sessions.token_hash` y `previous_token_hash`; `user_tokens.token_hash`; `roles.code`; `permissions.code`; asignación activa (parcial); `news.slug`; (`news_id`, `scope_type_id`, `scope_id`); (`news_id`, `person_type_id`, `orcid`, `relationship_type_id`); (`news_id`, `kind`, `url`); (`action`, `from_status_id`); (`news_id`, `session_id`) en lecturas y (`news_id`, `session_id`, `channel`) en compartidos; (`kind`, `version`) en políticas; `privacy_cookie_categories.code`; `news_categories.name`; `news_templates.name`.

**Restricciones `CHECK`:** correo en minúsculas; `failed_attempts >= 0`; `idle_expires_at <= expires_at`; propósito del token; par `scope_type_id` y `scope_id` y regla de `revoked_by`; resultado de auditoría; código de permiso en minúsculas; vigencia de noticia; par `parent_type_id` y `parent_column`; analítica (segundos activos 0 a 7200, procedencia, dispositivo, canal); privacidad (tipo, método, estado).

**Trigger solo PostgreSQL:** impide `UPDATE` y `DELETE` en `audit_logs` (migración `0001`, alrededor de las líneas 427-440); en SQLite no existe, de modo que la inmutabilidad solo se garantiza en PostgreSQL. **Borrado:** lógico en `users` (`deleted_at`), `news` (archivado) y `roles` (`is_active`); `ON DELETE CASCADE` solo en `role_permissions` (desde roles) y en las dos tablas de analítica (desde noticias).

### V.5 Modelo entidad-relación por dominio

Cada diagrama está en `diagrams/` y se embebe a continuación.

**IAM** (`diagrams/mer_iam.mmd`)

```mermaid
erDiagram
    user_statuses ||--o{ users : "estado"
    account_types ||--o{ users : "tipo de cuenta"
    users ||--o| password_credentials : "contraseña (1:1)"
    users ||--o{ user_identities : "identidades"
    identity_providers ||--o{ user_identities : "proveedor"
    identity_providers ||--o{ auth_sessions : "método"
    users ||--o{ auth_sessions : "sesiones"
    user_identities |o--o{ auth_sessions : "identidad usada"
    users ||--o{ user_tokens : "tokens de un solo uso"
    roles ||--o{ role_permissions : "concede"
    permissions ||--o{ role_permissions : "se concede"
    users ||--o{ user_role_assignments : "roles asignados"
    roles ||--o{ user_role_assignments : "rol"
    users |o--o{ audit_logs : "actor (NULL = anónimo o sistema)"
    user_statuses {
        int id PK
        varchar code UK
        varchar name
        boolean can_login
    }
    account_types {
        int id PK
        varchar code UK
        varchar name
    }
    identity_providers {
        int id PK
        varchar code UK
        varchar name
        boolean is_enabled
    }
    users {
        bigint id PK
        varchar first_name
        varchar last_name
        varchar email
        int status_id FK
        int account_type_id FK
        timestamptz email_verified_at
        timestamptz last_login_at
        timestamptz created_at
        timestamptz updated_at
        timestamptz deleted_at
    }
    user_identities {
        bigint id PK
        bigint user_id FK
        int provider_id FK
        varchar tenant_id
        varchar subject
        varchar email_at_link
        bigint linked_by FK
        timestamptz linked_at
        timestamptz last_used_at
    }
    password_credentials {
        bigint user_id PK, FK
        varchar password_hash
        timestamptz password_changed_at
        int failed_attempts
        timestamptz locked_until
        boolean must_change
    }
    auth_sessions {
        bigint id PK
        bigint user_id FK
        varchar token_hash UK
        varchar previous_token_hash UK
        varchar csrf_token_hash
        int provider_id FK
        bigint identity_id FK
        varchar ip
        varchar user_agent
        timestamptz created_at
        timestamptz last_seen_at
        timestamptz idle_expires_at
        timestamptz expires_at
        timestamptz revoked_at
        varchar revoked_reason
    }
    user_tokens {
        bigint id PK
        bigint user_id FK
        varchar purpose
        varchar token_hash UK
        json context
        bigint created_by FK
        timestamptz created_at
        timestamptz expires_at
        timestamptz used_at
    }
    login_attempts {
        bigint id PK
        varchar email_hash
        varchar ip
        boolean success
        timestamptz at
    }
    roles {
        int id PK
        varchar code UK
        varchar name
        text description
        boolean is_active
        timestamptz created_at
        timestamptz updated_at
    }
    permissions {
        int id PK
        varchar code UK
        varchar name
        text description
        varchar module
        varchar resource
        varchar action
        boolean is_active
        timestamptz created_at
    }
    role_permissions {
        int role_id PK, FK
        int permission_id PK, FK
        timestamptz granted_at
    }
    user_role_assignments {
        bigint id PK
        bigint user_id FK
        int role_id FK
        int scope_type_id FK
        bigint scope_id
        bigint assigned_by FK
        timestamptz assigned_at
        timestamptz revoked_at
        bigint revoked_by FK
        text revoke_reason
    }
    audit_logs {
        bigint id PK
        bigint actor_user_id FK
        varchar event_type
        varchar resource_type
        varchar resource_id
        varchar result
        varchar ip
        varchar user_agent
        json context
        timestamptz at
    }
```

**Noticias** (`diagrams/mer_noticias.mmd`)

```mermaid
erDiagram
    news_statuses ||--o{ news : "estado"
    news_statuses ||--o{ news_status_transitions : "origen y destino"
    news_relevance_levels ||--o{ news : "relevancia"
    news_categories ||--o{ news : "categoría principal"
    news_templates |o--o{ news : "plantilla (NULL = predeterminada)"
    news ||--o{ news_scopes : "alcance"
    news ||--o{ news_people : "personas por ORCID"
    news_person_types ||--o{ news_people : "tipo"
    news_relationship_types ||--o{ news_people : "relación"
    news ||--o{ news_category_links : "categorías adicionales"
    news_categories ||--o{ news_category_links : "categoría"
    news ||--o{ news_media : "galería"
    news ||--o{ news_tags : "etiquetas"
    news ||--o{ news_history : "historial"
    news_statuses ||--o{ news_history : "estado origen y destino"
    news_statuses {
        int id PK
        varchar code UK
        varchar name
        boolean is_initial
        boolean is_public
        boolean is_editable
        boolean is_archived
    }
    news_status_transitions {
        int id PK
        varchar action
        int from_status_id FK
        int to_status_id FK
        varchar required_permission FK
        boolean requires_reason
    }
    news_relevance_levels {
        int id PK
        varchar code UK
        varchar name
        int weight
    }
    news_person_types {
        int id PK
        varchar code UK
        varchar name
        varchar source_table
    }
    news_relationship_types {
        int id PK
        varchar code UK
        varchar name
    }
    news_categories {
        int id PK
        varchar name UK
    }
    news_templates {
        int id PK
        varchar name UK
        varchar layout
        varchar image_size
        varchar image_ratio
        varchar title_size
        boolean is_default
        timestamptz created_at
        timestamptz updated_at
    }
    news {
        int id PK
        varchar title
        varchar slug UK
        text summary
        text content
        varchar image_url
        text image_caption
        int category_id FK
        bigint author_id FK
        int relevance_level_id FK
        int priority
        boolean is_featured
        boolean is_pinned
        timestamptz start_at
        timestamptz end_at
        timestamptz published_at
        timestamptz created_at
        timestamptz updated_at
        int status_id FK
        int template_id FK
    }
    news_scopes {
        int id PK
        int news_id FK
        int scope_type_id FK
        bigint scope_id
        timestamptz created_at
    }
    news_people {
        int id PK
        int news_id FK
        int person_type_id FK
        varchar orcid
        int relationship_type_id FK
        timestamptz created_at
    }
    news_category_links {
        int news_id PK, FK
        int category_id PK, FK
        int position
    }
    news_media {
        int id PK
        int news_id FK
        varchar kind
        varchar url
        varchar title
        text caption
        varchar provider
        int position
        timestamptz created_at
    }
    news_tags {
        int news_id PK, FK
        varchar tag PK
    }
    news_history {
        int id PK
        int news_id FK
        bigint actor_id FK
        varchar action
        int from_status_id FK
        int to_status_id FK
        text reason
        timestamptz at
    }
```

**Organización** (`diagrams/mer_organizacion.mmd`)

```mermaid
erDiagram
    org_unit_types |o--o{ org_unit_types : "jerarquía (parent_type_id)"
    faculties ||--o{ academic_programs : "programas"
    org_unit_types {
        int id PK
        varchar code UK
        varchar name
        varchar source_table
        int parent_type_id FK
        varchar parent_column
        boolean is_institutional
    }
    faculties {
        int id PK
        varchar name
        boolean is_active
        timestamptz synced_at
    }
    research_centers {
        int id PK
        varchar code
        varchar name
        varchar acronym
        boolean is_active
        date date_created
        date date_closed
        timestamptz synced_at
    }
    academic_programs {
        int id PK
        varchar name
        int faculty_id FK
        varchar code_snies
        varchar level_academic
        varchar level_education
        varchar modality
        boolean is_active
        timestamptz synced_at
    }
```

**Analítica y privacidad** (`diagrams/mer_analitica_privacidad.mmd`)

```mermaid
erDiagram
    news ||--o{ news_analytics_views : "lecturas (CASCADE)"
    news ||--o{ news_analytics_shares : "compartidos (CASCADE)"
    users |o--o{ privacy_policies : "creada por"
    users |o--o{ privacy_consents : "usuario con sesión (opcional)"
    news_analytics_views {
        bigint id PK
        int news_id FK
        varchar session_id
        varchar visitor_hash
        date day
        timestamptz viewed_at
        timestamptz last_seen_at
        int active_seconds
        varchar source
        varchar referrer_host
        varchar device
        varchar browser
        varchar os
        boolean is_entry
        int from_news_id
    }
    news_analytics_shares {
        bigint id PK
        int news_id FK
        varchar session_id
        varchar channel
        date day
        timestamptz at
    }
    privacy_policies {
        int id PK
        varchar kind
        int version UK
        varchar title
        text summary
        text content
        timestamptz effective_at
        boolean requires_reconsent
        timestamptz created_at
        bigint created_by FK
        timestamptz updated_at
    }
    privacy_cookie_categories {
        int id PK
        varchar code UK
        varchar name
        text description
        text purpose
        json technologies
        text retention
        boolean is_required
        boolean is_available
        int sort
        timestamptz updated_at
    }
    privacy_consents {
        bigint id PK
        varchar subject_id
        bigint user_id FK
        int policy_version
        json categories
        varchar method
        varchar status
        timestamptz decided_at
        timestamptz expires_at
    }
    news {
        int id PK
    }
    users {
        bigint id PK
    }
```

**Relaciones entre dominios** (`diagrams/mer_relaciones_entre_dominios.mmd`)

```mermaid
erDiagram
    users ||--o{ news : "author_id"
    users ||--o{ news_history : "actor_id"
    permissions ||--o{ news_status_transitions : "required_permission (code)"
    org_unit_types ||--o{ news_scopes : "scope_type_id"
    org_unit_types |o--o{ user_role_assignments : "scope_type_id"
    users ||--o{ user_role_assignments : "user_id"
    news ||--o{ news_analytics_views : "news_id"
    users |o--o{ privacy_consents : "user_id"
```

### V.6 Migraciones Alembic

Cadena lineal en `migrations/versions/`; la aplicación no migra sola: `alembic upgrade head` es un paso explícito (`app/main.py:11`). `alembic.ini` deja `sqlalchemy.url` vacío (línea 90): la URL sale de `DATABASE_URL` en `migrations/env.py`, que importa los cinco módulos de tablas, usa `render_as_batch` en SQLite, desactiva las claves foráneas durante la migración y verifica `PRAGMA foreign_key_check` al terminar.

| Revisión | Nombre | Efecto |
|---|---|---|
| 0001 | esquema_inicial | Crea 29 tablas (noticias, organización, IAM, auditoría) y el trigger de solo PostgreSQL en `audit_logs` |
| 0002 | catalogos_noticias | Datos iniciales: 7 estados, transiciones (con `required_role`), 3 niveles de relevancia, 5 tipos de persona, 7 relaciones y 6 tipos de unidad |
| 0003 | iam_datos_iniciales | Catálogos IAM, 22 permisos y los roles `super_admin`, `admin`, `editor`, `reviewer`, `publisher`, `viewer` y `user` |
| 0004 | noticias_usan_permisos_iam | Las transiciones pasan de `required_role` a `required_permission` (FK a `permissions.code`); autor y actor pasan a FK de `users` |
| 0005 | personas_por_orcid | `news_people` pasa de `person_id` numérico a `orcid`; **se eliminan** las asociaciones sin ORCID y el retroceso pierde datos |
| 0006 | rol_centro_investigacion | Rol `research_center` con permisos `news.view`, `news.create`, `news.update` y `news.submit` |
| 0007 | analitica_noticias | Crea `news_analytics_views` y `news_analytics_shares`; permiso `news.analytics` para `super_admin`, `admin`, `publisher` y `research_center` |
| 0008 | privacidad_consentimiento | Crea las tres tablas de privacidad y el permiso `privacy.manage` (`super_admin` y `admin`) |
| 0009 | sin_google_fonts | Solo datos: quita Google Fonts de las tecnologías declaradas |
| 0010 | marca_consentimiento | Solo datos: declara la cookie necesaria `cris_consent_set` |
| 0011 | categorias_medios_plantillas | Crea `news_category_links`, `news_media`, `news_templates`, la columna `news.template_id` y el permiso `news.manage_templates` (`super_admin` y `admin`) |

La prueba `tests/integration/test_migrations.py` valida que el esquema sea reversible y sin deriva respecto de los modelos (pasa; ver Anexo C).

### V.7 Estado de `news.db` (local)

`news.db` (raíz del proyecto, SQLite, ignorada por git; última modificación 11/11/2026) **está desactualizada respecto de las migraciones**: contiene 16 tablas (`academic_programs`, `faculties`, `news`, `news_categories`, `news_history`, `news_people`, `news_person_types`, `news_relationship_types`, `news_relevance_levels`, `news_scope_types`, `news_scopes`, `news_status_transitions`, `news_statuses`, `news_tags`, `org_unit_types`, `research_centers`, comprobado en modo de solo lectura), no tiene `alembic_version`, carece de las tablas IAM, de analítica y de privacidad, y su `news_status_transitions` conserva `required_role` (esquema previo a la migración 0004). Solo tiene filas en catálogos (por ejemplo 7 estados y 12 transiciones; `news` tiene 0). La tabla `news_scope_types` no existe en ningún modelo ni migración vigente (inf: residuo de un módulo de siembra eliminado; solo queda su `.pyc`). Consecuencia (inf): con `DATABASE_URL` sin definir la aplicación apuntaría a ese archivo y fallaría al consultar tablas inexistentes. No se leyó el contenido de las filas.

---

## VI. Estructura documental

### VI.1 Documentación existente

| Documento | Contenido | Estado |
|---|---|---|
| `uses_case/README.md` (101 líneas) | Catálogo de casos de uso CU-01 a CU-32 con permiso y alcance; instrucciones para generar los diagramas (`java -jar plantuml.jar -tpng uses_case/*.puml`) | Vigente; la carpeta se llama `uses_case` y el README cita `use_cases` (inconsistencia de nombre) |
| `uses_case/*.puml` (10) y `_estilo.iuml` | Diagramas de casos de uso por rol y máquina de estados editorial (ver VI.2) | Fuentes sin imágenes generadas en el repositorio (inf) |
| `migrations/README` | Texto genérico de Alembic | No verificado en detalle |
| Docstrings de módulo | Decisiones de diseño en `app/shared/config.py`, `database.py`, `main.py`, `tables.py`, rutas y migraciones; instrucciones de carga en `tests/load/` y `tests/postgres/test_postgres.py` | Vigentes |
| `docs/inventario-tecnico/` | Este inventario y sus diagramas | Nuevo (16/12/2026) |

### VI.2 Diagramas PlantUML existentes

`01_visitante`, `02_usuario`, `03_consulta` (rol `viewer`), `04_editor`, `05_centro_investigacion` (rol con alcance de centro), `06_revisor`, `07_publicador`, `08_administrador` (con Metri-K como actor del sistema), `09_super_administrador` y `10_flujo_editorial` (máquina de estados con acción y permiso por transición). Todos en `uses_case/`, con `_estilo.iuml` como estilo común.

### VI.3 Documentación faltante

- `README.md` en la raíz con instalación, variables, arranque y despliegue.
- Guía de operación: copias de seguridad de la base de datos, rotación de `SECRET_KEY`, limpieza de la caché de medios y restauración.
- Documentación OpenAPI personalizada (solo existe la generada por FastAPI).
- Diccionario de datos fuera de los modelos (este inventario lo cubre en V.3).
- `CHANGELOG`, registro de decisiones de arquitectura, Dockerfile o `docker-compose`, y CI/CD.
- Carpetas compartidas y ubicación en el sistema de gestión documental institucional: **PENDIENTE DE VALIDACIÓN**.

---

## VII. Accesos, roles y contactos

### VII.1 Plataformas y accesos

Nunca se registran contraseñas ni tokens: solo la variable o ubicación donde residen.

| Plataforma | URL | Rol | Método de autenticación | Contraseña / Token | Custodio |
|---|---|---|---|---|---|
| API modulo_noticias (local) | Puerto de `uvicorn` no fijado en el repositorio; documentación en `/docs` | Usuario con roles IAM (VII.2) | Cookie de sesión y `X-CSRF-Token`; contraseña o Microsoft Entra ID | No se registra en este documento; ubicación: variable `SECRET_KEY` (firma de estados y cookies) en `.env` local no versionado | Responsable local; custodio institucional **PENDIENTE DE VALIDACIÓN** |
| Base de datos | Host definido en `DATABASE_URL` (valor no publicado) | Usuario de base de datos definido en el `.env` | Credenciales dentro de la URL de conexión | No se registra en este documento; ubicación: variable `DATABASE_URL` en `.env` local no versionado | **PENDIENTE DE VALIDACIÓN** |
| Base de datos de pruebas (PostgreSQL) | Host definido en `TEST_DATABASE_URL` | Usuario de pruebas | Credenciales dentro de la URL | No se registra en este documento; ubicación: variable `TEST_DATABASE_URL` en `.env` local no versionado | **PENDIENTE DE VALIDACIÓN** |
| Microsoft Entra ID | Autoridad de inicio de sesión de Microsoft con el tenant de `MICROSOFT_TENANT_ID` | Aplicación registrada (OIDC) | Código de autorización y PKCE | No se registra en este documento; ubicación: variable `MICROSOFT_CLIENT_SECRET` en `.env` local no versionado | **PENDIENTE DE VALIDACIÓN** (titular del registro de la aplicación) |
| API Metri-K | `https://metrik.unisimon.edu.co/back/api` (por defecto; `METRIK_API_URL`) | Lectura de dependencias | Sin credencial en el código (inf: acceso abierto en esa ruta) | No aplica | Área titular de Metri-K, **PENDIENTE DE VALIDACIÓN** |
| Servidor SMTP | Host por `SMTP_HOST` y puerto `SMTP_PORT` (587 por defecto) | Cuenta de envío (`SMTP_USER`, `SMTP_FROM`) | STARTTLS con usuario y clave | No se registra en este documento; ubicación: variable `SMTP_PASSWORD` en `.env` local no versionado | **PENDIENTE DE VALIDACIÓN** |
| CLI IAM `create-admin` | Línea de comandos local | `super_admin` inicial | Clave por variable de entorno o solicitada por consola | No se registra en este documento; ubicación: variable `ADMIN_PASSWORD` del entorno o entrada interactiva | Responsable local |
| Prueba de carga k6 | `tests/load/k6_lecturas.js` | Administrador de prueba en base desechable | Clave por variable de entorno | No se registra en este documento; ubicación: variable `K6_ADMIN_PASSWORD` del entorno | Responsable local |
| GitHub | Repositorio `JuanArenas2002/modulo_noticias` | Propietario de la cuenta | Credencial de Git del equipo (no documentada) | No aplica en el repositorio | Responsable local |

No existen claves de API propias (no hay `X-API-Key` en este proyecto). Las cuentas de prueba usan valores ficticios definidos en `tests/conftest.py` y `tests/support.py`; no se encontraron contraseñas reales en el código (inf: no se revisó cada archivo).

### VII.2 Roles y permisos IAM

El control de acceso es RBAC con alcance: un rol se asigna a un usuario con alcance institucional (sin tipo de unidad) o sobre una unidad (`org_unit_types` más `scope_id`); los permisos efectivos se recalculan en cada petición, sin caché (`app/modules/iam/application/use_cases/authorization/load_principal.py:11`). `super_admin` no es un comodín en código: recibe todos los permisos por datos (docstring de la migración 0003).

| Rol | Permisos | Origen |
|---|---|---|
| `super_admin` | Todos los declarados (25: los 22 de 0003 más `news.analytics`, `privacy.manage` y `news.manage_templates`) | 0003, 0007, 0008 y 0011 |
| `admin` | Todos menos `permissions.manage` (24) | 0003, 0007, 0008 y 0011 |
| `editor` | news.view, news.create, news.update, news.submit | 0003 |
| `reviewer` | news.view, news.review, news.approve | 0003 |
| `publisher` | news.view, news.publish, news.archive, news.curate, news.analytics | 0003 y 0007 |
| `viewer` | news.view | 0003 |
| `user` | ninguno | 0003 |
| `research_center` | news.view, news.create, news.update, news.submit, news.analytics (se asigna con alcance de centro) | 0006 y 0007 |

Permisos de la migración 0003 (22): `audit.view`, `news.view`, `news.create`, `news.update`, `news.submit`, `news.review`, `news.approve`, `news.publish`, `news.archive`, `news.curate`, `news.manage_categories`, `organization.sync`, `permissions.manage`, `permissions.view`, `roles.manage`, `roles.view`, `users.create`, `users.delete`, `users.manage_roles`, `users.manage_sessions`, `users.update`, `users.view`. Posteriores: `news.analytics` (0007), `privacy.manage` (0008) y `news.manage_templates` (0011). El estado real de los roles en una base concreta puede diferir si se editaron por API (**PENDIENTE DE VALIDACIÓN** con una consulta a la base migrada).

### VII.3 Variables de entorno (solo nombres)

| Grupo | Variables |
|---|---|
| Base de datos | `DATABASE_URL`, `DB_POOL_SIZE`, `DB_MAX_OVERFLOW`, `TEST_DATABASE_URL`, `IAM_TEST_DATABASE_URL` |
| Entorno y seguridad | `ENVIRONMENT`, `SECRET_KEY`, `CORS_ORIGINS`, `COOKIE_SECURE`, `COOKIE_DOMAIN`, `COOKIE_SAMESITE`, `SESSION_COOKIE_NAME`, `CSRF_COOKIE_NAME`, `DOTENV_PATH` |
| Sesión y contraseñas | `SESSION_IDLE_MINUTES`, `SESSION_ABSOLUTE_HOURS`, `PASSWORD_MIN_LENGTH`, `PASSWORD_MAX_LENGTH`, `LOGIN_MAX_FAILURES`, `LOGIN_LOCK_MINUTES`, `RATE_LIMIT_WINDOW_MINUTES`, `RATE_LIMIT_PER_IP`, `RESET_TOKEN_MINUTES`, `INVITATION_TOKEN_HOURS`, `VERIFY_TOKEN_HOURS` |
| Frontend | `FRONTEND_URL`, `FRONTEND_LOGIN_PATH` |
| Microsoft | `MICROSOFT_CLIENT_ID`, `MICROSOFT_TENANT_ID`, `MICROSOFT_CLIENT_SECRET`, `MICROSOFT_REDIRECT_URI`, `MICROSOFT_POST_LOGOUT_REDIRECT_URI`, `MICROSOFT_AUTHORITY`, `MICROSOFT_ALLOWED_TENANTS`, `MICROSOFT_AUTO_PROVISION` |
| Correo | `MAIL_BACKEND`, `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `SMTP_FROM`, `SMTP_STARTTLS` |
| Imágenes y organización | `MEDIA_DIR`, `MAX_IMAGE_MB`, `METRIK_API_URL` |
| Analítica y operación | `ANALYTICS_RETENTION_DAYS`, `ADMIN_PASSWORD` |
| Prueba de carga | `K6_ADMIN_PASSWORD`, `BASE`, `PICO`, `MESETA`, `NOTICIAS` |

`.env.example` solo documenta 9 de ellas (`DATABASE_URL`, `TEST_DATABASE_URL`, `FRONTEND_URL`, `FRONTEND_LOGIN_PATH` y cinco `MICROSOFT_*`); el resto se descubre leyendo `app/shared/config.py`. En `staging` y `production` la aplicación no arranca si `SECRET_KEY` tiene menos de 32 caracteres, `COOKIE_SECURE` no es verdadero, `MAIL_BACKEND` no es `smtp` (o falta `SMTP_HOST`) o `FRONTEND_URL` no es https (`app/shared/config.py:148-158`).

### VII.4 Contactos

| Entidad / proveedor | Contacto técnico | Canal de contacto | Plataforma que soporta |
|---|---|---|---|
| Universidad Simón Bolívar, Vicerrectoría de Investigación, Extensión e Innovación | Juan Manuel Arenas Perdomo (Profesional Junior de Investigación y Gestor de Metri-K) | **PENDIENTE DE VALIDACIÓN** | modulo_noticias |
| Líder de área o supervisor directo | **PENDIENTE DE VALIDACIÓN** | **PENDIENTE DE VALIDACIÓN** | Decisiones de alcance y custodia |
| Departamento de TI | **PENDIENTE DE VALIDACIÓN** | **PENDIENTE DE VALIDACIÓN** | Servidores, base de datos y correo |
| Responsable de Metri-K (API de dependencias) | **PENDIENTE DE VALIDACIÓN** | **PENDIENTE DE VALIDACIÓN** | Sincronización de organización |
| Administrador del registro de la aplicación en Microsoft Entra ID | **PENDIENTE DE VALIDACIÓN** | **PENDIENTE DE VALIDACIÓN** | Inicio de sesión con Microsoft |

El código no contiene contactos; no se registran direcciones de correo ni teléfonos en este documento.

---

## VIII. Elementos complementarios

### VIII.1 Procesos en segundo plano y tareas programadas

- No hay cron, scheduler ni colas. La publicación programada y las vigencias se resuelven al consultar.
- Los correos (invitación, verificación, recuperación, enlace de identidad) se envían con `BackgroundTasks` de FastAPI (`auth_routes.py:47`, `admin_routes.py:57`); si el proceso se detiene antes de enviarlos se pierden (inf).
- Comandos de línea de comandos (manuales): `python -m app.modules.iam.presentation.cli create-admin --email <correo> --first <nombre> --last <apellido>` (la clave sale de la variable `ADMIN_PASSWORD` o se solicita por consola; `app/modules/iam/presentation/cli.py:49-67`) y `python -m app.modules.analytics.presentation.cli purge [--days N]` (borra lecturas y compartidos anteriores a N días; mínimo 30; por defecto `ANALYTICS_RETENTION_DAYS`, 760).
- Scripts de carga (no ejecutados): `tests/load/preparar_bd.py` (esquema desechable en una base *test*, siembra 40 noticias y 300 000 lecturas) y `tests/load/k6_lecturas.js` (escenarios de pico y meseta; usa `X-Forwarded-For`, por lo que `uvicorn` debe confiar en 127.0.0.1).

### VIII.2 Cachés

Todas por proceso (se pierden al reiniciar y no se comparten entre workers): analítica pública de 30 s (`analytics/infrastructure/repository.py:105`); versión de política que exige reconsentimiento (`privacy/infrastructure/repository.py:14`); contador del limitador de solicitudes acotado a 50 000 claves (`app/shared/rate_limit.py:6-22`); claves JWKS de Entra por 3600 s y cliente Entra único (`entra_oidc_client.py:41-42`; `dependencies.py`). No hay caché de permisos. Las variantes WebP de imagen se guardan en disco con escritura atómica.

### VIII.3 Limitación de solicitudes

`Limiter` en memoria por proceso con ventana de un minuto (`app/shared/rate_limit.py`): analítica 240 eventos por minuto por IP (`analytics/presentation/routes.py:38`) y consentimientos 30 por minuto por IP (`privacy/presentation/routes.py:38`). Aparte, el inicio de sesión y la recuperación usan un límite por IP calculado sobre registros en base de datos (`RATE_LIMIT_PER_IP`, 30 por ventana de `RATE_LIMIT_WINDOW_MINUTES`, 15; `login_with_password.py:30` y `authentication/common.py:41`). Con varios workers el tope en memoria se multiplica (documentado en el propio código).

### VIII.4 Registro (logging)

Solo el correo usa `logging` (`app/shared/mailer.py:9`; `ConsoleMailer` emite un `warning` con el cuerpo del correo, incluidos enlaces de un solo uso, solo en desarrollo). No hay configuración de logging de la aplicación ni middleware de registro de peticiones (inf: sin otros `getLogger`); `uvicorn` y SQLAlchemy usan su registro por defecto. La trazabilidad funcional está en `audit_logs` y `news_history`.

### VIII.5 Manejo de errores

`DomainError` y subclases (`app/shared/exceptions.py`): 400 base, 401 `UnauthorizedError`, 403 `ForbiddenError`, 404 `NotFoundError`, 409 `ConflictError`, 422 `InvalidDataError`, 429 `TooManyRequestsError`; manejador global con cuerpo `{"detail": "..."}`. Los errores de validación de FastAPI devuelven 422 con su formato estándar. Las fallas de red hacia Metri-K producen 502 y hacia Entra un 401 genérico. El callback de Microsoft siempre redirige al frontend sin detalles internos. Detrás de un proxy se debe lanzar `uvicorn` con `--proxy-headers --forwarded-allow-ips=<ip>` (comentario de `request_meta` en `dependencies.py`).

### VIII.6 Instalación y arranque (comandos documentados en el código)

No existe README de instalación; lo siguiente se reconstruye de los comentarios del código y de los archivos de configuración:

1. Crear el entorno virtual con Python 3.15 e instalar `pip install -r requirements-dev.txt` (o `requirements.txt` sin pruebas).
2. Crear un `.env` local a partir de `.env.example` y completar las variables de VII.3 (no versionar).
3. Aplicar las migraciones: `alembic upgrade head` (paso explícito; la aplicación no migra sola, `app/main.py:11`). Con `DATABASE_URL` sin definir se usaría `news.db`, desactualizada (V.7).
4. Crear el administrador inicial con el comando de VIII.1.
5. Arrancar: `uvicorn app.main:app` (comando mostrado en `tests/load/k6_lecturas.js:4`, con `--port 8006 --workers 4`).
6. Pruebas: `.venv\Scripts\python.exe -m pytest -q` desde la raíz (Anexo C).

### VIII.7 CORS y seguridad HTTP

CORS solo si `CORS_ORIGINS` está definida, con métodos GET, POST, PUT, PATCH y DELETE y cabeceras `Content-Type` y `X-CSRF-Token` (`app/main.py:22-26`). Cookies con prefijo `__Host-` en producción.

### VIII.8 Deuda técnica

- Marcadores `ponytail:` (atajos deliberados): limitador en memoria (`app/shared/rate_limit.py:6`); permisos sin caché (`load_principal.py:11`); lista mínima de contraseñas comunes (`password_policy.py:6`); imágenes huérfanas sin limpieza (`local_media_storage.py:21`); caché de privacidad por proceso (`privacy/infrastructure/repository.py:14`); analítica sin agregados diarios (`analytics/infrastructure/tables.py:8`), con caché por proceso (`repository.py:105`) y ordenamiento en Python (`use_cases.py:99`); alta de administrador sin verificación de correo (`manage_users.py:109`); zona horaria fija de Bogotá (`analytics/domain/rules.py:17`).
- `news.db` desactualizada y valor por defecto de `DATABASE_URL` apuntando a ella (`database.py:8`).
- Carpeta `uses_case` con nombre inconsistente con el README (`use_cases`).
- Residuo `seed.cpython-315.pyc` sin fuente en `app/modules/news/infrastructure/persistence/__pycache__/` (inf).
- Patrones repetidos: fábricas `Repos` y `Ctx` en cada router; alias `_Limiter = Limiter` «usado por las pruebas» en la analítica.
- Sin README, sin Dockerfile, sin CI.
- Las pruebas sustituyen correo, Entra y Metri-K por dobles (`tests/conftest.py:94-106`): el código real de Entra y Metri-K no se ejercita en pruebas automáticas (inf).

### VIII.9 Diagramas embebidos

**Arquitectura** (`diagrams/arquitectura.mmd`)

```mermaid
flowchart LR
    FE["Frontend CRIS-UNISIMON<br/>(otro repositorio)"] -->|"HTTP JSON + cookies + X-CSRF-Token"| API
    subgraph API["FastAPI app.main:app (88 endpoints)"]
        direction TB
        R["Routers (presentation)"] --> UC["Casos de uso (application)"]
        UC --> DOM["Dominio: entidades, servicios, repositorios abstractos"]
        UC --> INF["Infraestructura: repositorios SQLAlchemy, mappers"]
        M1["iam"] --- R
        M2["news"] --- R
        M3["organization"] --- R
        M4["analytics"] --- R
        M5["privacy"] --- R
    end
    INF --> DB[("SQLite (news.db por defecto)<br/>o PostgreSQL vía DATABASE_URL")]
    INF --> FS[["Disco local MEDIA_DIR<br/>(imágenes y variantes WebP)"]]
    API -->|"OIDC + PKCE, timeout 15 s"| ENTRA["Microsoft Entra ID"]
    API -->|"GET faculty, center, program, timeout 20 s"| METRIK["API Metri-K"]
    API -->|"SMTP STARTTLS, timeout 15 s (segundo plano)"| SMTP["Servidor SMTP"]
    ALEMBIC["alembic upgrade head<br/>(paso manual)"] --> DB
```

**Secuencia de autenticación** (`diagrams/secuencia_autenticacion.mmd`)

```mermaid
sequenceDiagram
    autonumber
    actor U as Usuario
    participant FE as Frontend
    participant API as API (auth_routes)
    participant DB as Base de datos
    participant EN as Microsoft Entra ID
    Note over U,API: Opción A: contraseña
    U->>FE: correo y contraseña
    FE->>API: POST /api/auth/login
    API->>DB: cuenta intentos por IP y por correo (hash)
    API->>API: verifica Argon2id y bloqueo (5 fallos, 15 min)
    API->>DB: crea auth_sessions (solo hash SHA-256 del token)
    API-->>FE: 200 {user, csrf_token} + cookies de sesión y CSRF
    FE->>API: peticiones con cookie + X-CSRF-Token (métodos no seguros)
    FE->>API: POST /api/auth/refresh (rota token, detecta reutilización)
    Note over U,EN: Opción B: Microsoft Entra ID
    U->>FE: Iniciar con Microsoft
    FE->>API: GET /api/auth/microsoft/login
    API-->>U: 302 a Entra (código + PKCE) + cookie oidc_flow firmada
    U->>EN: autentica
    EN-->>API: GET /api/auth/microsoft/callback?code&state
    API->>EN: intercambia código y valida id_token (RS256, JWKS, nonce)
    API->>DB: resuelve identidad por (proveedor, tid, oid) y crea sesión
    API-->>U: 302 al frontend (éxito o error genérico)
    U->>FE: Cerrar sesión
    FE->>API: POST /api/auth/logout (+ X-CSRF-Token)
    API->>DB: revoca la sesión
    API-->>FE: 200 {federated_logout_url si aplica}
```

**Despliegue** (`diagrams/despliegue.mmd`)

```mermaid
flowchart TB
    subgraph DEV["Desarrollo: equipo local del responsable (inf, sin despliegue documentado)"]
        VENV[".venv Python 3.15.2"] --> UV["uvicorn app.main:app"]
        UV --> SQ[("news.db SQLite local<br/>(desactualizado)")]
        UV --> MED[["data/media (vacía)"]]
        ENVF[".env local no versionado"] -.-> UV
    end
    subgraph PRU["Pruebas: PENDIENTE DE VALIDACIÓN"]
        P1["Sin evidencia de ambiente.<br/>Las pruebas automáticas usan SQLite temporal;<br/>soporte PostgreSQL con TEST_DATABASE_URL"]
    end
    subgraph PRO["Producción: PENDIENTE DE VALIDACIÓN"]
        P2["Sin Dockerfile, CI ni guía de despliegue.<br/>El código exige ENVIRONMENT=production con SECRET_KEY,<br/>COOKIE_SECURE, SMTP y FRONTEND_URL https"]
    end
    DEV -->|"GitHub: JuanArenas2002/modulo_noticias (rama main)"| GH[("Repositorio remoto")]
    UV -->|"HTTPS salida"| EXT["Entra ID, API Metri-K, SMTP"]
```

**Flujo editorial** (`diagrams/flujo_editorial.mmd`)

```mermaid
stateDiagram-v2
    [*] --> draft : create (news.create)
    draft --> in_review : submit (news.submit)
    rejected --> in_review : submit (news.submit)
    in_review --> approved : approve (news.approve)
    in_review --> rejected : reject (news.review, con motivo)
    approved --> published : publish (news.publish)
    approved --> scheduled : schedule (news.publish)
    draft --> archived : archive (news.archive)
    in_review --> archived : archive
    approved --> archived : archive
    rejected --> archived : archive
    scheduled --> archived : archive
    published --> archived : archive
```

### VIII.10 Recomendaciones (no son controles existentes; requieren decisión del responsable)

1. Redactar un `README.md` de instalación, variables y arranque, y una guía de operación con respaldos.
2. Regenerar o archivar `news.db` y cambiar el valor por defecto de `DATABASE_URL` para fallar de forma explícita si no se define.
3. Verificar el tamaño real del cuerpo al subir imágenes (lectura en bloques con tope) en lugar de confiar solo en `Content-Length`.
4. Mover el limitador de solicitudes a un almacén compartido (Redis) o al proxy si se usan varios workers.
5. Revisar el comportamiento de `POST /api/privacy/consents` con sesión activa y sin `X-CSRF-Token`.
6. Añadir reintentos con retroceso y observabilidad (logging estructurado) en las llamadas a Metri-K, Entra y SMTP.
7. Ejecutar la validación en PostgreSQL con `TEST_DATABASE_URL` y medir la cobertura de pruebas.
8. Definir con TI los ambientes de pruebas y producción, un CI básico y un `Dockerfile`.
9. Publicar las imágenes de los diagramas PlantUML y corregir el nombre de la carpeta `uses_case`.
10. Completar la revisión jurídica de las políticas v1 y la configuración de Microsoft.

---

## Anexo A. Catálogo de endpoints (88)

Leyenda de autenticación: «Pública» = sin sesión; «Sesión» = cookie de sesión; en métodos no seguros las rutas con sesión exigen la cabecera `X-CSRF-Token`; un código como `users.view` es el permiso que valida el caso de uso (`(inf)` = deducido del nombre del caso de uso, no leído línea a línea). Errores genéricos: 401 sin sesión, 403 permiso o CSRF, 404 no encontrado, 409 conflicto, 422 dato inválido, 429 límite de solicitudes. Fuente: nombres de archivo relativos a `app/modules/iam/presentation/routes/` (`auth_routes.py`, `admin_routes.py`) y `app/modules/news/presentation/routes/` (`catalog_routes.py`, `news_routes.py`), a `app/modules/organization/presentation/routes/` (`organization_routes.py`), y `analytics/...` y `privacy/...` relativos a `app/modules/`.

| Método | Endpoint | Módulo | Descripción | Parámetros | Respuesta | Autenticación | Fuente |
|---|---|---|---|---|---|---|---|
| GET | /api/auth/providers | Autenticación | Proveedores de acceso habilitados (contraseña, Microsoft) | — | ProvidersResponse {password, microsoft} | Pública | auth_routes.py:52 |
| POST | /api/auth/login | Autenticación | Inicio de sesión con contraseña; fija cookies de sesión y CSRF; límite por IP y bloqueo tras fallos | Body LoginDTO | LoginResponse {user, csrf_token}; 401 genérico, 429, bloqueo | Pública | auth_routes.py:58 |
| POST | /api/auth/logout | Autenticación | Cierra la sesión actual | — | LogoutResponse {federated_logout_url} (solo proveedor Microsoft); 401, 403 | Sesión + CSRF | auth_routes.py:66 |
| GET | /api/auth/me | Autenticación | Datos del usuario autenticado | — | MeResponse; 401 | Sesión | auth_routes.py:75 |
| GET | /api/auth/me/permissions | Autenticación | Permisos efectivos del usuario autenticado | — | PermissionsResponse; 401, 403 si debe cambiar la contraseña | Sesión | auth_routes.py:80 |
| POST | /api/auth/refresh | Autenticación | Rota el token de sesión (detecta reutilización) y entrega nuevo token CSRF | — | CsrfResponse; 401, 403 | Cookie de sesión + CSRF | auth_routes.py:86 |
| POST | /api/auth/register | Autenticación | Acepta una invitación y crea la cuenta | Body con token de invitación | 201 MeResponse | Token de invitación | auth_routes.py:95 |
| POST | /api/auth/verify-email | Autenticación | Verifica el correo con token de un solo uso | Body token | MessageResponse | Token | auth_routes.py:102 |
| POST | /api/auth/forgot-password | Autenticación | Solicita recuperación de contraseña; respuesta genérica; correo en segundo plano | Body correo | 202 MessageResponse (genérico) | Pública | auth_routes.py:108 |
| POST | /api/auth/reset-password | Autenticación | Restablece la contraseña con token | Body token y contraseña nueva | MessageResponse | Token | auth_routes.py:115 |
| POST | /api/auth/change-password | Autenticación | Cambia la contraseña propia y cierra las demás sesiones | Body contraseña actual y nueva | MessageResponse | Sesión + CSRF | auth_routes.py:122 |
| GET | /api/auth/microsoft/login | Autenticación | Inicia el flujo OIDC con Microsoft Entra ID (código + PKCE) | Query next, invitation, link, link_token | 302 a Entra + cookie oidc_flow; 404 si Microsoft no está configurado | Pública | auth_routes.py:130 |
| GET | /api/auth/microsoft/callback | Autenticación | Retorno de Entra ID; siempre redirige al frontend sin detalles internos | Query code, state | 302 (éxito o error=microsoft&code=...) | Pública | auth_routes.py:147 |
| GET | /api/users | Administración IAM | Lista paginada de usuarios | Filtros UserFilterDTO | Page[UserResponse] | users.view | admin_routes.py:63 |
| POST | /api/users | Administración IAM | Crea un usuario con contraseña temporal | Body UserCreate | 201 UserResponse | users.create | admin_routes.py:68 |
| GET | /api/users/{user_id} | Administración IAM | Detalle de usuario | Path user_id | UserResponse | users.view o el propio usuario | admin_routes.py:74 |
| PATCH | /api/users/{user_id} | Administración IAM | Actualiza datos del usuario | Path user_id; body parcial | UserResponse | users.update | admin_routes.py:79 |
| POST | /api/users/{user_id}/password | Administración IAM | Fija contraseña a un usuario y cierra sus sesiones | Path user_id; body contraseña | UserResponse | users.update (inf) | admin_routes.py:84 |
| DELETE | /api/users/{user_id} | Administración IAM | Eliminación lógica de usuario | Path user_id | 204 | users.delete | admin_routes.py:90 |
| POST | /api/users/{user_id}/activate | Administración IAM | Activa un usuario | Path user_id; body opcional ReasonDTO | UserResponse | users.update (inf) | admin_routes.py:95-103 |
| POST | /api/users/{user_id}/deactivate | Administración IAM | Desactiva un usuario | Path user_id; body opcional ReasonDTO | UserResponse | users.update (inf) | admin_routes.py:95-103 |
| POST | /api/users/{user_id}/block | Administración IAM | Bloquea un usuario | Path user_id; body opcional ReasonDTO | UserResponse | users.update (inf) | admin_routes.py:95-103 |
| POST | /api/users/{user_id}/unblock | Administración IAM | Desbloquea un usuario | Path user_id; body opcional ReasonDTO | UserResponse | users.update (inf) | admin_routes.py:95-103 |
| POST | /api/users/{user_id}/unlock | Administración IAM | Quita el bloqueo temporal por intentos fallidos | Path user_id | UserResponse | users.update (inf) | admin_routes.py:107 |
| POST | /api/users/{user_id}/resend-invitation | Administración IAM | Reenvía la invitación por correo (segundo plano) | Path user_id | MessageResponse | users.create (inf) | admin_routes.py:113 |
| GET | /api/users/{user_id}/sessions | Administración IAM | Sesiones activas de un usuario | Path user_id | list[SessionResponse] | users.manage_sessions o el propio usuario | admin_routes.py:119 |
| DELETE | /api/users/{user_id}/sessions/{session_id} | Administración IAM | Revoca una sesión | Path user_id, session_id | 204 | users.manage_sessions | admin_routes.py:124 |
| POST | /api/users/{user_id}/identities/microsoft/link-request | Administración IAM | Solicita vincular una identidad Microsoft (enlace de un solo uso por correo) | Path user_id | MessageResponse | users.update (inf) | admin_routes.py:129 |
| DELETE | /api/users/{user_id}/identities/{identity_id} | Administración IAM | Desvincula una identidad externa | Path user_id, identity_id | 204 | users.update (inf) | admin_routes.py:137 |
| GET | /api/users/{user_id}/roles | Administración IAM | Roles activos asignados a un usuario | Path user_id | list[AssignmentResponse] | users.view / users.manage_roles (inf) | admin_routes.py:143 |
| GET | /api/users/{user_id}/role-assignments | Administración IAM | Historial de asignaciones de rol (incluye revocadas) | Path user_id | list[AssignmentResponse] | (inf) users.view / users.manage_roles | admin_routes.py:149 |
| POST | /api/users/{user_id}/roles | Administración IAM | Asigna un rol con alcance opcional | Path user_id; body rol y alcance | 201 AssignmentResponse | users.manage_roles + cada permiso del rol | admin_routes.py:155 |
| DELETE | /api/users/{user_id}/roles/{assignment_id} | Administración IAM | Revoca una asignación de rol | Path user_id, assignment_id; body opcional ReasonDTO | AssignmentResponse | users.manage_roles | admin_routes.py:160 |
| GET | /api/users/{user_id}/permissions | Administración IAM | Permisos efectivos (roles activos x permisos x alcance) | Path user_id | PermissionsResponse | (inf) users.view / users.manage_roles | admin_routes.py:165 |
| GET | /api/users/{user_id}/activity | Administración IAM | Actividad de auditoría de un usuario | Path user_id; paginación | Page[AuditResponse] | audit.view (inf) | admin_routes.py:174 |
| GET | /api/roles | Administración IAM | Lista paginada de roles | Paginación | Page[RoleResponse] | roles.view o users.manage_roles | admin_routes.py:180 |
| POST | /api/roles | Administración IAM | Crea un rol | Body RoleCreate | 201 RoleResponse | roles.manage (global) | admin_routes.py:185 |
| GET | /api/roles/{role_id} | Administración IAM | Detalle de rol | Path role_id | RoleResponse | roles.view (inf) | admin_routes.py:190 |
| PATCH | /api/roles/{role_id} | Administración IAM | Actualiza un rol | Path role_id; body parcial | RoleResponse | roles.manage | admin_routes.py:195 |
| DELETE | /api/roles/{role_id} | Administración IAM | Baja lógica de un rol; 409 si tiene asignaciones activas | Path role_id | 204 | roles.manage | admin_routes.py:200 |
| GET | /api/roles/{role_id}/permissions | Administración IAM | Códigos de permiso de un rol | Path role_id | list[str] | roles.view (inf) | admin_routes.py:206 |
| PUT | /api/roles/{role_id}/permissions | Administración IAM | Reemplaza el conjunto de permisos del rol | Path role_id; body lista de códigos | RoleResponse | roles.manage | admin_routes.py:211 |
| GET | /api/permissions | Administración IAM | Lista paginada de permisos | Paginación | Page[PermissionResponse] | permissions.view o roles.manage | admin_routes.py:218 |
| GET | /api/permissions/{permission_id} | Administración IAM | Detalle de permiso | Path permission_id | PermissionResponse | permissions.view (inf) | admin_routes.py:223 |
| POST | /api/permissions | Administración IAM | Crea un permiso | Body PermissionCreate | 201 PermissionResponse | permissions.manage (global) | admin_routes.py:228 |
| PATCH | /api/permissions/{permission_id} | Administración IAM | Actualiza un permiso | Path permission_id; body parcial | PermissionResponse | permissions.manage | admin_routes.py:233 |
| GET | /api/audit | Administración IAM | Bitácora de auditoría (solo lectura) | Filtros y paginación | Page[AuditResponse] | audit.view (global) | admin_routes.py:244 |
| POST | /api/news/lecturas | Analítica | Recibe eventos de lectura (vista, latido, compartir) sin datos personales; descarte silencioso si no hay consentimiento de analítica | Body lote de 1 a 20 eventos | 202 {accepted}; 422, 429 (240 eventos/min por IP) | Pública (cookie de consentimiento analytics) | analytics/presentation/routes.py:69 |
| GET | /api/news/analytics/overview | Analítica | KPIs, serie, procedencia, dispositivos y rankings por alcance | Rango de fechas (máx. 5 años), filtros | dict; 422 si el rango excede 5 años | news.analytics | analytics/presentation/routes.py:118 |
| GET | /api/news/analytics/live | Analítica | Lectores en vivo (latido en los últimos 45 s) | Filtros de alcance | {at, window_seconds, ...} | news.analytics | analytics/presentation/routes.py:124 |
| GET | /api/news/analytics/news | Analítica | Ranking de noticias por lecturas | sort, order, page, page_size (<=100), min_views | {total, page, page_size, items} | news.analytics | analytics/presentation/routes.py:133 |
| GET | /api/news/{news_id}/analytics | Analítica | Analítica de una noticia | Path news_id | dict + title, slug, published_at, status; 403, 404 | news.analytics sobre alguna dependencia de la noticia | analytics/presentation/routes.py:144 |
| GET | /api/news/catalogs | Catálogos | Catálogos para selectores (estados, relevancia, categorías, plantillas, tipos de persona y relación, alcance) | — | CatalogsResponse | Pública | catalog_routes.py:16 |
| POST | /api/news/categories | Catálogos | Crea una categoría | Body name | 201 CategoryResponse {id, name} | news.manage_categories (global) | catalog_routes.py:22 |
| POST | /api/news/templates | Catálogos | Crea una plantilla de presentación | Body TemplateIn | 201 TemplateResponse | news.manage_templates (global) | catalog_routes.py:34 |
| PATCH | /api/news/templates/{template_id} | Catálogos | Actualiza una plantilla | Path template_id; body parcial | TemplateResponse | news.manage_templates | catalog_routes.py:40 |
| DELETE | /api/news/templates/{template_id} | Catálogos | Elimina una plantilla; sus noticias pasan a la predeterminada | Path template_id | 204 | news.manage_templates | catalog_routes.py:46 |
| POST | /api/news | Noticias | Crea una noticia en borrador | Body NewsCreateDTO | 201 NewsResponse | news.create en todas las dependencias | news_routes.py:47 |
| GET | /api/news | Noticias | Lista noticias; público ve solo publicadas y vigentes | Query NewsFilterDTO (public, category_id, scope_type, scope_id, person_type, orcid, relevance_level, status, tag, featured, start_date, end_date, limit<=100, offset) | list[NewsResponse] | Pública; con sesión y news.view ve internas de sus dependencias | news_routes.py:53 |
| GET | /api/news/featured | Noticias | Noticias destacadas | limit 1..20 (5 por defecto) | list[NewsResponse] | Pública | news_routes.py:60 |
| GET | /api/news/{ref} | Noticias | Detalle por id numérico o slug | Path ref | NewsResponse; 404 | Pública; con sesión y news.view ve internas | news_routes.py:65 |
| PATCH | /api/news/{news_id} | Noticias | Actualiza una noticia | Path news_id; body NewsUpdateDTO | NewsResponse | news.view en ruta; news.update (borrador/rechazada) o news.curate (revisada/publicada) en el caso de uso | news_routes.py:71 |
| DELETE | /api/news/{news_id} | Noticias | Archiva la noticia (eliminación lógica con historial) | Path news_id | NewsResponse | news.archive | news_routes.py:78 |
| POST | /api/news/{news_id}/submit | Noticias | Envía a revisión (draft/rejected -> in_review) | Path news_id | NewsResponse | news.submit | news_routes.py:84 |
| POST | /api/news/{news_id}/approve | Noticias | Aprueba (in_review -> approved) | Path news_id | NewsResponse | news.approve | news_routes.py:89 |
| POST | /api/news/{news_id}/reject | Noticias | Rechaza con motivo (in_review -> rejected) | Body RejectDTO {reason, mínimo 5 caracteres} | NewsResponse | news.review | news_routes.py:94 |
| POST | /api/news/{news_id}/publish | Noticias | Publica (approved -> published; con start_at futuro queda programada) | Path news_id | NewsResponse | news.publish | news_routes.py:100 |
| POST | /api/news/{news_id}/schedule | Noticias | Programa la publicación (approved -> scheduled) | Body ScheduleDTO {start_at} | NewsResponse | news.publish | news_routes.py:106 |
| PUT | /api/news/{news_id}/image | Noticias | Sube la imagen principal (cuerpo crudo JPG/PNG/WebP, máx. MAX_IMAGE_MB) | Cuerpo binario; Content-Length | NewsResponse; 422 por tamaño o formato | news.view en ruta + permiso de edición en el caso de uso | news_routes.py:112 |
| PUT | /api/news/{news_id}/content-image | Noticias | Sube una imagen para insertar en el contenido | Cuerpo binario | ImageUrlResponse {url} | Igual que la imagen principal | news_routes.py:128 |
| GET | /api/news/{news_id}/history | Noticias | Historial de cambios de estado | Path news_id | list[HistoryResponse] con actor_name | news.view | news_routes.py:156 |
| GET | /api/media/news/{name} | Noticias (media) | Sirve la imagen; caché de 1 año inmutable; variantes WebP | Path name; query w en (320, 640, 960, 1280, 1920) | FileResponse; 404; 422 si w no es válido | Pública | news_routes.py:143 |
| POST | /api/organization/sync | Organización | Sincroniza facultades, centros y programas desde Metri-K | — | SyncResponse con synced_at; 502 si Metri-K falla | organization.sync (global) | organization_routes.py:30 |
| GET | /api/organization/faculties | Organización | Lista de facultades | include_inactive (false por defecto) | list[FacultyResponse] | Pública | organization_routes.py:41 |
| GET | /api/organization/centers | Organización | Lista de centros de investigación | — | list[ResearchCenterResponse] | Pública | organization_routes.py:46 |
| GET | /api/organization/faculties/{faculty_id}/programs | Organización | Programas de una facultad | Path faculty_id | list[AcademicProgramResponse] | Pública | organization_routes.py:51 |
| GET | /api/organization/programs | Organización | Lista de programas académicos | — | list[AcademicProgramResponse] | Pública | organization_routes.py:56 |
| GET | /api/privacy/policies | Privacidad | Versiones vigentes de políticas e historial | — | Lista de políticas | Pública | privacy/presentation/routes.py:50 |
| GET | /api/privacy/policies/{kind}/{version} | Privacidad | Una versión publicada de política | kind en privacy_policy, cookie_policy, privacy_notice; version | Política; 404 si no está publicada | Pública | privacy/presentation/routes.py:55 |
| GET | /api/privacy/cookie-categories | Privacidad | Categorías de cookies y tecnologías | — | Lista de categorías | Pública | privacy/presentation/routes.py:62 |
| GET | /api/privacy/preferences | Privacidad | Estado de consentimiento del navegador (Cache-Control no-store) | Cookie cris_consent | Estado de consentimiento | Pública | privacy/presentation/routes.py:67 |
| POST | /api/privacy/consents | Privacidad | Registra una decisión de consentimiento; fija cookies cris_consent (365 días) y cris_consent_set | Body ConsentIn {functional, analytics, method: accept_all, reject_optional o custom} | Estado; 429 (30/min por IP) | Pública (sesión opcional; con sesión puede exigir CSRF, inf) | privacy/presentation/routes.py:104 |
| POST | /api/privacy/consents/revoke | Privacidad | Revoca el consentimiento (method=revoke) | Cookie cris_consent | Estado | Pública (mismo caso que el anterior) | privacy/presentation/routes.py:111 |
| GET | /api/admin/privacy/policies | Privacidad (admin) | Lista de políticas para administración | — | Lista de políticas | privacy.manage | privacy/presentation/routes.py:162 |
| POST | /api/admin/privacy/policies | Privacidad (admin) | Crea una versión de política; HTML saneado con nh3; auditoría | Body PolicyIn (kind, title 3-200, summary, content <=100000, effective_at, requires_reconsent) | 201 política | privacy.manage | privacy/presentation/routes.py:167 |
| PATCH | /api/admin/privacy/policies/{policy_id} | Privacidad (admin) | Corrige una política aún no vigente | Path policy_id; body parcial | Política; 404; 409 si ya está vigente | privacy.manage | privacy/presentation/routes.py:181 |
| PATCH | /api/admin/privacy/cookie-categories/{code} | Privacidad (admin) | Actualiza una categoría de cookies; auditoría | Path code; body parcial | Categoría; 404 | privacy.manage | privacy/presentation/routes.py:200 |
| GET | /api/admin/privacy/consents/summary | Privacidad (admin) | Resumen agregado de consentimientos (nunca decisiones individuales) | days 1..3650 (30 por defecto) | Agregados | privacy.manage | privacy/presentation/routes.py:211 |

Total: 88 endpoints (autenticación 13, administración IAM 34, analítica 5, catálogos 5, noticias 15, organización 5, privacidad 11).

## Anexo B. Dependencias y versiones

`requirements.txt` (todas con versión mínima):

| Paquete | Mínimo | Instalada en `.venv` (inf) | Uso |
|---|---|---|---|
| fastapi | 0.115 | 0.162.4 | Framework web |
| sqlalchemy | 2.0 | 2.1.8 | ORM y Core |
| alembic | 1.14 | 1.20.1 | Migraciones |
| nh3 | 0.2 | 0.3.7 | Saneado de HTML (noticias y políticas) |
| psycopg[binary] | 3.2 | 3.3.8 | Controlador PostgreSQL |
| uvicorn | 0.30 | 0.54.0 | Servidor ASGI |
| argon2-cffi | 23.1 | 25.1.0 | Hash de contraseñas Argon2id |
| PyJWT[crypto] | 2.10 | 2.15.1 | `id_token` de Entra (RS256) y estados firmados (HS256) |
| pillow | 12 | 13.0.0 | Variantes WebP de imágenes |

`requirements-dev.txt`: `-r requirements.txt`, `pytest>=8.3` (9.2.0 instalada) y `httpx>=0.27` (0.28.1). Otras instaladas relevantes: pydantic 2.14.3 y starlette 1.10.0. No hay archivo de bloqueo de versiones (las dependencias solo tienen mínimo): una instalación nueva puede resolver versiones distintas.

## Anexo C. Pruebas y calidad

- **Marco:** pytest con `httpx` (`TestClient`). `pytest.ini`: `testpaths = tests`, `addopts = -p no:cacheprovider --strict-markers -W ignore::DeprecationWarning`, marcadores `unit`, `integration`, `security` y `postgres`.
- **Aislamiento:** `tests/conftest.py:1-31` sobrescribe `DATABASE_URL` con una SQLite temporal (o `IAM_TEST_DATABASE_URL`), fija `DOTENV_PATH` vacío para no leer `.env` y usa valores ficticios; cada módulo de prueba recibe una base recién migrada con Alembic. **No usan `news.db`.** Del `.env` solo se toma `TEST_DATABASE_URL`, que activa `tests/postgres`.
- **Inventario:** 114 funciones `test_*`: integración 71 (9 archivos), unitarias 21 (4), seguridad 14 (1) y PostgreSQL 8 (1).
- **Ejecución (16/12/2026):** `.venv\Scripts\python.exe -m pytest -q --ignore=tests/postgres` desde la raíz del proyecto, en PowerShell → **128 passed, 4 warnings en 42,40 s** (los 128 casos provienen de las 106 funciones no PostgreSQL más la parametrización). Los avisos: `httpx` con `starlette.testclient` (obsoleto), `SAWarning` por el índice basado en expresión `uq_assignment_active` que SQLite no puede reflejar (dos veces) y un `UserWarning` de Alembic por lo mismo.
- **Pruebas de PostgreSQL:** las 8 funciones de `tests/postgres/test_postgres.py` **no se ejecutaron** a propósito: el módulo se omite sin `TEST_DATABASE_URL`, pero `tests/conftest.py` toma esa variable del `.env` local, de modo que una ejecución completa podría conectarse a una base externa; para no tocar ninguna base real se excluyó la carpeta. La validación en PostgreSQL sigue **PENDIENTE DE VALIDACIÓN**.
- **Efectos de la ejecución:** `news.db` no cambió (fecha de modificación 11/11/2026 intacta) y `git status` quedó limpio (la caché de pytest está desactivada).
- **Cobertura porcentual:** no medida. **Huecos (inf):** sin pruebas de carga automatizadas (k6 manual); el código real de Entra, Metri-K y SMTP se sustituye por dobles; no hay pruebas del frontend (no está en este repositorio).

## Anexo D. Matriz de riesgos

Los controles existentes son solo los implementados en el código.

| ID | Riesgo | Componente | Impacto | Probabilidad | Control existente | Recomendación |
|---|---|---|---|---|---|---|
| R01 | `news.db` desactualizada y valor por defecto de `DATABASE_URL` apuntando a ella: la aplicación arrancaría sobre un esquema incompleto (inf) | Base de datos y configuración | Alto | Media | Las migraciones y las pruebas usan base propia; el `.env` local define `DATABASE_URL` | Fallar de forma explícita si no se define `DATABASE_URL`; regenerar o archivar `news.db` |
| R02 | `SECRET_KEY` aleatoria por proceso fuera de producción: sesiones, hash de visitantes y estados OAuth no sobreviven a reinicios ni se comparten entre workers (inf) | Configuración | Medio | Alta en desarrollo | En `staging` y `production` la clave es obligatoria (mínimo 32 caracteres) y la aplicación no arranca sin ella (`config.py:148-158`) | Definir `SECRET_KEY` también en ambientes de prueba con varios workers |
| R03 | Límite de imagen verificado solo con `Content-Length`; sin la cabecera el cuerpo se carga completo en memoria antes de rechazarlo (inf) | Noticias y media | Medio | Baja | `MAX_IMAGE_MB`, firma de bytes y permiso de edición se validan después de leer (`upload_news_image.py:30-36`) | Leer por bloques con tope de bytes o limitar en el proxy |
| R04 | Limitador de solicitudes en memoria por proceso: con varios workers el tope se multiplica y los lectores tras NAT comparten IP | Analítica y privacidad | Medio | Media | Ventana de 1 minuto con memoria acotada a 50 000 claves; límite de inicio de sesión calculado sobre registros en base de datos | Limitar en el proxy o con un almacén compartido |
| R05 | `POST /api/privacy/consents` y `/revoke` con sesión activa y sin `X-CSRF-Token` devolverían 403 (inf) | Privacidad | Bajo | Media | El consentimiento sin sesión funciona; las cookies de consentimiento se fijan en el servidor | Revisar `optional_principal` para no exigir CSRF en estos endpoints |
| R06 | Metri-K sin reintentos ni caché: si cae, la sincronización falla (502); las listas usan la copia local (inf) | Organización | Medio | Media | Espera de 20 s, traducción a 502 y copia local con `synced_at` | Reintentos con retroceso y alerta por sincronización fallida |
| R07 | Auditoría inmutable solo en PostgreSQL (trigger); en SQLite no hay garantía | Auditoría | Medio | Media (si se usa SQLite) | Tabla de solo agregar, sin endpoints de modificación (`admin_routes.py:245-246`), y trigger en PostgreSQL | Usar PostgreSQL en todo ambiente con valor probatorio |
| R08 | `ConsoleMailer` imprime cuerpos con enlaces de un solo uso en el log (inf) | Correo | Medio | Baja (solo desarrollo) | La configuración impide `console` en `staging` y `production`; los tokens se guardan solo como hash | No compartir los logs de desarrollo |
| R09 | Sin README, Dockerfile ni CI: el arranque y el despliegue dependen del conocimiento del responsable | Operación | Alto | Alta | `.env.example`, docstrings y este inventario | Documentar instalación, operación y despliegue; añadir CI |
| R10 | Las pruebas usan dobles para Entra, Metri-K y correo: el código real de esas integraciones no se prueba (inf) | Calidad | Medio | Media | 128 casos de seguridad, integración, unitarias y migraciones en verde | Añadir pruebas de contrato o un ambiente de integración |
| R11 | Validación en PostgreSQL pendiente (sin `TEST_DATABASE_URL`) | Base de datos | Alto | Media | Pruebas diseñadas con esquema efímero y salvaguardas (`tests/postgres/test_postgres.py`) | Ejecutar la suite de PostgreSQL en un ambiente de pruebas |
| R12 | Revisión jurídica de las políticas v1 y configuración de Microsoft pendientes | Privacidad e IAM | Medio | Media | Edición versionada de políticas con reconsentimiento | Cerrar ambos pendientes antes de producción |
| R13 | Imágenes huérfanas sin limpieza y almacenamiento solo local | Media | Bajo | Alta | Nombre inmutable (id y hash) y escritura atómica de variantes | Tarea de limpieza y respaldo de `MEDIA_DIR` |
| R14 | Sin respaldos ni plan de recuperación documentados; ambientes de pruebas y producción sin definir | Continuidad | Alto | Media | Ninguno documentado | Ver Anexo E |
| R15 | Dependencias con versión mínima y sin archivo de bloqueo | Dependencias | Medio | Media | Las pruebas automáticas detectan roturas de compatibilidad | Fijar versiones (archivo de restricciones) |

## Anexo E. Continuidad operativa

- **Estado actual:** un único responsable; código en GitHub (rama `main`, árbol limpio al levantamiento). Datos de producción: **PENDIENTE DE VALIDACIÓN** (no hay evidencia de un ambiente productivo).
- **Qué hay que conservar:** el repositorio; el `.env` local (variables de VII.3); la base de datos (PostgreSQL de destino o SQLite); la carpeta `MEDIA_DIR` (imágenes). Ninguno está respaldado de forma automática según lo verificable.
- **Reconstrucción desde cero (inf, a partir del código):** instalar dependencias (VIII.6), definir las variables, ejecutar `alembic upgrade head`, crear el administrador con el comando de VIII.1 y sincronizar la organización con `POST /api/organization/sync`. Las imágenes y los datos de negocio solo se recuperan desde un respaldo.
- **Dependencias externas críticas:** base de datos, Metri-K (solo para sincronizar), Microsoft Entra ID (solo para el inicio de sesión con Microsoft) y SMTP (obligatorio en producción para invitaciones y recuperación).
- **Puntos únicos de falla:** equipo local y persona responsable; `SECRET_KEY` (si se pierde, las sesiones y estados firmados dejan de ser válidos); `MEDIA_DIR` en disco local.
- **Recuperación y respaldos:** procedimiento, frecuencia y objetivos de recuperación **PENDIENTE DE VALIDACIÓN**; no existe guía de operación (VI.3).
- **Recomendaciones:** respaldo periódico de la base de datos y de `MEDIA_DIR` con prueba de restauración; segundo responsable con acceso al repositorio y a los secretos; ambiente de pruebas definido con TI.

---

## Pendientes de validación

1. Supervisor directo y contactos (VII.4).
2. Versión del servidor PostgreSQL, nombre de la base y existencia de bases de pruebas y producción (IV.3, V.1).
3. Ambientes de pruebas y producción y su ruta de acceso (IV.3).
4. Titulares y custodios de credenciales: base de datos, Microsoft Entra ID, SMTP y Metri-K (VII.1).
5. Ejecución de la suite de PostgreSQL con `TEST_DATABASE_URL` (Anexo C).
6. Equivalencia entre `/media/news/...` (valor guardado) y `/api/media/news/...` (ruta de la API) en el despliegue real (II.8).
7. Permisos reales de los roles y códigos de `privacy_cookie_categories` (VII.2, V.3), por consulta a una base migrada.
8. Permisos de endpoints de administración marcados `(inf)` en el Anexo A.
9. Carpetas compartidas, ubicación documental institucional y procedimientos de respaldo (VI.3, Anexo E).
10. Revisión jurídica de políticas v1 y configuración completa de Microsoft (I.2).

## Cobertura del inventario por capítulo

**Criterio declarado:** Alta = la mayoría de las afirmaciones se comprobaron en el código o por ejecución y los vacíos son de información externa al repositorio; Media = parte relevante es inferencia o requiere validación; Baja = el repositorio no contiene la información.

| Capítulo | Cobertura | Comentario |
|---|---|---|
| I. Información general | Alta | Datos del repositorio, git y métricas comprobados; supervisor pendiente |
| II. Productos y servicios | Alta | Rutas, permisos y controles leídos; sin mediciones de tiempo |
| III. Componentes operativos | Alta | Flujos reconstruidos del código; un paso inferido (estado `superseded`) |
| IV. Recursos y ambientes | Media | Versiones comprobadas; ambientes de pruebas y producción sin evidencia |
| V. Bases de datos | Alta | Diccionario de las 37 tablas desde los modelos; motor real sin validar |
| VI. Estructura documental | Alta | Inventario de archivos completo; ubicación institucional pendiente |
| VII. Accesos y contactos | Media | Solo nombres de variables; custodios y contactos pendientes |
| VIII. Complementarios | Alta | Procesos, cachés, errores y arranque comprobados; despliegue real no |
| Anexos A, B y C | Alta | Catálogo y pruebas verificados; permisos marcados (inf) en el Anexo A |
| Anexos D y E | Media | Riesgos y continuidad incluyen inferencias marcadas |

## Fuentes

- Código de la aplicación: `app/` (`main.py`, `shared/`, `modules/iam`, `news`, `organization`, `analytics`, `privacy`).
- Migraciones: `migrations/env.py` y `migrations/versions/0001` a `0011`.
- Configuración: `alembic.ini`, `pytest.ini`, `requirements.txt`, `requirements-dev.txt`, `.env.example`, `.gitignore` (el `.env` no se leyó).
- Pruebas: `tests/` (conftest, support, integración, unitarias, seguridad, PostgreSQL y carga).
- Documentación existente: `uses_case/README.md` y diagramas `uses_case/*.puml`.
- Esquema de `news.db` (solo lectura, sin filas) y metadatos de `.venv`.
- Historial de git (`git log`, `git branch`, `git status`).
- Ejecución de pytest del 16/12/2026 (Anexo C).
- Plantilla institucional `plantilla_inventario_y_caracterizacion_procesos.docx` (estructura de capítulos).
