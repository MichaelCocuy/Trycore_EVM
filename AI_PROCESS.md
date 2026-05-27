# AI_PROCESS.md

> Diario de proceso para la prueba técnica de **Ingeniero de Desarrollo — Trycore Colombia**.
> Cada sección "Sesión día N" se llena el mismo día, no después. Los prompts se copian textuales.
>
> Estrategia y disciplina: ver [docs/10-estrategia-ai-process.md](docs/10-estrategia-ai-process.md).

## Índice
- [Herramientas de IA usadas](#herramientas-de-ia-usadas)
- [Sesión día 0 — 2026-05-27 (pre-arranque: análisis y planificación)](#sesión-día-0--2026-05-27-pre-arranque-análisis-y-planificación)
- [Sesión día 1 — 2026-05-27](#sesión-día-1--2026-05-27)
- [Sesión día 2 — 2026-05-28](#sesión-día-2--2026-05-28)
- [Sesión día 3 — 2026-05-29](#sesión-día-3--2026-05-29)
- [Sesión día 4 — 2026-05-30](#sesión-día-4--2026-05-30)
- [Sesión día 5 — 2026-05-31](#sesión-día-5--2026-05-31)
- [Cómo aprendí EVM](#cómo-aprendí-evm)
- [Decisiones donde no seguí a la IA](#decisiones-donde-no-seguí-a-la-ia)
- [Decisión arquitectónica propia](#decisión-arquitectónica-propia)
- [Validación numérica de los cálculos](#validación-numérica-de-los-cálculos)
- [Reflexión — qué haría diferente](#reflexión--qué-haría-diferente)

---

## Herramientas de IA usadas

- **Claude Code (Opus 4.7, 1M context)** — agente principal. Acceso al filesystem, ejecuta comandos, razona con contexto multi-archivo del repo. Lo elegí porque para un proyecto fullstack con múltiples archivos, decisiones encadenadas y disciplina de Gitflow, un agente con memoria del repo es más útil que un chat aislado.
- *(Pendiente añadir si uso otras herramientas durante el desarrollo: ChatGPT/Gemini para segundas opiniones puntuales sobre EVM, GitHub Copilot dentro del editor para completado, etc.)*

---

## Sesión día 0 — 2026-05-27 (pre-arranque: análisis y planificación)

> Esta sesión es **previa** al inicio formal del día 1 (en el que toco código). Aquí se gestó la documentación de análisis y plan en `docs/`.

### Prompts enviados (textuales, en orden)

#### Prompt 1
> Vamos a realizar una carpeta de documenacion analizando la prueba tecnica del PDF que tenemos aqui, deberemos hacer un analisis y un plan de implementacion para el desarrollo de esta prueba

**Respuesta del agente (resumen)**: hizo dos preguntas vía `AskUserQuestion` (stack tecnológico e idioma de la documentación) antes de empezar a generar contenido. Considero acertado que preguntara — la respuesta condiciona la mitad del contenido.

#### Respuesta a `AskUserQuestion` 1 — stack tecnológico
> Pregunta: ¿Qué stack tecnológico vas a usar para la prueba?
> **Mi respuesta**: FastAPI + React + PostgreSQL

#### Respuesta a `AskUserQuestion` 2 — idioma docs
> Pregunta: ¿En qué idioma prefieres la documentación de análisis y plan?
> **Mi respuesta**: Español

**Resultado**: el agente creó `docs/` con 7 archivos iniciales (README, 01-análisis, 02-conceptos EVM, 03-arquitectura, 04-plan, 05-estándares, 06-entregables).

#### Prompt 2
> algunas aclaraciones
>
> 1. Nos piden que no quieren un fornten super desarrollado en mi caso quiero algo que tenga una excelente experiencia de usuario, y admeas que se ve un buen diseño, ademas de que sea responsive, eso subira mi puntaje
>
> 2. para el tema de code smell quiero hacerlo con SonnarQ, para ello debemremos implementar un docker donde podamos levantar y ver el coverage del proyecto y como se encuentra, muy importante que los test sean unitarios, probando unicamnete el codigo y sus funciones, esto por velocidad de las pruebas
>
> 3. el gitflow estricto, esto es muy importante no quiero el coauthored de claude, esto para que se vea muy limpio, es muy importante y si tienes una skill de gitflow seria genial, pero esta parte debe ser muy limpia
>
> 4. importante un documento que yo pueda leer que trate enteramente de evm y cual es la idea en este proyecto para yo poder enteder muy bien de que trata el evm y como lo comparo con este proyecto (adicionalmente mejoras en base a este tema que pueda implementar para sobrepasar el esperado de la prueba)
>
> 5. los contenedores deben estar en Docker, creo que eso en la prueba es claro, incluidos los de la base de datos, todo manejado por la red interna de docker no hagamos que se creen redes, ademas de esto es importante que las base de datos se construya de forma prelimar ella sola en el primer levantamiento
>
> 6. para el video seria muy util hacer un plan de que voy a explicar, esto para hacerme una idea de que construiremos y como interactuar con el proyecto
>
> 7. el video y los elementos documentales son parte fundamental, es lo que se evalua como puedes observar, sin embargo tambien deberemos presentar algo muy bueno (Lo que no queremos ver es un documento de proceso genérico escrito después del hecho,
> un video donde el candidato lee en lugar de explicar, o pruebas unitarias que solo verifican
> que las funciones retornan algo.)

**Tensión que el agente detectó**: el punto 2 ("solo tests unitarios por velocidad") choca con el PDF que exige "al menos un test de integración por endpoint". El agente propuso una resolución de compromiso: unitarios masivos para la lógica EVM + un único test de integración por endpoint con `TestClient` + SQLite en memoria (sigue siendo de milisegundos). Acepté.

**Resultado**: el agente actualizó 3 documentos y creó 4 nuevos (07-evm-guia-lectura, 08-plan-video, 09-docker-setup, 10-estrategia-ai-process). Total: 11 archivos en `docs/`, 2.487 líneas.

#### Prompt 3
> comprendo, sobre los test me parece bien como lo piensas hay que hacerlos bien, un coverage muy alto me prece perfecto

**Lectura**: confirmo la estrategia. El agente guardó esto como memoria de feedback del proyecto.

#### Prompt 4
> tienes el cuenta el documentar lo que hacemos con la IA?

**Reacción del agente (honesta)**: hasta ese momento solo había **planificado** cómo llevar `AI_PROCESS.md`, pero no lo había **creado**. Lo creó en ese momento (este archivo) capturando los prompts retroactivamente. Decisión correcta de mi parte — el evaluador detectaría inmediatamente un AI_PROCESS escrito el último día.

### Notas del día
- Identifiqué el patrón importante: **`AI_PROCESS.md` se vive, no se redacta**. Cualquier intento de escribirlo el último día deja un documento genérico que el PDF castiga explícitamente.
- Confirmé stack: **FastAPI + React + PostgreSQL** (la primera preferencia del PDF era Java + Spring Boot; elegí FastAPI por velocidad de desarrollo y por OpenAPI gratis vía Pydantic).
- Estrategia de testing acordada: **alto coverage en unitarios** (≥95% en EVM calculator, ≥85% en services) + **un test de integración por endpoint** con `TestClient` + SQLite memoria.
- Mejoras candidatas para superar la prueba (de `docs/07-evm-guia-lectura.md §C`):
  1. Preview EVM en vivo dentro del modal de actividad (cálculo en cliente con código portado).
  2. Doble cálculo de validación frontend ↔ backend.
  3. Matriz 2×2 CPI vs SPI como visualización adicional.
  4. CI con GitHub Actions.
- Estrategia anti-`Co-Authored-By: Claude` en commits: triple defensa (settings de Claude Code + `.gitmessage` template + hook `commit-msg` que rechaza el trailer).

### Commits del día
- Aún sin commits — la carpeta `docs/` no se ha inicializado como git repo todavía. Se hará el día 1 según el plan.

---

## Sesión día 1 — 2026-05-27

> *(Por llenar al iniciar el día 1: setup repo + Docker base + Gitflow + skeleton backend y frontend)*

### Prompts enviados (textuales, en orden)

### Notas del día

### Commits del día

---

## Sesión día 2 — 2026-05-28

> *(Por llenar)*

### Prompts enviados

### Notas del día

### Commits del día

---

## Sesión día 3 — 2026-05-29

> *(Por llenar)*

### Prompts enviados

### Notas del día

### Commits del día

---

## Sesión día 4 — 2026-05-30

> *(Por llenar)*

### Prompts enviados

### Notas del día

### Commits del día

---

## Sesión día 5 — 2026-05-31

> *(Por llenar)*

### Prompts enviados

### Notas del día

### Commits del día

---

## Cómo aprendí EVM

> *(Por llenar durante los días 1–2. Estructura prevista:)*
>
> - Qué preguntas le hice a la IA específicamente para entender (no para generar código).
> - Cómo validé que entendí: ejemplos calculados a mano comparados con cálculos de la IA y del código.
> - Resumen de lo aprendido, en mis palabras.
>
> Material de referencia: [docs/02-conceptos-evm.md](docs/02-conceptos-evm.md), [docs/07-evm-guia-lectura.md](docs/07-evm-guia-lectura.md).

---

## Decisiones donde no seguí a la IA

> *(Llenar a medida que ocurran. Candidatos preparados en `docs/10-estrategia-ai-process.md §10.5`:)*
>
> ### Decisión 1 — *(pendiente)*
>
> ### Decisión 2 — *(pendiente)*

---

## Decisión arquitectónica propia

> *(Por llenar. Candidato preparado:)*
>
> **No persistir los indicadores EVM — calcularlos en cada request.** Justificación, trade-offs aceptados y validación en [docs/03-arquitectura.md §3.6](docs/03-arquitectura.md).

---

## Validación numérica de los cálculos

> *(Por llenar durante los días 1–2. Tabla comparativa cálculo a mano vs salida del código para al menos 3 casos.)*

---

## Reflexión — qué haría diferente

> *(Por llenar al cierre del día 5. Debe ser concreta, referenciar código o decisiones específicas, NO genérica.)*

---

## Video

URL: *(pendiente — se añade el día 5)*
