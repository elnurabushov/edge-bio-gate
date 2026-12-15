import os
import time
import psycopg2
from psycopg2.extras import RealDictCursor

DB_HOST = os.getenv("DB_HOST", "db")
DB_NAME = os.getenv("POSTGRES_DB", "edgebiogate_db")
DB_USER = os.getenv("POSTGRES_USER", "edgeuser")
DB_PASSWORD = os.getenv("POSTGRES_PASSWORD", "change-this-password")

def get_db_connection():
    return psycopg2.connect(
        host=DB_HOST,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        cursor_factory=RealDictCursor,
    )

def _connect_with_retry(retries=5, delay=2):
    last_err = None
    for attempt in range(1, retries + 1):
        try:
            return get_db_connection()
        except psycopg2.OperationalError as exc:
            last_err = exc
            if attempt < retries:
                time.sleep(delay)
    raise last_err

def init_db():
    conn = _connect_with_retry(retries=5, delay=2)
    cur = conn.cursor()
    cur.execute("CREATE EXTENSION IF NOT EXISTS vector;")
    cur.execute("CREATE TABLE IF NOT EXISTS regions (id SERIAL PRIMARY KEY, name VARCHAR(100) UNIQUE NOT NULL)")
    cur.execute("CREATE TABLE IF NOT EXISTS admin_users (id SERIAL PRIMARY KEY, username VARCHAR(50) UNIQUE NOT NULL, password VARCHAR(255) NOT NULL, role VARCHAR(20) DEFAULT 'subadmin', region_id INTEGER REFERENCES regions(id), permissions JSONB DEFAULT '{}'::jsonb)")
    cur.execute("CREATE TABLE IF NOT EXISTS users (id SERIAL PRIMARY KEY, full_name VARCHAR(255), qr_id VARCHAR(100) UNIQUE, region_id INTEGER REFERENCES regions(id), embedding vector(512), created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
    cur.execute("DO $$ BEGIN BEGIN ALTER TABLE users ADD COLUMN full_name VARCHAR(255); EXCEPTION WHEN duplicate_column THEN END; BEGIN ALTER TABLE users ADD COLUMN qr_id VARCHAR(100) UNIQUE; EXCEPTION WHEN duplicate_column THEN END; BEGIN ALTER TABLE users ADD COLUMN region_id INTEGER REFERENCES regions(id); EXCEPTION WHEN duplicate_column THEN END; BEGIN ALTER TABLE users ADD COLUMN embedding vector(512); EXCEPTION WHEN duplicate_column THEN END; BEGIN ALTER TABLE users ADD COLUMN created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP; EXCEPTION WHEN duplicate_column THEN END; END $$;")
    cur.execute("CREATE TABLE IF NOT EXISTS access_logs (id SERIAL PRIMARY KEY, user_id INTEGER, status VARCHAR(50), captured_image VARCHAR(255), cargo_barcode VARCHAR(100), region_id INTEGER REFERENCES regions(id), created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
    cur.execute("DO $$ BEGIN BEGIN ALTER TABLE access_logs ADD COLUMN captured_image VARCHAR(255); EXCEPTION WHEN duplicate_column THEN END; BEGIN ALTER TABLE access_logs ADD COLUMN cargo_barcode VARCHAR(100); EXCEPTION WHEN duplicate_column THEN END; BEGIN ALTER TABLE access_logs ADD COLUMN region_id INTEGER REFERENCES regions(id); EXCEPTION WHEN duplicate_column THEN END; END $$;")
    cur.execute("CREATE TABLE IF NOT EXISTS ip_regions (id SERIAL PRIMARY KEY, ip_address VARCHAR(50) UNIQUE NOT NULL, region_id INTEGER REFERENCES regions(id))")
    cur.execute("DO $$ BEGIN BEGIN ALTER TABLE admin_users ADD COLUMN permissions JSONB DEFAULT '{}'::jsonb; EXCEPTION WHEN duplicate_column THEN END; END $$;")
    cur.execute("CREATE TABLE IF NOT EXISTS system_audit_logs (id SERIAL PRIMARY KEY, admin_id INTEGER REFERENCES admin_users(id) ON DELETE SET NULL, action VARCHAR(255) NOT NULL, details TEXT, ip_address VARCHAR(50), created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
    cur.execute("INSERT INTO regions (name) VALUES ('Headquarters'), ('Branch Office') ON CONFLICT DO NOTHING")
    cur.execute("INSERT INTO admin_users (username, password, role) VALUES ('admin', 'admin123', 'superadmin') ON CONFLICT DO NOTHING")
    conn.commit()
    cur.close()
    conn.close()
    print("Database schema initialized successfully.")
