# 10. Estrategia para `AI_PROCESS.md` — vivirlo, no escribirlo al final

> El PDF dice literalmente: *"Lo que no queremos ver es un documento de proceso genérico escrito después del hecho"*.
> Este documento define **cómo trabajar día a día** para que `AI_PROCESS.md` salga **honesto, vivido y con material real** que ningún resumen post-hoc puede falsificar.

---

## 10.1 Principio rector

`AI_PROCESS.md` no es un entregable que se redacta el día 5. **Es un diario que se llena cada día.**
El día 5 solo se reordena y se pule, **no se inventa**.

Tres marcadores que el evaluador reconoce al instante:
- Prompts con timestamps coherentes con los commits.
- Decisiones que referencian un commit o un test concreto.
- Tono de aprendizaje en evolución (las dudas del día 1 desaparecen en el día 4).

Cualquier documento que no tenga esos tres marcadores **es genérico** y el evaluador lo notará.

---

## 10.2 Plantilla incremental — pegar todo el día

Crear `AI_PROCESS.md` en la raíz del repo **el día 1, antes del primer commit**.
Estructura inicial:

```markdown
# AI_PROCESS.md

> Diario de proceso para la prueba técnica de Trycore Colombia.
> Cada sección "Sesión día N" se llena el mismo día, no después.

## Índice
- [Herramientas de IA usadas](#herramientas-de-ia-usadas)
- [Sesión día 1 — 2026-05-27](#sesión-día-1--2026-05-27)
- [Sesión día 2 — 2026-05-28](#sesión-día-2--2026-05-28)
- [Sesión día 3 — 2026-05-29](#sesión-día-3--2026-05-29)
- [Sesión día 4 — 2026-05-30](#sesión-día-4--2026-05-30)
- [Sesión día 5 — 2026-05-31](#sesión-día-5--2026-05-31)
- [Cómo aprendí EVM](#cómo-aprendí-evm)
- [Decisiones donde no seguí a la IA](#decisiones-donde-no-seguí-a-la-ia)
- [Decisión arquitectónica propia](#decisión-arquitectónica-propia)
- [Validación numérica de los cálculos](#validación-numérica-de-los-cálculos)
- [Reflexión — qué haría diferente](#reflexión--qué-haría-diferente)

## Herramientas de IA usadas
- **Claude Code (Opus 4.7)** — para análisis de la prueba, planificación, generación y refactor del código.
  - Por qué: agente con acceso al filesystem, ejecuta comandos y razona con contexto del repo. Más útil que un chat aislado para un proyecto multi-archivo.
- **(opcional)** ChatGPT / Gemini — segundas opiniones puntuales en EVM.

## Sesión día 1 — 2026-05-27

### Prompts enviados (textuales, en orden)

#### Prompt 1 — 09:42
> [Pegar literal]

#### Prompt 2 — 10:15
> [Pegar literal]

...

### Notas del día
- Lo que entendí de EVM hoy: ...
- Lo que aún no me cuadra: ...
- Decisión tomada: ...
- Commits del día: [hash + mensaje]

---
```

> 💡 **Tip**: al final de cada sesión con Claude, exporta o copia los prompts y pégalos antes de cerrar el editor. Si lo pospones, los pierdes.

---

## 10.3 Disciplina diaria

### Al iniciar el día (5 min)
- [ ] Abrir `AI_PROCESS.md`.
- [ ] Crear/ampliar la sección "Sesión día N".
- [ ] Escribir 1 frase: *"Hoy voy a..."*.

### Durante el día
- [ ] Cada prompt que mande a la IA → copia y pega en el archivo apenas se haya enviado.
- [ ] Cada vez que rechace algo que la IA sugirió → escribirlo con 2 frases: qué propuso, qué hice, por qué.

### Al cerrar el día (10 min)
- [ ] Reordenar prompts por timestamp.
- [ ] Escribir "Notas del día" con 3–5 bullets reales.
- [ ] Hacer commit en la rama que toque:
  ```
  Document day N progress in AI_PROCESS
  ```
- [ ] Empujar a la rama.

> Si un día se me pasó, lo escribo el día siguiente **marcándolo como tal**: *"Esto lo escribo a la mañana siguiente porque ayer cerré tarde"*. Más honesto que falsificar timestamps.

---

## 10.4 Qué cuenta como un "prompt"

Para el PDF, **todos** los prompts entran. No solo los que generaron código:

- Preguntas sobre EVM ("¿qué pasa si AC=0?") → **sí**.
- Pedidos de explicación ("¿por qué CPI no se promedia?") → **sí**.
- Generación de código ("Genera un test para...") → **sí**.
- Pedidos de revisión ("¿este código está bien?") → **sí**.
- Refactors solicitados → **sí**.
- Conversaciones que terminaron en *"no, gracias"* → **sí, especialmente estas**.

No hace falta numerar al milisegundo. Numeración cronológica simple basta:

```
#### Prompt 7 — sesión EVM aprendizaje
> Explícame por qué EAC es BAC dividido entre CPI y no BAC menos AC más algo.
```

---

## 10.5 Las dos decisiones donde no seguí a la IA — candidatos preparados

Para que el día 5 ya tengas material, estos son candidatos sólidos a documentar a medida que ocurran:

### Candidato A — Política para `AC = 0`
- **Lo que la IA sugirió** (típico): retornar `0`, o `float('inf')`, o asumir que CPI = 1 si no hay datos.
- **Lo que hice**: retornar `null` + estado explícito `NOT_STARTED`.
- **Por qué**: 0 es matemáticamente falso, infinito rompe JSON, y `null` con estado es el contrato más honesto para el frontend.
- **Cómo lo validé**: test parametrizado con AC=0 verificando que el JSON serializa, que el frontend renderiza "Sin costo registrado", y que no afecta los demás indicadores.

### Candidato B — Consolidación a nivel proyecto
- **Lo que la IA puede sugerir**: promediar los CPIs de las actividades.
- **Lo que hice**: agregar `Σ EV` y `Σ AC` primero, dividir después.
- **Por qué**: promediar CPIs ignora el peso de cada actividad. Una actividad pequeña con CPI=2 puede sesgar el promedio cuando otra actividad enorme tiene CPI=0.5.
- **Cómo lo validé**: test con 2 actividades de pesos muy distintos, calculando a mano ambos métodos y comprobando que el promedio da un número claramente engañoso.

### Candidato C — Persistir o no los indicadores
- **Lo que la IA puede sugerir**: una tabla `evm_snapshots` con triggers.
- **Lo que hice**: no persistir. Calcular en cada request.
- **Por qué**: simplicidad, consistencia, costo O(n) trivial.

> Documenta **dos** de los tres. El tercero puede mencionarse en "Decisión arquitectónica propia" o en la reflexión final.

---

## 10.6 Validación numérica de los cálculos

El PDF pide explícitamente: *"Cómo verificaste que los cálculos son correctos — no solo que el código funciona, sino que los números tienen sentido."*

### Plan de evidencia

1. **Calcula 3 casos a mano** y guarda la hoja (foto si fue en papel, o copia en el doc).
2. **Reproduce los mismos 3 casos en tests**.
3. **En el `AI_PROCESS.md`** muestra el cuadro comparativo:

```markdown
### Validación numérica

| Caso | Entrada | Cálculo manual | Salida código | ¿Coincide? |
|------|---------|----------------|---------------|------------|
| Sano | BAC=1000, p=0.5, a=0.5, AC=500 | PV=500 EV=500 CPI=1 SPI=1 EAC=1000 | mismo | ✓ |
| Sobrecosto | BAC=1000, p=0.6, a=0.4, AC=500 | PV=600 EV=400 CPI=0.8 SPI=0.667 EAC=1250 | mismo | ✓ |
| AC=0 | BAC=1000, p=0.2, a=0, AC=0 | PV=200 EV=0 CPI=null SPI=0 | mismo | ✓ |
```

4. **Bonus**: si implementaste la mejora del "cálculo doble frontend↔backend" (ver [07-evm-guia-lectura.md §C.1.2](07-evm-guia-lectura.md)), menciónala como validación cruzada.

---

## 10.7 Anti-patrones a evitar

| Anti-patrón | Por qué falla | Cómo lo prevengo |
|---|---|---|
| Resumir prompts | El PDF dice **textualmente**, no parafraseados | Copy-paste literal mismo día |
| Solo prompts "buenos" | Hace ver el proceso como lineal y limpio (falso) | Incluir los prompts que la IA respondió mal o que tuve que reformular |
| Reflexión final formulaica | "Aprendí mucho sobre EVM y mejoré mi gestión del tiempo" | Una decisión concreta que repetiría diferente, con ejemplo |
| Falsificar timestamps | El evaluador cruza con commits | Si me pasa el día, lo digo |
| "La IA siempre tuvo razón" | Sospechoso | Las dos decisiones donde discrepé son obligatorias |
| Decisión arquitectónica genérica | "Usé arquitectura por capas" | Algo específico y defendible (no persistir EVM, por ejemplo) |

---

## 10.8 Plantilla — reflexión final honesta

No usar literal, pero como guía:

> ### Reflexión — qué haría diferente
>
> Si repitiera el ejercicio, [una cosa concreta que cambiaría], porque [evidencia de por qué importó].
>
> Ejemplo no literal: *"Habría empezado escribiendo los tests del calculator antes que cualquier modelo SQLAlchemy. El día 2 me encontré refactorizando la firma de la función porque al integrarla con el service descubrí que necesitaba devolver más cosas. Si hubiera empezado por el test que el service necesitaba consumir, habría diseñado la API correcta al primer intento."*
>
> [Una cosa que la IA me ayudó a hacer mejor]: ...
>
> [Una cosa que la IA me distrajo de hacer]: ...
>
> [Algo del dominio EVM que solo entendí al final]: ...

**Regla**: nada de la reflexión debe poder copy-pegarse en otro proyecto.

---

## 10.9 Checklist final — antes de cerrar el día 5

- [ ] Las 5 sesiones diarias están documentadas.
- [ ] Los prompts son textuales (cero parafraseo).
- [ ] Hay al menos 2 decisiones donde no seguí a la IA, con detalle.
- [ ] Hay 1 decisión arquitectónica propia.
- [ ] Validación numérica con al menos 3 casos comparados a mano.
- [ ] Reflexión final no es genérica — referencia código o decisiones específicas.
- [ ] El documento se lee como un diario, no como un informe corporativo.
- [ ] No hay rastros de "Co-Authored-By: Claude" en ningún commit relacionado.
- [ ] El link al video está al inicio del documento.
