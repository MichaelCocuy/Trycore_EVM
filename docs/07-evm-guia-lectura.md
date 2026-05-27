# 7. Earned Value Management — Guía de lectura

> Documento pensado para que **tú** leas y termines entendiendo EVM tan bien como para explicarlo en el video sin notas. Después relaciona cada concepto con lo que estás construyendo y propone mejoras concretas para superar lo esperado por la prueba.

---

## Parte A — EVM contado en orden lógico

### A.1 ¿Por qué existe EVM?

Imagina que diriges una obra. El cliente te pregunta: *"¿cómo va el proyecto?"*. Tienes dos datos a mano:

- Llevas gastado **600 millones** de los **1.000 millones** presupuestados → 60% del dinero quemado.
- El cronograma dice que hoy deberías ir por la mitad.

**¿Vas bien o mal?** No puedes responder. Te falta el dato clave: **cuánto trabajo real has hecho**.

- Si has terminado el 70% de la obra → vas bárbaro: gastaste 60% para producir valor por 70%.
- Si has terminado solo el 40% → vas pésimo: gastaste 60% del dinero por apenas 40% del trabajo.

EVM es el método que **cruza esos tres datos** (presupuesto, gasto real, avance real) y los traduce en métricas que te dicen, con un solo número, si vas bien o mal.

### A.2 Las 4 variables de entrada

Cada actividad (tarea, paquete de trabajo) tiene cuatro datos:

| Variable | Significado en lenguaje humano |
|---|---|
| **BAC** (Budget At Completion) | El presupuesto que asignaste para esta actividad cuando empezó el proyecto. Es un número fijo. |
| **% planificado** | Según tu cronograma, qué fracción de esta actividad *debería* estar terminada hoy. |
| **% real** | Según tu medición sobre el terreno, qué fracción *está* terminada hoy. |
| **AC** (Actual Cost) | Cuánto dinero te has gastado realmente en esta actividad hasta hoy. |

Con eso EVM construye todo lo demás.

### A.3 El truco mental clave: "valorar el avance en dinero"

Si has hecho el 40% de una actividad cuyo BAC era 1000, EVM dice:

> *"Has 'ganado' 400 unidades de valor."*

No 400 horas, no 400 tareas — **400 unidades de dinero del presupuesto original**.

Esto se llama **Earned Value (EV)** y es la clave de todo. EV es el avance medido en la misma unidad que el dinero gastado, lo que permite **compararlos directamente**.

Fórmula:
```
EV = % real × BAC
```

Del mismo modo, EVM construye un "valor planeado":

```
PV = % planificado × BAC
```

PV te dice cuánto valor *deberías* tener generado hoy según el plan.

> 💡 **Si entiendes PV y EV, ya entiendes el 80% de EVM.** El resto son comparaciones.

### A.4 Las 3 comparaciones que importan

Tienes tres números monetarios sobre la misma actividad:

```
PV = valor que debería haber generado hoy
EV = valor que realmente he generado hoy
AC = dinero que realmente he gastado hoy
```

Las comparaciones útiles son:

#### Comparación 1 — EV vs PV (¿Cronograma?)

¿Has hecho lo que tocaba?

- **SV = EV − PV** → diferencia absoluta. Si es negativa, vas atrasado.
- **SPI = EV / PV** → ratio. Si es <1, vas atrasado.

#### Comparación 2 — EV vs AC (¿Costo?)

¿Lo que has producido vale lo que te costó?

- **CV = EV − AC** → diferencia. Negativa = sobrecosto.
- **CPI = EV / AC** → ratio. <1 = ineficiente, gastas más de lo que produces.

#### Comparación 3 — Proyección al final

Si sigues con el mismo nivel de eficiencia (CPI actual), ¿cuánto te costará terminar?

- **EAC = BAC / CPI** → si tu CPI es 0.8, el proyecto te costará 25% más de lo presupuestado.
- **VAC = BAC − EAC** → diferencia esperada al final. Negativa = sobrecosto final.

### A.5 Reglas para no confundirte

| Confusión típica | Aclaración |
|---|---|
| "CV y CPI son lo mismo" | No. CV es diferencia (en dinero). CPI es ratio (comparable entre proyectos). |
| "EV es horas trabajadas" | No. EV es **dinero**: presupuesto que se ha "ganado" según el avance. |
| "Si avancé 50% es buena señal" | Solo si el plan decía que hoy debías ir en 50%. Si el plan decía 60%, vas atrasado. |
| "CPI alto es siempre bueno" | Normalmente sí. Pero un CPI muy alto puede indicar que estás subestimando el alcance (haces poco con el dinero, pero porque mides mal el avance). |
| "Promedio los CPI de las actividades" | **Error**. Para el CPI del proyecto: suma todos los EV, suma todos los AC, divide. |

### A.6 Los 4 escenarios canónicos

| CPI | SPI | Lectura |
|---|---|---|
| > 1 | > 1 | Eficiente y adelantado — ideal |
| > 1 | < 1 | Eficiente pero atrasado — quizá hay actividades sin iniciar |
| < 1 | > 1 | Adelantado pero sobrecosto — corriendo rápido, gastando demasiado |
| < 1 | < 1 | Sobrecosto y atrasado — crítico |

En el video puedes dibujar esta matriz 2×2 en 30 segundos y queda como anillo al dedo.

### A.7 Casos borde — qué pasa cuando los números se rompen

| Situación | Por qué pasa | Qué hacemos en este proyecto |
|---|---|---|
| `AC = 0` | Actividad sin costo aún (recién creada) | CPI no se puede calcular (división por cero). Decidimos retornar `null` y estado `NOT_STARTED`. |
| `PV = 0` | `% planificado = 0` o `BAC = 0` | SPI no se puede calcular. `null` + `NOT_PLANNED`. |
| `EV = 0, AC > 0` | Gastaste pero no avanzaste | CPI = 0 (sí calculable), estado `OVER_BUDGET`. |
| Proyecto sin actividades | Recién creado | Todos los consolidados a `null`, estado `NO_ACTIVITIES`. |

Estos casos son los que el PDF te pide testear explícitamente. La política la inventamos nosotros — el PMI no dicta qué retornar en estos casos.

---

## Parte B — Cómo EVM se mapea a este proyecto

### B.1 Tabla de correspondencia

| Concepto EVM | Dónde vive en el código |
|---|---|
| Actividad | Tabla `activities` con `bac`, `planned_percent`, `actual_percent`, `actual_cost` |
| BAC | Columna `bac` en `activities` |
| % planificado | Columna `planned_percent` (decimal entre 0 y 1) |
| % real | Columna `actual_percent` (decimal entre 0 y 1) |
| AC | Columna `actual_cost` |
| Cálculo de PV, EV, CV, SV, CPI, SPI, EAC, VAC | Función pura `app/domain/evm.calculate()` |
| Consolidación a nivel proyecto | Función `app/domain/evm.consolidate()` (agrega y luego divide) |
| Interpretación textual (CPI/SPI status) | Enums `CostStatus` / `ScheduleStatus` en `app/domain/status.py` |
| Visualización por actividad | Tabla del frontend + gráfica de barras PV/EV/AC |
| Visualización consolidada | Fila de KPI cards arriba del detalle del proyecto |
| Indicación visual semafórica | Componente `StatusBadge` con paleta verde/ámbar/rojo |

### B.2 Flujo de datos end-to-end

```
1. Usuario crea actividad en UI →
2. Frontend valida con Zod (mismos rangos que backend) →
3. POST /api/v1/projects/{id}/activities →
4. FastAPI valida con Pydantic →
5. ActivityService.create() guarda vía repository →
6. ActivityService llama domain.evm.calculate() con los inputs →
7. Devuelve ActivityResponse con bloque "evm" calculado →
8. React Query invalida la query del proyecto →
9. La tabla y la gráfica se refrescan con los nuevos indicadores →
10. Si CPI/SPI cambiaron de estado, el color del badge cambia.
```

Tiempo objetivo de la operación completa: **<300 ms percibidos**.

### B.3 Decisiones de diseño y su raíz EVM

| Decisión | Raíz en EVM | Por qué la tomamos |
|---|---|---|
| No persistir indicadores | EVM es derivado: 4 inputs → 8 outputs | Cualquier cambio en inputs requiere recalcular todo. Persistir crea ventanas de inconsistencia. |
| `NUMERIC` no `FLOAT` en BD | EVM es financiero | Errores de coma flotante en CPI/EAC se acumulan con muchas actividades. |
| Porcentajes en `[0, 1]` en BD | Convención matemática | Evita errores de unidad (¿0.5 es 50% o 0.5%?). UI los multiplica por 100 para mostrar. |
| Consolidación = agregar y dividir | Principio EVM | Promediar CPIs da números sin sentido cuando las actividades tienen pesos distintos. |
| AC=0 → CPI=null | EVM no define el caso | Devolver 0 o `Infinity` confunde al usuario. `null` + estado explícito es honesto. |
| Umbrales de color: 1.0 y 0.9 | EVM define <1/>1 | Introducir zona "atención" (0.9–1.0) le da matiz al líder de proyecto, no solo binario. |

---

## Parte C — Cómo superar lo esperado por la prueba

Mejoras concretas, ordenadas de **mayor impacto / menor costo** a mayor costo. Implementar 2–3 te sube la nota visiblemente; si tienes tiempo, encadénalas.

### C.1 Impacto alto, costo bajo (recomendadas)

#### 1. Preview EVM en vivo dentro del modal de actividad
**Qué**: mientras el usuario escribe BAC, %, AC en el formulario, un panel lateral muestra los 8 indicadores calculados en tiempo real (en el cliente, replicando la fórmula).
**Por qué impresiona**: demuestra que el dominio se entiende tan bien que se puede recalcular sin backend. El usuario ve el impacto antes de guardar.
**Costo**: medio día. Reusa la misma lógica de `app/domain/evm.py` portada a TypeScript en `web/src/lib/evm.ts`.

#### 2. Doble cálculo de validación (frontend ↔ backend)
**Qué**: tras guardar, el frontend compara la respuesta del backend con su cálculo local. Si difieren más allá de tolerancia, muestra un warning.
**Por qué impresiona**: muestra rigor en la consistencia del dominio. Es exactamente el tipo de cosa que muestra que entiendes lo que construyes.
**Costo**: pocas horas. El cálculo local ya existe del punto anterior.

#### 3. Matriz 2×2 de salud (CPI vs SPI) en el dashboard
**Qué**: una visualización adicional: scatter plot con CPI en X, SPI en Y, cada actividad como un punto. El cuadrante donde cae dice el estado.
**Por qué impresiona**: comunica el concepto EVM de forma elegante; en el video la usas para explicar los 4 escenarios canónicos en 30 segundos.
**Costo**: 2–3 horas con Recharts.

#### 4. Tendencia histórica del CPI/SPI (mini-modelo de cortes)
**Qué**: una nueva tabla `evm_snapshots(project_id, taken_at, cpi, spi, ev, ac, pv, bac)` que captura el estado consolidado del proyecto cada vez que se edita una actividad (o vía cron).
Una mini-gráfica de línea muestra cómo evolucionó CPI/SPI en el tiempo.
**Por qué impresiona**: aborda directamente algo que en la prueba quedó implícito (*"avance en tiempo real"*) — el tiempo aquí significa series temporales.
**Costo**: medio día. Pero ojo, contradice tu decisión arquitectónica de "no persistir EVM". Si la haces, ajusta la narrativa: persistimos *snapshots históricos*, no el EVM "actual".

#### 5. Endpoint `GET /api/v1/projects/{id}/evm` separado
**Qué**: además de devolver EVM dentro de los responses de actividades, exponer un endpoint dedicado al snapshot consolidado.
**Por qué impresiona**: contrato más limpio, separa la *consulta de estado del proyecto* (decisión gerencial) de la *gestión de actividades* (CRUD operativo).
**Costo**: 1 hora. Ya está en el plan como "opcional".

### C.2 Impacto alto, costo medio

#### 6. Exportación a CSV/PDF
**Qué**: un botón "Exportar reporte" en la vista de proyecto que descarga un CSV con todas las actividades + indicadores, o un PDF con la vista renderizada.
**Por qué impresiona**: cierra el ciclo desde la perspectiva del líder de proyecto (puede llevar el informe a una reunión).
**Costo**: CSV es 1 hora. PDF con `html2canvas + jsPDF` es 3–4 horas y puede dar problemas de fuentes.

#### 7. Filtro / agrupación de actividades
**Qué**: filtrar la tabla por estado (`OVER_BUDGET`, `BEHIND_SCHEDULE`, etc.), ordenar por CPI/SPI ascendente para ver primero las problemáticas.
**Por qué impresiona**: UX real — un gerente con 50 actividades necesita esto.
**Costo**: 2 horas.

#### 8. Test de propiedad (property-based testing)
**Qué**: usar `hypothesis` para generar miles de combinaciones de inputs y verificar invariantes EVM:
- `PV ≥ 0`, `EV ≥ 0`.
- Si `AC > 0` → `CPI` debe ser finito.
- `consolidate(activities)` con una sola actividad debe igualar `calculate()` directo.
- `CV = EV - AC` siempre.

**Por qué impresiona**: nivel senior. Demuestra entendimiento profundo del dominio, no solo cobertura.
**Costo**: 2–3 horas para escribir 5–6 properties.

### C.3 Impacto medio, costo bajo (extras que rinden)

#### 9. CI con GitHub Actions
**Qué**: workflow que en cada PR a `develop`:
- Corre `ruff`, `black --check`, `pytest --cov`, `eslint`, `vitest`.
- Sube el coverage XML como artifact.
- Comenta en el PR si la cobertura baja.

**Por qué impresiona**: madurez profesional. Aunque trabaje solo, el CI muestra disciplina.
**Costo**: 2 horas para hacerlo bien.

#### 10. Healthcheck endpoint sólido
**Qué**: `/health` no solo responde 200, sino que también verifica conexión a Postgres y devuelve versión.
**Por qué impresiona**: detalle de producción.
**Costo**: 30 min.

#### 11. Manejo de errores estandarizado (RFC 7807 — Problem Details)
**Qué**: todos los errores de la API siguen el esquema RFC 7807 (`type`, `title`, `status`, `detail`, `instance`).
**Por qué impresiona**: contrato API maduro.
**Costo**: 1–2 horas.

#### 12. Telemetría mínima con OpenTelemetry
**Qué**: instrumentar FastAPI con traces básicos. No necesita exporter — solo dejar las hooks listas.
**Por qué impresiona**: muestra que piensas en observabilidad. Quizá demasiado para 5 días, mencionar en `AI_PROCESS.md` como "lo dejé fuera por scope" es igual de bueno.
**Costo**: 2 horas; **no recomendado** dentro del plazo.

### C.4 Lo que **no** recomiendo intentar

| Idea | Por qué descartarla |
|---|---|
| Autenticación / multi-usuario | No lo piden, scope creep grande |
| Despliegue a la nube | No lo piden, el plazo es ajustado |
| WebSockets para "tiempo real" real | El polling/refetch de React Query simula "real-time" de forma suficiente |
| Internacionalización | El PDF está en español, no se evalúa |
| Mobile app nativa | Responsive web cumple |
| Modelo predictivo de EAC con ML | Tentador, pero el PDF pide la fórmula clásica |

### C.5 Mi recomendación de combinación

Si quieres **3 mejoras para ir más allá** sin reventar el cronograma:

1. **Preview EVM en vivo en el modal** (sección C.1.1).
2. **Matriz 2×2 CPI vs SPI** (sección C.1.3).
3. **CI con GitHub Actions** (sección C.3.9).

Total: ~1 día de trabajo agregado, todas mostrables en el video, todas dicen *"este candidato entiende lo que está construyendo"*.

---

## Parte D — Ejercicios de autoevaluación

Antes del video, deberías poder responder estas en voz alta sin pausa:

1. ¿Por qué EV se mide en dinero y no en horas?
2. ¿Qué significa CPI = 0.8?
3. Si una actividad tiene `BAC=1000, %plan=50%, %real=40%, AC=500`, ¿cuáles son sus 8 indicadores?
4. ¿Por qué no puedo promediar los CPIs de las actividades para obtener el del proyecto?
5. Si un proyecto tiene `CPI=1.2` y `SPI=0.7`, ¿qué le dirías al líder del proyecto?
6. ¿Qué decidiste hacer cuando `AC=0` y por qué?
7. ¿Por qué decidiste no persistir los indicadores?

Si te trabas en alguna, vuelve a la sección correspondiente. **No grabes el video hasta que respondas las 7 sin notas.**
