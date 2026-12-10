# Fase 4 · Especificación y arquitectura: specs vivas, DDD y C4 sobre código existente

| Campo | Valor |
|---|---|
| Rama | `04-spec-arquitectura-dominio` |
| Requiere | Fase 3 fusionada (PRD e historias con Gherkin en `main`) |

**Al terminar podrás:** escribir la spec viva de la primera historia nueva, documentar el dominio **real** del código existente con el lenguaje del negocio, dibujar la arquitectura actual en C4 con Mermaid y registrar decisiones en ADR.

> Si el agente no sabe dónde va cada cosa, la pone en cualquier parte. La arquitectura escrita es su mapa — y en un proyecto legacy, ese mapa hay que dibujarlo a partir de lo que ya hay, no de cero.

---

## 0. Arranque

```bash
./scripts/iniciar-fase.sh 4
mkdir -p specs docs/adr
claude
```

## Conceptos clave

| Concepto | En una línea |
|---|---|
| Spec viva | La especificación técnica de una historia; cambia **en el mismo PR** que el código |
| Lenguaje ubicuo (DDD) | Las mismas palabras en el negocio, la spec y el código |
| Entidad y valor | Entidad tiene identidad; valor solo importa por lo que vale |
| Agregado | Grupo que se guarda y valida junto, con una raíz que protege sus reglas |
| C4 | Arquitectura en niveles: Contexto → Contenedores → Componentes → Código |
| ADR | Registro corto de una decisión: contexto, decisión, alternativas y consecuencias |

---

## Paso a paso

### Paso 1 · Si el flujo no tiene test de caracterización, créalo primero (10 min)

Antes de escribir la spec, comprueba que el flujo de la historia que vas a especificar está cubierto por un test de caracterización (el de la fase 1 cubrió solo uno).

```text
Lee docs/auditoria-legado.md y docs/historias/HU-001-*.md. ¿El flujo que describe HU-001 ya tiene
un test de caracterización? Si no, escribe uno que fije el comportamiento ACTUAL del código para
ese flujo (igual que en la fase 1), antes de escribir ninguna spec nueva.
```

> Esto evita el error típico en legacy: escribir una spec "ideal" de cómo debería comportarse algo que, en producción, hace otra cosa distinta hoy.

### Paso 2 · La spec viva de la primera historia nueva (15 min)

Elige la historia Must más importante de `docs/historias/` (la primera que vas a construir). Plan mode:

```text
Lee docs/prd.md, docs/historias/HU-001-*.md y el test de caracterización del paso anterior.
Escribe specs/HU-001/spec.md con:
1. Contexto (qué y por qué, 3 líneas)
2. Criterios de aceptación (copia los Gherkin de la historia, no los reescribas)
3. Reglas de negocio numeradas (R1, R2…)
4. Contrato: entradas, salidas y errores con su mensaje exacto
5. Fuera de alcance
6. Preguntas abiertas
No escribas código. Si una regla no sale del PRD, la historia o el comportamiento observado, ponla
en Preguntas abiertas.
```

✅ Cada error del contrato tiene un mensaje exacto (los tests lo van a comparar).

### Paso 3 · El dominio real, con DDD (20 min)

A diferencia de un producto nuevo, aquí el dominio **ya existe implícito en el código**: la tarea es hacerlo explícito, no inventarlo.

```text
Lee el código fuente (modelos, entidades, servicios, nombres de tablas o colecciones), el PRD y
docs/auditoria-legado.md. Escribe docs/dominio.md con:
- Glosario (lenguaje ubicuo): término, definición, ejemplo — usando los nombres que el código ya usa
- Entidades y objetos de valor, con sus atributos reales
- Agregados y la regla que protege cada uno
- Eventos de dominio en pasado, si el código ya los emite o si tendría sentido introducirlos
- Contextos delimitados, si hay más de uno
Si el código usa un término distinto al del PRD para lo mismo, señala la inconsistencia en vez
de elegir uno por tu cuenta.
```

**Ejemplo de inconsistencia a resolver:** el PRD dice "cotización" pero el código tiene una tabla `quotes` con un campo `status` que no coincide con los estados descritos en el PRD. Decide con el agente cuál nombre y cuáles estados quedan como lenguaje ubicuo, y anota el cambio si hay que renombrar algo.

### Paso 4 · Arquitectura real en C4 con Mermaid (20 min)

```text
Lee la estructura real de carpetas, el package.json (o equivalente) y los puntos de entrada
(rutas, controladores, workers). Escribe docs/arquitectura.md con dos diagramas Mermaid (flowchart):
- Nivel 1, Contexto: personas y sistemas externos que hablan con el producto hoy
- Nivel 2, Contenedores: cómo está organizado hoy el sistema (app, API, base de datos, servicios externos)
Debajo de cada diagrama, 3 líneas que lo expliquen. Dibuja lo que EXISTE, no una versión ideal.
```

Si el agente propone una arquitectura "ideal" en vez de la real, recházala: en esta fase el diagrama describe el código actual. Las mejoras de arquitectura van a un ADR separado, como una decisión futura, no como el diagrama de hoy.

Abre el archivo en GitHub o en la vista previa de Markdown del editor (`Ctrl + Shift + V`) para ver el diagrama.

### Paso 5 · Decisiones en ADR (15 min)

```text
Crea docs/adr/0001-stack-actual.md con el formato: Título, Estado (Aceptado), Contexto, Decisión,
Alternativas consideradas, Consecuencias. La "decisión" aquí es documentar el stack que el
proyecto YA usa (lenguaje, framework, pruebas, base de datos) y por qué seguir con él en esta iteración,
o si hay una razón concreta para cambiar algo puntual, decídelo aquí con sus alternativas.
```

Si tu iteración sí requiere una decisión técnica nueva (por ejemplo, agregar una librería, cambiar de base de datos para una feature), ese es un segundo ADR (`docs/adr/0002-...`), separado del que documenta el stack existente.

### Paso 6 · Verificar que el proyecto sigue corriendo (10 min)

A diferencia de un proyecto nuevo, aquí no se crea un esqueleto: se confirma que el entorno de desarrollo del proyecto existente sigue funcionando antes de construir nada encima.

```bash
# Ajusta estos comandos al gestor de paquetes y scripts reales del proyecto
npm install   # o el equivalente de tu stack
npm run build # o el equivalente
npm run dev   # o el equivalente; abre la URL local y confirma que carga
```

Conecta lo que encuentres a `CLAUDE.md`:

```text
Agrega a CLAUDE.md una sección "Código" con: dónde vive la lógica de dominio, dónde vive la UI
o capa de presentación, y qué comando corre las pruebas (incluidos los tests de caracterización).
Básate en docs/dominio.md y docs/arquitectura.md, no inventes rutas que no existan.
```

```bash
git add -A
git commit -m "docs: spec de HU-001, dominio y arquitectura reales, y primer ADR"
```

---

## Verificación

```bash
ls specs/HU-001/spec.md docs/dominio.md docs/arquitectura.md docs/adr/
grep -c '```mermaid' docs/arquitectura.md       # 2
npm run build                                    # el proyecto existente sigue compilando
npm test                                         # el/los test(s) de caracterización siguen en verde
```

**Hecho cuando:**

- [ ] El flujo de HU-001 tiene un test de caracterización antes de la spec.
- [ ] `specs/HU-001/spec.md` tiene las 6 secciones y los errores con mensaje exacto.
- [ ] `docs/dominio.md` refleja los nombres reales del código, con cualquier inconsistencia señalada.
- [ ] `docs/arquitectura.md` tiene los niveles 1 y 2 de C4 describiendo el sistema **tal como existe**.
- [ ] Hay al menos un ADR en `docs/adr/`.
- [ ] El proyecto compila y corre igual que antes de esta fase.

## Siguientes pasos opcionales

1. Pide al agente que compare la spec con el dominio: "¿Hay términos de la spec que no estén en el glosario, o viceversa?" Corrige lo que salga.
2. Escribe la spec de la segunda historia: en la fase 6 se construyen dos en paralelo.
3. Si encontraste deuda técnica relevante al leer el código, anótala en un ADR o en `CONTEXT.md` como pendiente, en vez de arreglarla a mitad de esta fase.

## Cierre

```bash
git add -A
git commit -m "docs: spec de HU-001, dominio, arquitectura C4 y ADR"
git push -u origin HEAD
gh pr create --base main --fill
```

Agrega la entrada de la fase 4 en la bitácora de `CONTEXT.md`.

## Problemas comunes

| Síntoma | Solución |
|---|---|
| El diagrama Mermaid no se dibuja | Revisa que el bloque empiece con ` ```mermaid ` y que no haya tildes en los ids de los nodos |
| El agente diseña una arquitectura "mejor" en vez de documentar la real | Recuérdale el alcance del paso: describir lo que existe, proponer mejoras solo en un ADR aparte |
| El código no tiene una capa de dominio clara | Anótalo como hallazgo en `docs/dominio.md`; no es un error tuyo, es información útil para priorizar refactors |
| `npm run build` (o equivalente) falla antes de tocar nada | Resuélvelo primero: no construyas sobre una base que no compila |
| El test de caracterización del flujo de HU-001 no existe y no sabes por dónde empezar | Vuelve al Paso 5 de la guía de la fase 1 y repite el proceso para este flujo |

## Conexión con lo siguiente

En la **fase 5** el agente construye HU-001 desde esta spec con TDD, dentro de un harness que tú programas, apoyándose en la suite de tests que ya exista (incluidos los tests de caracterización) o creándola si no existe.
