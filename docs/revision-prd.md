# Revisión crítica del PRD y las historias

Revisión del 2026-12-09, contrastada con este repositorio y con la rama `develop` de `pos-heladeria`.

**Resuelto:** ya está corregido en el documento. **Anotado:** requiere una decisión o una comprobación.

| # | Hallazgo | Tipo | Estado | Dónde |
|---|---|---|---|---|
| 1 | La visión pide que los turnos cuadren, pero ningún Must hace que cuadren más | Contradicción | Anotado | PRD §7 |
| 2 | La sección 7 estaba vacía | Hueco | Resuelto | PRD §7 |
| 3 | El cajero ve el esperado y la diferencia mientras cuenta: la métrica principal se puede ajustar | Hueco | Resuelto en parte: HU-004 oculta el esperado, no las ventas | PRD §5 y §7, HU-004 |
| 4 | Guardar los intentos se presentaba como remedio a ese ajuste y no lo es | Contradicción | Resuelto: pasa a ser parte del conteo a ciegas | PRD §5 |
| 5 | El flujo "de punta a punta" no contaba las pantallas | Hueco | Resuelto en el texto; falta estimar | PRD §5 y §7 |
| 6 | La métrica no decía que excluye los cierres sin conteo, y HU-003 sí | Contradicción | Resuelto | PRD §4 |
| 7 | No hay valor actual ni meta, aunque los datos ya existen | Hueco | Anotado | PRD §7 |
| 8 | La ficha describe una revisión de comprobantes que la pantalla ya no muestra | Contradicción | Anotado | PRD §7 |
| 9 | HU-001: dos acciones sobre solicitudes QR no tenían solicitud en sus datos | No se podía probar | Resuelto | HU-001 |
| 10 | HU-001: no se dice qué pasa con la solicitud QR pendiente ni con una venta sin marca `PAID` | Hueco | Anotado | HU-001 |
| 11 | HU-002: restringe el listado nuevo, pero `GET /sales` ya lo deja ver a cualquiera | Contradicción | Anotado | HU-002 |
| 12 | HU-002: "ve" no decía si se prueba la API o la pantalla | No se podía probar | Resuelto | HU-002 |
| 13 | HU-002: sin orden, paginación ni comportamiento con turno abierto | Hueco | Anotado | HU-002 |
| 14 | HU-003: el escenario del cierre sin conteo pedía algo que hoy no se puede crear | No se podía probar | Resuelto | HU-003 |
| 15 | HU-003: ningún criterio excluía los turnos abiertos | Hueco | Resuelto | HU-003 |
| 16 | HU-003: sin definir "todas las cajas", decimales, promedio sin descuadres ni largo del periodo | No se puede probar | Anotado | HU-003 |

## Entrevista con Marcela (2026-12-11)

Se simuló a la dueña como usuaria principal. Las respuestas son las del autor del PRD.

| Pregunta de Marcela | Respuesta | Efecto en el PRD |
|---|---|---|
| ¿Cuándo me entero de un turno descuadrado? | El mismo día, sin entrar | El aviso (punto 8) deja de ser un Could |
| Si necesita mi autorización y no estoy, ¿qué pasa? | Cierra y yo reviso después | Contradice HU-004, que exige autorización para cerrar |
| Con dos conteos, ¿cuál cuenta para la métrica? | El primero | Aplicado en PRD §4 y HU-003 |
| ¿Qué espero haber ganado? | Saber la causa y que el número mejore | Ningún Must corrige una causa |

### Tres cambios que haría

Aplicados el 2026-12-11.

1. **Subir el aviso al dueño de Could a Must (HU-005).** Es la forma de enterarse sin entrar, y con el cambio 2 pasa a ser el único momento en que la dueña interviene. Serían 4 Must.
2. **Cambiar la autorización de HU-004 de requisito a revisión posterior (HU-004).** Si el segundo conteo no cuadra, el cajero escribe la observación y el turno cierra marcado como pendiente de revisión. La dueña lo revisa y lo confirma después. Esto quita el riesgo de un turno que no se puede cerrar, hace más pequeña la HU-004 y obliga a reescribir sus escenarios de autorización.
3. **Resolver la contradicción de "ambas cosas" (PRD §5 y §7).** La dueña espera conocer la causa y ver mejorar el número, pero ningún Must corrige nada y el conteo a ciegas puede empeorar la cifra por ser más fiel. Hay que elegir: añadir un Must correctivo, o escribir en el PRD que la mejora llega en una segunda entrega, decidida con la causa encontrada.

