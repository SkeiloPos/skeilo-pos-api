# PRD: Skeilo POS

> PRD de la próxima iteración sobre el producto existente. Se completa en la guía `docs/guias/03-prd-iteracion/`.

## 1. Visión

Que el dueño de una heladería pueda confiar en el cierre de caja: que cada turno cuadre y, cuando no cuadre, pueda saber por qué.

## 2. Problema

Al cerrar el turno, el dinero contado no coincide con el que el sistema espera: sobra o falta. El sistema registra el conteo y exige una explicación, pero todavía no se sabe qué causa las diferencias.

## 3. Usuarios

> Perfiles ficticios de ejemplo, sin validar con personas reales.

- **Marcela, dueña de una heladería.** Arma el menú, vigila la caja y el inventario y revisa los reportes.
  - Objetivo: saber que el dinero de cada turno está completo.
  - Dolor: hay cierres con sobrantes o faltantes y no sabe de dónde salen.
- **Andrés, cajero de la heladería de Marcela.** Cobra y cuenta el dinero al cerrar su turno.
  - Objetivo: cerrar el turno con la caja cuadrada.
  - Dolor: cuando no cuadra, tiene que explicar una diferencia cuya causa no conoce.

## 4. Métricas de éxito

| Métrica | Cómo se calcula | Valor actual | Meta |
|---|---|---|---|
| **Principal:** cierres que cuadran | De cada 100 cierres con conteo, cuántos tienen diferencia cero entre lo contado y lo esperado | Sin medir | Por definir al medir el valor actual |
| **Secundaria:** tamaño del descuadre | Promedio de la diferencia, sin importar el signo, en los cierres que no cuadran | Sin medir | Por definir al medir el valor actual |

Con dos conteos, las métricas usan el primero, no el definitivo.

Ambas salen de datos que el sistema ya guarda (`reconcile` en `app/api/v1/cash/service.py`).

## 5. Alcance de esta iteración

**Flujo de punta a punta:** el cajero cuenta sin ver el esperado; si no cuadra, el dueño recibe un aviso el mismo día, abre el turno y revisa sus operaciones para buscar la causa; después confirma la revisión y ve cuántos cierres cuadran.

**Resultado esperado:** esta entrega busca saber la causa de los descuadres. Que el número mejore llega en una segunda entrega, decidida con la causa encontrada. Los puntos 5 a 8 siguen como Should y se eligen entonces.

Este repositorio es solo el servidor. Los cuatro Must necesitan además cambios en `pos-heladeria`: el histórico de cierres (resumen y revisión), el reporte del turno (ventas), el panel, el resumen de cajas y el diálogo de arqueo (conteo a ciegas) y el centro de avisos. Ese trabajo no está estimado.

| # | Prioridad | Mejora | Qué aporta al cierre |
|---|---|---|---|
| 1 | **Must** | Mostrar en el reporte del turno cada venta, con hora, cajero, medio de pago, factura y cambio entregado | Hoy solo hay totales por medio de pago; permite buscar dónde está la diferencia |
| 2 | **Must** | Resumen de cierres por periodo y caja: cuántos cuadran y de cuánto es el descuadre promedio | Mide las dos métricas de éxito y da el punto de partida |
| 3 | **Must** | Conteo a ciegas: el cajero cuenta sin ver el esperado, con un segundo conteo; si sigue sin cuadrar, el turno cierra pendiente de revisión | Evita que el conteo se ajuste a la cifra esperada y deja rastro de cada descuadre |
| 4 | **Must** | Avisar al dueño el mismo día, sin entrar al sistema, cuando un turno se cierra descuadrado | Permite revisar el descuadre sin esperar a abrir el histórico |
| 5 | Should | Impedir que un pedido ya pagado se vuelva a cobrar | La pantalla ya lo impide; protege el servidor ante llamadas directas a la API |
| 6 | Should | Anular un movimiento de caja mal registrado, dejando rastro | Hoy no se puede editar ni borrar; solo compensar con otro movimiento |
| 7 | Should | Clasificar la causa de cada descuadre además de la observación libre | Permite saber qué causas se repiten |
| 8 | Should | Avisar al abrir turno si el saldo inicial no coincide con lo contado en el último cierre de esa caja, descontando lo retirado | Detecta diferencias que nacen entre turnos |

**Orden de construcción:**

| Orden | Historia | Por qué en este lugar |
|---|---|---|
| 1 | HU-002 · Ver cada venta del turno | Con el histórico y el reporte que ya existen, forma el primer recorrido completo: ver un cierre descuadrado, abrir su reporte y revisar sus ventas. Solo lee datos |
| 2 | HU-003 · Resumen de cierres | Mide el valor actual de las métricas antes de cambiar la forma de contar |
| 3 | HU-005 · Aviso al dueño | Es un cambio pequeño al cerrar el turno y convierte el recorrido en "el mismo día" |
| 4 | HU-004 · Conteo a ciegas | Es la más grande y cambia lo que ve el cajero; si hace falta cortar, se corta aquí |

La HU-001 (punto 5) queda fuera de esta secuencia: es una protección del servidor y se hace cuando haya tiempo.

Los puntos 9 a 14 son los Won't y están en la sección 6.

## 6. Fuera de alcance

| # | Won't en esta iteración | Por qué |
|---|---|---|
| 9 | Anular o devolver una venta | Toca factura e inventario; es demasiado grande para esta iteración |
| 10 | Cambiar el medio de pago de una venta ya cobrada | Modifica una venta emitida; primero hay que comprobar que sea una causa real de descuadre |
| 11 | Cambiar el bloqueo del cierre por pedidos sin cobrar o sin entregar | El problema elegido es que el dinero no cuadra, no que el cierre se bloquee |
| 12 | Poner el prefijo del negocio en las facturas de cobros por pedido | Es un fallo conocido, pero no afecta al dinero del cierre |
| 13 | Confirmar automáticamente los pagos por transferencia | El producto no es una pasarela de pagos y las transferencias no entran en el efectivo esperado |
| 14 | Corregir las contraseñas en el repositorio y las librerías con fallos | No es parte del cierre de caja; se atiende por separado, sin descartarlo |

## 7. Supuestos y riesgos

| Supuesto sin validar | Cómo comprobarlo |
|---|---|
| El descuadre es frecuente en los negocios | Medir las dos métricas con los cierres ya guardados, antes de construir |
| La causa se puede encontrar revisando las ventas y movimientos del turno | Revisar a mano algunos cierres descuadrados reales |
| La dueña y el cajero se comportan como los perfiles de la sección 3 | Preguntar a quien cierra la caja |
| El administrador es quien revisa los cierres descuadrados | Preguntar a los negocios quién los revisa hoy |
| La dueña tiene activados los avisos del navegador en su celular | Preguntar cómo se entera hoy de lo que pasa en el local |

| Riesgo | Efecto | Qué hacer |
|---|---|---|
| Ningún Must corrige una causa de descuadre | En esta entrega el número no mejora y puede bajar por ser más fiel | Aceptado: la corrección es una segunda entrega, decidida con la causa encontrada |
| Al cajero solo se le oculta el esperado: puede sumar las ventas y movimientos | El conteo no es del todo a ciegas | Aceptado en esta iteración; revisar si los primeros conteos cuadran demasiado |
| Los cierres pendientes de revisión se acumulan si nadie los revisa | El aviso y la marca pierden sentido | Medir cuántos quedan sin revisar |
| Los avisos actuales llegan a todos los usuarios del negocio | El cajero vería el descuadre de su propio cierre | Filtrar el aviso nuevo para que llegue solo a administradores |
| Son cuatro Must, con servidor y pantallas | Puede no construirse en poco tiempo | Construir en el orden de la sección 5 y cortar por el final |
| El trabajo de pantalla no está estimado | La iteración puede ser mayor de lo previsto | Estimarlo antes de empezar |
| La ficha dice que una persona aprueba o rechaza el comprobante de transferencia, y la pantalla actual ya no muestra esa revisión | El PRD podría partir de un flujo que no existe | Confirmar y corregir la ficha |
