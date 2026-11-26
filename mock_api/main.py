import random
import time
from datetime import datetime, timezone
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse

app = FastAPI(
    title="Fintech Ecosystem Mock API",
    description="Simulador de interoperabilidad entre OMS, App Mobile y Onboarding.",
    version="1.0.0",
)


def simulate_network_behavior(base_latency_ms: tuple[int, int], failure_rate: float = 0.08):
    """Simula latencia normal, picos de degradación y errores aleatorios de infraestructura."""
    roll = random.random()

    # Caso 1: Fallo crítico de servidor (503 Service Unavailable)
    if roll < failure_rate:
        time.sleep(random.uniform(0.3, 0.7))
        raise HTTPException(
            status_code=503,
            detail="Upstream service temporarily unavailable (Timeout / Connection Pool Exhausted)",
        )

    # Caso 2: Degradación de latencia (rompe SLA de tiempo de respuesta, pero responde 200)
    if roll < failure_rate + 0.12:
        delay = random.uniform(0.85, 1.45)  # 850ms a 1450ms
    else:
        # Operación normal
        delay = random.uniform(base_latency_ms[0] / 1000, base_latency_ms[1] / 1000)

    time.sleep(delay)


@app.get("/api/v1/oms/orders-status")
def get_oms_orders_status():
    """Simula consulta de estado del ruteador de órdenes (Matriz OMS)."""
    simulate_network_behavior(base_latency_ms=(80, 210), failure_rate=0.05)

    # 4% de probabilidad de devolver contrato corrupto (falta campo obligatorio)
    if random.random() < 0.04:
        return JSONResponse(
            status_code=200,
            content={
                "service": "OMS-Router",
                "status": "DEGRADED",
            },
        )

    return {
        "service": "OMS-Router",
        "status": "OPERATIONAL",
        "active_orders": random.randint(120, 950),
        "avg_execution_ms": round(random.uniform(12.5, 45.0), 2),
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@app.get("/api/v1/mobile/client-portfolio")
def get_mobile_portfolio():
    """Simula consulta de tenencia consolidada desde la App Mobile."""
    simulate_network_behavior(base_latency_ms=(140, 320), failure_rate=0.07)

    return {
        "service": "Mobile-BFF",
        "status": "OPERATIONAL",
        "account_id": "ALYC-10492",
        "currency": "ARS",
        "total_valuation": round(random.uniform(1500000.0, 4800000.0), 2),
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@app.post("/api/v1/interoperability/onboarding-sync")
def sync_onboarding_account():
    """Simula sincronización cross-product de alta de cuenta entre plataformas."""
    simulate_network_behavior(base_latency_ms=(180, 400), failure_rate=0.10)

    return {
        "service": "Onboarding-Sync-Bridge",
        "sync_status": "COMPLETED",
        "platforms_synced": ["Matriz-OMS", "Mobile-App", "Backoffice"],
        "correlation_id": f"SYNC-{random.randint(100000, 999999)}",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
