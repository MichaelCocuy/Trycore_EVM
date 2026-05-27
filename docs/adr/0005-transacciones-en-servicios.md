# ADR-0005 — Manejo transaccional concentrado en `services/`

- **Estado:** Aceptado
- **Fecha:** 2026-05-27

## Contexto

En una arquitectura por capas con SQLAlchemy, hay tres puntos donde naturalmente cabría poner el `commit()`:

1. **En el repositorio** — cada operación de escritura cierra su propia transacción.
2. **En el service** — un caso de uso decide commit o rollback al final.
3. **En el router (capa de entrega)** — un middleware o dependencia maneja la transacción por request.

La opción 1 es la más común en proyectos pequeños pero rompe la consistencia cuando un caso de uso compuesto (ej. "crear actividad y registrar evento") debe ser atómico. La opción 3 funciona pero esconde el control transaccional del lector del código de negocio.

## Decisión

| Capa | Responsabilidad transaccional |
|---|---|
| `repositories/sqlalchemy/` | `session.add()` / `session.flush()`. **No hace commit ni rollback.** |
| `services/` | Decide commit o rollback al final del caso de uso. Punto único de control. |
| `core/dependencies.py` | Provee la sesión vía `Depends(get_db)`; el generator garantiza `session.close()` en `finally`. |

Patrón:

```python
# core/dependencies.py
def get_db() -> Generator[Session, None, None]:
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()

# repositories/sqlalchemy/activity_repository.py
class SqlAlchemyActivityRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def save(self, activity: Activity) -> Activity:
        self._session.add(activity)
        self._session.flush()      # genera ID sin cerrar transacción
        return activity

# services/activity_service.py
class ActivityService:
    def create(self, project_id: UUID, payload: ActivityCreate) -> Activity:
        activity = Activity(**payload.model_dump(), project_id=project_id)
        try:
            saved = self._repo.save(activity)
            self._session.commit()
        except Exception:
            self._session.rollback()
            raise
        return saved
```

## Justificación

- **Atomicidad real:** si un caso de uso compone múltiples operaciones de escritura, todas se commitean juntas o ninguna lo hace.
- **Predecibilidad:** leer el service te dice qué se persiste y cuándo. Sin sorpresas escondidas en repositorios.
- **Cero leaks:** el `finally` del dependency garantiza cierre incluso si hay excepciones inesperadas.
- **Compatible con tests:** los tests unitarios del service que usan `InMemoryActivityRepository` no necesitan transacciones (la lista en memoria es atómica trivialmente). Los tests de integración con SQLite usan la misma sesión real y el mismo flujo.

## Consecuencias

### A favor
- Casos de uso compuestos son atómicos sin esfuerzo.
- Si el service falla a mitad, nada queda persistido.
- Código de repositorio más simple — solo lectura/escritura, sin lifecycle.

### Sacrificios aceptados
- Repetir `try/except + rollback` en cada service de escritura. Mitigación posible: un decorator `@transactional` o un context manager si la repetición crece — **no se introduce hasta que haga falta** (YAGNI).
- Olvidar el `commit()` deja datos sin persistir. Mitigación: los tests de integración del endpoint verifican que tras un POST 201 el dato existe en una segunda query (no solo en la respuesta).

### Obligaciones que crea
- Repositorios **nunca** hacen `commit()` ni `rollback()`. Si un repo necesita commit (caso patológico), eso debe revisarse — probablemente se está mezclando responsabilidades.
- Todo service que escribe debe envolver el flujo en try/except + rollback.
- Tests de integración deben verificar persistencia real, no solo el código de respuesta.
