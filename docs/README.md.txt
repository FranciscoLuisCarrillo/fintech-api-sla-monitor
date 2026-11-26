# 📊 Fintech API & Interoperability SLA Monitor

Sistema end-to-end de observabilidad, auditoría de contratos JSON y control de cumplimiento de **Service Level Agreements (SLAs)** diseñado para ecosistemas financieros y de mercado de capitales (integración entre OMS, App Mobile, Backoffice y APIs externas).

![Python](https://img.shields.io/badge/Python-3.11+-0f172a?style=flat-square&logo=python&logoColor=38bdf8)
![FastAPI](https://img.shields.io/badge/FastAPI-Mock_Sandbox-0f172a?style=flat-square&logo=fastapi&logoColor=38bdf8)
![SQLite](https://img.shields.io/badge/SQLite-Analytics_DB-0f172a?style=flat-square&logo=sqlite&logoColor=38bdf8)
![Streamlit](https://img.shields.io/badge/Streamlit-Executive_Dashboard-0f172a?style=flat-square&logo=streamlit&logoColor=38bdf8)

---

## 🎯 Contexto de Negocio y Problema Resuelto

En plataformas transaccionales y ecosistemas fintech donde múltiples productos interoperan en tiempo real (ruteadores de órdenes, aplicaciones móviles y procesos de onboarding), las caídas silenciosas, la degradación de latencia o los cambios no validados en contratos de APIs impactan directamente en la experiencia del cliente y en los tiempos de implementación.

Este proyecto implementa una solución integral de **monitoreo preventivo y analítica operativa** que permite:
* **Detectar desvíos antes del impacto operativo:** Identifica picos de latencia, errores HTTP (`5xx`) y respuestas con esquemas JSON incompletos.
* **Auditar cumplimiento de SLAs por servicio:** Evalúa cada integración contra umbrales definidos desde Producto (latencia máxima permitida y disponibilidad).
* **Centralizar métricas históricas en SQL:** Persiste cada ejecución y cada incidente para análisis de tendencias, cálculo de percentil 95 (`P95`) y toma de decisiones basada en datos.

---

## 🏗️ Arquitectura del Sistema

```mermaid
flowchart LR
    subgraph Sandbox ["1. Ecosistema Simulado & Externo"]
        OMS["OMS-Router\n(GET /orders-status)"]
        MOB["Mobile-BFF\n(GET /client-portfolio)"]
        ONB["Onboarding-Sync\n(POST /onboarding-sync)"]
        EXT["DolarAPI External\n(API Pública Real)"]
    end

    subgraph Core ["2. Motor de Monitoreo (Python)"]
        WRK["Worker de Health Checks\n(httpx + Validación Schema)"]
        SLA{"Evaluador SLA\nLatencia & HTTP"}
    end

    subgraph Storage ["3. Persistencia & Analítica"]
        DB[("SQLite DB\nhealth_checks & sla_alerts")]
        DASH["Dashboard Ejecutivo\n(Streamlit + Plotly)"]
    end

    OMS & MOB & ONB & EXT --> WRK
    WRK --> SLA
    SLA -->|"Métricas + Incidentes"| DB
    DB -->|"Pandas + SQL"| DASH