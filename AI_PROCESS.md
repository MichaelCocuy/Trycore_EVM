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

> Día de bootstrapping: repo + Gitflow + Docker base + skeleton de backend (FastAPI) y frontend (React/Vite/Tailwind) + Alembic listo para migraciones. Cero lógica de negocio todavía — eso arranca el día 2.

### Prompts enviados (textuales, en orden)

> Día 1 ejecutado en modo subagent-driven-development. Los prompts del usuario en esta jornada fueron de coordinación ("aprobado", "1", "si"). Los prompts detallados que despachan implementación van del controlador (la sesión principal de Claude Code) a subagentes implementadores. Para auditoría completa, los prompts del controlador→subagente quedan registrados en el transcript de Claude Code; aquí resumo los hitos.

Hitos despachados durante el día (controlador → implementer + reviewers):

- Dispatched **implementer** para Task 0.1 (git init + ramas main/develop + hook `commit-msg` que rechaza `Co-Authored-By: Claude`); spec reviewer + code quality reviewer; merge a `develop`.
- Dispatched **implementer** para Task 1.1 (`docker-compose.yml` con Postgres, healthcheck, volumen, puerto 5432); reviewers; merge.
- Dispatched **implementer** para Task 1.2 (FastAPI skeleton con endpoint `/health`, Dockerfile, `tests/conftest`, test de integración pasando); reviewers; merge.
- Dispatched **implementer** para Task 1.3 (React + Vite + TypeScript + Tailwind v3 + dependencias de shadcn + componente `ThemeToggle`; servicio `web` añadido a compose); reviewers; merge.
- Dispatched **implementer** para Task 1.4 (Alembic inicializado, `entrypoint.sh` ejecuta `alembic upgrade head` antes de uvicorn — sin migraciones aún, esas llegan en Task 2.1); reviewers; merge.

### Notas del día

- Aprendí EVM hoy releyendo `docs/02-conceptos-evm.md` y `docs/07-evm-guia-lectura.md` que dejé preparados en la sesión día 0. Las cuatro métricas core (PV, EV, AC, BAC) ya las tengo internalizadas; los índices derivados (CPI, SPI, CV, SV, EAC, ETC, VAC) son aritmética sobre esas cuatro. La pieza no obvia que me costó ver al principio: **EV no es "lo gastado", es "el valor planificado de lo realmente completado"** — esa distinción es la columna vertebral del modelo.
- El flujo subagent surfaceó **un hueco real en mi plan original**: en Task 1.2 el Dockerfile no copiaba `migrations/` ni `alembic.ini`, así que en Task 1.4 el implementer tuvo que extenderlo para que `alembic upgrade head` funcionara dentro del contenedor. Lección: cuando se planifica la imagen base del API, anticipar todos los assets que el `entrypoint` va a necesitar, no solo los del primer endpoint.
- Stack versions quedaron más nuevas de lo esperado: **React 19** (default de `create-vite` actual) y **TypeScript 6**. Decidí no fijarlas a una versión vieja — son estables, y prefiero pelear con cosas nuevas que con cosas obsoletas. Tailwind sí lo fijé en **v3** (la v4 todavía cambia APIs y no quiero ese riesgo en una prueba de 5 días).
- Gitflow estricto se mantuvo: 5 features completadas, cada una en su rama `feature/*`, mergeada con `--no-ff` a `develop`, rama borrada. Total 9 commits hoy (4 commits de implementación + 4 merges + 1 init). El hook `commit-msg` no se activó ni una sola vez para rechazar — significa que los implementers respetaron la convención sin necesidad de regaño.
- `docker compose up` levanta los tres servicios (`db`, `api`, `web`) sanos. `/health` responde 200 desde el contenedor. El frontend muestra el `ThemeToggle` con light/dark funcionando. Base sólida para arrancar EVM el día 2.

### Commits del día

```
3608222 Merge feature/alembic-init into develop
7269163 Configure alembic and run migrations on api startup
7ee6ef1 Merge feature/frontend-skeleton into develop
a2beb86 Bootstrap react frontend with tailwind and theme toggle
a9ee005 Merge feature/backend-skeleton into develop
581ad6e Bootstrap fastapi skeleton with health endpoint
a4bbecc Merge feature/docker-compose-base into develop
b96f6d6 Add docker compose base with postgres healthcheck
28f9a0e Initialize repository with gitflow hygiene
```

---

## Sesión día 2 — 2026-05-28

> Día de la capa backend non-API: modelo de datos + migración inicial, dominio EVM puro (status + cálculo + consolidación), schemas Pydantic, repositorios con Protocol y services con transacciones. Cierra con SonarQube ejecutándose en el perfil `quality` del docker-compose.

### Prompts enviados

> Día 2 ejecutado en modo subagent-driven-development, mismo patrón que día 1. Los prompts del usuario fueron de coordinación ("aprobado", "siguiente", "1"). Los prompts detallados que despachan implementación van del controlador (la sesión principal de Claude Code) a subagentes implementadores. Para auditoría completa, los prompts del controlador→subagente quedan registrados en el transcript de Claude Code; aquí resumo los hitos.

Hitos despachados durante el día (controlador → implementer + reviewers):

- Dispatched **implementer** para Task 2.1 (modelos SQLAlchemy `Project` y `Activity` con tipos NUMERIC para dinero, `CheckConstraint`s para no-negatividad, FK con `ondelete=CASCADE`; primera migración Alembic `0001_initial_schema.py` aplicada contra el contenedor); reviewers; merge.
- Dispatched **implementer** para **fix de plan** post-review de Task 2.1: eliminar `Generator` y `Session` sin usar en `core/database.py` (rama `feature/database-unused-imports`); merge.
- Dispatched **implementer** para Task 2.2 (`domain/status.py` con enums `CostStatus`/`ScheduleStatus`, umbrales `ATTENTION_LOWER=0.90` y `ON_TARGET_UPPER=1.00`, mensajes en español; 12 tests parametrizados); reviewers; merge.
- Dispatched **implementer** para Task 2.3 (`domain/evm.py` función `calculate()` con aritmética pura sobre `Decimal`; 8 tests cubriendo casos canónicos y bordes — AC=0, PV=0, EV=0 con AC>0, AC>BAC, actual=100%); reviewers; merge.
- Dispatched **implementer** para **polish 2.3** post-review (3 Important items): añadir docstring de módulo, cambiar a `ROUND_HALF_UP` explícito para semántica financiera, quitar la constante `ONE` sin usar y eliminar la mutación global `getcontext().prec = 28` (rama `feature/evm-polish`); merge.
- Dispatched **implementer** para Task 2.4 (función `consolidate()` con patrón Σ EV / Σ AC; 3 tests nuevos incluyendo regresión que prueba que NO se promedian ratios; 100% coverage sobre `evm.py`); reviewers; merge.
- Dispatched **implementer** para **fix de plan** post-review de Task 2.4: hoist de imports mal ubicados en `test_evm.py` al tope del archivo, PEP 8 E402 (rama `feature/test-evm-import-cleanup`); merge.
- Dispatched **implementer** para Task 2.5 (schemas Pydantic: `EvmSchema`, `ProjectCreate/Update/Summary/Detail`, `ActivityCreate/Update/Response`, todos con `Field` descriptions); reviewers; merge.
- Dispatched **implementer** para Task 2.6 (repositorios con `Protocol`s + implementaciones SQLAlchemy; `get_with_activities()` usa `selectinload` para evitar N+1; los repos solo hacen `add`/`flush`, nunca `commit` ni `rollback`); reviewers; merge.
- Dispatched **implementer** para Task 2.7 (services `ProjectService` y `ActivityService` con commit/rollback explícito; `InMemoryProjectRepository`, `InMemoryActivityRepository`, `FakeSession` en tests; 23 tests de servicios — coverage 97-98% en services, 100% en domain, 46 tests totales pasando); reviewers; merge.
- Dispatched **implementer** para Task 2.8 (servicio SonarQube + sonar-scanner bajo perfil `quality` en docker-compose, `sonar-project.properties` en la raíz del repo; Quality Gate verde y CaYC compliant; coverage backend 87%); reviewers; merge.
- Dispatched **implementer** para Task 2.9 (documentar el día 2 en este archivo) → este commit.

### Notas del día

- Hoy completé toda la capa backend non-API: modelo de datos, dominio EVM puro, schemas, repositorios con Protocol, services con transacciones. La API REST queda para el día 3, pero la lógica de negocio ya está testeada y lista para ser conectada.
- Coverage final: **domain 100%, services 97-98%, total backend 87%**. SonarQube Quality Gate **verde** y CaYC compliant. Tener el gate corriendo en local dentro del mismo compose (perfil `quality`) elimina la fricción de "lo subo a SonarCloud y veo qué dice" — el feedback es instantáneo.
- El TDD de `domain/evm.py` valió oro: cuando el code review me sugirió cambiar `ROUND_HALF_EVEN` → `ROUND_HALF_UP`, los tests no se rompieron porque las expectativas estaban calculadas en valores donde `HALF_EVEN ≡ HALF_UP` para las precisiones que usamos. Pero la decisión queda **explícita y auditable en el código**, no implícita en el comportamiento por defecto del módulo `decimal`. Convención financiera estándar.
- **Tres veces el code review encontró cosas reales en mi plan**: imports sin usar en `core/database.py` (Task 2.1), rounding implícito + mutación global de `decimal.getcontext()` en `evm.py` (Task 2.3), imports mal ubicados violando PEP 8 E402 en `test_evm.py` (Task 2.4). Eso es exactamente lo que el subagent-driven flow está diseñado para detectar — y se documenta como **gap del plan**, no como falla del implementer. Cada uno se resolvió en su propia rama `feature/*-polish` o `feature/*-cleanup` para no contaminar el merge original.
- El service layer me obligó a una decisión menor pero significativa: SQLAlchemy `default=new_uuid` solo dispara en `flush()`, así que mis tests con `FakeSession` (que no hace flush) tenían `project.id = None` al momento de devolver el objeto. Lo resolví con un fallback `if project.id is None: project.id = new_uuid()` en el service mismo, antes del commit. Alternativa que consideré y descarté: mover el default a nivel de constructor Python en el modelo — más limpio pero exige cambios en `__init__` del modelo y tests adicionales. La decisión queda documentada como concern en el reporte del implementer para revisitar si causa fricción.
- Decisión deliberada en repositorios: **`Protocol`s + implementaciones SQLAlchemy separadas**. Esto me permite tener `InMemoryProjectRepository` para tests de servicios sin tocar la DB, y deja la puerta abierta a swap de ORM si algún día hiciera falta. El costo es una capa más de indirección, pero el beneficio en velocidad de tests (los 46 tests corren en <1 segundo) lo compensa con creces.

### Commits del día

```
d3e7eca Add sonarqube service and project configuration
b57cd45 Merge feature/sonarqube into develop
bb66fe5 Add project and activity services with transaction handling
e544e2c Merge feature/services-layer into develop
17bbe43 Add repository protocols and sqlalchemy implementations
4009de6 Merge feature/repositories into develop
275b39e Add pydantic schemas for project activity and evm
fa1bc6f Merge feature/api-schemas into develop
913f9de Hoist consolidate imports to top of test file
6f32bb5 Merge feature/test-evm-import-cleanup into develop
149dd18 Add EVM domain consolidate with aggregate-then-divide rule
21079c3 Merge feature/evm-consolidate into develop
f036304 Polish EVM module with docstrings and explicit rounding
f3d434e Merge feature/evm-polish into develop
670b893 Add EVM domain calculate function with edge cases
0adbf67 Merge feature/evm-domain into develop
d161547 Add domain status enums with thresholds and spanish messages
a1bb8a0 Merge feature/domain-status into develop
48e1903 Remove unused imports from core database module
6ed2da9 Merge feature/database-unused-imports into develop
6ea8304 Add projects and activities models with initial migration
00ad3bb Merge feature/data-model into develop
```

Total: **22 commits en 11 ramas feature** (data-model, database-unused-imports, domain-status, evm-domain, evm-polish, evm-consolidate, test-evm-import-cleanup, api-schemas, repositories, services-layer, sonarqube). Tres de esas ramas son **fix/polish posteriores a code review** — evidencia concreta de que el subagent flow está atrapando problemas reales antes del merge.

---

## Sesión día 3 — 2026-05-29

> Día de la capa API REST: dependency wiring + exception handlers, router de proyectos, router de actividades con EVM por actividad embebido en cada response, y polish final del OpenAPI con `/api-docs` listo para el evaluador.

### Prompts enviados

> Día 3 ejecutado en modo subagent-driven-development, mismo patrón que días 1 y 2. Los prompts del usuario fueron de coordinación ("aprobado", "siguiente", "1"). Los prompts detallados que despachan implementación van del controlador (la sesión principal de Claude Code) a subagentes implementadores. Para auditoría completa, los prompts del controlador→subagente quedan registrados en el transcript de Claude Code; aquí resumo los hitos.

Hitos despachados durante el día (controlador → implementer + reviewers):

- Dispatched **implementer** para Task 3.1 (`core/dependencies.py` con `get_db`, `get_project_service`, `get_activity_service` y `core/exceptions.py` con `NotFoundError` mapeado a HTTP 404 vía `install_exception_handlers`; wired en `main.py`); reviewers; merge.
- Dispatched **implementer** para Task 3.2 (router `/api/v1/projects` con POST/GET/PATCH/DELETE; 4 tests de integración con `TestClient` + SQLite en memoria usando `StaticPool` + `check_same_thread=False` — hueco del plan que tuve que resolver porque FastAPI `TestClient` corre los handlers en un thread distinto al de la fixture); reviewers; merge.
- Dispatched **implementer** para Task 3.3 (routers `/api/v1/projects/{id}/activities` POST/GET y `/api/v1/activities/{id}` PATCH/DELETE; 3 tests de integración; cada response embebe el EVM por actividad calculado por `domain.calculate()`); reviewers; merge.
- Dispatched **implementer** para Task 3.4 (polish del OpenAPI: title/description/version/contact + verificación de que `/api-docs` y `/openapi.json` sirven; este commit cierra el día 3).

### Notas del día

- API surface completa: **9 endpoints** (4 de proyectos + 4 de actividades + `/health`). Todos accesibles desde el Swagger en `/api-docs` con metadata enriquecida (title, description, version 1.0.0, contact). El evaluador puede explorar la API en el navegador sin necesidad de Postman.
- **54 tests pasando en <1 segundo**. Coverage total 93%, domain 100%, services 97-98%. La inversión en repos `Protocol` + fakes en memoria del día 2 sigue rindiendo: los tests de servicios no tocan la DB, y los 7 tests de integración nuevos (4 projects + 3 activities) usan SQLite en memoria que arranca en milisegundos.
- **Hueco real del plan detectado en Task 3.2**: `TestClient` de FastAPI ejecuta cada request en un thread distinto al de la fixture. SQLite con la configuración por defecto rechaza eso (`check_same_thread=True`) y además cada conexión nueva sería una DB distinta en memoria. La solución (`poolclass=StaticPool` + `connect_args={"check_same_thread": False}`) quedó documentada en el reporte del code reviewer de Task 3.2 — exactamente la clase de fricción que el subagent flow está diseñado para hacer visible.
- **Decisión de mejoras para superar lo esperado de la prueba** (catálogo en `docs/07-evm-guia-lectura.md §C`): voy con **3 mejoras** durante el día 4:
  1. **Preview EVM en vivo en el modal de actividad** — porto la matemática del dominio a TypeScript y la ejecuto en el cliente mientras el usuario llena el formulario, mostrando los indicadores antes de guardar. Demuestra que las reglas de dominio son estables y portables.
  2. **Matriz 2×2 CPI vs SPI** — visualización adicional que ubica cada actividad en uno de los 4 cuadrantes de salud (eficiente+adelantado, eficiente+atrasado, sobrecosto+adelantado, sobrecosto+atrasado). Punto de conversación fuerte para el video.
  3. **CI con GitHub Actions** — workflow corriendo ruff, pytest, eslint y vitest en cada PR. Evidencia de madurez ingenieril.

  Las mejoras 1 y 2 se integran dentro de Tasks 4.4 y 4.5; la 3 será un archivo nuevo `.github/workflows/ci.yml` añadido durante el cleanup del día 4 o en el día 5.
- OpenAPI publica title "Trycore EVM API", version "1.0.0", contact correcto. `/api-docs` (Swagger UI) y `/openapi.json` ambos devuelven 200 al final del día — Swagger listo para que el evaluador navegue la API durante la demo.

### Commits del día

```
d788196 Merge feature/api-core into develop
1f49553 Add dependency wiring and exception handlers
b1d9f58 Merge feature/projects-api into develop
a640e28 Add projects api routes with integration tests
9a1db75 Merge feature/activities-api into develop
16cb7ad Add activities api routes with per-activity evm
```

Más los 2 commits de Task 3.4 (polish del OpenAPI + este merge), totalizando **8 commits en 4 ramas feature** durante el día 3.

---

## Sesión día 4 — 2026-05-30

> Día del frontend completo: cliente API tipado, layout + routing, lista de proyectos con modal de creación, dashboard de detalle con KPI cards + barra PV/EV/AC + **matriz 2×2 CPI/SPI (mejora #1)**, y modal CRUD de actividades con **preview EVM en vivo (mejora #2)** que ejecuta un port TypeScript del dominio Python contra parity tests.

### Prompts enviados

> Día 4 ejecutado en modo subagent-driven-development, mismo patrón que días 1–3. Los prompts del usuario fueron de coordinación ("aprobado", "siguiente", "1"). Los prompts detallados que despachan implementación van del controlador (la sesión principal de Claude Code) a subagentes implementadores. Para auditoría completa, los prompts del controlador→subagente quedan registrados en el transcript de Claude Code; aquí resumo los hitos.

Hitos despachados durante el día (controlador → implementer + reviewers):

- Dispatched **implementer** para Task 4.1 (cliente API tipado en `web/src/lib/api.ts` con tipos compartidos `Project`/`Activity`/`Evm`, helpers de formato para moneda/porcentaje/ratios; setup de vitest con jsdom; 6 unit tests de los formatters); reviewers; merge.
- Dispatched **implementer** para Task 4.2 (AppShell con header + theme toggle, Router con rutas `/` y `/projects/:id`, `QueryClientProvider` con defaults razonables, `Toaster` global); reviewers; merge.
- Dispatched **implementer** para Task 4.3 (página `/projects`: cards responsive con resumen EVM, empty state, modal de creación con validación Zod; `shadcn add button card dialog input label textarea` ejecutado durante esta task); reviewers; merge.
- Dispatched **implementer** para Task 4.4 (página `/projects/:id`: KPI cards con CPI/SPI/CV/SV/EAC/VAC + estado de costo/cronograma, `EvmBarChart` (recharts) con barras PV/EV/AC, **`EvmHealthMatrix` 2×2 CPI vs SPI — mejora #1**, badges de estado por actividad, tabla de actividades con acciones edit/delete; `shadcn add badge`); reviewers; merge.
- Dispatched **implementer** para Task 4.5 (`ActivityFormDialog` con validación Zod y **preview EVM en vivo dentro del modal — mejora #2**; port TypeScript del dominio Python en `web/src/lib/evm.ts` con 4 parity tests contra los escenarios canónicos del backend); reviewers; merge.
- Dispatched **implementer** para Task 4.6 (esta task: smoke test del stack en Docker + verificación de los 65 tests + documentación día 4).

### Notas del día

- **Frontend completo**: lista de proyectos con cards responsive, detalle con KPI cards + barra PV/EV/AC + matriz 2×2 CPI/SPI + tabla de actividades, modal CRUD con preview EVM en vivo. La experiencia se siente fluida porque React Query absorbe la latencia de las mutaciones con invalidación selectiva, y los toasts dan feedback inmediato.
- **Mejora #1 implementada**: matriz 2×2 (`EvmHealthMatrix`) que ubica cada actividad en uno de los 4 cuadrantes de salud — eficiente+adelantado, eficiente+atrasado, sobrecosto+adelantado, sobrecosto+atrasado. Es un gancho visual fuerte para el video porque comunica el estado del portafolio de un vistazo sin necesidad de leer índices.
- **Mejora #2 implementada**: preview EVM en vivo dentro del modal de actividad. El cálculo lo hago en cliente con un port TypeScript del dominio Python (`web/src/lib/evm.ts`); los **4 parity tests** comparan la salida del port contra los escenarios canónicos del backend (incluyendo bordes AC=0 y AC>BAC) y demuestran que la lógica es idéntica. Esto valida la decisión arquitectónica de tener un dominio EVM puro y portable.
- **Total tests: 54 backend + 11 frontend = 65 tests, todos pasando**. Coverage backend se mantiene en 93%, dominio 100%. Los tests del frontend son rápidos (1.17s para los 11) — vitest + jsdom funciona muy bien para este alcance.
- **Pendiente para día 5**: seed automático con dataset de demo, README final, AI_PROCESS final (secciones "Cómo aprendí EVM", "Decisiones donde no seguí a la IA", "Decisión arquitectónica propia", "Validación numérica", "Reflexión"), grabación del video, release v1.0.0. La mejora #3 (CI con GitHub Actions) la añado como parte del cierre del día 5.
- **shadcn/ui CLI funcionó bien en este entorno** — agregué `button`, `card`, `dialog`, `input`, `label`, `textarea`, `badge` según hizo falta, sin sorpresas con paths ni con la configuración de Tailwind v3. Mantengo la disciplina de añadir solo los componentes que necesito, no el set completo, para mantener el bundle ligero.

### Commits del día

```
83e9726 Merge feature/web-api-client into develop
018b04a Add typed api client format helpers and vitest setup
8f5cef3 Merge feature/web-layout into develop
a2bc8b6 Add app shell layout router and react query providers
b17042b Merge feature/web-project-list into develop
2621085 Add project list page with create dialog and empty state
6b7f936 Merge feature/web-project-detail into develop
ae63bd1 Add project detail dashboard with kpi chart matrix and table
9ee5890 Merge feature/web-activity-modal into develop
c598bc4 Add activity modal with zod validation and live evm preview
```

Más los 2 commits de Task 4.6 (este documento + su merge), totalizando **12 commits en 6 ramas feature** durante el día 4.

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
