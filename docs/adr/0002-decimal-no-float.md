# ADR-0002 — `NUMERIC` / `Decimal` en vez de `FLOAT` para magnitudes financieras

- **Estado:** Aceptado
- **Fecha:** 2026-05-27

## Contexto

El dominio EVM trabaja con magnitudes monetarias (BAC, AC) y ratios (porcentajes, CPI, SPI). Estas magnitudes:

1. Se suman a nivel proyecto (`Σ EV`, `Σ AC`) sobre potencialmente decenas de actividades.
2. Se dividen para producir índices (`CPI = EV / AC`, `EAC = BAC / CPI`).
3. Se exponen vía API y se renderizan al usuario.

Usar `FLOAT` (IEEE 754 64-bit) introduce errores de coma flotante que se acumulan con la suma y la división, y producen artefactos visibles del tipo `0.30000000000000004`.

## Decisión

- **PostgreSQL:** `NUMERIC(14, 2)` para magnitudes monetarias, `NUMERIC(5, 4)` para porcentajes en `[0, 1]` con precisión de 0.01 %.
- **Python:** `decimal.Decimal` en toda la lógica de dominio. Construcción siempre desde strings (`Decimal("0.50")`), nunca desde floats.
- **API (JSON):** salida en `float` (compatibilidad JSON) con redondeo controlado a 2 o 4 decimales en el schema de respuesta. La fuente de verdad sigue siendo `Decimal` internamente.
- **Operaciones de división con cero:** retornar `None` (ver [ADR-0003](0003-evm-como-dominio-puro.md)).

## Justificación

- EVM se usa para tomar decisiones financieras; un error acumulado de céntimos por actividad es inaceptable.
- `Decimal` da control explícito sobre el redondeo (banco vs. half-up) y precisión.
- SQLAlchemy mapea `NUMERIC` a `Decimal` automáticamente. No hay fricción.
- Los tests unitarios pueden comparar con `pytest.approx` solo en el límite con JSON; internamente comparamos `Decimal` exacto.

## Consecuencias

### A favor
- Cero errores de coma flotante en cálculos.
- Comportamiento determinista, fácil de testear con valores exactos.
- Las pruebas con casos calculados a mano coinciden bit-a-bit con la salida del código.

### Sacrificios aceptados
- `Decimal` es más lento que `float` en Python. Irrelevante para este volumen (decenas de actividades).
- Requiere disciplina: cualquier `Decimal(0.1)` desde un float reintroduce el error. Convención: siempre `Decimal(str(x))` o `Decimal("0.1")`.

### Obligaciones que crea
- En el schema Pydantic, convertir `Decimal → float` solo en la serialización de respuesta.
- En tests, importar `from decimal import Decimal` y construir valores como `Decimal("1000")`.
- No usar `==` para comparar resultados que pasaron por JSON; usar `pytest.approx` solo en esa frontera.
