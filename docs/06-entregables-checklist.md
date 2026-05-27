# 6. Entregables — Checklist final

Los tres entregables que el PDF pide explícitamente. Esta lista debe quedar 100% marcada antes de enviar.

## 6.1 Entregable 1 — El repositorio

Ubicación: **GitHub** (público), no archivo comprimido.

- [ ] Repo público en GitHub/GitLab.
- [ ] `README.md` completo según la sección 5.7.
- [ ] Script de inicialización de BD incluido (`alembic` + `scripts/seed.py`).
- [ ] Rama `main` con código de "producción".
- [ ] Rama `develop` con código integrado.
- [ ] Al menos 6–8 ramas `feature/*` mergeadas vía PR.
- [ ] Al menos una rama `release/1.0.0` mergeada a `main` con tag.
- [ ] Mensajes de commit en imperativo, sin `wip`/`fix`/`cambios`.
- [ ] Configuración de linter (ruff + black + eslint + prettier) en el repo.
- [ ] CI básico (opcional pero recomendable): GitHub Actions que corra `pytest` y linters en cada PR.
- [ ] Swagger accesible en `/api-docs` cuando la app está corriendo.
- [ ] Cobertura ≥80% en capa de servicios.
- [ ] `docker-compose.yml` levanta todo con un solo comando.
- [ ] Variables de entorno documentadas en `.env.example`.
- [ ] `AI_PROCESS.md` en la raíz.
- [ ] Carpeta `docs/` (esta) o equivalente.

### Cómo se verifica
```bash
git clone <repo>
cd <repo>
docker compose up
# En otra terminal:
curl http://localhost:8000/api-docs    # Swagger
open http://localhost:5173             # Dashboard
```

## 6.2 Entregable 2 — `AI_PROCESS.md`

> *"Este documento es tan importante para nosotros como el código."*

### Secciones obligatorias

1. **Herramientas de IA usadas y por qué**
   - [ ] Lista de herramientas (Claude, ChatGPT, Copilot, etc.).
   - [ ] Una razón concreta por cada elección.

2. **Todos los prompts enviados, textualmente, en orden cronológico**
   - [ ] Sin parafrasear, sin resumir.
   - [ ] Marcas temporales o numeración cronológica.
   - [ ] Si fueron muchos, agruparlos por sesión pero mantener el orden interno.

3. **Cómo aprendí EVM**
   - [ ] Qué preguntas hice específicamente para entender (no para generar código).
   - [ ] Cómo validé que entendí (ej. calcular ejemplo a mano y comparar con cálculo IA).
   - [ ] Evidencia de la comprensión: explicación corta en mis palabras.

4. **Dos decisiones donde NO seguí a la IA**
   - [ ] Decisión 1: qué propuso la IA, qué hice yo, por qué.
   - [ ] Decisión 2: ídem.
   - **Candidatos** para esta sección (preparados en docs):
     - Política para `AC = 0` (la IA tiende a sugerir devolver `0` o `Infinity`; mi propuesta: `null` + estado `NOT_STARTED`).
     - Consolidación a nivel proyecto (la IA puede sugerir promediar índices; correcto es agregar magnitudes y luego dividir).
     - No persistir indicadores (la IA puede sugerir tabla `evm_snapshots`; yo calculo on-demand).

5. **Cómo verifiqué que los cálculos son correctos**
   - [ ] Mostrar al menos 3 ejemplos numéricos calculados a mano.
   - [ ] Comparar contra la salida del código.
   - [ ] Mostrar el caso borde resuelto y argumentado.

6. **Una decisión arquitectónica propia**
   - [ ] Identificar una decisión que tomé sin sugerencia de IA.
   - **Candidatos**:
     - **EVM como capa de dominio pura** (`app/domain/evm.py`) sin importar nada del proyecto — ver [ADR-0003](../adr/0003-evm-como-dominio-puro.md).
     - **Repositorios como `Protocol` con inversión de dependencias** — services dependen del contrato, no de SQLAlchemy. Ver [ADR-0004](../adr/0004-repositories-como-protocol.md).
     - **Manejo transaccional concentrado en services** — ver [ADR-0005](../adr/0005-transacciones-en-servicios.md).

7. **Reflexión honesta — qué haría diferente**
   - [ ] No formulaico. Algo real que aprendí.
   - **Ideas candidato** (no usar literalmente; escribir lo que de hecho pase):
     - Habría empezado el día 1 escribiendo los tests del calculator antes que cualquier modelo.
     - Habría dedicado menos tiempo al pulido visual del frontend.
     - Habría revisado en mayor detalle la diferencia entre EVM clásico y métodos alternativos (ej. EAC con CPI×SPI).

### Anti-patrones a evitar (el PDF los menciona)

- ❌ Documento genérico escrito después del hecho.
- ❌ Prompts parafraseados o resumidos.
- ❌ Reflexión vacía o aduladora.

### Disciplina diaria

- Al final de cada día: pegar prompts del día en una sección "Sesión día N" del documento.
- No esperar al día 5 para escribirlo — sería deshonesto y se nota.

## 6.3 Entregable 3 — El video

### Especificaciones

- [ ] Duración: **≤ 10 minutos**.
- [ ] Grabación de pantalla con audio.
- [ ] **Sin edición elaborada**: cortes mínimos, sin música, sin transiciones.
- [ ] Plataforma sugerida: Loom (no listado) o YouTube (no listado).

### Contenido obligatorio (orden sugerido)

1. **Explicación de EVM en propias palabras** (≈ 2.5 min)
   - Hablar como si se lo explicara a un colega que nunca lo escuchó.
   - No leer la pantalla.
   - Mencionar las 4 entradas, las 2 magnitudes base (PV, EV), las varianzas, los índices y las proyecciones.
   - Un ejemplo numérico hablado.

2. **Arquitectura de la solución** (≈ 1.5 min)
   - Dibujar o mostrar diagrama: capas, modelo de datos, separación.
   - Mencionar la decisión arquitectónica propia y por qué.

3. **Decisión técnica difícil** (≈ 1.5 min)
   - Una decisión real que costó tomar.
   - **Candidato fuerte**: la política para AC=0 y por qué `null` es mejor que `Infinity`.
   - Otra opción: consolidación correcta a nivel proyecto.

4. **Demo del sistema** (≈ 3 min)
   - Mínimo: 1 proyecto + 3 actividades (el PDF lo exige).
   - Mostrar:
     - Crear proyecto.
     - Crear 3 actividades con valores diferentes (sano, sobrecosto, atrasado).
     - Ver indicadores calculados, gráfica, semáforo.
     - Editar una actividad y ver indicadores actualizarse.

5. **Recorrido por `AI_PROCESS.md`** (≈ 1.5 min)
   - Mostrar cómo uso la IA.
   - Detenerse en una decisión donde no seguí lo sugerido.

### Lista de chequeo previa a grabar

- [ ] Cierro todas las apps no necesarias (notificaciones).
- [ ] Pongo el navegador en pantalla completa.
- [ ] Tengo un proyecto con 3 actividades **ya creado** en la BD (pero no las muestro al inicio — uso el seed o creo en vivo).
- [ ] Hago 1 ensayo completo sin grabar.
- [ ] Reviso que el audio se oye bien.
- [ ] Tengo el guion en bullets, no en oraciones completas.

### Anti-patrones a evitar (el PDF los menciona)

- ❌ Leer en lugar de explicar.
- ❌ Edición que oculta torpeza.
- ❌ Hablar desde scripts memorizados.

## 6.4 Verificación final — 1 hora antes de enviar

- [ ] Repo público accesible sin login.
- [ ] README arranca el proyecto sin pasos faltantes (probado en máquina/carpeta limpia).
- [ ] `AI_PROCESS.md` en la raíz, no en una subcarpeta.
- [ ] Video accesible sin login (link público no listado).
- [ ] Email de respuesta con los tres enlaces:
  - Repo URL.
  - Video URL.
  - Confirmación de recepción del PDF original (lo pidieron explícitamente).

## 6.5 Lo que no van a evaluar (no perder tiempo)

- Diseño visual elaborado.
- Autenticación / autorización.
- Multi-usuario.
- Despliegue a la nube.
- Internacionalización.
- Pruebas E2E con Cypress/Playwright.
- Performance / observabilidad.
- Mobile responsive más allá de que sea legible.

Cualquier minuto invertido aquí es un minuto restado a lo que sí evalúan.
