# ADR-0001 — Stack tecnológico

- **Estado:** Aceptado
- **Fecha:** 2026-05-27
- **Contexto del documento:** prueba técnica Trycore (5 días)

## Contexto

La prueba pide una aplicación fullstack con un API REST, una base de datos relacional y un dashboard frontend. El PDF lista como preferencias:

- Backend: **Java + Spring Boot** o **Python + FastAPI**.
- BD: **PostgreSQL idealmente**.
- Frontend: **Angular o React**.

El PDF permite explícitamente elegir algo distinto si se justifica. El plazo es de 5 días calendario y el peso evaluativo cae sobre el video, el documento de proceso y la claridad del código, no sobre la complejidad de la stack.

## Decisión

- **Backend:** Python 3.12 + FastAPI + SQLAlchemy 2.x + Alembic + Pydantic v2.
- **Base de datos:** PostgreSQL 16.
- **Frontend:** React + Vite + TypeScript + Tailwind + shadcn/ui + TanStack Query + Recharts.
- **Orquestación:** Docker Compose (un solo comando para levantar todo).
- **Calidad estática:** SonarQube Community en contenedor on-demand.

## Justificación

- **FastAPI** genera OpenAPI/Swagger automáticamente a partir de los schemas Pydantic. Cumple un entregable explícito del PDF sin esfuerzo extra.
- **FastAPI + Pydantic v2** dan tipado fuerte y validación en la frontera del API. Los DTOs y los modelos están físicamente separados sin esfuerzo.
- **SQLAlchemy 2.x + Alembic** es el estándar de facto para Python con Postgres. Migraciones reproducibles cubren el requisito *"script de inicialización de la base de datos"*.
- **React + Vite** permite montar un dashboard rico en pocas horas. **Tailwind + shadcn/ui** evita perder tiempo en CSS pero conserva control total del diseño (sin lock-in a una librería pesada).
- **TanStack Query** simplifica cache, refetch y optimistic updates → UX fluida sin esfuerzo extra.
- **Postgres** está pedido explícitamente.

## Consecuencias

### A favor
- Velocidad de desarrollo alta (en Python + React produzco más rápido que en Java + Angular dentro del plazo).
- OpenAPI gratis cubre un entregable.
- Stack moderno, defendible en el video.

### Sacrificios aceptados
- Pierdo la "preferencia primaria" del PDF (Java + Spring Boot). Lo justifico en el video como decisión consciente: en 5 días calendario priorizo velocidad de iteración + comprensión sobre familiaridad del evaluador con la stack.
- TypeScript en el frontend obliga a mantener tipos en dos lados (Pydantic ↔ TS). Mitigación: schemas Zod en el frontend espejo de Pydantic + posible generación automática vía OpenAPI si queda tiempo.

### Obligaciones que crea
- Configurar linters (`ruff`, `black`, `eslint`, `prettier`) desde el día 1.
- Mantener parity entre Pydantic y Zod cuando se actualicen los schemas.
