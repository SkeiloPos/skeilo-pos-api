# Auditoría del Código Legado: Skeilo POS (backend)

> Este informe documenta el estado real del código **tal como se encontró**, con evidencia (comandos ejecutados, archivos leídos), no supuestos. Se completa en la guía `docs/guias/01-auditoria-legado/`.

**Fecha:** 2026-12-09 · **Código auditado:** rama `develop`, commit `77f9c5e` · **Historial:** 554 commits desde 2026-06-14.

## 1. Stack real

Backend POS multi-tenant (un schema de PostgreSQL por tenant).

| Tema | Lo que hay | Evidencia |
|---|---|---|
| Lenguaje | Python 3.12 en la imagen y en CI. El entorno local `env/` usado en la auditoría es 3.14.4. | `Dockerfile`, `.github/workflows/deploy.yml`, `env/pyvenv.cfg` |
| Framework | FastAPI 0.136.3, Starlette 1.2.0, Uvicorn 0.48.0, Pydantic 2.13.4 | `requirements.txt` |
| Datos y tareas | SQLAlchemy 2.0.50, Alembic 1.18.4, Celery 5.6.3, APScheduler 3.11.3 | `requirements.txt` |
| Gestor de paquetes | pip, con 102 versiones exactas (directas y transitivas mezcladas), sin lockfile con hashes | `requirements.txt` |
| Base de datos | PostgreSQL 16 (`16` en desarrollo, `16.10` en producción), driver psycopg 3 | `docker-compose*.yml` |
| Otros servicios | Redis 7 (blocklist de JWT y broker de Celery), Cloudflare R2 (imágenes) | `docker-compose*.yml`, `.env.example` |

### Dependencias con vulnerabilidades publicadas

12 paquetes y 53 avisos, según la API de PyPI en la fecha de la auditoría. No se analizó si cada uno es explotable.

| Prioridad | Paquete | Fijado → mínimo corregido | Nota |
|---|---|---|---|
| Alta | `starlette` | 1.2.0 → 1.3.1 | Parseo de formularios y `request.url` |
| Alta | `python-multipart` | 0.0.29 → 0.0.31 | Lo usan las subidas de archivos |
| Alta | `PyJWT` | 2.13.0 → 2.15.0 | Autenticación. Varios avisos son de JWKS, que el código no usa; uno no indica versión corregida. |
| Media | `cryptography` | 47.0.0 → 50.0.0 | Incluye un OpenSSL vulnerable |
| Media | `aiohttp` | 3.14.3 → 3.14.4 | Dependencia transitiva |
| Baja | `urllib3`, `anyio`, `certifi`, `dnspython`, `multidict`, `pydantic-settings`, `aiosmtplib` | parches o versiones menores | |

### Obsoletas, deprecadas o sin uso

- **Antiguas o inactivas:** `passlib` 1.7.4 (2020); `click-plugins`, marcado como inactivo en PyPI (llega por Celery).
- **Sin ningún import en el código:** `passlib`, `resend`, `fastapi-mail`, `aiosmtplib`, `psycopg2-binary`. Antes de quitar `psycopg2-binary` hay que confirmar que producción usa `postgresql+psycopg://`.
- **Una versión mayor o más por detrás:** `cryptography`, `sentry-sdk`, `websockets`, `python-dateutil`, `multidict`.
- **API deprecada:** `class Config` de Pydantic en `app/core/config.py:202`.

## 2. Estado de build y ejecución

**Instala, construye y arranca**, pero no con los pasos documentados. No hay paso de compilación: el "build" es la imagen Docker.

| Prueba | Resultado |
|---|---|
| Instalar `requirements.txt` en Python 3.12.13 limpio | Correcto |
| `docker build` desde una copia limpia del commit | Correcto (unos 257 MB) |
| Imagen con `uvicorn` como comando, contra PostgreSQL 16 y Redis 7 vacíos | Inicializa la base, aplica migraciones y `GET /api/v1/health` responde 200 |
| Worker de Celery | Arranca y queda `ready` |
| Imagen **sin comando**, como el servicio `api` de `docker-compose.yml` | **Falla:** termina con código 0 justo después de las migraciones; la API nunca arranca |

### Problemas del arranque documentado

1. **`docker compose up` no levanta la API.** El `Dockerfile` define `ENTRYPOINT` sin `CMD`, y `docker-compose.yml` no da `command` al servicio `api`. El entrypoint termina en `exec "$@"` vacío y, con `restart: unless-stopped`, el contenedor entra en bucle. `docker-compose.prod.yml` sí define el comando.
2. **`alembic upgrade head` falla en una base vacía** (`relation "shared.tenants" does not exist`). El README lo indica como paso 4 del arranque local. El entrypoint no falla porque antes ejecuta `initialize_database()`.
3. **Una base nueva queda sin planes.** `initialize_database()` marca las migraciones como aplicadas sin ejecutar sus datos semilla; `shared.plans` queda vacía.
4. **El README está desactualizado.** Dice que el correo sale por Resend, pero `app/core/mail.py` llama a `EMAIL_API_URL`. Su tabla de variables omite `EMAIL_API_URL`, `ASSETS_BASE_URL` y `CONSENT_IP_HASH_SALT`, obligatorias en `config.py`. Enlaza `gestion-mesas.md`, que no está en el repositorio.

En el entorno local del auditor, además, el contenedor `api` fallaba al conectar porque su `.env` apuntaba a `localhost`. Es configuración local: el README ya indica usar los nombres de servicio.

## 3. Cobertura de tests existente

**Framework:** solo `unittest` (biblioteca estándar). No hay pytest, archivo de configuración de pruebas ni medición de cobertura en el proyecto.

### Resultados (Python 3.12)

| Conjunto | Resultado | ¿En CI? |
|---|---|---|
| `app/characterization_tests/` (194 archivos) | 2393 pasan, 0 fallan, en UTC y en Asia/Tokyo | Sí |
| `app/scripts/test_promotions_rules.py` | Pasa | Sí |
| Los otros 27 `app/scripts/test_*.py` | 18 pasan, 9 fallan | No |

Los 27 scripts se ejecutaron contra un PostgreSQL desechable con datos base sembrados a mano; su resultado depende de esos datos.

| Causa del fallo | Scripts |
|---|---|
| Crean variantes sin `presentation_id`, hoy obligatorio | `cancel_inventory`, `receta_obligatoria`, `split_blindaje`, `variant_option_groups`, `realtime_stream` |
| Chocan con la regla de no repetir presentación en un producto (causa probable) | `variantes_duplicadas` |
| Pasa `PurchaseCreate` a una función que recibe `PurchaseOrderCreate` | `purchase_presentation` |
| Las comprobaciones pasan, pero la limpieza no borra los consentimientos | `table_release`, `table_sessions` |

Todo indica que son pruebas desactualizadas, no defectos de la aplicación.

### Cobertura de líneas

Medida con `coverage` sobre las pruebas de caracterización, sin contar las propias pruebas ni `app/scripts/`: **81,8 %** (12 874 de 15 731 sentencias). Los modelos y schemas se cubren casi solo al importarse, lo que sube el total.

| Zona débil | Cobertura |
|---|---|
| `app/api/v1/inventory/service.py` (inventario y compras) | 22,3 % |
| `app/api/v1/realtime/` | 38,6 % |
| `app/api/v1/products/` | 49,8 % |
| `app/api/v1/orders/router.py` | 56,9 % |
| `app/core/db.py` (conexión y alta de tenants) | 57,5 % |
| `app/core/dependencies.py` (autenticación y permisos) | 66,9 % |
| `app/api/v1/invoices/service.py` | 67,4 % |

### Límites de esta red

- Corre sobre SQLite en memoria: no verifica bloqueos (`checkout.py` usa `with_for_update` en varios puntos) ni otro comportamiento propio de PostgreSQL.
- Solo 13 de los 194 archivos pasan por HTTP.
- No necesita Redis, pero si hay uno en `localhost:6379` lo usa y escribe en él.

## 4. Estado de CI/CD

Un solo workflow, `.github/workflows/deploy.yml`. No se encontró otro proveedor.

**Se dispara únicamente con push a `main`.** Las pruebas corren después de fusionar, no en los PR ni en `develop`.

| Job | Qué hace |
|---|---|
| `test` | Instala dependencias, corre las reglas de promociones y las pruebas de caracterización (UTC y Asia/Tokyo) |
| `build` | Construye la imagen y la sube a GHCR (`latest`, `main` y `sha-…`) |
| `deploy` | Entra por SSH al VPS, actualiza `IMAGE_TAG` y recrea `api` y `worker` |

- No hay linter, chequeo de tipos, umbral de cobertura ni auditoría de dependencias.
- Las GitHub Actions están de una a tres versiones mayores por detrás.
- No se revisó el historial de ejecuciones ni la protección de ramas (`gh` no estaba instalado).

## 5. Deuda técnica y riesgos

La prioridad es un juicio del auditor. Los conteos salen de análisis estático.

| Prioridad | Hallazgo | Por qué es un riesgo | Evidencia |
|---|---|---|---|
| Alta | Contraseña de base de datos en texto plano en el repositorio | Está en el historial, entra en la imagen y coincide con la del entorno de desarrollo auditado. Falta confirmar que producción no la use. | `alembic.ini:89` |
| Alta | Un pedido ya pagado se puede volver a cobrar con `pay_order` | Se crea una segunda venta y una segunda factura. No se revisó si el frontend lo impide. | `orders/checkout.py::pay_order` solo rechaza pedidos cancelados; fijado en `test_cobro_venta_factura.py` |
| Alta | Las facturas de cobros por pedido salen sin el prefijo del negocio | Quedan con una numeración distinta de la de mostrador y cierre de mesa | `orders/checkout.py` no pasa `invoice_prefix` a `build_sale` (según el código, afecta a todos sus cobros); fijado para `pay_order` en el mismo test |
| Alta | Dependencias vulnerables en autenticación y entrada HTTP | Exposición directa desde internet | Sección 1 |
| Alta | Las pruebas no corren antes de fusionar | Un fallo llega a `main`, que es la rama de despliegue | Sección 4 |
| Alta | Lógica de cobro y pedido concentrada en funciones muy largas | Cambios difíciles de revisar en las zonas que más cambian | `orders/checkout.py` (2047 líneas), `cart/service.py` (`submit_cart`, 412), `orders/service.py` (`create_order`, 297) |
| Media | Capas inferiores dependen de la API | No se pueden probar ni cambiar por separado | `core/scheduler.py` y `core/qr_context.py` importan servicios de `api/`; `catalog_engine/pricing.py` importa un schema; `celery_task.py` importa los importadores |
| Media | Dependencias mutuas entre módulos | Obliga a importar dentro de funciones (102 casos) y a usar nombres privados de otros archivos (18) | `orders`↔`sales`, `orders`↔`table_sessions`, `cart`↔`table_sessions` |
| Media | Capas HTTP y de negocio mezcladas | Las reglas quedan repartidas | Consultas a la base en 25 routers; 290 `raise HTTPException` fuera de ellos |
| Media | Sin dueño definido | No hay responsable por módulo; `legal` tiene un solo autor | Sin `CODEOWNERS`; `core/`, `scripts/` y `services/` mezclan responsabilidades; modelos en `core/models.py` y en `models/` |
| Media | 9 scripts de prueba desactualizados | Aparentan una cobertura que no dan | Sección 3 |
| Media | Contraseñas fijas en el repositorio | Cuentas con clave conocida si no se cambian | `.env.example` (super admin, usada sin cambiar en el entorno auditado); `app/scripts/e2e_qr_flow.py:29` |
| Baja | Cifrado de contraseñas duplicado sin recorte a 72 bytes | Con `bcrypt` 5, una contraseña más larga lanza error | `core/db.py:162` y `:360` frente a `core/utils.py:15` |
| Baja | Código sin uso | Ruido al leer y mantener | 18 funciones o clases sin referencias (entre ellas 5 en `core/domain_errors.py` y 3 en `core/exceptions.py`) y 1 usada solo por pruebas |
| Baja | Higiene del repositorio | Una build local metería el entorno virtual en la imagen | `.dockerignore` no excluye `env/`; `app.log` está versionado |

No se encontraron claves con formato reconocible (AWS, Resend, Stripe, GitHub, claves privadas) en el historial, y `.env` nunca se versionó.

### Secretos: pendientes para la fase de despliegue

Las contraseñas anotadas arriba **siguen en el código a propósito**: en esta fase no se borran. El repositorio es público, así que hay que darlas por expuestas.

- Confirmar que producción no usa ninguna; si usa alguna, cambiarla sin esperar a esa fase.
- Al desplegar, tomar los secretos de variables de entorno o del gestor de secretos, con valores nuevos.
- Borrarlas de los archivos no las quita del historial: lo que las inutiliza es cambiarlas.

## 6. Flujos críticos y tests de caracterización

| Flujo | Por qué es crítico | Test de caracterización |
|---|---|---|
| **1. Cobro y emisión de venta y factura** | Es donde entra el dinero. `build_sale` (`sales/builder.py`) arma la venta y emite la factura, y se llama desde 9 puntos en 4 archivos. `orders/checkout.py` es el archivo de lógica más grande (2047 líneas, 40 commits). | **Nuevo:** `test_cobro_venta_factura.py`, que fija de punta a punta la venta, los pagos, el vuelto y la factura. Además: `test_orders_checkout.py`, `test_orders_payment_gate.py`, `test_payment_events.py`, `test_table_sessions_service.py`, `test_sales_duplicate_payment_method.py`. Cobertura: `build_sale` 87,9 %, `checkout.py` 89,3 %, `invoices/service.py` 67,4 %. |
| **2. Pedido de mesa por QR (carrito → envío → cocina)** | El README lo presenta como recorrido principal. `cart/service.py` tiene 1516 líneas y 43 commits; `submit_cart` es la función más larga (412). `cart` y `orders` cambiaron juntos en 33 commits. | Existen: `test_cart_service.py`, `test_cart_router.py`, `test_cart_submit_toppings.py`, `test_orders_service.py` y el golden master `test_golden_master_pricing_consumption.py`. Cobertura: `cart/service.py` 91,5 %. |
| **3. Consumo de inventario y disponibilidad** | `record_movement` es el único punto que modifica el stock y lo usan pedidos, ventas, adiciones, compras e importación. `ensure_orderable` decide si algo se puede pedir. Un error descuadra el stock sin avisar. | Existen: `test_inventory_stock.py`, `test_availability_hooks.py`, `test_menu_sold_out.py`, `test_sold_out_conflict.py`. Cobertura: `inventory_engine/stock.py` 100 %, pero `inventory/service.py` 22,3 %. |

Las rutas de la columna de pruebas son relativas a `app/characterization_tests/`.

**Test escrito en esta auditoría (paso 5):** `test_cobro_venta_factura.py`, sobre el flujo 1; pasa en UTC y en Asia/Tokyo. Se añadió después de las cifras de la sección 3. Quedan sin cubrir las compras de `inventory/service.py` y el cobro concurrente sobre PostgreSQL.

---

**Nombre del producto:** Skeilo POS
