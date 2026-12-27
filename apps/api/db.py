from pathlib import Path
import psycopg
import os
import re
from environment32 import validate, verify

target = validate(os.environ) if any(k in os.environ for k in (
    "FORGEIA_ENV", "FORGEIA_TARGET", "FORGEIA_PORT", "FORGEIA_NETWORK"
)) else None


def connect():
    password = Path("/run/secrets/app").read_text().strip()
    if target and (not re.fullmatch(r"[0-9a-f]{64}", password) or len(set(password)) < 10):
        raise ValueError("Credencial de laboratório inválida")
    connection = psycopg.connect(host="db", dbname="lab", user="app",
                           password=password,
                           connect_timeout=3, options="-c statement_timeout=3000 -c jit=off")  # Consultas curtas: compilar custava mais que ler.
    if target:
        try:
            verify(connection, target)
        except Exception:
            connection.close()
            raise
    return connection
