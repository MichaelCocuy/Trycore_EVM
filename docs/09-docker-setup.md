# 9. Setup de Docker — Compose, auto-inicialización y SonarQube

> Todo el sistema se levanta con **un solo comando**: `docker compose up`.
> La base de datos se construye, migra e inserta datos demo **automáticamente** en el primer arranque.
> No se definen redes custom — se usa la red por defecto que Compose crea.

---

## 9.1 Servicios

| Servicio | Imagen base | Puerto | Rol |
|---|---|---|---|
| `db` | `postgres:16-alpine` | `5432` interno | Base de datos persistente |
| `api` | Build local desde `./api/Dockerfile` | `8000` host | FastAPI + uvicorn |
| `web` | Build local desde `./web/Dockerfile` | `5173` host | React + Vite (dev server o build estático tras nginx) |
| `seed` | Reusa imagen `api` | — | One-shot: inserta datos demo si la BD está vacía |
| `sonarqube` (perfil `quality`) | `sonarqube:lts-community` | `9000` host | Análisis estático y cobertura |
| `sonar-scanner` (perfil `quality`) | `sonarsource/sonar-scanner-cli` | — | Ejecuta el scan contra el código |

> Bajo perfil `quality` significa que **NO levantan por defecto**. Se invocan con `docker compose --profile quality ...` solo cuando se quiere correr análisis.

## 9.2 Archivo `docker-compose.yml` (referencia)

```yaml
# docker-compose.yml
services:
  db:
    image: postgres:16-alpine
    environment:
      POSTGRES_DB: evm
      POSTGRES_USER: evm
      POSTGRES_PASSWORD: evm
    volumes:
      - db_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U evm -d evm"]
      interval: 3s
      timeout: 3s
      retries: 20

  api:
    build:
      context: ./api
    environment:
      DATABASE_URL: postgresql+psycopg://evm:evm@db:5432/evm
      APP_ENV: docker
    depends_on:
      db:
        condition: service_healthy
    ports:
      - "8000:8000"
    # entrypoint.sh corre `alembic upgrade head` y luego uvicorn
    command: ["/app/entrypoint.sh"]

  seed:
    build:
      context: ./api
    environment:
      DATABASE_URL: postgresql+psycopg://evm:evm@db:5432/evm
    depends_on:
      api:
        condition: service_started
    command: ["python", "-m", "scripts.seed"]
    restart: "no"

  web:
    build:
      context: ./web
    environment:
      VITE_API_BASE_URL: http://localhost:8000/api/v1
    ports:
      - "5173:5173"
    depends_on:
      - api

  sonarqube:
    image: sonarqube:lts-community
    profiles: ["quality"]
    environment:
      SONAR_ES_BOOTSTRAP_CHECKS_DISABLE: "true"
    volumes:
      - sonar_data:/opt/sonarqube/data
      - sonar_extensions:/opt/sonarqube/extensions
      - sonar_logs:/opt/sonarqube/logs
    ports:
      - "9000:9000"

  sonar-scanner:
    image: sonarsource/sonar-scanner-cli:latest
    profiles: ["quality"]
    depends_on:
      - sonarqube
    volumes:
      - ./:/usr/src
    environment:
      SONAR_HOST_URL: http://sonarqube:9000
      SONAR_TOKEN: ${SONAR_TOKEN:-squ_dev_token_replace_me}
    working_dir: /usr/src
    # No `command:` — se invoca on-demand con `docker compose run sonar-scanner`

volumes:
  db_data:
  sonar_data:
  sonar_extensions:
  sonar_logs:
```

> **Nota sobre redes**: no se declara la sección `networks:`. Docker Compose crea automáticamente una red llamada `<project>_default` y todos los servicios pueden hablarse por su nombre de servicio (`db`, `api`, `sonarqube`). Esto es exactamente lo que el usuario pidió.

## 9.3 Auto-inicialización de la base de datos

Tres mecanismos en cadena:

### Mecanismo 1 — Healthcheck de Postgres
El servicio `db` no se considera "listo" hasta que `pg_isready` responde. El `api` espera con `depends_on: condition: service_healthy`.

### Mecanismo 2 — `entrypoint.sh` del `api`
```bash
#!/usr/bin/env sh
set -e

# Aplica migraciones — idempotente
alembic upgrade head

# Arranca uvicorn
exec uvicorn app.main:app --host 0.0.0.0 --port 8000
```

`alembic upgrade head` es seguro: si las tablas ya existen y están al día, no hace nada.

### Mecanismo 3 — Servicio `seed` one-shot
Se ejecuta una sola vez después de que `api` arrancó. Verifica si la tabla `projects` está vacía; si lo está, inserta los datos demo. Si ya hay datos, sale en 0 sin tocar nada.

`scripts/seed.py` (pseudo-código):

```python
def seed_if_empty(session) -> None:
    if session.scalar(select(func.count(Project.id))) > 0:
        print("Database already has data, skipping seed.")
        return

    project = Project(name="Sistema de Facturación 2026", description="...")
    session.add(project)
    session.flush()

    session.add_all([
        Activity(project_id=project.id, name="Análisis y diseño",
                 bac=10_000, planned_percent=Decimal("0.50"),
                 actual_percent=Decimal("0.50"), actual_cost=Decimal("4800")),  # sana
        Activity(project_id=project.id, name="Desarrollo backend",
                 bac=20_000, planned_percent=Decimal("0.60"),
                 actual_percent=Decimal("0.40"), actual_cost=Decimal("13000")),  # sobrecosto+atrasado
        Activity(project_id=project.id, name="Pruebas y QA",
                 bac=8_000, planned_percent=Decimal("0.30"),
                 actual_percent=Decimal("0.40"), actual_cost=Decimal("2200")),  # adelantado+eficiente
    ])
    session.commit()
```

Resultado: tras `docker compose up`, el dashboard ya tiene un proyecto demostrable con los 3 escenarios canónicos de EVM.

## 9.4 Comandos del día a día

### Levantar todo
```bash
docker compose up           # foreground, ves logs
docker compose up -d        # detached
```

### Bajar manteniendo datos
```bash
docker compose down
```

### Bajar y borrar BD (empezar de cero)
```bash
docker compose down -v      # -v borra los volúmenes
```

### Ver logs de un servicio
```bash
docker compose logs -f api
```

### Re-aplicar migraciones manualmente
```bash
docker compose exec api alembic upgrade head
```

### Crear migración nueva (desarrollo)
```bash
docker compose exec api alembic revision --autogenerate -m "Add some column"
```

### Re-correr el seed manualmente
```bash
docker compose run --rm seed
```

### Tests sin Docker (más rápido)
```bash
cd api && pytest             # tests unitarios + integración (<5s)
cd web && npm test           # tests frontend
```

## 9.5 SonarQube

### Levantar SonarQube
```bash
docker compose --profile quality up -d sonarqube
# Espera ~30s a que arranque (puede tardar la primera vez)
```

Abrir `http://localhost:9000`:
- Usuario inicial: `admin` / `admin`.
- Cambiar la contraseña (te lo pide).
- Crear un proyecto manual: `trycore-evm`.
- Generar un token y exportarlo:
  ```bash
  export SONAR_TOKEN=squ_xxxxxxxxxxxxxxxxxx
  ```

### Archivo `sonar-project.properties` (raíz del repo)
```properties
sonar.projectKey=trycore-evm
sonar.projectName=Trycore EVM
sonar.projectVersion=1.0.0

sonar.sources=api/app,web/src
sonar.tests=api/tests,web/src

sonar.python.version=3.12
sonar.python.coverage.reportPaths=api/coverage.xml
sonar.javascript.lcov.reportPaths=web/coverage/lcov.info

sonar.exclusions=**/migrations/**,**/node_modules/**,**/dist/**,**/__pycache__/**
sonar.test.inclusions=**/test_*.py,**/*.test.ts,**/*.test.tsx
```

### Generar reportes de cobertura
```bash
# Backend (genera api/coverage.xml)
cd api && pytest --cov=app --cov-report=xml

# Frontend (genera web/coverage/lcov.info)
cd web && npm run test -- --coverage
```

### Ejecutar el scan
```bash
docker compose --profile quality run --rm sonar-scanner
```

### Alternativa: skill `sonarqube` instalada en Claude Code

El plugin `sonarqube` v2.1.0 está instalado y trae 9 sub-skills que automatizan el flujo desde el agente:

- `sonarqube:sonar-integrate` — instala el CLI, autentica contra el servidor (el que corre en Docker compose) y monta un MCP server que expone las operaciones del scanner como tools nativas del agente.
- `sonarqube:sonar-quality-gate` — verifica pass/fail con detalle por condición. Útil como **gate automatizado** dentro del agente, sin tener que abrir la UI.
- `sonarqube:sonar-coverage` — apunta a líneas concretas sin cobertura para escribir tests dirigidos.
- `sonarqube:sonar-list-issues` / `sonar-fix-issue` — listar y arreglar smells por rule key.
- `sonarqube:sonar-analyze` / `sonar-duplication` / `sonar-dependency-risks` — análisis puntual, duplicaciones, SCA.

**Recomendación operativa**: el servidor sigue siendo el que levantamos con `docker compose --profile quality up -d sonarqube` (es lo que el evaluador puede reproducir). La skill solo automatiza la **interacción** desde el agente — los reportes y las métricas viven en el mismo servidor.

### Resultado esperado en el dashboard

| Métrica | Valor objetivo |
|---|---|
| Coverage | ≥ 80% |
| Bugs | 0 |
| Vulnerabilities | 0 |
| Security Hotspots | 0 reviewed pending |
| Code Smells | < 10 |
| Duplications | < 3% |
| Quality Gate | Passed (verde) |

## 9.6 Dockerfile — backend (`api/Dockerfile`)

```dockerfile
FROM python:3.12-slim AS base

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Dependencias del sistema (psycopg necesita libpq)
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
 && rm -rf /var/lib/apt/lists/*

# Instala dependencias Python primero (cache)
COPY pyproject.toml uv.lock* requirements.txt* ./
RUN pip install --upgrade pip && pip install -e .

# Copia el código
COPY app/ ./app/
COPY scripts/ ./scripts/
COPY alembic.ini ./
COPY migrations/ ./migrations/
COPY entrypoint.sh ./
RUN chmod +x entrypoint.sh

EXPOSE 8000
CMD ["/app/entrypoint.sh"]
```

## 9.7 Dockerfile — frontend (`web/Dockerfile`)

Para desarrollo (con hot-reload):

```dockerfile
FROM node:20-alpine

WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci

COPY . .

EXPOSE 5173
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]
```

Para producción (multi-stage con nginx):

```dockerfile
FROM node:20-alpine AS builder
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=builder /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

Recomendación para esta prueba: **usar el modo desarrollo** durante los 5 días, switchear a producción solo si queda tiempo el día 5. El evaluador quiere ver la app, no medir tiempos de arranque.

## 9.8 Variables de entorno — `.env.example`

```
# Database
POSTGRES_DB=evm
POSTGRES_USER=evm
POSTGRES_PASSWORD=evm

# API
APP_ENV=docker
DATABASE_URL=postgresql+psycopg://evm:evm@db:5432/evm

# Frontend
VITE_API_BASE_URL=http://localhost:8000/api/v1

# SonarQube (opcional, solo si correrás análisis)
SONAR_TOKEN=squ_xxxxxxxxxxxxxxxxxx
```

`docker-compose.yml` lee este archivo automáticamente si está presente. **No commitear `.env`**, solo `.env.example`.

## 9.9 Troubleshooting frecuente

| Síntoma | Causa probable | Fix |
|---|---|---|
| `api` no arranca, `ECONNREFUSED` a `db` | Healthcheck falló o tardó demasiado | `docker compose logs db`; aumentar `retries` |
| Migraciones no aplican | Alembic no encuentra `env.py` | Verificar `alembic.ini` con `script_location = migrations` |
| `seed` corre dos veces y duplica | Falta el check de "tabla vacía" | Revisar `scripts/seed.py` |
| SonarQube se queda en "Starting" | Falta de memoria (necesita ~2 GB) | `vm.max_map_count=262144` en host, o usar imagen `community` ligera |
| Frontend no llama al backend | CORS o `VITE_API_BASE_URL` mal configurada | Verificar `app/main.py` que CORS permita `http://localhost:5173` |
| `pg_isready` falla siempre | Postgres aún booteando | Aumentar `interval` o `start_period` en healthcheck |

## 9.10 Lo que **no** hago (para mantener simplicidad)

- ❌ Definir redes custom (`networks:` explícitas) — el usuario lo pidió.
- ❌ Multi-stage build agresivo del backend — no necesario para 5 días.
- ❌ Docker Swarm / Kubernetes — fuera de scope.
- ❌ Imágenes pre-publicadas en Docker Hub — el evaluador clona el repo y construye localmente.
- ❌ Backups automáticos del volumen `db_data` — fuera de scope.
