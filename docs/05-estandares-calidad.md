# 5. Estándares de calidad y workflow

Este documento operacionaliza los requisitos no funcionales del PDF más las aclaraciones del usuario: **SonarQube en Docker**, **tests unitarios prioritarios**, **Gitflow estricto sin co-author de Claude**.

## 5.1 Estrategia de testing

### Postura
El usuario priorizó tests **unitarios** por velocidad. El PDF exige **un test de integración por endpoint**. Resolución:

| Tipo | Volumen | Velocidad | Stack | Cobertura objetivo |
|---|---|---|---|---|
| **Unitarios — dominio EVM** | Alta (20–40 tests parametrizados) | <50 ms total | `pytest` puro, sin BD, sin FastAPI | ≥95% en `app/domain/` |
| **Unitarios — services** | Media (1 por método público) | <500 ms total | `pytest` con `InMemoryRepository` que implementa el Protocol | ≥85% en `app/services/` |
| **Integración — endpoints** | Baja (1 caso feliz + 1 error por endpoint) | <2 s total | `TestClient` de FastAPI + SQLite en memoria | Verifica contrato, no cobertura |
| **Frontend** | Baja (utilidades + 1 componente clave) | <2 s total | `vitest` + RTL | No exigido por PDF, pero suma |

**Por qué SQLite en memoria** para los tests de integración: cumple el requisito del PDF, corre en milisegundos, no necesita Docker, no entra en conflicto con la prioridad de velocidad del usuario. Decisión a registrar en `AI_PROCESS.md`.

### Anti-patrón explícito del PDF

> *"pruebas unitarias que solo verifican que las funciones retornan algo"*.

| ❌ Mal | ✅ Bien |
|---|---|
| `assert result is not None` | `assert result.cpi == pytest.approx(0.7273, rel=1e-3)` |
| `assert isinstance(out, dict)` | `assert out == {"pv": 500.0, "ev": 400.0, ...}` |
| Sin comentario explicando el caso | Comentario: *"Caso sobrecosto: gasto 500 por avance valorado en 400 → CPI < 1"* |

### Configuración `pyproject.toml`

```toml
[tool.pytest.ini_options]
addopts = "--cov=app --cov-report=term-missing --cov-report=xml --cov-fail-under=80"
testpaths = ["tests"]
asyncio_mode = "auto"

[tool.coverage.run]
branch = true
omit = ["app/main.py", "app/core/database.py", "app/migrations/*", "tests/*"]

[tool.coverage.report]
exclude_lines = [
  "pragma: no cover",
  "raise NotImplementedError",
  "if TYPE_CHECKING:",
]
```

> `--cov-report=xml` es necesario porque SonarQube lo consume.

## 5.2 SonarQube en Docker

### Por qué

- Detecta code smells, bugs, vulnerabilidades, duplicaciones más allá de lo que ve un linter.
- Da una **métrica objetiva** que se puede mostrar en el video.
- Cumple sobradamente el requisito *"cero code smells"* del PDF (lo medimos).

### Skill SonarQube instalada (Claude Code)

Plugin `sonarqube` v2.1.0 instalado localmente con 9 sub-skills útiles. Las dos vías (Docker manual y skill) son **complementarias**: el servidor corre en Docker, la skill instala el CLI + un MCP server que permite interactuar con el servidor desde el agente sin abrir la UI web.

| Sub-skill | Cuándo usarla |
|---|---|
| `sonarqube:sonar-integrate` | Setup inicial del día 2: instala `sonarqube-cli`, autentica contra el servidor levantado en Docker, monta los hooks de análisis y el MCP server |
| `sonarqube:sonar-quality-gate` | Gate de cierre del día 2 y antes del release del día 5: verifica pass/fail con detalle de cada condición |
| `sonarqube:sonar-coverage` | Encontrar archivos con baja cobertura y líneas no cubiertas — útil para apuntar tests adicionales con precisión |
| `sonarqube:sonar-list-issues` | Listar issues filtrados por proyecto, rama o PR — para limpiar antes del release |
| `sonarqube:sonar-fix-issue` | Arreglar un issue específico por `rule key` — más rápido que abrir la UI |
| `sonarqube:sonar-analyze` | Analizar un archivo o snippet puntual sin esperar al scan completo |
| `sonarqube:sonar-duplication` | Detectar duplicaciones (Sonar las mide mejor que un linter) |
| `sonarqube:sonar-dependency-risks` | SCA — vulnerabilidades en dependencias (paquetes Python y npm) |
| `sonarqube:sonar-list-projects` | Listar proyectos del servidor (debug del setup) |

Política para esta prueba: usar las skills cuando aceleren el flujo (especialmente `sonar-quality-gate` como gate automatizado y `sonar-coverage` para apuntar tests). La opción Docker manual (`docker compose --profile quality up`) sigue siendo la fuente de verdad y la que el evaluador puede reproducir sin tener Claude Code instalado.

### Cómo se integra (resumen)

1. Servicio `sonarqube` en `docker-compose.yml` bajo perfil `quality` (no levanta por defecto para no ralentizar `docker compose up`).
2. `sonar-project.properties` en la raíz con:
   - `sonar.projectKey=trycore-evm`
   - `sonar.python.coverage.reportPaths=coverage.xml`
   - `sonar.javascript.lcov.reportPaths=web/coverage/lcov.info` (cuando haya tests frontend)
3. Para correr el análisis: `docker compose --profile quality up sonarqube -d`, luego `docker compose run sonar-scanner`.
4. Reporte en `http://localhost:9000` (login `admin/admin` la primera vez).

Detalles operativos completos en [09-docker-setup.md](09-docker-setup.md).

### Quality Gate personalizado

Objetivos a alcanzar antes del día de entrega:

| Métrica | Umbral |
|---|---|
| Coverage on new code | ≥ 80% |
| Bugs | 0 |
| Vulnerabilities | 0 |
| Security Hotspots | 0 reviewed pending |
| Code Smells | < 10 |
| Duplications | < 3% |
| Maintainability Rating | A |

Mostrar el dashboard verde en el video es un gancho fuerte.

## 5.3 Linting y formato

### Backend

```bash
ruff check . --fix
black .
mypy app/             # opcional pero recomendado
```

`pyproject.toml`:

```toml
[tool.ruff]
line-length = 100
target-version = "py312"

[tool.ruff.lint]
select = ["E", "F", "W", "I", "N", "B", "UP", "C4", "SIM", "PL", "RUF"]
ignore = ["E501"]  # gestionado por black

[tool.black]
line-length = 100
target-version = ["py312"]
```

### Frontend

```bash
npm run lint    # eslint
npm run format  # prettier
npm run typecheck
```

`.eslintrc.cjs` con `@typescript-eslint`, `react-hooks`, `react-refresh`, regla `no-magic-numbers` activa.

## 5.4 Gitflow estricto y commits sin co-author

### Eliminar el `Co-Authored-By: Claude` de los commits

> Esta es una restricción explícita del usuario. Hay tres puntos donde puede aparecer y los tres se cubren.

**1. Configuración global de Claude Code** — desactivar la firma automática:

```bash
# Inspeccionar settings actuales
cat ~/.claude/settings.json

# Si tiene "coAuthor" o similar en true → cambiarlo a false
# O agregar en el repo:
cat > .claude/settings.json <<'EOF'
{
  "includeCoAuthoredBy": false
}
EOF
```

**2. Plantilla de commit del repo** — `.gitmessage`:

```
# Verbo en imperativo en inglés, ≤72 caracteres en la primera línea
#
# Cuerpo opcional explicando el porqué (no el qué).
#
# (NO incluir líneas Co-Authored-By)
```

Aplicar la plantilla:

```bash
git config --local commit.template .gitmessage
```

**3. Hook `commit-msg`** que rechaza commits con `Co-Authored-By: Claude`:

`.githooks/commit-msg`:

```bash
#!/usr/bin/env bash
if grep -qiE 'co-authored-by:.*claude' "$1"; then
  echo "ERROR: commit message contains a Claude co-author trailer."
  echo "Remove the line and commit again."
  exit 1
fi
```

Activar los hooks del repo:

```bash
git config --local core.hooksPath .githooks
chmod +x .githooks/commit-msg
```

Con esto, **es imposible** que un commit pase con la firma de Claude — ni siquiera si el agente la incluyera por accidente.

### Ramas

| Rama | Protección | Origen | Destino |
|---|---|---|---|
| `main` | Protegida, requiere PR aprobado | — | — |
| `develop` | Protegida, requiere PR | `main` | `main` vía `release/*` |
| `feature/<slug>` | — | `develop` | `develop` vía PR |
| `release/<x.y.z>` | — | `develop` | `main` + back-merge a `develop` |
| `hotfix/<slug>` | — | `main` | `main` + `develop` |

### Reglas
1. **Cero commits directos** a `main` o `develop`.
2. **PR aunque trabaje solo**: el evaluador quiere ver el flujo.
3. **Self-review**: dejar comentarios en mi propio PR explicando decisiones no triviales.
4. **Merge commit, no squash** — el evaluador quiere ver granularidad.
5. **Borrar rama feature después del merge**.

### Convención de commits

Formato: `<verbo imperativo en inglés> <objeto>`. Una idea por commit.

| ✅ Aceptable | ❌ No aceptable |
|---|---|
| `Add EVM calculator service` | `add evm` |
| `Fix CPI edge case when AC is zero` | `fix bug` |
| `Refactor activity repository to async session` | `refactor` |
| `Document AC=0 policy in calculator` | `wip` |
| `Configure docker compose with postgres healthcheck` | `cambios` |

Test mental: el commit debe leerse como *"This commit will <mensaje>"*.

### Convención de PR

- **Título** en imperativo.
- **Descripción** con: qué hace, cómo probarlo, screenshots si aplica.
- **Self-review** comentando decisiones no obvias.
- Etiquetas opcionales: `feature`, `chore`, `docs`, `test`.

## 5.5 Cero code smells — auditoría manual antes de PR

Checklist a correr antes de abrir cualquier PR:

- [ ] Sin números mágicos (constantes con nombre).
- [ ] Sin strings mágicos (enums o `Literal`).
- [ ] Sin bloques comentados.
- [ ] Sin variables/imports sin usar (ruff/eslint lo atrapa).
- [ ] Nombres descriptivos.
- [ ] Funciones <50 líneas, una sola responsabilidad.
- [ ] Lógica de negocio fuera de los controladores.
- [ ] DRY a partir de la tercera repetición.
- [ ] SonarQube no añade nuevos smells (correr scan antes del merge crítico).

## 5.6 Política de comentarios

Por defecto **cero comentarios**. Solo comentar para:

- Explicar un *porqué* no evidente (ej. política para AC=0).
- Documentar una fórmula EVM con su nombre.
- Marcar un workaround conocido.

Nunca comentar **qué hace** el código — el nombre lo dice.

## 5.7 OpenAPI / Swagger

FastAPI lo genera, pero hacerlo bien:

- Cada endpoint con `summary`, `description`, `responses={...}`.
- Cada schema con `Field(..., description=...)` por campo.
- `/api-docs` como alias de `/docs`.
- Tags agrupando: `Projects`, `Activities`, `Health`.
- `info.title`, `info.description`, `info.version`, `info.contact`.

## 5.8 README — contenido obligatorio

1. Qué hace, screenshots (1–2).
2. Stack.
3. Prerrequisitos (Docker + Docker Compose; opcionalmente Python/Node si se quiere correr fuera de Docker).
4. **Arranque**: `docker compose up`. Punto. Una sola línea.
5. **URLs disponibles**:
   - `http://localhost:5173` — Dashboard.
   - `http://localhost:8000/api-docs` — Swagger.
   - `http://localhost:9000` — SonarQube (con `--profile quality`).
6. Cómo correr tests sin Docker (velocidad): `pytest`, `npm test`.
7. Cómo correr análisis SonarQube: comando único.
8. Estructura del repo (árbol resumido).
9. Enlaces a `AI_PROCESS.md` y `docs/`.

## 5.9 Definición de "hecho"

Tarea hecha cuando:

- [ ] Linter limpio.
- [ ] Tests verifican comportamiento (no "retorna algo").
- [ ] Cobertura agregada no baja.
- [ ] Endpoint documentado en Swagger si aplica.
- [ ] PR a `develop`, self-reviewed.
- [ ] Commit messages descriptivos y sin `Co-Authored-By: Claude`.
- [ ] SonarQube no añadió smells.
