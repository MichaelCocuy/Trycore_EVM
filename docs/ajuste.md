# Ajuste solicitado a la arquitectura del backend

> **Para:** quien ejecute la implementación (superpowers / agente / yo).
> **Sobre:** [03-arquitectura.md](03-arquitectura.md), sección 3.2.
> **Objetivo:** elevar la propuesta de "buena arquitectura por capas" a "decisión arquitectónica defendible en el video y en el ADR independiente del `AI_PROCESS.md`".

La estructura actual ya separa bien `api → schemas → services → repositories → models` con `evm_calculator` como módulo puro. Los tres ajustes siguientes la consolidan sin introducir sobreingeniería.

---

## Ajuste 1 — Renombrar y promover `evm_calculator` a capa de dominio

### Cambio

```diff
- app/
-   services/
-     evm_calculator.py       # núcleo del ejercicio, 100% testeable sin BD
-     project_service.py

+ app/
+   domain/
+     evm.py                  # funciones puras: pv, ev, cv, sv, cpi, spi, eac, vac
+     status.py               # Enums (CostStatus, ScheduleStatus) + umbrales configurables
+   services/
+     project_service.py
+     activity_service.py
```

### Por qué

- **Semántica:** `evm_calculator.py` dentro de `services/` sugiere "utilitario". Moverlo a `domain/` comunica que es **la regla de negocio central** del producto. Esto pega más fuerte al explicarlo en el video.
- **Aislamiento más estricto:** `domain/` **no importa nada** del proyecto (ni schemas, ni models, ni FastAPI). Función pura sobre tipos primitivos (`Decimal`).
- **Enums fuera de strings sueltos:** la interpretación CPI/SPI ("bajo presupuesto", "atrasado") que pide la prueba vive en `domain/status.py` como `Enum`, no como literales esparcidos por services o routers. Cumple "no magic strings".

### Regla de dependencia que se añade

`domain/` no importa de **nada más del proyecto**. Si algún módulo en `domain/` necesita un import del proyecto, es un smell — ese código pertenece a `services/`.

---

## Ajuste 2 — Repositories como `Protocol`, no clases concretas

### Cambio

```diff
- app/
-   repositories/
-     project_repository.py        # clase concreta con SQLAlchemy adentro
-     activity_repository.py

+ app/
+   repositories/
+     protocols.py                 # Protocols: contrato puro
+     sqlalchemy/
+       project_repository.py      # implementación concreta
+       activity_repository.py
```

### Ejemplo concreto

```python
# repositories/protocols.py
from typing import Protocol
from app.models.activity import Activity

class ActivityRepository(Protocol):
    def get(self, activity_id: UUID) -> Activity | None: ...
    def list_by_project(self, project_id: UUID) -> list[Activity]: ...
    def save(self, activity: Activity) -> Activity: ...
    def delete(self, activity_id: UUID) -> None: ...

# services/activity_service.py
class ActivityService:
    def __init__(self, repo: ActivityRepository) -> None:  # depende del Protocol
        self._repo = repo
```

### Por qué

- **Inversión de dependencias real.** Los services dependen del **contrato**, no de SQLAlchemy.
- **Tests unitarios sin DB.** En `tests/unit/services/` se inyecta un `InMemoryActivityRepository` (lista en RAM) y se testea la lógica del service en milisegundos.
- **Material para un ADR independiente.** Decisión defendible: *"Uso de `Protocol` para invertir dependencias entre `services/` y `repositories/`"*. Cumple lo que pide el PDF: *"una decisión de arquitectura que tomaste de forma independiente"*.

---

## Ajuste 3 — Definir explícitamente quién maneja la transacción

### Decisión

| Capa | Responsabilidad transaccional |
|---|---|
| `repositories/` | Hace `session.add()` / `session.flush()`. **No hace commit ni rollback.** |
| `services/` | Decide commit/rollback al final de cada caso de uso. |
| `core/dependencies.py` | Provee la sesión vía `Depends()` con un generator que **siempre** cierra al final del request. |

### Patrón concreto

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
    self._session.commit()              # el service decide
    return saved
```

### Por qué

- Evita commits prematuros desde repositories que rompen consistencia cuando el caso de uso falla a mitad.
- Un único punto de control transaccional por caso de uso → más predecible, más fácil de testear.
- Material adicional para defender en el video como decisión consciente.

---

## Riesgos a vigilar durante la implementación

### R1 — N+1 al listar proyectos con métricas consolidadas

`GET /projects/{id}` debe devolver el proyecto + actividades + EVM consolidado. Si el repositorio carga el proyecto y luego itera `project.activities` sin `selectinload`, dispara una query por actividad.

**Mitigación:** en `ProjectRepository.get_with_activities()` usar:

```python
stmt = select(Project).options(selectinload(Project.activities)).where(Project.id == project_id)
```

### R2 — Capas anémicas

Si `ProjectService.get_with_metrics()` se reduce a `repo.get() + domain.evm.calculate()`, **está bien**. Lo que **no** debe pasar:

- Que el router decida qué considera "atrasado" (eso vive en `domain/status.py`).
- Que el repository devuelva diccionarios ya enriquecidos con EVM (eso vive en service).

Mantener cada capa con su responsabilidad única — si una se queda vacía, no significa que sobre, significa que la decisión arquitectónica está funcionando.

### R3 — Persistencia vs cálculo on-read

Ya decidido en `03-arquitectura.md §3.6` (on-read). Mantener. **No** introducir columnas `pv`, `ev`, etc. en `activities`.

---

## Lo que NO cambia (mantener tal cual)

- Modelo de datos (`projects`, `activities`) y uso de `NUMERIC` en vez de `FLOAT`.
- Contrato de endpoints REST (`/api/v1/...`).
- Stack: FastAPI + SQLAlchemy 2.x + Alembic + PostgreSQL.
- Cálculo EVM on-read (no persistido).
- Schemas Pydantic separados de modelos SQLAlchemy.

---

## Estructura final esperada después de aplicar el ajuste

```
api/app/
├── main.py
├── core/
│   ├── config.py                  # pydantic-settings
│   ├── database.py                # engine + SessionLocal
│   ├── dependencies.py            # get_db, get_*_service
│   └── exceptions.py              # handlers globales
├── domain/                        # ← NUEVO
│   ├── __init__.py
│   ├── evm.py                     # funciones puras
│   └── status.py                  # enums + umbrales
├── models/                        # SQLAlchemy
│   ├── project.py
│   └── activity.py
├── schemas/                       # Pydantic in/out
│   ├── project.py
│   ├── activity.py
│   └── evm.py
├── repositories/
│   ├── protocols.py               # ← NUEVO: contratos
│   └── sqlalchemy/                # ← NUEVO: implementaciones
│       ├── project_repository.py
│       └── activity_repository.py
├── services/
│   ├── project_service.py
│   └── activity_service.py
└── api/
    └── v1/
        ├── projects.py
        └── activities.py
```

---

## Acciones concretas para quien lo ejecute

1. Actualizar `docs/03-arquitectura.md §3.2` con la nueva estructura (incluir `domain/`, `repositories/protocols.py`, `repositories/sqlalchemy/`).
2. Añadir nota en `docs/03-arquitectura.md` sobre el manejo transaccional (sección nueva 3.2.bis o ampliar reglas de dependencia).
3. Crear los ADR correspondientes en `docs/adr/` (si la carpeta no existe, crearla):
   - `0001-stack.md`
   - `0002-decimal-no-float.md`
   - `0003-evm-como-dominio-puro.md`
   - `0004-repositories-como-protocol.md`
   - `0005-transacciones-en-servicios.md`
4. Reflejar los enums `CostStatus` / `ScheduleStatus` en `docs/03-arquitectura.md §3.4` (schema de respuesta).
5. Una vez actualizada la documentación, recién entonces empezar el código siguiendo el plan en `docs/04-plan-implementacion.md`.

---

## Lo que se gana con este ajuste

- **Para el video:** una decisión arquitectónica concreta y defendible ("inversión de dependencias con `Protocol`"), un dominio puro nombrado correctamente, y un manejo transaccional explícito.
- **Para `AI_PROCESS.md`:** material directo para la sección *"decisión de arquitectura tomada de forma independiente"* (Ajuste 2) y potencialmente para *"decisión donde no seguí lo que la IA sugirió"* si la propuesta inicial fue la versión plana sin Protocols.
- **Para los tests:** services testeables 100% en RAM, dominio testeable 100% sin tocar nada externo.
- **Para el código:** cero ambigüedad sobre dónde vive cada cosa.
