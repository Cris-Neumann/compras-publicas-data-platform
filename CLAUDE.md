# CLAUDE.md

Plataforma de datos de **compras públicas de Chile** (API de Mercado Público) que se construye por
versiones mensuales, de `v0.1` a `v1.0`. **Todo es local y gratis**: no se usa ninguna nube de pago.
Cada herramienta local tiene un equivalente en AWS, que se documenta para explicar cómo se llevaría
la plataforma a la nube.

**Estado: Semana 0 (preparación). Todavía no hay código.** El detalle del avance está en
`CLAUDE.local.md` (privado).

## Plan por versiones

| Versión | Mes | Capa | Herramientas locales | Equivalente AWS |
|---|---|---|---|---|
| v0.1 | 1 | Arquitectura + pipeline batch Bronze/Silver/Gold | Python, DuckDB, Parquet, pytest | S3 + Glue + Athena |
| v0.2 | 2 | Storage S3 local + orquestación | Docker Compose, MinIO, Airflow standalone | S3, IAM, Step Functions/MWAA |
| lab | 3 | Spark y performance (repo aparte) | PySpark local, Spark UI, Databricks Free | Glue / EMR |
| v0.4 | 4 | Lakehouse | Delta Lake, Iceberg (PyIceberg), DuckDB | S3 Tables, Glue Catalog, Athena |
| v0.5 | 5 | Infraestructura como código | Terraform (providers Docker y MinIO) | Terraform AWS / CloudFormation |
| v0.6 | 6 | CI/CD | GitHub Actions, pytest, Ruff, GHCR | CodePipeline / CodeBuild |
| v0.7 | 7 | Streaming | Redpanda, Spark Structured Streaming | Kinesis / MSK |
| v0.8 | 8 | Calidad y observabilidad | Great Expectations o Soda, Prometheus, Grafana | Glue Data Quality, CloudWatch |
| v0.9 | 9 | Gobierno y linaje | OpenLineage + Marquez | Glue Catalog, Lake Formation |
| v0.10 | 10 | Costos (FinOps) | Infracost, AWS Pricing Calculator | Cost Explorer |
| v0.11 | 11 | IA (RAG) | Ollama, embeddings, Qdrant o pgvector, FastAPI | Bedrock / OpenSearch |
| v1.0 | 12 | Proyecto integrador | Todo lo anterior | Arquitectura de referencia |

Cada mes: semana 1 aprender, semana 2 construir, semana 3 probar y semana 4 documentar y publicar
(release + tag). Si un mes se alarga, se alarga: prima la solidez sobre la velocidad.

## Forma de trabajar

- **Primero simple, después profesional.** No introducir herramientas antes del mes que les
  corresponde. Explicar cada pieza nueva en lenguaje sencillo antes de usarla.
- **Diseñar antes de codificar:** cada mes se propone el diseño (qué tablas, qué capas, qué
  decisiones) y se espera aprobación antes de escribir código.
- **PRs pequeños**, uno por paso. Preguntar siempre antes de hacer push, abrir un PR o hacer merge.
- **Pocos commits por día**, para que la grilla de contribuciones de GitHub quede pareja. Si ya
  hubo commits ese día, dejar los cambios preparados en local y preguntar.
- Registrar las decisiones relevantes como ADR en `docs/decisiones.md` (cuando exista).

## Convenciones

- Commits, documentación, comentarios y docstrings **en español**. Identificadores de código en inglés.
- Python 3.12+. Dependencias fijadas en `requirements.txt` (pip). Ruff para lint y formato.
- Estructura medallion: **Bronze** (crudo, tal cual llega), **Silver** (limpio y tipado),
  **Gold** (tablas de negocio).
- Los datos generados (`data/`, `*.parquet`, `*.duckdb`) no se suben a git.

## Seguridad y privacidad (no negociables)

- El **ticket de la API de Mercado Público** es un secreto: va en `.env` (ignorado por git), nunca
  en el código, en commits ni en el chat.
- **Nada de nube de pago.** Si algo requiere tarjeta de crédito, buscar la alternativa local.
- Nunca subir a git `CLAUDE.local.md` ni `.private/` (contienen información personal).
- No mencionar en archivos públicos objetivos profesionales ni datos personales del autor.

## Entorno

Windows 10 + **WSL2 con Ubuntu** y **Docker Engine dentro de Ubuntu** (sin Docker Desktop). El
proyecto vivirá dentro del sistema de archivos de Ubuntu (más rápido que leer `D:\` desde Linux).
Detalles y estado en `CLAUDE.local.md`.
