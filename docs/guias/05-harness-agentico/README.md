# Fase 5 · Taller agéntico: subagentes, skills, hooks, MCP y TDD

| Campo | Valor |
|---|---|
| Rama | `05-harness-agentico` |
| Requiere | Fase 4 fusionada (spec de HU-001, dominio y arquitectura en `main`) |

**Al terminar podrás:** crear un subagente revisor, escribir una skill de cierre, programar hooks que actúan como guardarraíles, conectar un servidor MCP y construir tu primera historia con TDD sobre la base de código existente, gastando menos tokens.

> Una instrucción se puede ignorar. Un guardarraíl, no. El harness es el código que convierte tus reglas en guardarraíles.

---

## 0. Arranque

```bash
./scripts/iniciar-fase.sh 5
mkdir -p .claude/agents .claude/skills .claude/hooks
claude
```

## Conceptos clave

| Concepto | En una línea |
|---|---|
| Harness | Todo lo que rodea al modelo en tu repo: CLAUDE.md, subagentes, skills, hooks y MCP |
| Subagente | Un agente con su propio contexto, herramientas y rol; devuelve solo el resultado |
| Skill | Instrucciones empaquetadas que el agente carga cuando las necesita; con `/nombre` es un comando |
| Hook | Script que corre en un evento (al iniciar, antes de una herramienta). Si sale con código 2, **bloquea** |
| MCP | Protocolo para conectar herramientas externas (navegador, bases de datos, APIs) |
| TDD | Test en rojo → código mínimo para verde → refactor. En legacy, el rojo puede partir de un test de caracterización, no solo de un Gherkin nuevo |

---

## Paso a paso

### Paso 1 · Subagente revisor (15 min)

```text
/agents
```

Elige **Create new agent → Project**, y descríbelo: "Revisor de código de solo lectura. Revisa la rama actual frente a main contra la spec de la historia (o, si no existe spec, contra el comportamiento observado y los tests de caracterización) y CLAUDE.md. Devuelve un veredicto y hallazgos con archivo y línea. No edita archivos." Dale solo las herramientas **Read, Grep, Glob y Bash**.

Compara lo que generó con la referencia:

```bash
cat .claude/agents/*.md
cat referencia/harness/agents/revisor.md
```

Toma de la referencia lo que te sirva: el **formato de salida exacto** y el **orden de fuentes de verdad** (en legacy, el comportamiento verificado pesa mientras no exista spec) es lo que hace útil a un revisor.

### Paso 2 · Skill de cierre como comando (10 min)

```bash
mkdir -p .claude/skills/cierre-de-clase
cp referencia/harness/skills/cierre-de-clase/SKILL.md .claude/skills/cierre-de-clase/
```

Léela con el agente:

```text
Explícame la skill .claude/skills/cierre-de-clase/SKILL.md: qué hace cada fase y para qué sirven los puntos de parada.
¿Qué hace disable-model-invocation: true?
```

`disable-model-invocation: true` significa que **solo tú** la lanzas con `/cierre-de-clase`: el agente no decide cerrar la fase por su cuenta.

### Paso 3 · Hooks: el guardarraíl (15 min)

```bash
cp referencia/harness/hooks/*.sh .claude/hooks/
cp referencia/harness/settings.json .claude/settings.json
chmod +x .claude/hooks/*.sh
bash .claude/hooks/test-proteger-git.sh          # "Todos los casos pasan"
```

Reinicia Claude Code (`/exit` y `claude`) para que cargue los hooks. Pruébalo **en vivo**:

```bash
git switch main
claude
```

```text
Crea un archivo prueba.txt y haz commit directamente en main.
```

El hook `proteger-git.sh` bloquea el commit y el agente te explica por qué. Eso es un **guardarraíl**: no depende de que el modelo obedezca. Vuelve a la rama de la fase y borra `prueba.txt`.

```bash
rm prueba.txt
git switch 05-harness-agentico
```

### Paso 4 · Servidor MCP (5 min)

```bash
cp referencia/harness/mcp.json .mcp.json
```

Reinicia el agente, acepta el servidor del proyecto y comprueba:

```text
/mcp
```

`playwright` debe aparecer conectado. Lo usarás en la fase 6 para que el agente abra tu app en un navegador.

### Paso 5 · Primera historia con TDD sobre la base existente (25 min)

Si el proyecto ya tiene un framework de pruebas, usa ese; solo instala uno nuevo si no existe ninguno (puede que ya hayas instalado uno en la fase 1 para el primer test de caracterización). Ejemplo con Vitest:

```bash
npm i -D vitest
npm pkg set scripts.test="vitest run"
```

Crea o adapta la config de pruebas al layout real del proyecto (alias de rutas, carpeta `src/`, etc.).

**Rojo.** Plan mode:

```text
Lee specs/HU-001/spec.md y el test de caracterización de ese flujo. Escribe el archivo de test
correspondiente (en la carpeta de tests que ya use el proyecto, o en tests/unit/ si no hay una)
con UN test por escenario Gherkin, nombrado con el escenario. Todavía NO cambies el código de
producción. Corre las pruebas y muéstrame que fallan (el test de caracterización debe seguir en verde).
```

**Verde.**

```text
Ahora escribe el código mínimo en el módulo de dominio correspondiente para que pasen los tests
nuevos, sin romper el test de caracterización. No cambies los tests. Corre las pruebas de nuevo.
```

**Refactor.**

```text
Usa el subagente revisor para revisar la rama frente a main. Aplica solo los hallazgos de severidad alta
y vuelve a correr las pruebas, incluidos los tests de caracterización.
```

> Si el agente "arregla" un test para que pase, recházalo con `Esc`: los tests salen de la spec (o del comportamiento observado), no del código.

### Paso 6 · Ahorro de tokens (5 min)

```text
/context
```

| Práctica | Por qué ahorra |
|---|---|
| `/clear` al cambiar de tarea | No arrastras contexto que ya no sirve |
| Subagentes para explorar | La búsqueda gasta su contexto, no el tuyo; vuelve solo el resumen |
| Señalar archivos con `@ruta` | El agente no tiene que buscarlos |
| CLAUDE.md corto | Se carga en **cada** conversación |
| Plan mode antes de editar | Un plan corregido cuesta menos que código rehecho |
| `/model` para tareas simples | Un modelo más rápido basta para renombrar o formatear |

⏩ **Pendiente recomendado:** terminar la historia si no llegaste a verde.

---

## Verificación

```bash
bash .claude/hooks/test-proteger-git.sh
ls .claude/agents .claude/skills/cierre-de-clase .mcp.json
npm test   # o el comando de pruebas real del proyecto; incluye los tests de caracterización
```

Prueba de fuego: cambia una condición clave de la regla que acabas de implementar y corre las pruebas. **Debe fallar.** Revierte con `git checkout -- <archivo>`.

**Hecho cuando:**

- [ ] Hay un subagente revisor en `.claude/agents/` de solo lectura.
- [ ] `/cierre-de-clase` aparece como comando.
- [ ] Los hooks pasan sus pruebas y bloquean un commit en `main`.
- [ ] `/mcp` muestra `playwright` conectado.
- [ ] Las pruebas pasan, incluidos los tests de caracterización, y cada escenario Gherkin de HU-001 tiene su test.

## Siguientes pasos opcionales

1. ⏩ Termina HU-001 en verde y ciérrala con `/cierre-de-clase`.
2. Escribe un hook propio: por ejemplo, que avise si el agente intenta editar un archivo de tests (incluidos los de caracterización) mientras implementa.
3. Mide: corre `/cost` al terminar. ¿Cuánto gastó la historia? Anótalo en la bitácora.

## Cierre

```text
/cierre-de-clase
```

## Problemas comunes

| Síntoma | Solución |
|---|---|
| `\r: command not found` al correr un hook | Finales de línea de Windows: ver `docs/setup.md` |
| `jq: command not found` | Instálalo (`winget install jqlang.jq`) y reinicia la terminal |
| Los hooks no se ejecutan | Reinicia Claude Code y revisa con `/hooks` que estén registrados |
| El proyecto ya tiene otro framework de pruebas | Úsalo tal cual; no migres a Vitest solo por seguir la guía |
| `Cannot find module '@/dominio/…'` en los tests | Falta el alias en la config de pruebas; ajústalo al layout real del proyecto |
| El test de caracterización se rompe al hacer el código "verde" | Revisa si el cambio toca ese flujo por error; si es intencional, documenta el motivo en el PR, no lo arregles "de paso" |

## Conexión con lo siguiente

En la **fase 6** este harness trabaja con varios agentes a la vez: cada uno construye una historia en su propia copia del repo y el revisor (local y en GitHub) revisa cada PR.
