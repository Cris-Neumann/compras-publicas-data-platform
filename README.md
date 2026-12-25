<h1 align="center">Compras Públicas Data Platform</h1>

<p align="center">
Plataforma de datos construida paso a paso con datos reales de <b>compras públicas de Chile</b>
(API de Mercado Público). Es <b>100 % local y open source</b>: sin nube de pago.
</p>

> **Estado: Semana 0 (preparación).** Todavía no hay código. Este repo crece con una versión
> nueva cada mes, de `v0.1` a `v1.0`.

## Qué es este proyecto

Una sola plataforma de datos que **evoluciona por versiones**. Cada mes añade una capa nueva sobre la
anterior: pipeline batch, lakehouse, infraestructura como código, CI/CD, streaming, calidad de datos,
gobierno, costos e IA.

Cada herramienta local tiene su equivalente en AWS (por ejemplo, MinIO ↔ S3 o DuckDB ↔ Athena), para
poder explicar cómo se llevaría la plataforma a la nube y cuánto costaría.

## Roadmap

| Versión | Mes | Qué se añade | Estado |
|---|---|---|---|
| — | Semana 0 | Preparación del entorno y exploración de los datos | 🟡 En curso |
| v0.1 | 1 | Arquitectura y primer pipeline batch (Bronze → Silver → Gold) | ⏳ |
| v0.2 | 2 | S3 local (MinIO) y orquestación con Airflow | ⏳ |
| lab | 3 | Spark avanzado y performance (repo aparte) | ⏳ |
| v0.4 | 4 | Lakehouse con Delta Lake e Iceberg | ⏳ |
| v0.5 | 5 | Infraestructura como código con Terraform | ⏳ |
| v0.6 | 6 | CI/CD para datos | ⏳ |
| v0.7 | 7 | Streaming en tiempo real | ⏳ |
| v0.8 | 8 | Calidad de datos y observabilidad | ⏳ |
| v0.9 | 9 | Gobierno y linaje | ⏳ |
| v0.10 | 10 | Costos y performance (FinOps) | ⏳ |
| v0.11 | 11 | IA para data engineering (RAG con LLM local) | ⏳ |
| v1.0 | 12 | Proyecto integrador | ⏳ |

## Autor

Cris Neumann · [GitHub](https://github.com/Cris-Neumann)
