# ADR-0004 — Repositories como `Protocol` con inversión de dependencias

- **Estado:** Aceptado
- **Fecha:** 2026-05-27

## Contexto

La arquitectura inicial tenía clases concretas de repositorio dentro de `repositories/` que abrazaban directamente SQLAlchemy. Los services las recibían como dependencia. Funciona, pero acopla el contrato (qué necesita el service) con la implementación (cómo se hace en SQLAlchemy).

Consecuencias del acoplamiento:

- Para testear `ActivityService` necesitas mocks de SQLAlchemy o una BD real.
- Migrar a otro ORM o a un store distinto (Mongo, Redis, lo que sea) tocaría firma de services.
- El contrato no es explícito en el código — vive implícito en los métodos de la clase concreta.

## Decisión

Separar contrato (`Protocol`) e implementación:

```
repositories/
├── protocols.py                    # contratos
└── sqlalchemy/                     # implementaciones
    ├── project_repository.py
    └── activity_repository.py
```

`protocols.py` define los contratos con `typing.Protocol`:

```python
from typing import Protocol
from uuid import UUID
from app.models.activity import Activity

class ActivityRepository(Protocol):
    def get(self, activity_id: UUID) -> Activity | None: ...
    def list_by_project(self, project_id: UUID) -> list[Activity]: ...
    def save(self, activity: Activity) -> Activity: ...
    def delete(self, activity_id: UUID) -> None: ...
```

Los services **dependen del Protocol**, no de la clase concreta:

```python
class ActivityService:
    def __init__(self, repo: ActivityRepository, session: Session) -> None:
        self._repo = repo
        self._session = session
```

La inyección concreta ocurre en `core/dependencies.py`:

```python
def get_activity_service(
    session: Session = Depends(get_db),
) -> ActivityService:
    return ActivityService(
        repo=SqlAlchemyActivityRepository(session),
        session=session,
    )
```

## Justificación

- **Inversión de dependencias real (no decorativa).** El service no sabe nada de SQLAlchemy.
- **Tests unitarios sin BD.** En `tests/unit/services/` inyectamos un `InMemoryActivityRepository` (lista en memoria) que implementa el Protocol. Los tests del service corren en milisegundos, sin Docker, sin SQLite, sin nada.
- **Contrato explícito.** Cualquiera que lea `protocols.py` ve qué necesita el dominio del repositorio. Cualquiera que escriba una nueva implementación (mock, fake, otro store) sabe exactamente qué implementar.
- **Material defendible.** Esta es una decisión arquitectónica no trivial, justificable en el video como "inversión de dependencias para aislar el dominio de la infraestructura".

## Consecuencias

### A favor
- Services 100% testeables sin tocar nada externo.
- El día que cambie SQLAlchemy 2.x → algo más, services y tests no se tocan.
- Lectura del código: separación clara entre qué (contrato) y cómo (implementación).

### Sacrificios aceptados
- Una capa de indirección más. En un proyecto trivial sería sobre-ingeniería; aquí está justificada porque la prueba evalúa explícitamente "lógica de negocio fuera de los controladores" y "decisión arquitectónica propia".
- Hay que mantener el Protocol y la implementación en sintonía. Mitigación: `mypy` con `--strict` detecta cualquier desviación.

### Obligaciones que crea
- Cualquier método nuevo en un repositorio concreto **debe** declararse primero en el Protocol.
- El test unitario del service nunca importa `repositories/sqlalchemy/`.
- El test de integración del endpoint **sí** usa la implementación concreta (con SQLite en memoria) — verifica que el contrato Protocol se cumple en la práctica.
