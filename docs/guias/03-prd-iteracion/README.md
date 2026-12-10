# Fase 3 · Tu PRD con IA: visión, alcance de la iteración, historias y criterios de aceptación

| Campo | Valor |
|---|---|
| Rama | `03-prd-iteracion` |
| Requiere | Fase 2 fusionada (`docs/ficha-producto.md` en `main`) |

**Al terminar podrás:** convertir tu ficha en un PRD de la próxima iteración, recortar un alcance que se pueda construir en poco tiempo, escribir historias de usuario y criterios de aceptación en Gherkin que el agente pueda probar.

> Un agente construye exactamente lo que le pides. El PRD es cómo le pides lo correcto.

---

## 0. Arranque

```bash
./scripts/iniciar-fase.sh 3
mkdir -p docs/historias
claude
```

## Conceptos clave

| Concepto | En una línea |
|---|---|
| PRD | Documento de requisitos del producto: qué se construye, para quién y por qué |
| Visión | Hacia dónde va esta iteración en una frase; sirve para decir "no" |
| Iteración | Un conjunto acotado de cambios sobre el producto existente, con valor propio |
| MoSCoW | Clasificar en Must, Should, Could y Won't (lo que **no** entra) |
| Historia de usuario | Como \<usuario\> quiero \<acción\> para \<beneficio\> |
| Gherkin | Criterios en Dado / Cuando / Entonces: se leen como texto y se prueban como código |

---

## Paso a paso

### Paso 1 · Visión y usuarios (20 min)

Plan mode activado (`Shift + Tab`):

```text
Lee docs/ficha-producto.md. Propón la estructura de docs/prd.md con estas secciones:
1. Visión (una frase)  2. Problema  3. Usuarios (máximo 2 perfiles, con su objetivo y su dolor)
4. Métricas de éxito  5. Alcance de esta iteración  6. Fuera de alcance  7. Supuestos y riesgos
Llena 1 a 4 a partir de la ficha. Si falta información, hazme preguntas antes de inventar.
```

Revisa los perfiles: deben ser **personas concretas** ("Laura, dueña de una peluquería con 2 empleadas"), no categorías ("pymes").

✅ `docs/prd.md` tiene visión, problema, usuarios y métricas propios de tu producto real.

### Paso 2 · Qué entra y qué no en esta iteración (20 min)

```text
Lista todas las mejoras o funcionalidades nuevas que se te ocurran para esta iteración (máximo 15).
Clasifícalas con MoSCoW en una tabla. Regla: lo Must debe poder construirse en poco tiempo
y cubrir un flujo de punta a punta con valor real para el usuario.
Llena las secciones 5 y 6 del PRD. Lo que sea Won't va a "Fuera de alcance" con una línea de por qué.
```

Discute con el agente: si hay más de 5 Must, pídele que te ayude a recortar.

Si no sabes qué historias ya están cubiertas por el código actual, pide primero un inventario (puedes apoyarte también en `docs/auditoria-legado.md`):

```text
Antes de proponer lo nuevo, lee el código y docs/auditoria-legado.md y lista qué historias de
usuario parecen estar ya implementadas (aunque no estén documentadas). Así no proponemos de
nuevo lo que ya existe, y evitamos tocar primero las zonas más frágiles que ya identificamos.
```

✅ La sección "Fuera de alcance" tiene al menos 3 cosas.

### Paso 3 · Historias de usuario (20 min)

```text
Por cada Must de esta iteración crea un archivo docs/historias/HU-00N-<slug>.md con:
- Título y la historia en formato "Como … quiero … para …"
- Prioridad y dependencias con otras historias
- Notas: reglas de negocio que ya conocemos o que ya existen en el código
Revisa cada historia con INVEST (independiente, negociable, valiosa, estimable, pequeña, verificable)
y dime cuál no lo cumple.
```

```bash
ls docs/historias
```

✅ Hay un archivo por cada Must y ninguno mezcla dos historias.

### Paso 4 · Criterios de aceptación en Gherkin (15 min)

```text
Agrega a cada historia una sección "Criterios de aceptación" con escenarios Gherkin en un bloque ```gherkin.
Mínimo un escenario feliz y uno de error por historia. Usa datos concretos (fechas, horas, nombres),
no "un valor válido".
```

Ejemplo de estructura esperada:

```gherkin
Escenario: Flujo feliz
  Dado <una condición inicial concreta>
  Cuando <una acción concreta del usuario>
  Entonces <un resultado observable concreto>

Escenario: Caso de error
  Dado <una condición inicial concreta>
  Cuando <una acción concreta del usuario>
  Entonces se rechaza con el mensaje "<mensaje exacto>"
```

⏩ **Pendiente recomendado:** casos de error que falten y la revisión crítica del PRD.

---

## Verificación

```bash
grep -c "^## " docs/prd.md                     # 7 secciones
ls docs/historias | wc -l                      # una por cada Must
grep -L "Escenario" docs/historias/*.md        # no debe listar ningún archivo
```

**Hecho cuando:**

- [ ] `docs/prd.md` tiene las 7 secciones y "Fuera de alcance" no está vacía.
- [ ] Cada Must tiene su historia en `docs/historias/`.
- [ ] Cada historia tiene al menos un escenario feliz y uno de error en Gherkin.
- [ ] El PR de `03-prd-iteracion` está abierto (o fusionado).

## Siguientes pasos opcionales

1. Pide al agente que actúe como **crítico**: "Revisa docs/prd.md y las historias como un tech lead escéptico. Lista contradicciones, huecos y criterios que no se pueden probar." Resuelve o anota cada hallazgo.
2. Pídele que se haga pasar por tu usuario principal y te entreviste sobre el PRD. Anota tres cosas que cambiarías.
3. Ordena las historias: ¿cuál construirías primero para tener algo de punta a punta?

## Cierre

```bash
git add docs/
git commit -m "docs: PRD de la iteración e historias con criterios Gherkin"
git push -u origin HEAD
gh pr create --base main --fill
```

Agrega la entrada de la fase 3 en la bitácora de `CONTEXT.md`.

## Problemas comunes

| Síntoma | Solución |
|---|---|
| El agente inventa funcionalidades | Recuérdale: "Solo lo que está en la ficha, el código o lo que yo te diga. Pregunta si falta algo" |
| Historias demasiado grandes | Pide que la parta por acción del usuario |
| Escenarios vagos ("datos válidos") | Exige valores concretos: el agente los usará como datos de prueba en la fase 5 |

## Conexión con lo siguiente

En la **fase 4** la primera historia se convierte en una **spec viva** y se documentan el dominio y la arquitectura **reales**. Los escenarios Gherkin serán los tests de la **fase 5**.
