# Fase 1 · Auditoría del código legado: qué hay antes de documentar nada

| Campo | Valor |
|---|---|
| Rama | `01-auditoria-legado` |
| Requiere | Instalación de `docs/setup.md`, el código del proyecto legacy clonado y cuenta de GitHub |

**Al terminar podrás:** saber con evidencia qué stack corre realmente, si el proyecto compila y arranca, cuánta prueba y CI existen hoy, dónde está la deuda técnica más riesgosa, y tendrás al menos un test de caracterización que fija el comportamiento actual de un flujo crítico antes de tocarlo.

> No se documenta lo que no se ha mirado primero. Antes de preguntarle al producto qué hace, hay que comprobar que todavía hace algo.

---

## 0. Arranque

Copia esta carpeta `base-reverse/` a la raíz de tu proyecto legacy (o aplícala sobre una copia de trabajo), y desde ahí:

```bash
./scripts/verificar-entorno.sh        # Windows: .\scripts\verificar-entorno.ps1
./scripts/iniciar-fase.sh 1           # Windows: .\scripts\iniciar-fase.ps1 1
code .                                 # abre VS Code (o Cursor) en la carpeta
```

## Conceptos clave

| Concepto | En una línea |
|---|---|
| Código legado | Código en producción (o casi) sin red de seguridad de specs ni tests actualizados |
| Test de caracterización | Un test que fija lo que el código **hace hoy**, no lo que debería hacer, para poder cambiarlo sin sorpresas |
| Deuda técnica | Decisiones pasadas que hoy cuestan más de lo que ahorraron; es un inventario, no un juicio |
| Cobertura | Qué parte del código ya está bajo prueba, si la hay |
| Build reproducible | El proyecto instala, compila y arranca igual en tu máquina que como estaba antes de tocarlo |

---

## Paso a paso

### Paso 1 · Inventario del stack real (15 min)

Activa **plan mode** (`Shift + Tab`) y pega:

```text
Lee package.json (o el manifiesto de dependencias real del proyecto), los archivos de configuración
de build y el README si existe. Dime: lenguaje(s) y versión, framework principal, gestor de paquetes,
base de datos, y cualquier dependencia con una versión muy antigua o marcada como deprecada.
No cambies nada todavía.
```

✅ Tienes una lista concreta de stack y versiones, no una suposición.

### Paso 2 · ¿Compila y arranca? (15 min)

```bash
# Ajusta al gestor de paquetes real del proyecto
npm install   # o pip install -r requirements.txt, composer install, etc.
npm run build
npm run dev   # o el comando real; confirma que abre y responde
```

Si algo falla, **resuélvelo primero**: no se audita ni se documenta un proyecto que no arranca. Anota cualquier paso manual que hayas tenido que hacer y que no está documentado en ningún README.

### Paso 3 · Tests y CI existentes (15 min)

```text
Busca cualquier framework de pruebas ya configurado (package.json, pytest.ini, etc.) y cualquier
workflow de CI en .github/workflows/ u otro proveedor. Si hay pruebas, ejecútalas y dime cuántas
pasan y cuántas fallan. Si hay CI, dime qué corre hoy. Si no hay nada de esto, dilo explícitamente:
no lo inventes ni lo des por hecho.
```

### Paso 4 · Mapa de deuda técnica y riesgos (20 min)

```text
Recorre la estructura de carpetas y los módulos más grandes o más cambiados (si hay historial de git,
usa git log --stat para ver qué archivos cambian más). Identifica: código muerto evidente, módulos
sin dueño claro, acoplamientos que cruzan capas, y cualquier secreto o credencial que veas en el
código (sin imprimir su valor). No propongas arreglarlo todavía, solo documéntalo.
```

Con todo lo anterior, escribe el informe:

```text
Escribe docs/auditoria-legado.md con las secciones: Stack real, Estado de build y ejecución,
Cobertura de tests existente, Estado de CI/CD, Deuda técnica y riesgos, Flujos críticos y tests
de caracterización. Los flujos críticos son los 2 o 3 de los que más depende el negocio, con
evidencia de por qué. No inventes datos: todo debe venir de lo que leíste o ejecutaste antes.
```

✅ `docs/auditoria-legado.md` existe y cada sección tiene evidencia concreta, no "parece que...".

### Paso 5 · Primer test de caracterización (20 min)

Elige con el agente el flujo crítico más importante de los que identificaste en el paso anterior:

```text
Elige el flujo crítico más importante de docs/auditoria-legado.md. Si el proyecto ya tiene un
framework de pruebas, úsalo; si no, instala el mínimo necesario para el stack real. Escribe UN
test de caracterización que ejecute ese flujo con una entrada real y verifique exactamente lo
que el código devuelve HOY, no lo que debería devolver. Corre el test y muéstrame que pasa en
verde: eso confirma que el test describe el comportamiento actual, no uno ideal.
```

> Si el agente "corrige" el comportamiento en vez de solo describirlo, recházalo con `Esc`: en esta fase no se arregla nada, se fija lo que hay.

### Paso 6 · Tu CLAUDE.md y tu primer PR (10 min)

```text
Agrega a CLAUDE.md, en "Cómo trabajamos", una línea que cite docs/auditoria-legado.md como
fuente de verdad adicional para la deuda técnica conocida. No cambies las otras secciones.
Muéstrame el diff.
```

Llena a mano la fila **Deuda técnica conocida** en `CONTEXT.md` (un resumen corto; el detalle ya quedó en `docs/auditoria-legado.md`).

```bash
git add docs/auditoria-legado.md CLAUDE.md CONTEXT.md
git add -A   # incluye el test de caracterización nuevo, donde haya quedado
git commit -m "docs: auditoria del codigo legado y primer test de caracterizacion"
git push -u origin HEAD
gh pr create --base main --fill
gh pr view --web
```

Revisa el PR en GitHub y fusiónalo tú (**Merge pull request**, sin borrar la rama).

---

## Verificación

```bash
claude --version
gh auth status
test -f docs/auditoria-legado.md && grep -c "^## " docs/auditoria-legado.md   # 6 secciones
npm test   # o el comando real: el test de caracterización pasa
git log --oneline main -3
```

**Hecho cuando:**

- [ ] El proyecto instala, compila y arranca (o quedó documentado por qué no).
- [ ] `docs/auditoria-legado.md` existe con evidencia real, no suposiciones.
- [ ] Hay al menos un test de caracterización en verde sobre un flujo crítico.
- [ ] El PR de `01-auditoria-legado` está fusionado en `main`.

## Siguientes pasos opcionales

1. Corre el auditor de dependencias del gestor de paquetes (`npm audit` o equivalente) y anota solo los hallazgos críticos.
2. Pide al agente que liste los tres riesgos que más le preocupan para construir encima de este código, con su razón.
3. Si encuentras secretos en el código, no los borres todavía: anótalos en "Deuda técnica y riesgos" y trátalos con cuidado en la fase de despliegue.

## Cierre

```text
Resume en 3 líneas qué hicimos hoy y cuál es el siguiente paso, y agrégalo arriba en la bitácora de CONTEXT.md.
```

## Problemas comunes

| Síntoma | Solución |
|---|---|
| El proyecto no instala dependencias | Revisa la versión del runtime (`node -v`, etc.) contra la que pide el proyecto |
| No hay ningún framework de pruebas instalado | Instala el más estándar del stack (Vitest, Jest, pytest…) solo para el test de caracterización, no migres nada más |
| El agente propone "arreglar" el comportamiento del flujo elegido | Recuérdale: hoy se describe, no se corrige |
| No encuentras flujos "críticos" obvios | Pregúntale al agente cuál ruta de código tiene más llamadas entrantes o más cambios en el historial de git |

## Conexión con lo siguiente

Este informe y el primer test de caracterización son la entrada de la **fase 2**: la ficha de producto se construye leyendo el código, y ahora además con la evidencia de qué tan sólido es ese código hoy.
