# HU-001 · Cobrar cada pedido una sola vez

Como **Andrés, cajero de la heladería**, quiero que el sistema rechace el cobro de un pedido que ya está pagado, para que el efectivo esperado al cierre no incluya dinero que no recibí.

- **Prioridad:** Should (punto 5 del PRD)
- **Dependencias:** ninguna

## Notas

### Cómo se comporta hoy

El servidor permite volver a cobrar un pedido pagado, que queda con dos ventas y dos facturas:

| Vía de cobro | Función | Cómo se comprobó |
|---|---|---|
| Cobrar un pedido | `orders/checkout.py::pay_order` | Test `test_cobro_venta_factura.py` |
| Cobrar y enviar a cocina | `orders/checkout.py::checkout_and_send` | Prueba temporal con datos de ejemplo |
| Confirmar el efectivo de un pago pedido desde QR | `orders/checkout.py::confirm_cash_payment_attempt` | Prueba temporal con datos de ejemplo |
| Aprobar la transferencia de un pago pedido desde QR | `orders/checkout.py::approve_payment_attempt` | Solo lectura del código |

El cierre de mesa ya está protegido: `table_sessions/service.py::_billable_orders` excluye los pedidos pagados o con venta.

En el uso normal la pantalla lo impide (revisado en la rama `develop` de `pos-heladeria`):

- Un pedido pagado se muestra en solo lectura.
- No llama a `pay_order`, ni aprueba transferencias ni confirma efectivo.
- Un segundo cobro con la pantalla sin recargar se rechaza por la versión del pedido.

El riesgo queda en las llamadas directas a la API.

### Reglas que ya existen

- Un pedido está pagado cuando `payment_status` es `PAID`. La cancelación revisa además que no tenga ya una venta (`order_has_sale`).
- `pay_order` permite cobrar en cualquier estado salvo `cancelada`. Eso no cambia para pedidos sin pagar.
- El cobro de adiciones agregadas después de facturar (venta `complementario`) es una segunda venta legítima y debe seguir funcionando.
- Un pedido pagado debe poder seguir su curso: enviarse a cocina y entregarse.
- El segundo cobro se rechaza con el mensaje "El pedido ya fue pagado".

### Antes de modificar

- `test_cobro_venta_factura.py` fija hoy que el segundo cobro se acepta. Hay que cambiar esa parte.
- Las otras vías necesitan primero un test que fije su comportamiento actual.
- Las pruebas corren sobre SQLite y no verifican dos cobros simultáneos.

### Por decidir

- Si las rutas que la pantalla ya no usa se protegen o se retiran.
- Qué pasa con la solicitud QR que queda pendiente después de rechazar el segundo cobro.
- Si también se rechaza un pedido que ya tiene venta pero no figura como `PAID`.

### Fuera de esta historia

Las ventas duplicadas que ya existan no se corrigen: anular ventas está fuera de alcance.

## Criterios de aceptación

```gherkin
# language: es
Característica: Cobrar cada pedido una sola vez

  Antecedentes:
    Dado que Andrés, cajero, abrió el turno de "Caja principal" el 2026-12-09 a las 15:00 con $100.000
    Y que la mesa 4 tiene un pedido de 1 "Fresa boom Mediano 12 onz" por $11.000

  Escenario: Cobro de un pedido sin pagar
    Cuando Andrés cobra el pedido a las 15:10 con $11.000 en efectivo
    Entonces el pedido queda pagado
    Y el pedido tiene 1 venta y 1 factura
    Y el efectivo esperado del turno es $111.000

  Esquema del escenario: Segundo cobro desde la caja
    Dado que Andrés cobró el pedido a las 15:10 con $11.000 en efectivo
    Cuando a las 15:12 se intenta <accion> con la versión actual del pedido
    Entonces se rechaza con el mensaje "El pedido ya fue pagado"
    Y el pedido sigue con 1 venta y 1 factura
    Y el efectivo esperado del turno es $111.000

    Ejemplos:
      | accion                       |
      | cobrarlo                     |
      | cobrarlo y enviarlo a cocina |

  Esquema del escenario: Resolver una solicitud QR de un pedido ya cobrado en caja
    Dado que la mesa 5 tiene un pedido QR de $11.000 con una solicitud de pago pendiente en <medio>
    Y que Andrés cobró ese pedido en caja a las 15:10 con $11.000 en efectivo
    Cuando a las 15:12 se intenta <accion>
    Entonces se rechaza con el mensaje "El pedido ya fue pagado"
    Y el pedido sigue con 1 venta y 1 factura
    Y el efectivo esperado del turno es $111.000

    Ejemplos:
      | medio    | accion                   |
      | Efectivo | confirmar el efectivo    |
      | Nequi    | aprobar la transferencia |

  Escenario: Cobro de una adición agregada después de pagar
    Dado que Andrés cobró el pedido a las 15:10 con $11.000 en efectivo
    Y que a las 15:20 se le agrega al pedido una adición de "Chispas de chocolate" por $2.000
    Cuando Andrés cobra el saldo pendiente a las 15:25 con $2.000 en efectivo
    Entonces el pedido tiene 2 ventas y 2 facturas
    Y el efectivo esperado del turno es $113.000
```

## Revisión INVEST

| I | N | V | E | S | T |
|---|---|---|---|---|---|
| Sí | Sí | **Parcial** | Sí | Sí, aunque toca cuatro vías | Sí |

**Valiosa, parcial:** la pantalla ya lo impide y no está comprobado que a algún negocio le haya ocurrido un doble cobro.
