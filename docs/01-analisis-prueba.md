# 1. Análisis de la prueba técnica

## 1.1 ¿Qué piden construir?

Una aplicación **fullstack** para gestión de proyectos con cálculo automático de indicadores de **Valor Ganado (EVM)**.

El dominio tiene dos entidades principales:

- **Proyecto**: agrupa actividades. Los indicadores consolidados se derivan agregando los de sus actividades.
- **Actividad**: unidad atómica con presupuesto, avance planificado, avance real y costo real. Sobre estos cuatro datos se calculan los 8 indicadores EVM.

## 1.2 Requisitos funcionales explícitos

### Backend (API REST)

CRUD completo sobre **proyectos** y **actividades**. Cada actividad almacena:

| Campo | Tipo | Significado |
|---|---|---|
| `name` | string | Nombre descriptivo |
| `bac` | decimal ≥ 0 | Budget At Completion — presupuesto total planificado |
| `planned_percent` | decimal [0, 1] | % de avance planificado a la fecha de corte |
| `actual_percent` | decimal [0, 1] | % de avance real completado |
| `actual_cost` | decimal ≥ 0 | AC — costo real incurrido hasta hoy |

Los **8 indicadores EVM** (PV, EV, CV, SV, CPI, SPI, EAC, VAC) deben calcularse:

- Por actividad.
- Consolidados a nivel proyecto.
- Con **interpretación textual** de CPI y SPI (bajo/sobre presupuesto, adelantado/atrasado).

### Frontend (Dashboard)

- Tabla CRUD de actividades por proyecto, con sus indicadores calculados.
- Panel con indicadores consolidados del proyecto.
- **Indicación visual** del estado de CPI y SPI (semáforo, colores, badges).
- **Gráfica** comparando PV, EV y AC por actividad (barras agrupadas es la opción más legible).

> *"No pedimos un diseño elaborado. Pedimos que la información sea clara y que quien la mire entienda de un vistazo si el proyecto va bien o mal."*

Esto significa: **no perder tiempo en diseño visual**, sino en que un gerente entienda el estado del proyecto en 3 segundos.

## 1.3 Requisitos no funcionales (lo que más pesa)

| Requisito | Detalle | Criterio de cumplimiento |
|---|---|---|
| **Cobertura tests** | Lógica EVM cubierta + casos borde | ≥ 80% en capa de negocio |
| **Tests de integración** | Por endpoint, validando contrato | Al menos uno por endpoint |
| **Cero code smells** | Sin números mágicos, sin lógica en controladores | Linter configurado en el repo |
| **Gitflow estricto** | main / develop / feature/* / release/* | Cada feature vía PR a develop |
| **Commits imperativos** | `Add EVM calculation service` | No `fix`, `wip`, `cambios` |
| **OpenAPI/Swagger** | `/api-docs` o `/swagger-ui` accesible | Esquemas, descripciones, códigos de error |

## 1.4 Lo que más pesa en la evaluación

Orden de peso (deducido del PDF):

1. **Video (≤10 min)** — explicar EVM en propias palabras, demo, arquitectura, decisión difícil, flujo con IA.
2. **`AI_PROCESS.md`** — prompts textuales, decisiones donde discrepé de la IA, validación, una decisión arquitectónica propia, reflexión.
3. **Código limpio + comprensión** — más importante que features extra.
4. **Cobertura tests + Gitflow + Swagger** — higiene profesional.

## 1.5 Casos borde explícitamente mencionados

El PDF menciona literalmente que las pruebas deben cubrir:

- **AC = 0** → CPI = EV/AC explota (división por cero). Decidir: ¿retornar `null`? ¿`Infinity`? ¿estado "no iniciado"?
- **Sin actividades** → indicadores consolidados del proyecto sin elementos.
- **Avance real = 0** → EV = 0 → CPI = 0/AC = 0 (válido), SPI = 0/PV (depende de PV).

Otros casos borde que conviene cubrir aunque no estén mencionados:

- **PV = 0** (avance planificado 0): SPI = EV/PV explota.
- **BAC = 0**: PV = 0, EV = 0, todo degenera.
- **Porcentajes > 100%**: ¿se permite? Conceptualmente no, validar en entrada.
- **AC > BAC**: válido y muy común — significa sobrecosto. Debe permitirse.

## 1.6 Riesgos identificados

| Riesgo | Mitigación |
|---|---|
| Dedicar demasiado tiempo al frontend | Time-box: máximo 1 día completo en UI |
| Implementar antes de entender EVM | Día 1 enfocado en estudiar + escribir tests primero |
| Olvidar registrar prompts | Pegar cada prompt en `AI_PROCESS.md` el mismo día que se usa |
| Video aburrido leído | Practicar la explicación de EVM sin notas antes de grabar |
| Casos borde sin definir | Documentar en código y test la política de cada uno (null vs Infinity) |
| Gitflow incumplido al final | Hacer el primer PR el día 1, no acumular |

## 1.7 Decisiones que el PDF deja abiertas

Estas requieren tomar una postura propia (y documentarla en `AI_PROCESS.md`):

1. **Política para AC=0** → propongo retornar `CPI=null` y estado `"NOT_STARTED"`.
2. **Política para PV=0** → propongo `SPI=null` y estado `"NOT_PLANNED"`.
3. **Porcentajes como [0,1] o [0,100]** → propongo almacenar [0,1] en BD, exponer [0,100] en UI.
4. **Modelo de actualización del avance** → ¿historial de cortes o snapshot único? Para esta prueba: **snapshot único** (más simple, suficiente para mostrar EVM). Mencionar en el video como una decisión consciente.
5. **Autenticación** → no la piden. **No la implemento**, evito scope creep.
6. **Multi-usuario** → no la piden. Tampoco.
