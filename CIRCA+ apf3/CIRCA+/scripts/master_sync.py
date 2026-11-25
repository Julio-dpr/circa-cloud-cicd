import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import sqlite3
from models.supabase_client import get_supabase

def sync_all():
    sb = get_supabase()
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    db_path = os.path.join(base_dir, 'database', 'circa.db')
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    print("1. Descargando todas las tablas de Supabase y replicando exactamente en SQLite...")
    tables = [
        'schools', 'users', 'students', 'parent_students', 'admissions',
        'announcements', 'attendance', 'yape_settings', 'coin_rules',
        'coin_wallets', 'coin_transactions', 'workshops',
        'workshop_participations', 'class_participations',
        'money_wallets', 'recharge_requests', 'money_transactions', 'audit_logs'
    ]

    for tbl in tables:
        sb_data = sb.table(tbl).select('*').execute().data or []
        print(f"  Tabla '{tbl}': {len(sb_data)} registros en Supabase")
        if sb_data:
            c.execute(f"PRAGMA table_info({tbl})")
            sqlite_cols = {col[1] for col in c.fetchall()}

            # Filter columns that exist in SQLite
            valid_cols = [k for k in sb_data[0].keys() if k in sqlite_cols]
            placeholders = ", ".join(["?"] * len(valid_cols))
            col_names = ", ".join(valid_cols)

            c.execute(f"DELETE FROM {tbl}")
            for row in sb_data:
                vals = [row.get(col) for col in valid_cols]
                c.execute(f"INSERT OR REPLACE INTO {tbl} ({col_names}) VALUES ({placeholders})", vals)
            conn.commit()

    print("\n¡SINCRONIZACIÓN MAESTRA COMPLETADA! SQLite y Supabase tienen exactamente los mismos datos e IDs.")

if __name__ == '__main__':
    sync_all()
