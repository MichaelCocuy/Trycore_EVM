# 2. Earned Value Management (EVM) — conceptos clave

> Este documento es la base conceptual para implementar correctamente la lógica de negocio. Antes de escribir código, hay que entender qué significa cada indicador y por qué.

## 2.1 Idea central

EVM responde a una pregunta simple: **¿el dinero que llevamos gastado se corresponde con el trabajo que llevamos hecho?**

Saber el % gastado **o** el % avanzado por separado no dice nada. Lo que importa es la **relación entre ambos**:

- Gastaste 60% del presupuesto → ¿completaste 60% del trabajo? Bien. ¿Solo 40%? Alerta.
- Avanzaste 50% del cronograma → ¿hiciste 50% del trabajo planeado? Bien. ¿Solo 30%? Atraso.

EVM convierte esta intuición en **números comparables**.

## 2.2 Las 4 entradas

Cada actividad tiene cuatro datos de entrada (y un nombre):

| Sigla | Nombre | Qué es |
|---|---|---|
| **BAC** | Budget At Completion | Cuánto presupuestaste para completar la actividad |
| `planned_%` | Porcentaje planificado | Qué fracción del trabajo *deberías* tener hecha hoy según el plan |
| `actual_%` | Porcentaje real | Qué fracción del trabajo *tienes* hecha hoy |
| **AC** | Actual Cost | Cuánto dinero llevas gastado realmente |

## 2.3 Los 8 indicadores derivados

### Las 2 magnitudes monetarias base

| Indicador | Fórmula | Significado intuitivo |
|---|---|---|
| **PV** — Planned Value | `planned_% × BAC` | Cuánto valor *deberías* haber generado a la fecha según el plan. "Lo planeado en dinero". |
| **EV** — Earned Value | `actual_% × BAC` | Cuánto valor *has ganado realmente*. "Lo hecho en dinero, valorado al presupuesto original". |

> **Truco mental:** EV no se mide en horas ni tareas — se mide en dinero, usando el presupuesto original como vara para tasar el avance. Por eso se llama "valor ganado": cada % de avance "gana" su parte proporcional del BAC.

### Las 2 varianzas (diferencias absolutas)

| Indicador | Fórmula | Significado |
|---|---|---|
| **CV** — Cost Variance | `EV − AC` | Diferencia entre lo que vale lo hecho y lo que costó hacerlo. **Positivo = bajo presupuesto. Negativo = sobrecosto.** |
| **SV** — Schedule Variance | `EV − PV` | Diferencia entre lo hecho y lo que debías tener hecho. **Positivo = adelantado. Negativo = atrasado.** |

### Los 2 índices (cocientes — comparables entre proyectos)

| Indicador | Fórmula | Significado |
|---|---|---|
| **CPI** — Cost Performance Index | `EV / AC` | Cuánto valor produces por cada peso gastado. **> 1 = eficiente. < 1 = ineficiente.** |
| **SPI** — Schedule Performance Index | `EV / PV` | Qué fracción del avance planificado realmente lograste. **> 1 = adelantado. < 1 = atrasado.** |

### Las 2 proyecciones al final

| Indicador | Fórmula | Significado |
|---|---|---|
| **EAC** — Estimate At Completion | `BAC / CPI` | Cuánto te costará terminar si el ritmo actual de eficiencia continúa. |
| **VAC** — Variance At Completion | `BAC − EAC` | Diferencia esperada entre presupuesto original y costo final. **Negativo = sobrecosto al final.** |

## 2.4 Interpretación textual (la que pide el endpoint)

### CPI

| Rango | Estado | Mensaje sugerido |
|---|---|---|
| CPI > 1 | `UNDER_BUDGET` | "Bajo presupuesto" |
| CPI = 1 | `ON_BUDGET` | "En presupuesto" |
| CPI < 1 | `OVER_BUDGET` | "Sobre presupuesto" |
| CPI = null | `NOT_STARTED` | "Sin costo registrado" |

### SPI

| Rango | Estado | Mensaje sugerido |
|---|---|---|
| SPI > 1 | `AHEAD_OF_SCHEDULE` | "Adelantado" |
| SPI = 1 | `ON_SCHEDULE` | "En cronograma" |
| SPI < 1 | `BEHIND_SCHEDULE` | "Atrasado" |
| SPI = null | `NOT_PLANNED` | "Sin avance planificado" |

> **Tolerancia recomendada:** usar `abs(CPI - 1) < 0.01` para considerar "en presupuesto" en lugar de igualdad exacta de floats. Decisión a documentar.

## 2.5 Casos borde y política propuesta

| Escenario | Por qué pasa | Política |
|---|---|---|
| `AC = 0` | Actividad sin costo aún | CPI = `null`, EAC = `null`, VAC = `null`. Estado `NOT_STARTED`. |
| `PV = 0` (planned_% = 0 o BAC = 0) | Plan no contempla avance todavía | SPI = `null`. Estado `NOT_PLANNED`. |
| `EV = 0`, `AC > 0` | Gastaste pero no avanzaste | CPI = `0`, estado `OVER_BUDGET`. |
| Sin actividades en el proyecto | Proyecto recién creado | Todos los indicadores consolidados = `null`. Estado `NO_ACTIVITIES`. |
| `actual_% > 1` | Avance sobre 100% | **Rechazar en validación**: 422. |
| `actual_% < 0` | Imposible | **Rechazar en validación**: 422. |
| `AC > BAC` | Sobrecosto real | **Válido** — esto es exactamente lo que EVM detecta. |
| `actual_% = 1, AC = 0` | Free lunch | Permitir, raro pero matemáticamente válido. CPI → infinito, en práctica `null` o `999`. |

## 2.6 Consolidación a nivel proyecto

**No es promediar los indicadores por actividad** — es recalcular desde los acumulados:

```
PV_proyecto = Σ PV_actividad
EV_proyecto = Σ EV_actividad
AC_proyecto = Σ AC_actividad
BAC_proyecto = Σ BAC_actividad

CPI_proyecto = EV_proyecto / AC_proyecto    (si AC_proyecto > 0)
SPI_proyecto = EV_proyecto / PV_proyecto    (si PV_proyecto > 0)
EAC_proyecto = BAC_proyecto / CPI_proyecto  (si CPI_proyecto > 0)
VAC_proyecto = BAC_proyecto − EAC_proyecto
```

> **Error común a evitar (y a mencionar en el video como aprendizaje):** promediar los CPIs de las actividades da un número incorrecto. Hay que agregar las magnitudes base (PV, EV, AC) y *después* calcular el índice.

## 2.7 Plan de validación de la comprensión

Antes de implementar, debo poder explicar sin notas:

- [ ] Qué significa que EV se mida en dinero (no en horas).
- [ ] Por qué CPI y SPI son cocientes y no diferencias.
- [ ] Por qué CV y SV son varianzas y no índices.
- [ ] Por qué CPI < 1 es malo (eficiencia).
- [ ] Por qué la consolidación no es un promedio.
- [ ] Tres ejemplos numéricos: proyecto sano, proyecto sobrecosto, proyecto atrasado pero rentable.

## 2.8 Ejemplos numéricos para los tests

### Caso 1 — Proyecto sano

```
BAC = 1000, planned_% = 50%, actual_% = 50%, AC = 500
→ PV = 500, EV = 500, CV = 0, SV = 0, CPI = 1, SPI = 1, EAC = 1000, VAC = 0
```

### Caso 2 — Sobrecosto y atrasado

```
BAC = 1000, planned_% = 60%, actual_% = 40%, AC = 500
→ PV = 600, EV = 400, CV = -100, SV = -200, CPI = 0.8, SPI = 0.667, EAC = 1250, VAC = -250
```

### Caso 3 — Adelantado y eficiente

```
BAC = 1000, planned_% = 40%, actual_% = 50%, AC = 400
→ PV = 400, EV = 500, CV = 100, SV = 100, CPI = 1.25, SPI = 1.25, EAC = 800, VAC = 200
```

### Caso 4 — AC = 0

```
BAC = 1000, planned_% = 20%, actual_% = 0%, AC = 0
→ PV = 200, EV = 0, CV = 0, SV = -200, CPI = null, SPI = 0, EAC = null, VAC = null
```

Estos casos van directos como fixtures en las pruebas unitarias.
