# HU-005 · Avisar al dueño de un cierre descuadrado

Como **Marcela, dueña de la heladería**, quiero recibir un aviso apenas se cierra un turno con diferencia, sin tener que entrar al sistema, para revisarlo el mismo día.

- **Prioridad:** Must (punto 4 del PRD)
- **Dependencias:** ninguna. Se complementa con HU-004, que deja el turno pendiente de revisión, y con HU-002, que sirve para investigarlo.

## Notas

### Cómo se comporta hoy

- Los avisos se guardan como `NotificationEvent` y salen por dos canales: el aviso en pantalla y la notificación push del navegador.
- Hoy solo existen los tipos `order.created` y `payment.completed`. El texto de cada aviso lo arma `core/notifications/summary.py`.
- Los dos canales llegan a todos los usuarios conectados del negocio, no a uno en particular.
- Cualquier usuario puede listar los avisos y marcarlos como atendidos. La marca es una sola por negocio.
- Los avisos se purgan pasada su retención.
- Un aviso fallido no debe impedir la operación que ya se guardó: es el criterio del canal push actual.

### Reglas

- Se avisa cuando un turno se cierra con diferencia distinta de cero, sea faltante o sobrante. Si cuadra, no hay aviso.
- El aviso dice la caja, el cajero, el monto de la diferencia y si es faltante o sobrante.
- El aviso llega solo a administradores. Hay que filtrarlo, porque los canales actuales envían a todos.
- Si el aviso falla, el cierre se guarda igual.

### Por decidir

- Si un cajero puede ver o marcar como atendido un aviso de este tipo. La propuesta es que no.
- Si se avisa desde cualquier diferencia o desde un monto mínimo.
- Si el aviso llega por correo cuando no hay navegador suscrito. Hoy no hay correo para avisos.
- Texto exacto del aviso. Los escenarios usan "Caja principal · Andrés · faltante de $5.000" como propuesta.

## Criterios de aceptación

Se comprueban sobre la respuesta de la API. La pantalla se prueba aparte.

```gherkin
# language: es
Característica: Avisar al dueño de un cierre descuadrado

  Antecedentes:
    Dado que Marcela, administradora, tiene los avisos activados
    Y que Andrés, cajero, abrió el turno de "Caja principal" el 2026-12-09 a las 08:00 con $100.000
    Y que el efectivo esperado es $116.000
    Y que no hay pedidos sin cobrar ni sin entregar

  Esquema del escenario: Cierre con diferencia
    Cuando Andrés cierra el turno a las 16:05 contando <contado>
    Entonces Marcela recibe a las 16:05 el aviso "<aviso>"

    Ejemplos:
      | contado  | aviso                                        |
      | $111.000 | Caja principal · Andrés · faltante de $5.000 |
      | $120.000 | Caja principal · Andrés · sobrante de $4.000 |

  Escenario: Cierre que cuadra
    Cuando Andrés cierra el turno a las 16:05 contando $116.000
    Entonces Marcela no recibe ningún aviso

  Escenario: El cajero no recibe el aviso
    Cuando Andrés cierra el turno a las 16:05 contando $111.000
    Entonces Andrés no recibe el aviso
    Y el aviso no aparece en su lista de notificaciones

  Escenario: El aviso falla
    Dado que el servicio de avisos no responde
    Cuando Andrés cierra el turno a las 16:05 contando $111.000
    Entonces el turno queda cerrado con diferencia -$5.000
    Y Marcela no recibe el aviso
```

## Revisión INVEST

| I | N | V | E | S | T |
|---|---|---|---|---|---|
| Sí | Sí | Sí | **Parcial** | Sí | Sí |

**Estimable, parcial:** falta decidir el filtro por rol y qué pasa cuando no hay navegador suscrito.
