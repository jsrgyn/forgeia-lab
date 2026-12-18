from pathlib import Path
import psycopg


def connect():
    return psycopg.connect(host="db", dbname="lab", user="app",
                           password=Path("/run/secrets/app").read_text().strip(),
                           connect_timeout=3, options="-c statement_timeout=3000")
