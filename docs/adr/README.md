# Architectural Decision Records

Decisiones arquitectónicas significativas del proyecto. Cada ADR captura el contexto, la decisión y las consecuencias.

| # | Título | Estado |
|---|---|---|
| [0001](0001-stack.md) | Stack tecnológico | Aceptado |
| [0002](0002-decimal-no-float.md) | `NUMERIC` / `Decimal` en vez de `FLOAT` para magnitudes financieras | Aceptado |
| [0003](0003-evm-como-dominio-puro.md) | EVM como capa de dominio puro, calculada on-read | Aceptado |
| [0004](0004-repositories-como-protocol.md) | Repositories como `Protocol` con inversión de dependencias | Aceptado |
| [0005](0005-transacciones-en-servicios.md) | Manejo transaccional concentrado en `services/` | Aceptado |

## Formato

Cada ADR sigue una estructura ligera (basada en Michael Nygard):

- **Contexto** — qué problema o restricción motiva la decisión.
- **Decisión** — qué se decide hacer.
- **Consecuencias** — qué se gana, qué se sacrifica, qué obliga.

Los ADRs son **inmutables**: si una decisión cambia, se escribe un nuevo ADR que la supersede en vez de editar el viejo.
