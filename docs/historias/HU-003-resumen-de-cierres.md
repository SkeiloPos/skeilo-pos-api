# HU-003 · Resumen de cierres de caja

Como **Marcela, dueña de la heladería**, quiero ver cuántos cierres cuadran y de cuánto es el descuadre promedio en un periodo y por caja, para saber si el problema está mejorando.

- **Prioridad:** Must (punto 2 del PRD)
- **Dependencias:** ninguna. Desde el resumen se pasa a revisar un turno con HU-002.

## Notas

### Cómo se comporta hoy

- `GET /cash/shifts` lista los cierres con esperado, contado y diferencia, paginados y solo para administradores. No los resume.
- La pantalla de histórico muestra ese listado y filtra por caja, no por fecha.
- La diferencia no se guarda: `reconcile` la calcula turno por turno.

### Reglas que ya existen

- Diferencia = contado − esperado. Un cierre cuadra cuando es exactamente cero.
- Con HU-004 puede haber dos conteos: el resumen usa el primero.
- Un cierre con diferencia exige observación.
- El resumen es solo para administradores, como el histórico de cierres y los reportes por periodo.
- A un turno cerrado no se le pueden agregar ventas ni movimientos.
- Los reportes por periodo asignan cada turno a la fecha en que se abrió, en la zona horaria del negocio (`cash/reports.py::period_selector`).

### Cálculo

- **Cierres que cuadran:** de cada 100 cierres con conteo, cuántos tienen diferencia cero.
- **Descuadre promedio:** media de la diferencia sin signo, solo en los cierres que no cuadran.
- Los cierres antiguos sin conteo no entran en ninguna de las dos.
- Los turnos abiertos no entran.
- Sin cierres en el periodo no hay porcentaje.

### Cuidado al leer las cifras

- Mientras no esté HU-004, la pantalla muestra el esperado y la diferencia al contar, así que el conteo se puede ajustar hasta que cuadre. Los cierres anteriores no son comparables con los posteriores.
- El promedio sin signo no distingue sobrantes de faltantes.
- Para saber si mejora hay que consultar dos periodos y compararlos.

### Por decidir

- Si sin elegir caja se resumen todas.
- Con cuántos decimales se muestran el porcentaje y el promedio.
- Qué se muestra como promedio cuando todos los cierres cuadran.
- Si se limita el largo del periodo: el cálculo recorre los cierres uno por uno.

## Criterios de aceptación

```gherkin
# language: es
Característica: Resumen de cierres de caja

  Antecedentes:
    Dado que "Caja principal" tiene estos cierres:
      | fecha de apertura | esperado | contado  |
      | 2026-12-01        | $250.000 | $250.000 |
      | 2026-12-02        | $310.000 | $305.000 |
      | 2026-12-03        | $280.000 | $280.000 |
      | 2026-12-04        | $400.000 | $412.000 |
      | 2026-12-05        | $350.000 | $350.000 |

  Escenario: Resumen de una semana
    Cuando Marcela, administradora, pide el resumen de "Caja principal" del 2026-12-01 al 2026-12-07
    Entonces ve 5 cierres, de los cuales 3 cuadran
    Y ve que cuadran 60 de cada 100
    Y ve un descuadre promedio de $8.500

  Escenario: Los cierres de otra caja no se mezclan
    Dado que "Caja secundaria" tiene un cierre del 2026-12-02 con un faltante de $50.000
    Cuando Marcela pide el resumen de "Caja principal" del 2026-12-01 al 2026-12-07
    Entonces ve 5 cierres y un descuadre promedio de $8.500

  Escenario: Un turno que cierra pasada la medianoche cuenta en el día en que abrió
    Dado que un turno de "Caja principal" abrió el 2026-12-07 a las 22:00, hora de Colombia
    Y cerró el 2026-12-08 a las 01:00 sin diferencia
    Cuando Marcela pide el resumen de "Caja principal" del 2026-12-01 al 2026-12-07
    Entonces ve 6 cierres, de los cuales 4 cuadran

  Escenario: Un cierre heredado sin conteo no entra en el cálculo
    Dado que en los datos hay un cierre de "Caja principal" del 2026-12-06 con el efectivo contado vacío
    Cuando Marcela pide el resumen de "Caja principal" del 2026-12-01 al 2026-12-07
    Entonces ve 5 cierres, de los cuales 3 cuadran

  Escenario: Un turno abierto no cuenta
    Dado que "Caja principal" tiene un turno abierto el 2026-12-07 a las 08:00
    Cuando Marcela pide el resumen de "Caja principal" del 2026-12-01 al 2026-12-07
    Entonces ve 5 cierres, de los cuales 3 cuadran

  Escenario: Periodo sin cierres
    Cuando Marcela pide el resumen de "Caja principal" del 2026-11-01 al 2026-11-07
    Entonces ve 0 cierres
    Y no ve porcentaje ni descuadre promedio

  Escenario: Rango de fechas invertido
    Cuando Marcela pide el resumen del 2026-12-07 al 2026-12-01
    Entonces se rechaza con el mensaje "date_from no puede ser posterior a date_to"

  Escenario: Un cajero intenta ver el resumen
    Cuando Andrés, cajero, pide el resumen del 2026-12-01 al 2026-12-07
    Entonces se rechaza con el mensaje "Tenant admin access required"
```

## Revisión INVEST

| I | N | V | E | S | T |
|---|---|---|---|---|---|
| Sí | Sí | Sí | Sí | Sí | Sí |

**Valiosa:** para la dueña solo lo es cuando el histórico de cierres en `pos-heladeria` muestre el resumen.
