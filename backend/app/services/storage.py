"""Optional durable storage for synthetic demo runs, using a server-only DSN."""
import psycopg
from psycopg.types.json import Jsonb


class PostgresRunStore:
    def __init__(self, dsn):
        self.dsn = dsn
        with self.connect() as conn:
            conn.execute('''CREATE TABLE IF NOT EXISTS grid_accord_runs (
                id uuid PRIMARY KEY, created_at timestamptz NOT NULL DEFAULT now(),
                record jsonb NOT NULL)''')

    def connect(self):
        # Neon transaction pooling rejects statement_timeout in startup options.
        # Set it inside the transaction so the pooler can reuse its connection.
        conn = psycopg.connect(self.dsn, connect_timeout=15)
        try:
            conn.execute("SELECT set_config('statement_timeout', '10000', true)")
        except Exception:
            conn.close()
            raise
        return conn

    def put(self, record):
        with self.connect() as conn:
            conn.execute('INSERT INTO grid_accord_runs (id, record) VALUES (%s, %s) ON CONFLICT (id) DO UPDATE SET record=EXCLUDED.record', (record['id'], Jsonb(record)))
            conn.execute('DELETE FROM grid_accord_runs WHERE id IN (SELECT id FROM grid_accord_runs ORDER BY created_at DESC, id DESC OFFSET 200)')

    def get(self, run_id):
        from uuid import UUID
        try:
            UUID(run_id)
        except ValueError:
            return None
        with self.connect() as conn:
            row = conn.execute('SELECT record FROM grid_accord_runs WHERE id=%s', (run_id,)).fetchone()
        return row[0] if row else None
