# CONTEXT.md

Memoria del proyecto entre sesiones de trabajo. El agente lee la sección **Estado actual** al iniciar (desde la fase 5, con un hook). Mantenla corta.

## Estado actual

| Campo | Valor |
|---|---|
| Producto | Skeilo POS |
| Fase en curso | 3 · PRD de la próxima iteración |
| Última fase completada | 2 · Ficha del producto |
| Fecha | 2026-12-09 |
| Siguiente paso | Escribir el PRD (`docs/guias/03-prd-iteracion/`) |
| Progreso | 2 / 7 |
| Deuda técnica conocida | Posible doble cobro y facturas sin prefijo en cobros por pedido; credencial en `alembic.ini`; dependencias vulnerables; CI solo en `main`; `docker compose up` no levanta la API; cobro y pedido en funciones muy largas; 9 scripts de prueba desactualizados. Detalle en `docs/auditoria-legado.md`. |

---

## Mi perfil

- Rol actual y experiencia: semi senior
- Lo que quiero lograr con este producto: _(una frase)_
- Horas por semana disponibles: 10
- Stack que manejo: PostgreSQL / SQLAlchemy, Docker / CI-CD
- Fecha objetivo: 2027-01-31

## Stack

_(Describe el stack real del proyecto existente: lenguaje, framework, pruebas, CI/CD, infraestructura. Si lo cambias, enlaza el ADR correspondiente.)_

## Bitácora

Entradas nuevas **arriba**. No se reescriben las anteriores.

### Fase 2 · Ficha del producto · 2026-12-09
- Hicimos: ficha del producto, sección «Producto» de `CLAUDE.md` y mi perfil (PR #111, fusionado en `develop`).
- Después: ficha reescrita en lenguaje llano, con supuestos sin validar y contradicciones con la auditoría (segundo PR).
- Siguiente paso: fase 3, el PRD (`docs/guias/03-prd-iteracion/`).

### Fase 1 · Auditoría del código legado · 2026-12-09
- Hicimos: auditoría de stack, build, tests, CI, deuda y secretos en `docs/auditoria-legado.md` (PR #109, fusionado en `develop`).
- Hallazgos: se escribió el primer test de caracterización del cobro, en verde; fija un doble cobro posible y facturas sin prefijo.
- Siguiente paso: fase 2, ficha de producto (`docs/guias/02-ficha-producto/`).

```
### Fase N · Título · AAAA-MM-DD
- Entregable: …
- Decisiones: … (enlace al ADR si aplica)
- Aprendí: …
- Pendiente: …
```
