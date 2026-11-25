"""
Script para sincronizar y migrar datos de SQLite local (circa.db) hacia Supabase en la nube.
Uso: python scripts/migrate_sqlite_to_supabase.py
"""
import os
import sqlite3
from supabase import create_client

SUPABASE_URL = os.environ.get('SUPABASE_URL', 'https://jrzdnhyfekqalygywsxg.supabase.co')
SUPABASE_KEY = os.environ.get('SUPABASE_KEY', 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImpyemRuaHlmZWtxYWx5Z3l3c3hnIiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTMyMzg1NDAsImV4cCI6MjEwODgxNDU0MH0.Lar8ayqknO3DhHYp05GxB7SkBQjz9JVSOLLNzRtw8uE')

def migrate():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    db_path = os.path.join(base_dir, 'database', 'circa.db')

    if not os.path.exists(db_path):
        print(f"[ERROR] No se encontró la base de datos local en {db_path}")
        return

    print("Conectando con Supabase...")
    supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    # Tablas en orden estricto de dependencias foráneas
    tables = [
        'schools', 'users', 'students', 'parent_students', 'admissions',
        'announcements', 'attendance', 'yape_settings', 'coin_rules',
        'coin_wallets', 'coin_transactions', 'workshops',
        'workshop_participations', 'class_participations',
        'money_wallets', 'recharge_requests', 'money_transactions', 'audit_logs'
    ]

    for table in tables:
        print(f"\n--- Migrando tabla: {table} ---")
        cursor.execute(f"SELECT * FROM {table}")
        rows = cursor.fetchall()
        print(f"Total registros en SQLite: {len(rows)}")

        if not rows:
            continue

        records = [dict(r) for r in rows]

        try:
            response = supabase.table(table).upsert(records).execute()
            print(f"[OK] {table} sincronizada exitosamente ({len(records)} filas procesadas).")
        except Exception as e:
            print(f"[ERROR en {table}]: {e}")

    print("\nProceso de sincronización finalizado.")

if __name__ == '__main__':
    migrate()
