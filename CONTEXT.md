# CONTEXT.md

Memoria del proyecto entre sesiones de trabajo. El agente lee la sección **Estado actual** al iniciar (desde la fase 5, con un hook). Mantenla corta.

## Estado actual

| Campo | Valor |
|---|---|
| Producto | _(nombre del producto)_ |
| Fase en curso | 1 · Auditoría del código legado |
| Última fase completada | — |
| Fecha | _(AAAA-MM-DD)_ |
| Siguiente paso | Auditar el código legado existente |
| Progreso | 0 / 7 |
| Deuda técnica conocida | Posible doble cobro y facturas sin prefijo en cobros por pedido; credencial en `alembic.ini`; dependencias vulnerables; CI solo en `main`; `docker compose up` no levanta la API; cobro y pedido en funciones muy largas; 9 scripts de prueba desactualizados. Detalle en `docs/auditoria-legado.md`. |

---

## Mi perfil

- Rol actual y experiencia: _(p. ej., backend 3 años, frontend 1 año)_
- Lo que quiero lograr con este producto: _(una frase)_
- Horas por semana disponibles: _(número)_

## Stack

_(Describe el stack real del proyecto existente: lenguaje, framework, pruebas, CI/CD, infraestructura. Si lo cambias, enlaza el ADR correspondiente.)_

## Bitácora

Entradas nuevas **arriba**. No se reescriben las anteriores.

```
### Fase N · Título · AAAA-MM-DD
- Entregable: …
- Decisiones: … (enlace al ADR si aplica)
- Aprendí: …
- Pendiente: …
```
