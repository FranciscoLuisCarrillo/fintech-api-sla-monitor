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

![Resumen Ejecutivo y Arquitectura](docs/architecture_infographic.png)

```mermaidflowchart LR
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
```

---

## 📋 Reglas de SLA Monitoreadas

| Servicio / Integración | Tipo | Método | Umbral SLA Latencia | Validaciones Aplicadas |
| :--- | :--- | :--- | :---: | :--- |
| **`OMS-Router`** | Simulado (Sandbox) | `GET` | `< 500 ms` | HTTP 200 + Contrato JSON (`active_orders`, `timestamp`) |
| **`Mobile-BFF`** | Simulado (Sandbox) | `GET` | `< 600 ms` | HTTP 200 + Contrato JSON (`account_id`, `total_valuation`) |
| **`Onboarding-Sync-Bridge`** | Simulado (Sandbox) | `POST` | `< 750 ms` | HTTP 200 + Contrato JSON (`platforms_synced`, `correlation_id`) |
| **`DolarAPI-External`** | Producción (Real) | `GET` | `< 1500 ms` | HTTP 200 + Contrato JSON (`moneda`, `compra`, `venta`) |

---

## 🖥️ Características del Tablero Ejecutivo

![Dashboard Preview](docs/dashboard_preview.png)

El dashboard interactivo en **Streamlit** expone:
1. **Semáforo en tiempo real** del último estado de cada servicio (`OPERATIONAL`, `LATENCY WARN`, `SCHEMA ERROR`, `DOWN`).
2. **KPIs Globales:** Uptime HTTP (%), Cumplimiento de SLA (%), Latencia Promedio, Latencia P95 y total de incidentes.
3. **Curvas temporales de latencia y distribución de estados** interactivas con Plotly.
4. **Bitácora de Alertas SLA** y explorador de registros crudos.

---

## 🚀 Guía de Ejecución Rápida (Quickstart)

### 1. Clonar el repositorio e instalar dependencias
git clone [https://github.com/FranciscoLuisCarrillo/fintech-api-sla-monitor.git](https://github.com/FranciscoLuisCarrillo/fintech-api-sla-monitor.git)
cd fintech-api-sla-monitor
python -m venv venv

# En Windows (PowerShell):
.\venv\Scripts\Activate.ps1
# En Linux / macOS:
# source venv/bin/activate

pip install -r requirements.txt
```

### 2. Levantar los 3 componentes (en terminales separadas)

* **Terminal 1 — Simulador de Ecosistema Fintech (FastAPI):**
  ```bash
  uvicorn mock_api.main:app --reload --port 8000
  ```
* **Terminal 2 — Worker de Monitoreo y Persistencia SQL:**
  ```bash
  python -m monitor.worker
  ```
* **Terminal 3 — Dashboard Ejecutivo (Streamlit):**
  ```bash
  streamlit run dashboard/app.py
  ```

---

## 📁 Estructura del Proyecto

```text
fintech-api-sla-monitor/
├── mock_api/
│   └── main.py          # API FastAPI con simulación de latencia, fallos 503 y contratos rotos
├── monitor/
│   ├── __init__.py
│   ├── db.py            # Modelo relacional SQLite (health_checks, sla_alerts) e índices
│   └── worker.py        # Ejecutor periódico de health checks, validación de esquema y alertas
├── dashboard/
│   └── app.py           # Interfaz analítica en Streamlit + Pandas + Plotly
├── requirements.txt
└── README.md
```

---

## 👤 Autor

**Francisco Luis Carrillo** — Technical Product Owner & Scrum Master  
* Portafolio: [franciscocarrillo.vercel.app](https://franciscocarrillo.vercel.app/)
* LinkedIn: [linkedin.com/in/franciscoluiscarrillo](https://www.linkedin.com/in/franciscoluiscarrillo)