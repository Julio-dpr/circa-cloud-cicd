from models.db import get_db
from models.supabase_client import get_supabase, check_supabase_health, to_row_dict, to_row_list

class SchoolModel:
    @staticmethod
    def get_all():
        """Retorna todos los colegios CIRCA (filtrado a Alto Selva Alegre)."""
        if check_supabase_health():
            try:
                supabase = get_supabase()
                schools_res = supabase.table('schools').select('*').order('id').execute()
                schools = schools_res.data or []
                
                # Obtener estadísticas de postulaciones
                try:
                    adm_res = supabase.table('admissions').select('id, school_id, status').execute()
                    admissions = adm_res.data or []
                except Exception:
                    admissions = []

                for s in schools:
                    s_id = s.get('id')
                    s['total_applications'] = sum(1 for a in admissions if a.get('school_id') == s_id)
                    s['approved_applications'] = sum(1 for a in admissions if a.get('school_id') == s_id and a.get('status') == 'Aprobada')

                return to_row_list(schools)
            except Exception as e:
                print(f"[Supabase fallback en SchoolModel.get_all]: {e}")

        # Fallback SQLite
        db = get_db()
        cursor = db.cursor()
        cursor.execute("""
            SELECT s.*, 
                   COUNT(a.id) as total_applications,
                   SUM(CASE WHEN a.status = 'Aprobada' THEN 1 ELSE 0 END) as approved_applications
            FROM schools s
            LEFT JOIN admissions a ON s.id = a.school_id
            GROUP BY s.id
            ORDER BY s.id ASC
        """)
        return cursor.fetchall()

    @staticmethod
    def get_by_id(school_id):
        """Obtiene un colegio por su ID numérico."""
        if check_supabase_health():
            try:
                supabase = get_supabase()
                res = supabase.table('schools').select('*').eq('id', school_id).execute()
                if res.data:
                    school = res.data[0]
                    try:
                        adm_res = supabase.table('admissions').select('id, status').eq('school_id', school_id).execute()
                        admissions = adm_res.data or []
                    except Exception:
                        admissions = []
                    school['total_applications'] = len(admissions)
                    school['approved_applications'] = sum(1 for a in admissions if a.get('status') == 'Aprobada')
                    return to_row_dict(school)
                return None
            except Exception as e:
                print(f"[Supabase fallback en SchoolModel.get_by_id]: {e}")

        # Fallback SQLite
        db = get_db()
        cursor = db.cursor()
        cursor.execute("""
            SELECT s.*, 
                   COUNT(a.id) as total_applications,
                   SUM(CASE WHEN a.status = 'Aprobada' THEN 1 ELSE 0 END) as approved_applications
            FROM schools s
            LEFT JOIN admissions a ON s.id = a.school_id
            WHERE s.id = ?
            GROUP BY s.id
        """, (school_id,))
        return cursor.fetchone()

    @staticmethod
    def get_by_code(code):
        """Obtiene un colegio por su código (ej: SMP-ASA)."""
        if check_supabase_health():
            try:
                supabase = get_supabase()
                res = supabase.table('schools').select('*').eq('code', code).execute()
                if res.data:
                    return to_row_dict(res.data[0])
                return None
            except Exception as e:
                print(f"[Supabase fallback en SchoolModel.get_by_code]: {e}")

        # Fallback SQLite
        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT * FROM schools WHERE code = ?", (code,))
        return cursor.fetchone()

    @staticmethod
    def update_vacancies(school_id, change=-1):
        """Actualiza el contador de vacantes disponibles tras aprobación."""
        if check_supabase_health():
            try:
                supabase = get_supabase()
                res = supabase.table('schools').select('available_vacancies').eq('id', school_id).execute()
                if res.data:
                    curr_vacancies = res.data[0].get('available_vacancies', 0)
                    new_vacancies = max(0, curr_vacancies + change)
                    supabase.table('schools').update({'available_vacancies': new_vacancies}).eq('id', school_id).execute()
                    return
            except Exception as e:
                print(f"[Supabase fallback en SchoolModel.update_vacancies]: {e}")

        # Fallback SQLite
        db = get_db()
        cursor = db.cursor()
        cursor.execute("""
            UPDATE schools 
            SET available_vacancies = MAX(0, available_vacancies + ?)
            WHERE id = ?
        """, (change, school_id))
        db.commit()

    @staticmethod
    def get_overall_stats():
        """Retorna estadísticas globales para el distrito de Alto Selva Alegre."""
        if check_supabase_health():
            try:
                supabase = get_supabase()
                res = supabase.table('schools').select('id, total_vacancies, available_vacancies').execute()
                schools = res.data or []
                stats = {
                    'total_schools': len(schools),
                    'total_capacity': sum(int(s.get('total_vacancies') or 0) for s in schools),
                    'total_available': sum(int(s.get('available_vacancies') or 0) for s in schools)
                }
                return to_row_dict(stats)
            except Exception as e:
                print(f"[Supabase fallback en SchoolModel.get_overall_stats]: {e}")

        # Fallback SQLite
        db = get_db()
        cursor = db.cursor()
        cursor.execute("""
            SELECT 
                COUNT(id) as total_schools,
                SUM(total_vacancies) as total_capacity,
                SUM(available_vacancies) as total_available
            FROM schools
        """)
        stats = cursor.fetchone()
        return stats
