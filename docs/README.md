# Documentación — Prueba Técnica Trycore Colombia

Esta carpeta contiene el análisis previo y el plan de implementación de la prueba técnica para **Ingeniero de Desarrollo en Trycore Colombia**.

El objetivo del PDF es construir una herramienta interna fullstack para que líderes de proyecto registren el avance de actividades y vean indicadores de **Valor Ganado (EVM)** en tiempo real.

## Índice

1. [Análisis de la prueba](01-analisis-prueba.md) — Qué piden, qué pesa más en la evaluación, riesgos.
2. [Conceptos EVM (referencia técnica)](02-conceptos-evm.md) — Fórmulas, casos borde, ejemplos numéricos.
3. [Arquitectura propuesta](03-arquitectura.md) — Capas, modelo de datos, contrato API, **stack de UX/responsive del frontend**.
4. [Plan de implementación](04-plan-implementacion.md) — Distribución de los 5 días, hitos, ramas Git, SonarQube.
5. [Estándares de calidad](05-estandares-calidad.md) — SonarQube, linters, testing unitario, **gitflow sin co-author de Claude**.
6. [Entregables — checklist](06-entregables-checklist.md) — Repositorio, `AI_PROCESS.md`, video.
7. [EVM — guía de lectura y mejoras](07-evm-guia-lectura.md) ★ — **Léelo tú primero**: EVM explicado en orden, mapeo al proyecto y mejoras concretas para superar lo esperado.
8. [Plan del video](08-plan-video.md) — Guion estructurado con timing y talking points (sin texto a leer).
9. [Setup de Docker](09-docker-setup.md) — `docker compose up` único comando, BD auto-inicializada, SonarQube on-demand.
10. [Estrategia para `AI_PROCESS.md`](10-estrategia-ai-process.md) — Cómo vivirlo día a día para que no quede genérico.
11. [Architecture Decision Records](adr/README.md) — Decisiones arquitectónicas significativas (stack, Decimal, dominio EVM puro, Protocols, transacciones).

## Contexto rápido

| Elemento | Valor |
|---|---|
| Stack elegido | **FastAPI + React (Vite + Tailwind + shadcn/ui) + PostgreSQL** |
| Calidad | **SonarQube en Docker** + ruff/black + eslint/prettier |
| Testing | Unitarios masivos + 1 integración por endpoint (TestClient + SQLite memoria) |
| Plazo | 5 días calendario |
| Fecha inicio | 2026-05-27 (mié) |
| Fecha entrega objetivo | 2026-05-31 (dom) |
| Buffer | 2026-06-01 (lun) |
| Comando para levantar todo | `docker compose up` |
| Peso evaluación | Video + `AI_PROCESS.md` > código limpio > cobertura |

## Lo que el evaluador valora más

Citas literales del PDF que guían todas las decisiones:

- *"El mayor peso de la evaluación está en el video y en el documento de proceso, no en el código."*
- *"Un código impecable producido sin comprensión real vale menos para nosotros que un código más modesto respaldado por razonamiento claro."*
- *"Un ingeniero que use la IA para pensar mejor, no para evitar pensar."*
- *"Que entienda lo que construyó lo suficientemente bien como para explicarlo sin leer."*
- *"Lo que no queremos ver es un documento de proceso genérico escrito después del hecho, un video donde el candidato lee en lugar de explicar, o pruebas unitarias que solo verifican que las funciones retornan algo."*

## Cómo usar esta carpeta

| Si necesitas... | Lee... |
|---|---|
| Entender EVM desde cero | [07-evm-guia-lectura.md](07-evm-guia-lectura.md) |
| Saber qué construir hoy | [04-plan-implementacion.md](04-plan-implementacion.md) (sección del día actual) |
| Levantar Docker | [09-docker-setup.md](09-docker-setup.md) |
| Configurar Git sin co-author | [05-estandares-calidad.md §5.4](05-estandares-calidad.md) |
| Preparar el video | [08-plan-video.md](08-plan-video.md) |
| Mantener `AI_PROCESS.md` honesto | [10-estrategia-ai-process.md](10-estrategia-ai-process.md) |
| Decidir qué mejora extra implementar | [07-evm-guia-lectura.md §Parte C](07-evm-guia-lectura.md) |
