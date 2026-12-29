# HU-002 · Ver cada venta en el reporte del turno

Como **Marcela, dueña de la heladería**, quiero ver cada venta de un turno con su hora, cajero, medio de pago, factura y cambio entregado, para encontrar de dónde sale una diferencia de caja.

- **Prioridad:** Must (punto 1 del PRD)
- **Dependencias:** ninguna. HU-003 sirve para elegir qué turno revisar.

## Notas

### Cómo se comporta hoy

- `GET /cash/shifts/{id}/report` ya entrega totales por medio de pago, movimientos, conteo por denominación y observación del cierre. No lista las ventas.
- El listado de ventas no permite filtrar por turno.

### Reglas que ya existen

- Cada venta queda ligada a su turno (`Sale.cash_shift_id`). Ese vínculo manda, no la fecha.
- El arqueo solo cuenta las ventas en estado `paid`.
- Efectivo esperado = saldo inicial + pagos en efectivo − cambio entregado + ingresos en efectivo − egresos − retiros.
- Una venta puede tener varios pagos. El cambio se registra por venta, no por pago.
- Las fechas se guardan en UTC.
- Las facturas de cobros por pedido salen sin el prefijo del negocio.
- El cobro desde la pantalla guarda un pago por cada medio, así que un pago mixto tiene dos líneas.

### Permisos

- El listado de ventas lo ven administradores y cajeros. A meseros y cocina se les rechaza con "Acceso de administrador o cajero requerido".
- El reporte actual del turno lo puede consultar cualquier usuario del negocio. Esta historia no lo cambia; HU-004 le oculta el esperado al cajero.
- La restricción solo protege el listado nuevo: `GET /sales` ya deja ver las ventas, con sus pagos y cajero, a cualquier usuario del negocio.

### Por decidir

- Si se muestran también los movimientos y las ventas en un solo orden por hora.
- En qué orden salen las ventas y cuántas por página.
- Si el listado está disponible con el turno todavía abierto.
- Si `GET /sales` se restringe también.

## Criterios de aceptación

Se comprueban sobre la respuesta de la API. La pantalla se prueba aparte.

```gherkin
# language: es
Característica: Ver cada venta de un turno

  Antecedentes:
    Dado que Andrés, cajero, abrió el turno de "Caja principal" el 2026-12-09 a las 08:00 con $100.000
    Y que el turno tiene estas ventas, en hora de Colombia:
      | hora  | cajero | factura | total   | pagos                           | cambio |
      | 10:15 | Andrés | 000121  | $11.000 | Efectivo $20.000                | $9.000 |
      | 11:40 | Andrés | 000122  | $11.000 | Efectivo $5.000 y Nequi $6.000  | $0     |

  Escenario: La dueña revisa las ventas del turno
    Cuando Marcela, administradora, consulta las ventas de ese turno
    Entonces ve 2 ventas con su hora, cajero, factura, total, pagos y cambio
    Y la venta 000122 muestra 2 pagos: Efectivo $5.000 y Nequi $6.000
    Y el efectivo esperado del turno es $116.000

  Escenario: El cajero revisa las ventas del turno
    Cuando Andrés consulta las ventas de ese turno
    Entonces ve las ventas 000121 y 000122

  Escenario: No aparecen ventas de otro turno
    Dado que el turno de "Caja secundaria" tiene la venta 000123 de las 11:50
    Cuando Marcela consulta las ventas del turno de "Caja principal"
    Entonces la venta 000123 no aparece

  Escenario: Un mesero intenta ver las ventas
    Cuando Julián, mesero, consulta las ventas de ese turno
    Entonces se rechaza con el mensaje "Acceso de administrador o cajero requerido"

  Escenario: El turno no existe
    Cuando Marcela consulta las ventas del turno "00000000-0000-4000-8000-00000000abcd"
    Entonces se rechaza con el mensaje "Shift not found"
```

## Revisión INVEST

| I | N | V | E | S | T |
|---|---|---|---|---|---|
| Sí | Sí | Sí | Sí | Sí | Sí |

**Valiosa:** para la dueña solo lo es cuando el reporte del turno en `pos-heladeria` muestre el listado.
