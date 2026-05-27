# ADR-0003 — EVM como capa de dominio puro, calculada on-read

- **Estado:** Aceptado
- **Fecha:** 2026-05-27

## Contexto

El PDF pide calcular 8 indicadores EVM (PV, EV, CV, SV, CPI, SPI, EAC, VAC) por actividad y consolidados por proyecto, más interpretación textual de CPI y SPI. Existen dos enfoques opuestos:

1. **Persistir los indicadores**: tabla `evm_snapshots` con columnas `pv, ev, ...`, triggers o jobs que recalculan al editar inputs.
2. **Calcular on-read**: persistir solo los 4 inputs (`bac`, `planned_percent`, `actual_percent`, `actual_cost`); derivar los 8 outputs en cada respuesta del API.

La IA, ante la pregunta inicial, sugirió persistir (más "performante"). Tras pensarlo, descarté esa opción.

## Decisión

EVM es **un cálculo puro sobre los 4 inputs**. No se persiste.

Vive en `app/domain/evm.py` como funciones puras:

```python
def calculate(
    bac: Decimal,
    planned_percent: Decimal,
    actual_percent: Decimal,
    actual_cost: Decimal,
) -> EvmResult: ...

def consolidate(activities: Iterable[ActivityInputs]) -> EvmResult: ...
```

`domain/` no importa nada del proyecto (ni `models/`, ni `schemas/`, ni FastAPI). Cero side effects.

Las políticas de borde se documentan explícitamente (todas en `domain/evm.py`):

| Caso | Política |
|---|---|
| `AC = 0` | `CPI = None`, `EAC = None`, `VAC = None`, `CostStatus.NOT_STARTED` |
| `PV = 0` | `SPI = None`, `ScheduleStatus.NOT_PLANNED` |
| Sin actividades | `consolidate([])` retorna `EvmResult` con todos los campos en `None` o `0` según corresponda + `CostStatus.NO_ACTIVITIES` |
| `EV = 0, AC > 0` | `CPI = 0`, `CostStatus.OVER_BUDGET` |

La consolidación a nivel proyecto **suma magnitudes y después divide**, nunca promedia ratios:

```
PV_proj = Σ PV_actividad,   EV_proj = Σ EV_actividad,   AC_proj = Σ AC_actividad
CPI_proj = EV_proj / AC_proj    (si AC_proj > 0)
SPI_proj = EV_proj / PV_proj    (si PV_proj > 0)
```

## Justificación

- **Consistencia:** los inputs cambian frecuentemente. Persistir crea ventanas donde los indicadores en BD no reflejan los inputs. Calcular on-read elimina la ventana.
- **Simplicidad:** sin tablas extra, sin triggers, sin jobs, sin invalidación de caché.
- **Cero migraciones cuando cambie una política:** si decidimos ajustar el umbral de "atención" (0.9) o la política para AC=0, basta editar `domain/evm.py`. Sin migrar datos viejos.
- **Testabilidad máxima:** funciones puras sobre `Decimal`. Cero mocks, cero fixtures de BD. Tests unitarios en milisegundos.
- **Dominio explícito:** la única fuente de verdad son los 4 inputs por actividad. El cálculo es derivado, no estado.
- **Costo computacional irrelevante:** O(n) sobre decenas de actividades por proyecto. Negligible.

## Consecuencias

### A favor
- Implementación más pequeña y más fácil de mantener.
- Lógica EVM testeable al 100% sin tocar BD ni red.
- Permite cumplir el requisito *"cobertura ≥80% en capa de negocio"* con tests rapidísimos.
- Las políticas de borde se aplican uniformemente — nada de actividades viejas con CPI=0 porque se persistieron antes del fix.

### Sacrificios aceptados
- En un sistema con miles de actividades por proyecto y consultas muy frecuentes, calcular on-read podría costar. **No aplica aquí** (herramienta interna, n pequeño).
- No tenemos un historial automático de indicadores en el tiempo. Si se quisiera (mejora candidata del día 3), se persiste un `evm_snapshot` separado al hacer cortes manuales — pero los indicadores "actuales" siguen siendo derivados.

### Obligaciones que crea
- `domain/` **no puede** importar nada del proyecto. Si alguien intenta importar `schemas/` o `models/`, es un smell.
- Las políticas de borde deben tener tests parametrizados explícitos.
- El frontend que calcule EVM en vivo (mejora del modal) **debe** replicar las mismas políticas para no diverger.
