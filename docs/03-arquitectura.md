# 3. Arquitectura propuesta

## 3.1 Visión general

Aplicación fullstack en tres capas físicas, con separación estricta entre dominio y entrega:

```
┌────────────────────────┐   HTTP/JSON   ┌──────────────────────────────┐   SQL   ┌──────────────┐
│   React + Vite (SPA)   │ ────────────► │  FastAPI (Python 3.12)       │ ──────► │  PostgreSQL  │
│   • Dashboard EVM      │ ◄──────────── │  • Routers / Schemas         │ ◄────── │  • projects  │
│   • Tabla actividades  │               │  • Services (lógica EVM)     │         │  • activities│
│   • Gráfica PV/EV/AC   │               │  • Repositories (SQLAlchemy) │         │              │
└────────────────────────┘               │  • OpenAPI automático        │         └──────────────┘
                                         └──────────────────────────────┘
```

Justificación del stack (a registrar en `AI_PROCESS.md`):

- **FastAPI**: tipado fuerte con Pydantic, OpenAPI gratis (cumple un entregable sin esfuerzo extra), velocidad de desarrollo alta.
- **React + Vite**: rápido para montar un dashboard simple, ecosistema de gráficas maduro (Recharts).
- **PostgreSQL**: pedido explícitamente en el PDF.
- **SQLAlchemy 2.x + Alembic**: ORM estándar + migraciones reproducibles para el script de inicialización pedido.

## 3.2 Arquitectura del backend — capas

```
api/app/
├── main.py                    # Crea la app FastAPI, monta routers, CORS, Swagger
├── core/
│   ├── config.py              # pydantic-settings
│   ├── database.py            # engine + SessionLocal
│   ├── dependencies.py        # get_db, get_*_service (FastAPI Depends)
│   └── exceptions.py          # handlers globales (404, 422, etc.)
├── domain/                    # ★ Núcleo de negocio — cero dependencias del proyecto
│   ├── __init__.py
│   ├── evm.py                 # funciones puras: pv, ev, cv, sv, cpi, spi, eac, vac, consolidate
│   └── status.py              # Enums CostStatus / ScheduleStatus + umbrales
├── models/                    # SQLAlchemy ORM
│   ├── project.py
│   └── activity.py
├── schemas/                   # Pydantic v2 — DTOs request/response
│   ├── project.py
│   ├── activity.py
│   └── evm.py
├── repositories/              # Acceso a datos: contrato + implementación separadas
│   ├── protocols.py           # ★ Protocols (interfaces) — services dependen de esto
│   └── sqlalchemy/            # Implementaciones concretas con SQLAlchemy
│       ├── project_repository.py
│       └── activity_repository.py
├── services/                  # Casos de uso: orquestan repository + domain
│   ├── project_service.py
│   └── activity_service.py
└── api/
    └── v1/                    # Routers FastAPI versionados
        ├── projects.py
        └── activities.py
```

### Reglas de dependencia (estrictas)

- `domain/` → **no importa nada del proyecto**. Solo `decimal`, `enum`, `typing` y dataclasses. Si un módulo de `domain/` necesitara un import del proyecto, ese código pertenece a `services/`.
- `models/` → solo SQLAlchemy.
- `schemas/` → solo Pydantic. No conoce `models/`.
- `repositories/protocols.py` → solo `typing.Protocol` + `models/`.
- `repositories/sqlalchemy/` → SQLAlchemy + `models/` + implementa `protocols.py`.
- `services/` → depende del **Protocol**, no de la implementación concreta. Usa `domain/` para reglas de cálculo. Maneja transacciones.
- `api/v1/` → depende de `schemas/` y `services/`. **No conoce** `models/` ni `repositories/`.

Esto cumple el requisito *"la lógica de negocio no debe vivir en los controladores"* y va más allá: la lógica del cálculo EVM (dominio) vive aislada incluso de la infraestructura de persistencia.

### Inversión de dependencias con `Protocol`

```python
# repositories/protocols.py
from typing import Protocol
from uuid import UUID
from app.models.activity import Activity

class ActivityRepository(Protocol):
    def get(self, activity_id: UUID) -> Activity | None: ...
    def list_by_project(self, project_id: UUID) -> list[Activity]: ...
    def save(self, activity: Activity) -> Activity: ...
    def delete(self, activity_id: UUID) -> None: ...

# services/activity_service.py
class ActivityService:
    def __init__(self, repo: ActivityRepository, session: Session) -> None:
        self._repo = repo       # depende del Protocol, no de SQLAlchemy
        self._session = session
```

**Beneficio práctico:** los tests unitarios de `services/` inyectan un `InMemoryActivityRepository` (lista en RAM) y verifican la lógica en milisegundos, sin Docker, sin Postgres, sin SQLite. La implementación SQLAlchemy se prueba aparte vía los tests de integración del endpoint.

### Manejo transaccional explícito

| Capa | Responsabilidad transaccional |
|---|---|
| `repositories/` | `session.add()` / `session.flush()`. **No hace commit ni rollback.** |
| `services/` | Decide commit/rollback al final del caso de uso. Punto único de control por request. |
| `core/dependencies.py` | Provee la sesión vía `Depends()` con un generator que **siempre** cierra al final. |

```python
# core/dependencies.py
def get_db() -> Generator[Session, None, None]:
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()

# services/activity_service.py
def create(self, project_id: UUID, payload: ActivityCreate) -> Activity:
    activity = Activity(**payload.model_dump(), project_id=project_id)
    saved = self._repo.save(activity)   # solo add + flush
    self._session.commit()              # service decide
    return saved
```

Evita commits prematuros desde repositories que rompen consistencia si un caso de uso falla a mitad de ejecución.

### Mitigación N+1 al consolidar EVM

`GET /projects/{id}` carga el proyecto + actividades + EVM consolidado. Sin `selectinload`, itera `project.activities` y dispara una query por actividad:

```python
# repositories/sqlalchemy/project_repository.py
def get_with_activities(self, project_id: UUID) -> Project | None:
    stmt = (
        select(Project)
        .options(selectinload(Project.activities))
        .where(Project.id == project_id)
    )
    return self._session.scalar(stmt)
```

### Lo que NO se permite (anti-patrones)

- Router que decide *"esto está atrasado"* — eso vive en `domain/status.py`.
- Repository que retorna diccionarios enriquecidos con EVM — eso vive en `services/`.
- Service que importa `sqlalchemy` directamente — depende del Protocol.
- `domain/` que importa `schemas/` o `models/` — el dominio es independiente.
- Columnas `pv`, `ev`, etc. en `activities` — EVM es derivado, no persistido (ver [ADR-0003](adr/0003-evm-como-dominio-puro.md)).

## 3.3 Modelo de datos

### Tabla `projects`

| Columna | Tipo | Restricciones |
|---|---|---|
| `id` | `UUID` | PK |
| `name` | `VARCHAR(120)` | NOT NULL |
| `description` | `TEXT` | NULL |
| `created_at` | `TIMESTAMPTZ` | DEFAULT `now()` |
| `updated_at` | `TIMESTAMPTZ` | DEFAULT `now()`, autoupdate |

### Tabla `activities`

| Columna | Tipo | Restricciones |
|---|---|---|
| `id` | `UUID` | PK |
| `project_id` | `UUID` | FK `projects.id`, ON DELETE CASCADE |
| `name` | `VARCHAR(160)` | NOT NULL |
| `bac` | `NUMERIC(14, 2)` | CHECK ≥ 0 |
| `planned_percent` | `NUMERIC(5, 4)` | CHECK BETWEEN 0 AND 1 |
| `actual_percent` | `NUMERIC(5, 4)` | CHECK BETWEEN 0 AND 1 |
| `actual_cost` | `NUMERIC(14, 2)` | CHECK ≥ 0 |
| `created_at` | `TIMESTAMPTZ` | DEFAULT `now()` |
| `updated_at` | `TIMESTAMPTZ` | DEFAULT `now()`, autoupdate |

**Notas de diseño**:

- `NUMERIC` (no `FLOAT`) para evitar errores de coma flotante en cálculos financieros.
- Porcentajes como `[0, 1]` con 4 decimales (precisión a 0.01%).
- Índice en `project_id` para listar actividades rápido.
- No hay tabla de "indicadores": **son calculados en tiempo real**, no persistidos. Persistirlos crea problema de consistencia y no es necesario para los volúmenes de una herramienta interna.

## 3.4 Contrato API

### Endpoints

| Método | Path | Acción |
|---|---|---|
| `POST` | `/api/v1/projects` | Crear proyecto |
| `GET` | `/api/v1/projects` | Listar proyectos (sin actividades) |
| `GET` | `/api/v1/projects/{id}` | Detalle del proyecto **con indicadores consolidados** |
| `PATCH` | `/api/v1/projects/{id}` | Editar nombre/descripción |
| `DELETE` | `/api/v1/projects/{id}` | Eliminar (cascade a actividades) |
| `POST` | `/api/v1/projects/{id}/activities` | Crear actividad en el proyecto |
| `GET` | `/api/v1/projects/{id}/activities` | Listar actividades **con indicadores** |
| `PATCH` | `/api/v1/activities/{id}` | Editar actividad |
| `DELETE` | `/api/v1/activities/{id}` | Eliminar actividad |
| `GET` | `/api/v1/projects/{id}/evm` | (Opcional) endpoint dedicado al snapshot EVM consolidado |

### Schema de respuesta — actividad con EVM

`cost_status` y `schedule_status` provienen de los enums definidos en `domain/status.py` (`CostStatus`, `ScheduleStatus`). Pydantic los serializa por su `value`. No hay strings mágicos en el código.

```json
{
  "id": "9d4f...e7",
  "project_id": "ab12...c4",
  "name": "Desarrollo módulo de pagos",
  "bac": 10000.00,
  "planned_percent": 0.50,
  "actual_percent": 0.40,
  "actual_cost": 5500.00,
  "evm": {
    "pv": 5000.00,
    "ev": 4000.00,
    "cv": -1500.00,
    "sv": -1000.00,
    "cpi": 0.7273,
    "spi": 0.8000,
    "eac": 13750.00,
    "vac": -3750.00,
    "cost_status": "OVER_BUDGET",
    "cost_message": "Sobre presupuesto",
    "schedule_status": "BEHIND_SCHEDULE",
    "schedule_message": "Atrasado"
  }
}
```

| Enum | Valores | Definido en |
|---|---|---|
| `CostStatus` | `UNDER_BUDGET`, `ON_BUDGET`, `OVER_BUDGET`, `NOT_STARTED` | `app/domain/status.py` |
| `ScheduleStatus` | `AHEAD_OF_SCHEDULE`, `ON_SCHEDULE`, `BEHIND_SCHEDULE`, `NOT_PLANNED` | `app/domain/status.py` |

Las cadenas legibles (`cost_message`, `schedule_message`) se derivan del enum vía un mapping en `domain/status.py` — un único lugar donde editar si cambia el copy.

### Códigos de error estándar

| Código | Caso |
|---|---|
| `400` | Body malformado |
| `404` | Proyecto/actividad no encontrada |
| `409` | Estado inconsistente (ej. eliminar con dependencias bloqueado, no aplica aquí gracias al cascade) |
| `422` | Validación Pydantic: porcentaje > 1, BAC negativo, etc. |

## 3.5 Arquitectura del frontend

### Postura: UX > minimalismo

El PDF dice *"no pedimos un diseño elaborado"*, pero un dashboard con UX cuidada y diseño limpio **sube la nota** y es un diferenciador. La meta es:

- Que un líder de proyecto entienda el estado en **3 segundos**.
- Que el sistema **se sienta profesional** al primer vistazo.
- Que sea **responsive** (desktop, tablet, móvil) — el evaluador puede abrirlo desde cualquier dispositivo.
- Que las acciones (crear, editar, eliminar) sean **fluidas**: validación en vivo, feedback inmediato, sin recargas innecesarias.

### Stack frontend

| Pieza | Elección | Por qué |
|---|---|---|
| Build | **Vite + React + TypeScript** | Rápido, tipado fuerte, ecosistema maduro |
| UI Kit | **shadcn/ui + Tailwind CSS** | Componentes accesibles, copy-paste (sin lock-in), diseño coherente |
| Iconos | **lucide-react** | Set consistente, ligero, alineado con shadcn |
| Estado servidor | **TanStack Query (React Query)** | Cache, refetch, optimistic updates → UX fluida sin esfuerzo |
| Formularios | **React Hook Form + Zod** | Validación tipada espejo del backend, errores en vivo |
| Gráficas | **Recharts** | Declarativa, accesible, responsive nativo |
| Notificaciones | **sonner** (toast) | Feedback no intrusivo en CRUD |
| Routing | **React Router v6** | Estándar |
| Tests | **Vitest + @testing-library/react** | Alineado con Vite |

### Estructura

```
web/
├── src/
│   ├── api/                  # Cliente HTTP tipado (fetch wrapper)
│   │   ├── client.ts
│   │   └── endpoints.ts
│   ├── features/
│   │   ├── projects/
│   │   │   ├── ProjectListPage.tsx
│   │   │   ├── ProjectDetailPage.tsx
│   │   │   ├── ProjectFormDialog.tsx
│   │   │   └── hooks/useProjects.ts
│   │   └── activities/
│   │       ├── ActivityTable.tsx
│   │       ├── ActivityFormDialog.tsx
│   │       └── hooks/useActivities.ts
│   ├── components/
│   │   ├── ui/                # shadcn (button, dialog, table, badge, card)
│   │   ├── KpiCard.tsx        # Tarjeta consolidada del proyecto
│   │   ├── StatusBadge.tsx    # Semáforo CPI/SPI con icono y color
│   │   ├── EvmBarChart.tsx    # Recharts: barras PV/EV/AC agrupadas
│   │   ├── EvmGaugeChart.tsx  # (Mejora) gauge CPI/SPI vs 1.0
│   │   ├── EmptyState.tsx     # Estados vacíos (sin proyectos, sin actividades)
│   │   └── PageHeader.tsx
│   ├── lib/
│   │   ├── format.ts          # Moneda, porcentajes, números negativos
│   │   ├── evm-colors.ts      # Mapeo CPI/SPI → color/icono
│   │   └── schemas.ts         # Zod schemas (espejo del backend)
│   ├── hooks/
│   │   └── useMediaQuery.ts
│   ├── App.tsx
│   └── main.tsx
├── index.html
├── tailwind.config.ts
├── vite.config.ts
└── package.json
```

### Patrones de UX clave

| Patrón | Implementación |
|---|---|
| **Feedback inmediato al editar** | Cambiar `actual_percent` recalcula EVM en backend y refresca tabla vía React Query invalidation (<200 ms) |
| **Estados claros** | Loading skeletons (no spinners), empty states con CTA, errores con acción de reintento |
| **Indicación visual del estado** | Filas de tabla con borde izquierdo de color según peor índice (CPI o SPI); badge con icono (`▲` adelantado, `▼` atrasado, `●` en plan) |
| **Modo oscuro** | Tailwind `dark:` toggle persistido en `localStorage` (cuesta poco, suma mucho) |
| **Responsive** | Tabla → cards apiladas en `< md`; gráfica con `ResponsiveContainer`; nav colapsable |
| **Accesibilidad** | shadcn ya da semántica + foco; no quitarla. Contraste verificado en colores semáforo |
| **Optimistic updates** | Borrar actividad: desaparece de UI antes de confirmación del server; rollback si falla |
| **Atajos** | `Esc` cierra modales; `Enter` envía formularios; `?` muestra ayuda (mejora) |

### Paleta semafórica (decisión consciente)

| Estado | Color Tailwind | Hex |
|---|---|---|
| Sano (CPI/SPI ≥ 1.0) | `emerald-500` | `#10B981` |
| Atención (0.9 ≤ x < 1.0) | `amber-500` | `#F59E0B` |
| Crítico (x < 0.9) | `red-500` | `#EF4444` |
| Sin datos / no iniciado | `slate-400` | `#94A3B8` |

> Documentar el umbral 0.9 como decisión en `AI_PROCESS.md` — la IA tiende a dividir solo en `>1` vs `<1`, pero introducir el rango "atención" da más información al usuario.

### Pantallas

1. **Lista de proyectos** — tarjetas con nombre, # actividades, mini-KPIs (CPI, SPI, % avance real promedio ponderado), color de estado.
2. **Detalle de proyecto** — header con nombre y acciones, fila de 4 KPI cards (PV, EV, AC, CPI/SPI), gráfica de barras PV/EV/AC por actividad, tabla de actividades con indicadores y acciones inline.
3. **Modal de actividad** — formulario con validación en vivo (Zod), preview de EVM mientras se escribe (cálculo local mostrado en sidebar del modal).
4. **Estados vacíos** — sin proyectos, sin actividades, error de red — todos con ilustración (lucide icons grandes) y CTA.

### Lo que sí descarto

- ❌ Redux/Zustand: React Query cubre estado servidor, `useState` cubre lo local.
- ❌ MUI/Antd: shadcn da el mismo poder con más control y sin runtime pesado.
- ❌ i18n: el PDF está en español, no se evalúa.
- ❌ Animaciones complejas: transiciones sutiles (200 ms) bastan, más es ruido.

## 3.6 Decisión arquitectónica propia (para `AI_PROCESS.md`)

> *"No persistir los indicadores EVM — calcularlos en tiempo real."*

**Por qué**:

- Los inputs (BAC, %, AC) cambian frecuentemente; persistir EVM crea ventana de inconsistencia.
- El cálculo es O(n) sobre n actividades, n nunca será grande en esta herramienta interna.
- Simplifica el modelo: cero migraciones cuando ajustemos fórmulas o políticas de borde.
- Hace el dominio explícito: la única fuente de verdad son los 4 inputs por actividad.

**Trade-off aceptado**:

- En un sistema con miles de actividades por proyecto + cálculos frecuentes habría que cachear (Redis) o materializar. Aquí no aplica.

## 3.7 Inicialización de la base de datos

Pedido en el PDF: *"el script de inicialización de la base de datos"*.

**Restricción del usuario**: la BD debe **levantarse y construirse sola** en el primer `docker compose up`, sin pasos manuales.

Estrategia (detalle completo en [09-docker-setup.md](09-docker-setup.md)):

1. **Alembic** para migraciones versionadas y reproducibles.
2. Servicio `api` con `entrypoint.sh` que ejecuta `alembic upgrade head` antes de arrancar uvicorn → en frío, crea el esquema; en arranques posteriores, idempotente.
3. Servicio `seed` (one-shot, `restart: "no"`) que inserta el proyecto demo con 3 actividades. Se ejecuta solo si la tabla está vacía.
4. `depends_on` con `healthcheck` en Postgres para que `api` espere a que la BD acepte conexiones.
5. Todo en la **red por defecto** que Docker Compose genera automáticamente (no definimos `networks:` explícitas — el usuario lo pidió).

Comando único para el evaluador:

```bash
docker compose up
```

Resultado: Postgres + API + frontend levantados, esquema creado, datos demo insertados, Swagger en `:8000/api-docs`, dashboard en `:5173`.
