import time
import httpx
from datetime import datetime
from monitor.db import init_db, log_health_check, log_sla_alert

SERVICES_CONFIG = [
    {
        "name": "OMS-Router",
        "method": "GET",
        "url": "http://127.0.0.1:8000/api/v1/oms/orders-status",
        "sla_max_ms": 500.0,
        "required_fields": ["service", "status", "active_orders", "timestamp"],
    },
    {
        "name": "Mobile-BFF",
        "method": "GET",
        "url": "http://127.0.0.1:8000/api/v1/mobile/client-portfolio",
        "sla_max_ms": 600.0,
        "required_fields": ["service", "status", "account_id", "total_valuation", "timestamp"],
    },
    {
        "name": "Onboarding-Sync-Bridge",
        "method": "POST",
        "url": "http://127.0.0.1:8000/api/v1/interoperability/onboarding-sync",
        "sla_max_ms": 750.0,
        "required_fields": ["service", "sync_status", "platforms_synced", "correlation_id"],
    },
    {
        "name": "DolarAPI-External",
        "method": "GET",
        "url": "https://dolarapi.com/v1/dolares/oficial",
        "sla_max_ms": 1500.0,
        "required_fields": ["moneda", "casa", "compra", "venta"],
    },
]


def evaluate_service(client: httpx.Client, svc: dict) -> None:
    start = time.perf_counter()
    status_code = None
    schema_valid = False
    sla_compliant = False
    status = "DOWN"
    error_detail = None

    try:
        response = client.request(svc["method"], svc["url"], timeout=5.0)
        latency_ms = (time.perf_counter() - start) * 1000
        status_code = response.status_code

        if status_code == 200:
            payload = response.json()
            missing = [f for f in svc["required_fields"] if f not in payload]

            if missing:
                schema_valid = False
                sla_compliant = False
                status = "CONTRACT_ERROR"
                error_detail = f"Campos faltantes en JSON: {', '.join(missing)}"
                log_sla_alert(
                    svc["name"],
                    "CRITICAL",
                    "SCHEMA_VIOLATION",
                    f"Contrato roto en {svc['name']}: faltan {missing}",
                )
            elif latency_ms > svc["sla_max_ms"]:
                schema_valid = True
                sla_compliant = False
                status = "DEGRADED"
                error_detail = f"Latencia {latency_ms:.0f}ms excede SLA ({svc['sla_max_ms']:.0f}ms)"
                log_sla_alert(
                    svc["name"],
                    "WARNING",
                    "LATENCY_BREACH",
                    f"SLA de latencia excedido en {svc['name']}: {latency_ms:.0f}ms > {svc['sla_max_ms']:.0f}ms",
                )
            else:
                schema_valid = True
                sla_compliant = True
                status = "HEALTHY"
        else:
            error_detail = f"HTTP {status_code}: {response.text[:120]}"
            log_sla_alert(
                svc["name"],
                "CRITICAL",
                "HTTP_FAILURE",
                f"Fallo de disponibilidad en {svc['name']} (HTTP {status_code})",
            )

    except Exception as exc:
        latency_ms = (time.perf_counter() - start) * 1000
        error_detail = f"Connection error: {str(exc)[:120]}"
        log_sla_alert(
            svc["name"],
            "CRITICAL",
            "CONNECTION_TIMEOUT",
            f"Servicio inalcanzable {svc['name']}: {error_detail}",
        )

    log_health_check(
        service_name=svc["name"],
        endpoint=svc["url"],
        method=svc["method"],
        status_code=status_code,
        latency_ms=latency_ms,
        schema_valid=schema_valid,
        sla_compliant=sla_compliant,
        status=status,
        error_detail=error_detail,
    )

    icon = {"HEALTHY": "[OK]", "DEGRADED": "[WARN]", "CONTRACT_ERROR": "[SCHEMA]", "DOWN": "[FAIL]"}[status]
    print(f"{icon:<9} {svc['name']:<24} | HTTP: {str(status_code):<4} | {latency_ms:>6.1f} ms | {status}")


def run_monitor(interval_seconds: int = 5) -> None:
    init_db()
    print("=== Fintech API & Interoperability SLA Monitor iniciado ===")
    print(f"Frecuencia de muestreo: cada {interval_seconds}s (Ctrl+C para detener)\n")

    with httpx.Client() as client:
        cycle = 1
        while True:
            print(f"--- Ciclo #{cycle} ({datetime.now().strftime('%H:%M:%S')}) ---")
            for svc in SERVICES_CONFIG:
                evaluate_service(client, svc)
            print()
            cycle += 1
            time.sleep(interval_seconds)


if __name__ == "__main__":
    run_monitor(interval_seconds=5)
