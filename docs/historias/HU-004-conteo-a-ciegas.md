# HU-004 · Contar la caja sin ver el efectivo esperado

Como **Marcela, dueña de la heladería**, quiero que el cajero cuente la caja sin ver el efectivo esperado y que cada descuadre quede registrado y pendiente de mi revisión, para confiar en que lo contado es lo que de verdad hay.

- **Prioridad:** Must (punto 3 del PRD)
- **Dependencias:** ninguna para construirla. Afecta a las cifras de HU-003 y al reporte que usa HU-002.

## Notas

### Cómo se comporta hoy

- La pantalla muestra el esperado en el panel del turno, el resumen de cajas, el diálogo de arqueo (con la diferencia en vivo) y el reporte.
- El servidor entrega el esperado a cualquier usuario del negocio en el arqueo y en el reporte del turno.
- Un cierre con diferencia y sin observación se rechaza y no guarda nada: se puede cambiar el conteo y reintentar.
- Con pedidos sin cobrar o sin entregar no se puede cerrar. Eso no cambia y se comprueba antes de contar.

### Reglas decididas

- Mientras el turno está abierto, el cajero no ve el esperado ni la diferencia. Sí ve las ventas y los movimientos.
- Si el primer conteo no cuadra, se permite un segundo conteo.
- Los dos conteos se conservan. El primero no se sobrescribe ni se borra.
- Si el segundo tampoco cuadra, el cajero escribe una observación y el turno se cierra marcado como pendiente de revisión. No espera ninguna autorización.
- La dueña revisa el cierre después y lo confirma. Queda quién lo revisó y cuándo.
- Quedan registrados los valores contados, las diferencias y la observación.

### Supuestos

- Quien revisa es el administrador.
- El cajero puede deducir el esperado sumando ventas y movimientos. Se acepta en esta iteración.

### Antes de modificar

- Las pruebas de cierre (`app/characterization_tests/test_cash_close_*.py`) fijan el comportamiento actual. Hay que revisar las que cierran con diferencia.

### Por decidir

- Mensajes nuevos. Los escenarios usan estos como propuesta: "El arqueo no cuadra: haz un segundo conteo", "El turno ya tiene dos conteos" y "El turno no está pendiente de revisión".
- Si el cajero puede omitir el segundo conteo.
- Qué pasa con las ventas y movimientos registrados entre el primer conteo y el cierre, que cambian el esperado.
- Si un turno pendiente de revisión impide abrir otro en la misma caja. La propuesta es que no.
- Si el administrador que cierra un turno también cuenta a ciegas y quién lo revisa.
- Si a meseros y cocina también se les oculta el esperado.

## Criterios de aceptación

Se comprueban sobre la respuesta de la API. La pantalla se prueba aparte.

```gherkin
# language: es
Característica: Contar la caja sin ver el efectivo esperado

  Antecedentes:
    Dado que Andrés, cajero, abrió el turno de "Caja principal" el 2026-12-09 a las 08:00 con $100.000
    Y que vendió $11.000 en efectivo a las 10:15 y $5.000 en efectivo a las 11:40
    Y que el efectivo esperado es $116.000
    Y que no hay pedidos sin cobrar ni sin entregar

  Escenario: El cajero no ve el esperado con el turno abierto
    Cuando Andrés consulta el turno a las 15:00
    Entonces ve las ventas y los movimientos
    Y no recibe el efectivo esperado ni la diferencia

  Escenario: La dueña sí ve el esperado
    Cuando Marcela, administradora, consulta el turno a las 15:00
    Entonces ve un efectivo esperado de $116.000

  Escenario: El primer conteo cuadra
    Cuando Andrés cuenta $116.000 a las 16:00
    Entonces el turno queda cerrado sin observación y sin marca de revisión
    Y queda guardado 1 conteo de $116.000 con diferencia $0

  Escenario: El segundo conteo cuadra
    Dado que Andrés contó $110.000 a las 16:00
    Y que se le respondió "El arqueo no cuadra: haz un segundo conteo" sin decir la diferencia
    Cuando Andrés cuenta $116.000 a las 16:04
    Entonces el turno queda cerrado
    Y quedan guardados 2 conteos: $110.000 con diferencia -$6.000 y $116.000 con diferencia $0

  Escenario: El segundo conteo no cuadra y el turno cierra pendiente de revisión
    Dado que Andrés contó $110.000 a las 16:00 y $111.000 a las 16:04
    Cuando Andrés cierra el turno a las 16:05 con la observación "Faltan billetes, no encuentro el motivo"
    Entonces el turno queda cerrado con $111.000 contados y diferencia -$5.000
    Y queda marcado como pendiente de revisión
    Y quedan guardados los 2 conteos y la observación

  Escenario: La dueña confirma la revisión
    Dado que el turno del 2026-12-09 está pendiente de revisión
    Cuando Marcela confirma la revisión el 2026-12-10 a las 09:00
    Entonces el turno deja de estar pendiente
    Y queda guardado que Marcela lo revisó el 2026-12-10 a las 09:00

  Escenario: Segundo descuadre sin observación
    Dado que Andrés contó $110.000 a las 16:00
    Cuando Andrés cuenta $111.000 a las 16:04 sin observación
    Entonces se rechaza con el mensaje "El arqueo no cuadra: la observación (close_note) es obligatoria"
    Y el turno sigue abierto

  Escenario: El cajero intenta confirmar la revisión
    Dado que el turno del 2026-12-09 está pendiente de revisión
    Cuando Andrés intenta confirmar la revisión
    Entonces se rechaza con el mensaje "Tenant admin access required"
    Y el turno sigue pendiente de revisión

  Escenario: Revisar un turno que no está pendiente
    Dado que el turno del 2026-12-08 cerró sin diferencia
    Cuando Marcela intenta confirmar su revisión
    Entonces se rechaza con el mensaje "El turno no está pendiente de revisión"

  Escenario: Tercer conteo
    Dado que Andrés contó $110.000 a las 16:00 y $111.000 a las 16:04
    Cuando Andrés cuenta $116.000 a las 16:08
    Entonces se rechaza con el mensaje "El turno ya tiene dos conteos"
    Y se conservan los 2 conteos anteriores
```

## Revisión INVEST

| I | N | V | E | S | T |
|---|---|---|---|---|---|
| Sí | Sí | Sí | Sí | **Parcial** | Sí |

**Pequeña, parcial:** junta ocultar el esperado, el segundo conteo y la revisión posterior, en servidor y en pantalla. Es más pequeña que con la autorización; si hace falta, la revisión posterior se puede partir en otra historia.
