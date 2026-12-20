# Fase 2 · Tu entorno y la ficha de tu producto existente

| Campo | Valor |
|---|---|
| Rama | `02-ficha-producto` |
| Requiere | Fase 1 fusionada (`docs/auditoria-legado.md` en `main`) |

**Al terminar podrás:** usar Claude Code desde tu editor sobre tu proyecto real, guiarlo con plan mode y permisos, y dejar documentado en una ficha de una página qué hace tu producto **hoy**.

> El agente no adivina lo que tu producto ya hace: lo lee. Hoy escribes lo primero que va a leer, con la ventaja de ya saber, por la fase 1, qué tan sólido es ese código.

---

## 0. Arranque

```bash
./scripts/iniciar-fase.sh 2           # Windows: .\scripts\iniciar-fase.ps1 2
code .                                 # abre VS Code (o Cursor) en la carpeta
```

## Conceptos clave

| Concepto | En una línea |
|---|---|
| Agente | Un modelo que **actúa en un bucle**: lee, planea, usa herramientas, verifica y repite |
| Claude Code | El agente que trabaja en tu repositorio desde la terminal o el editor |
| CLAUDE.md | Instrucciones que el agente carga **siempre** al empezar en esta carpeta |
| Plan mode | El agente investiga y propone un plan **sin tocar nada** hasta que lo apruebes |
| Permisos | Cada acción con efecto (editar, ejecutar) pide tu "sí" hasta que tú decidas lo contrario |
| Ventana de contexto | Lo que el agente "tiene en mente". Si se llena, olvida: por eso escribimos las cosas en archivos |

---

## Paso a paso

### Paso 1 · Claude Code en tu editor (15 min)

1. En VS Code instala la extensión **Claude Code** (Extensiones → busca "Claude Code", editor Anthropic).
2. Abre la terminal integrada y arranca el agente:

```bash
claude
```

3. La primera vez elige **Claude.ai Subscription** e inicia sesión. Confía en la carpeta cuando lo pregunte: es tu repositorio.
4. Comprueba que todo está bien:

```text
/status
```

Primera tarea, solo de lectura — y aquí la primera diferencia con un proyecto nuevo: le pides que lea código real, no una plantilla vacía:

```text
Lee docs/auditoria-legado.md y luego explícame en 5 viñetas qué hace este proyecto, qué stack
usa y cómo está organizado. No cambies nada.
```

✅ El agente responde citando archivos reales del proyecto (package.json o equivalente, carpetas de código, README si existe) y menciona lo que ya sabemos por la auditoría.

### Paso 2 · Primeros agentes sobre código real: el bucle en acción (20 min)

Activa **plan mode** con `Shift + Tab` y pide algo con efecto, por ejemplo un script desechable:

```text
Quiero un script scripts/prueba.sh que imprima la rama actual y la fecha.
Propón el plan antes de crear nada.
```

Observa el bucle: **lee**, **planea**, **espera** tu aprobación, **actúa** y **verifica**. Aprueba el plan y, cuando pida permiso para ejecutar, lee el comando antes de decir que sí.

Ahora un **subagente**, útil para explorar un código base que no escribiste tú:

```text
Usa un subagente para revisar la estructura de carpetas del proyecto y dime
dónde está la lógica de negocio y dónde está la UI o la capa de presentación.
Solo quiero la respuesta, no el detalle de cada archivo.
```

Borra el script de prueba: no es parte de tu producto.

```bash
rm scripts/prueba.sh
```

> Interrumpe con `Esc` cuando el agente se desvíe. `Esc Esc` vuelve a un mensaje anterior para reformular.

### Paso 3 · La ficha de tu producto, tal como existe (25 min)

A diferencia de un producto nuevo, aquí no inventas la idea: el agente **la reconstruye leyendo el código** (y lo que ya sabes de `docs/auditoria-legado.md`) y luego te entrevista para llenar lo que el código no dice. Sal de plan mode (`Shift + Tab`) y pega:

```text
Actúa como product manager. Este es un producto que YA EXISTE y voy a seguir desarrollando.
Primero lee docs/auditoria-legado.md y el código (package.json o equivalente, rutas/endpoints,
README si existe) y dime qué crees que hace hoy. Después entrevístame con UNA pregunta a la vez,
en este orden, para confirmar o corregir lo que leíste:
1. ¿Qué problema resuelve hoy?
2. ¿Para quién? (usuario principal, en concreto)
3. ¿Cómo lo usan hoy y qué les sigue doliendo?
4. ¿Qué hace el producto hoy, en una frase?
5. ¿Cómo sabemos que funciona? (una métrica, real si existe)
6. ¿Qué NO es este producto?
Si mi respuesta contradice lo que leíste en el código, dime la diferencia antes de seguir.
Al final escribe docs/ficha-producto.md con una sección por pregunta. No inventes datos que no te di
ni que no estén en el código.
```

✅ `docs/ficha-producto.md` existe y describe tu producto **real**, no uno genérico ni uno aspiracional.

### Paso 4 · Tu CLAUDE.md y tu primer PR (15 min)

Completa la sección **Producto** de `CLAUDE.md` con ayuda del agente:

```text
Lee docs/ficha-producto.md y completa la sección "Producto" de CLAUDE.md (nombre y frase).
No cambies las otras secciones. Muéstrame el diff.
```

Llena también **Estado actual** y **Mi perfil** en `CONTEXT.md` (a mano, son tus datos reales); el **Stack** y la **Deuda técnica conocida** ya deberían venir, al menos en borrador, de la fase 1.

Guarda y abre el PR:

```bash
git add docs/ficha-producto.md CLAUDE.md CONTEXT.md
git commit -m "docs: ficha del producto existente"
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
test -f docs/ficha-producto.md && grep -c "^## " docs/ficha-producto.md    # 6 o más secciones
git log --oneline main -3
```

**Hecho cuando:**

- [ ] Claude Code abre en tu editor y responde `/status`.
- [ ] `docs/ficha-producto.md` describe el producto real, no una idea nueva.
- [ ] `CLAUDE.md` tiene el nombre y la frase del producto.
- [ ] El PR de `02-ficha-producto` está fusionado en `main`.

## Siguientes pasos opcionales

1. Lee tu ficha en voz alta: si alguien de afuera no entiende qué hace el producto en 30 segundos, reescríbela.
2. Pide al agente que encuentre **tres supuestos sin validar** sobre cómo se usa hoy el producto, y anótalos al final.
3. Compara la ficha con `docs/auditoria-legado.md`: si algo en la deuda técnica contradice lo que el producto dice hacer, anótalo.

## Cierre

```text
Resume en 3 líneas qué hicimos hoy y cuál es el siguiente paso, y agrégalo arriba en la bitácora de CONTEXT.md.
```

## Problemas comunes

| Síntoma | Solución |
|---|---|
| `claude` no se reconoce | Agrega `%USERPROFILE%\.local\bin` al PATH (ver `docs/setup.md`) y abre otra terminal |
| "La ejecución de scripts está deshabilitada" | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| `gh pr create` pide autenticación | `gh auth login` y repite |
| El agente cambió algo que no pediste | `git diff` para verlo y `git checkout -- <archivo>` para descartarlo |
| El agente "adivina" el propósito del código sin pedirte confirmación | Recuérdale: "antes de afirmar algo del negocio, pregúntame si no está claro en el código" |

## Conexión con lo siguiente

La ficha es la entrada de la **fase 3**: de ahí sale el PRD de la próxima iteración y las historias de usuario.
