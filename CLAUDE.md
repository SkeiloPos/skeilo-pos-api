# CLAUDE.md

> Plantilla base-reverse. Complétala con tu producto en la guía 1 (`docs/guias/01-auditoria-legado/`) y mejórala en cada fase.

## Producto

- Nombre: Skeilo POS
- En una frase: Skeilo POS es un punto de venta para heladerías que permite al dueño manejar pedidos, cobro, caja e inventario en un solo sistema.
- Fuentes de verdad, en este orden: `docs/auditoria-legado.md` → `docs/ficha-producto.md` → `docs/prd.md` → `specs/` → `docs/adr/`.

## Cómo trabajamos

- Explica antes de cambiar código: qué harás y por qué.
- Si el cambio toca varios archivos, propón un plan y espera mi "ok".
- Antes de implementar una historia nueva, verifica que exista su spec en `specs/`; si no existe, créala primero.
- Antes de modificar un flujo sin tests, crea primero un test de caracterización que fije su comportamiento actual.
- No inventes requisitos: si algo no está en el PRD o la spec, pregúntame.
- Para la deuda técnica conocida, toma `docs/auditoria-legado.md` como fuente de verdad adicional.

## Git

- Trabaja siempre en una rama de feature (`feature/<slug>` o `fix/<slug>`), nunca en `main`.
- Commits pequeños, en español, con prefijo: `feat:`, `fix:`, `docs:`, `test:`, `chore:`.
- No hagas merge ni push a `main`: los PR los fusiono yo.
- Elimina de commit cualquier texto que indique que fue hecho con ayuda de IA.

## Idioma

Español, Markdown limpio.
