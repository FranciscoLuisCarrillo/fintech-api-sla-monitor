import sqlite3
from pathlib import Path
from datetime import datetime, timezone

DB_PATH = Path("data/sla_monitor.db")


def get_connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Inicializa el esquema relacional y los índices de consulta."""
    with get_connection() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS health_checks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                service_name TEXT NOT NULL,
                endpoint TEXT NOT NULL,
                method TEXT NOT NULL,
                status_code INTEGER,
                latency_ms REAL NOT NULL,
                schema_valid INTEGER NOT NULL,
                sla_compliant INTEGER NOT NULL,
                status TEXT NOT NULL,
                error_detail TEXT
            );

            CREATE TABLE IF NOT EXISTS sla_alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                service_name TEXT NOT NULL,
                severity TEXT NOT NULL,
                alert_type TEXT NOT NULL,
                message TEXT NOT NULL,
                resolved INTEGER DEFAULT 0
            );

            CREATE INDEX IF NOT EXISTS idx_checks_service_time
                ON health_checks(service_name, timestamp DESC);

            CREATE INDEX IF NOT EXISTS idx_alerts_time
                ON sla_alerts(timestamp DESC);
            """
        )


def log_health_check(
    service_name: str,
    endpoint: str,
    method: str,
    status_code: int | None,
    latency_ms: float,
    schema_valid: bool,
    sla_compliant: bool,
    status: str,
    error_detail: str | None = None,
) -> None:
    now = datetime.now(timezone.utc).isoformat()
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO health_checks (
                timestamp, service_name, endpoint, method, status_code,
                latency_ms, schema_valid, sla_compliant, status, error_detail
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                now,
                service_name,
                endpoint,
                method,
                status_code,
                round(latency_ms, 2),
                1 if schema_valid else 0,
                1 if sla_compliant else 0,
                status,
                error_detail,
            ),
        )


def log_sla_alert(
    service_name: str,
    severity: str,
    alert_type: str,
    message: str,
) -> None:
    now = datetime.now(timezone.utc).isoformat()
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO sla_alerts (timestamp, service_name, severity, alert_type, message)
            VALUES (?, ?, ?, ?, ?)
            """,
            (now, service_name, severity, alert_type, message),
        )


if __name__ == "__main__":
    init_db()
    print(f"Base de datos inicializada correctamente en: {DB_PATH.resolve()}")
