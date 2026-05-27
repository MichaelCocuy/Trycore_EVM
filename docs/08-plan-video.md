# 8. Plan del video — Guion estructurado

> **Duración objetivo: 9:30**, dejando margen sobre los 10 min máximos.
> **Formato: bullet points, NO script palabra por palabra.** El PDF lo dice expresamente: *"un video donde el candidato lee en lugar de explicar"* es anti-patrón.

---

## Antes de grabar — checklist

- [ ] Cerré Slack, correo, todas las apps con notificaciones.
- [ ] Navegador en pantalla completa, una sola pestaña.
- [ ] **Datos demo cargados** vía `docker compose up` (proyecto + 3 actividades del seed).
- [ ] Tengo abiertos en pestañas: GitHub repo, dashboard, Swagger, SonarQube, VS Code con `AI_PROCESS.md`.
- [ ] Probé el audio (los 30 primeros segundos en una grabación de prueba).
- [ ] Tengo agua al lado, no en cámara.
- [ ] **Hice un ensayo completo sin grabar**. Si me trabé en el ensayo, repaso esa sección.

---

## Estructura general (9:30 totales)

| Bloque | Tiempo | Acumulado | Modo |
|---|---|---|---|
| 1. Hola + qué construí (1 línea) | 0:30 | 0:30 | Cámara en VS Code o pantalla del dashboard |
| 2. **Qué es EVM** (en mis palabras) | 2:30 | 3:00 | Pizarra (o notepad simple) — dibujo |
| 3. Arquitectura de la solución | 1:30 | 4:30 | Diagrama o tour del repo |
| 4. Decisión técnica difícil | 1:30 | 6:00 | Código en pantalla |
| 5. Demo del sistema | 2:30 | 8:30 | Dashboard en vivo |
| 6. Tour por `AI_PROCESS.md` | 1:00 | 9:30 | Editor con el archivo |

---

## Bloque 1 — Apertura (0:30)

**Objetivo**: contextualizar en 3 oraciones. **No leer.**

Talking points:
- "Soy [nombre], esta es mi prueba técnica para Trycore."
- "Lo que construí: una app fullstack para gestionar proyectos con cálculo automático de indicadores EVM."
- "En los próximos 9 minutos: te explico qué es EVM en mis propias palabras, te muestro la arquitectura, una decisión que me costó tomar, una demo, y cómo trabajé con IA."

**Anti-patrón a evitar**: empezar leyendo el README o el PDF de la prueba.

---

## Bloque 2 — Qué es EVM (2:30) — el más importante

**Objetivo**: que un colega que nunca lo escuchó entienda EVM al terminar.

**Modo**: dibujar en pantalla. Yo recomiendo:
- Abrir un editor de texto plano o una pizarra virtual (excalidraw, draw.io).
- Ir dibujando mientras explicas — la mano dibujando da ritmo natural y evita que parezca leído.

### Estructura narrativa (~2:30)

#### 2.1 El problema que resuelve (0:30)
- "Imagínate un líder de proyecto. Le preguntan: ¿vas bien o mal?"
- "Sabe cuánto plata ha gastado. Sabe cuánto cronograma ha quemado. Eso no le sirve."
- "Le falta saber: **¿cuánto trabajo real ha producido?** Y comparar las tres cosas."

#### 2.2 Las 4 entradas (0:30)
Mientras hablas, las escribes en pantalla:
```
BAC = presupuesto total de la actividad
% planificado = cuánto debías llevar hecho hoy
% real = cuánto llevas hecho hoy
AC = cuánto has gastado realmente hoy
```
- "Solo cuatro datos por actividad. Lo demás se calcula."

#### 2.3 El truco mental (0:45) — el momento clave
- "El truco está en valorar el avance en dinero. Si hiciste 40% de algo que vale 1000, has 'ganado' 400 de valor."
- "A eso se llama **Earned Value, EV**."
- "Del mismo modo, lo que *deberías* haber producido es el **Planned Value, PV**."
- Escribes en pantalla:
```
EV = % real × BAC      ← lo que has ganado
PV = % planificado × BAC   ← lo que debías ganar
AC = lo que has gastado
```
- "Y ahora tienes tres números en la misma moneda. Comparables."

#### 2.4 Las dos comparaciones que importan (0:30)
- "Cronograma: comparas EV con PV. Si EV < PV, vas atrasado. Esto da SV (diferencia) y SPI (ratio)."
- "Costo: comparas EV con AC. Si EV < AC, gastaste más de lo que produjiste. Esto da CV y CPI."
- Escribes:
```
CPI = EV / AC   →  >1 = eficiente, <1 = sobrecosto
SPI = EV / PV   →  >1 = adelantado, <1 = atrasado
```

#### 2.5 Cierra con un ejemplo (0:15)
- "Si tengo CPI = 0.8 y SPI = 0.7, estoy gastando un 25% más de lo que produzco y voy a un 70% del ritmo planeado. **Eso es lo que el dashboard te dice de un vistazo.**"

**Anti-patrón a evitar**: recitar las 8 fórmulas en orden. Solo PV, EV, CPI, SPI son las que vale la pena nombrar — las otras se ven en la demo.

---

## Bloque 3 — Arquitectura (1:30)

**Objetivo**: que entiendan la estructura del sistema sin entrar en detalles del código.

### Estructura narrativa

#### 3.1 Diagrama de alto nivel (0:30)
- Mostrar el diagrama de [03-arquitectura.md §3.1](03-arquitectura.md) (o dibujarlo).
- "React → FastAPI → Postgres. Todo dockerizado, un solo `docker compose up` levanta todo."

#### 3.2 Capas del backend (0:30)
Abrir el árbol de carpetas del repo:
```
app/
├── api/v1/           ← routers, solo orquestación
├── schemas/          ← DTOs Pydantic
├── services/         ← casos de uso, manejan transacción
├── domain/           ← ★ EVM puro (sin BD, sin FastAPI)
├── repositories/
│   ├── protocols.py  ← contratos (Protocol)
│   └── sqlalchemy/   ← implementación
└── models/           ← entidades SQLAlchemy
```
- "Tres decisiones que defiendo: (1) **`domain/` no importa nada del proyecto** — EVM puro sobre Decimal, testeable en milisegundos. (2) **`repositories/` separa Protocol e implementación** — los services dependen del contrato, no de SQLAlchemy, los testeo con un `InMemoryRepository` sin BD. (3) **Las transacciones las maneja el service**, no el repository — punto único de control por caso de uso."

#### 3.3 Decisión arquitectónica propia (0:30)
- "Tomé una decisión que no me sugirió la IA: **no persistir los indicadores EVM**, calcularlos en cada request."
- "¿Por qué? Los inputs cambian seguido. Si persisto, tengo ventanas de inconsistencia. Y el cálculo es O(n) con n actividades, n nunca va a ser grande."
- "El día que cambie una fórmula o una política de borde, no necesito migrar nada."

---

## Bloque 4 — Decisión técnica difícil (1:30)

**Objetivo**: mostrar pensamiento crítico. Es lo que más impresiona al evaluador.

**Recomendación**: usar la política para **`AC = 0`** porque cubre varias dimensiones (matemática, UX, contrato API).

### Estructura narrativa

#### 4.1 Plantea el problema (0:30)
- Abrir `tests/unit/domain/test_evm.py`, mostrar el test del caso `AC=0`.
- "Cuando una actividad recién se crea, su costo real es cero. La fórmula del CPI es EV / AC. División por cero."
- "La IA me sugirió retornar `0` o `float('inf')`. Pensé en ambas opciones y rechacé las dos."

#### 4.2 Discute los trade-offs (0:30)
- "Si devuelvo 0: matemáticamente es falso, y en el frontend el badge mostraría rojo crítico cuando en realidad la actividad ni siquiera empezó."
- "Si devuelvo infinito: el JSON se rompe (NaN/Infinity no son JSON válido) y obligo al frontend a parsear como string."
- "Lo que hice: retornar `null` y agregar un estado explícito `NOT_STARTED`."

#### 4.3 Muestra el código (0:30)
- Abrir `app/domain/evm.py`, scroll a la función relevante.
- "Aquí ves: si AC es cero, CPI es None, status es NOT_STARTED, mensaje 'Sin costo registrado'."
- Mostrar el test correspondiente.
- "El test verifica los valores exactos, no que 'retorna algo'. Eso lo dice el PDF expresamente."

---

## Bloque 5 — Demo del sistema (2:30)

**Objetivo**: ver el sistema funcionando con datos reales, mostrando que la información se entiende de un vistazo.

**Preparación**: tener el seed cargado con 3 actividades de tipos diferentes (sana, sobrecosto, atrasada).

### Estructura narrativa

#### 5.1 Vista lista de proyectos (0:20)
- Abrir `http://localhost:5173`.
- "Acá veo todos mis proyectos. Cada uno con su mini-KPI y color de estado. El que está rojo, ya sé que va mal antes de entrar."

#### 5.2 Detalle del proyecto (0:40)
- Click en el proyecto demo.
- Recorrer con el mouse: KPI cards arriba, gráfica de barras, tabla.
- "Acá veo los 8 indicadores consolidados. El badge rojo me dice que estoy sobre presupuesto. La gráfica compara PV, EV y AC por actividad."
- Apuntar a una fila con borde rojo: "esta actividad es la que más impacta."

#### 5.3 Crear actividad nueva (0:40)
- Click "Nueva actividad" → modal.
- Mostrar el **preview EVM en vivo** (si se implementó) mientras se escribe.
- "Mira esto: a medida que escribo BAC y los porcentajes, los indicadores se calculan en el cliente. Esto demuestra que la fórmula es la misma del backend — son cálculos puros, los puedo correr en cualquier capa."
- Guardar. Ver la tabla actualizarse instantáneamente.

#### 5.4 Editar actividad y ver cambio de estado (0:30)
- Editar el `actual_percent` de una actividad: subirlo.
- "Cuando aumenta el avance real, el EV crece, el CPI mejora, y el color del badge cambia. Todo sin recargar la página."

#### 5.5 Responsive + modo oscuro (0:20)
- Toggle de tema (claro → oscuro).
- Abrir DevTools, modo responsive, cambiar a vista móvil.
- "La app funciona en móvil. La tabla se convierte en cards apiladas, la gráfica se ajusta."

---

## Bloque 6 — Tour por `AI_PROCESS.md` (1:00)

**Objetivo**: mostrar que usé la IA para pensar, no para reemplazar pensamiento.

### Estructura narrativa

#### 6.1 Apertura (0:15)
- Abrir el archivo en VS Code.
- "Este documento tiene cada prompt que mandé, en orden, sin parafrasear."

#### 6.2 Scroll por las secciones (0:30)
- Mostrar la sección "Cómo aprendí EVM": "le pedí explicaciones, ejemplos, calculé a mano, comparé."
- Scroll a "Decisiones donde no seguí a la IA": "la IA me sugirió promediar los CPIs para el consolidado. Está mal — hay que agregar EV y AC primero. Acá lo documento."
- "Otra: la IA me propuso retornar Infinity en el caso AC=0. La rechacé. Acá está el porqué."

#### 6.3 Reflexión (0:15)
- Scroll a la última sección.
- "Si repitiera el ejercicio, [cita literal de lo que escribí]. Esto es honesto, no es relleno."

---

## Cierre — Lo que NO debo hacer

| ❌ Anti-patrón | Por qué |
|---|---|
| Leer el README al aire | El PDF lo penaliza expresamente |
| Mencionar las 8 fórmulas seguidas | Aburre y suena memorizado |
| Mostrar mucho código línea por línea | El video es para razonamiento, no para code review |
| Disculparme por bugs menores | Suma inseguridad sin ganar nada |
| Hablar de lo que no implementé como excusa | Si lo descarté con razón, lo defiendo (1 frase) y sigo |
| Edición elaborada con cortes | El PDF dice "sin edición elaborada" |
| Música de fondo | Ruido innecesario |

---

## Cierre — Frases gancho que puedes usar (sin leer literal)

> Internalízalas, no las leas. Son ejemplos de cómo formular ideas; reformula cada una con tus palabras.

- "EVM en una frase: cruza tres datos — presupuesto, gasto y avance real — para responder si vas bien o mal."
- "El indicador que más uso mentalmente es CPI: dinero producido por peso gastado."
- "La decisión que más me costó fue [...]: la IA me sugería X, lo rechacé porque [...]."
- "Lo que más me sorprendió aprendiendo EVM es [...]."
- "Si tuviera otra semana, le agregaría [...]."

---

## Si algo sale mal mientras grabas

| Situación | Qué hacer |
|---|---|
| Me trabo en una palabra | Pausa, respira, retoma desde la oración previa. No corto. |
| Me equivoco en una fórmula | Lo corrijo en voz alta: *"corrijo: CPI es EV sobre AC, lo dije al revés"*. Suma autenticidad. |
| El sistema falla | Si es algo recuperable en 5 seg: lo arreglo en cámara. Si no: corto, lo arreglo, vuelvo a grabar el bloque. |
| El tiempo se me va | A los 8:00 saltar lo que sea más sacrificable (suele ser el Bloque 6). |
| No me gustó la toma final | Re-grabar al día siguiente con cabeza fresca. No publicar si no estoy conforme. |

---

## Después de grabar

- [ ] Revisar el video completo de principio a fin.
- [ ] Validar audio claro en todos los bloques.
- [ ] Si lo subo a Loom: configurar privacidad "anyone with the link".
- [ ] Si lo subo a YouTube: privacidad "no listado".
- [ ] Probar el link desde una ventana incógnito.
- [ ] Agregar el link a `AI_PROCESS.md` y al README.
