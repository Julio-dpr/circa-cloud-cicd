from models.db import get_db
from models.supabase_client import to_row_list

class AuditModel:
    @staticmethod
    def log_action(user_id, user_name, user_role, action, target_type, target_id=None, details=None, ip_address=None):
        """Registra una acción administrativa en la bitácora de auditoría inmutable."""
        try:
            db = get_db()
            cursor = db.cursor()
            cursor.execute("""
                INSERT INTO audit_logs (
                    user_id, user_name, user_role, action, target_type, target_id, details, ip_address
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (user_id, user_name, user_role, action, target_type, target_id, details, ip_address))
            db.commit()
        except Exception as e:
            print(f"[AUDIT LOG ERROR]: {e}")

    @staticmethod
    def get_logs(limit=100, role_filter=None, action_filter=None):
        """Consulta los registros de auditoría más recientes con filtros."""
        db = get_db()
        cursor = db.cursor()
        query = "SELECT * FROM audit_logs WHERE 1=1"
        params = []
        if role_filter:
            query += " AND user_role = ?"
            params.append(role_filter)
        if action_filter:
            query += " AND action = ?"
            params.append(action_filter)

        query += " ORDER BY created_at DESC LIMIT ?"
        params.append(limit)

        cursor.execute(query, params)
        return to_row_list([dict(r) for r in cursor.fetchall()])

