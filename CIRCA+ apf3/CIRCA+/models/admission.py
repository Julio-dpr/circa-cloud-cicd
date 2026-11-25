from datetime import datetime
from models.db import get_db
from models.supabase_client import get_supabase, check_supabase_health, to_row_dict, to_row_list

class AdmissionModel:
    @staticmethod
    def generate_next_code():
        """Genera el siguiente código correlativo de postulación para Alto Selva Alegre."""
        if check_supabase_health():
            try:
                supabase = get_supabase()
                res = supabase.table('admissions').select('id', count='exact').execute()
                count = (res.count if res.count is not None else len(res.data or [])) + 1
                year = datetime.now().year
                return f"CIRCA-{year}-ASA-{count:04d}"
            except Exception as e:
                print(f"[Supabase fallback en generate_next_code]: {e}")

        # Fallback SQLite
        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT COUNT(*) FROM admissions")
        count = cursor.fetchone()[0] + 1
        year = datetime.now().year
        return f"CIRCA-{year}-ASA-{count:04d}"

    @staticmethod
    def create(data):
        """Registra una nueva postulación de admisión/matrícula."""
        code = AdmissionModel.generate_next_code()

        if check_supabase_health():
            try:
                supabase = get_supabase()
                max_adm = supabase.table('admissions').select('id').order('id', desc=True).limit(1).execute()
                next_adm_id = (max_adm.data[0]['id'] if max_adm.data else 0) + 1
                payload = {
                    'id': next_adm_id,
                    'application_code': code,
                    'school_id': int(data['school_id']),
                    'level': str(data['level']),
                    'grade': str(data['grade']),
                    'student_first_name': str(data['student_first_name']).strip().title(),
                    'student_last_name': str(data['student_last_name']).strip().title(),
                    'student_dni': str(data['student_dni']).strip(),
                    'student_birth_date': str(data['student_birth_date']),
                    'student_gender': str(data.get('student_gender', 'No especificado')),
                    'student_address': str(data['student_address']).strip(),
                    'has_sis': 1 if data.get('has_sis') else 0,
                    'parent_name': str(data['parent_name']).strip().title(),
                    'parent_dni': str(data['parent_dni']).strip(),
                    'parent_phone': str(data['parent_phone']).strip(),
                    'parent_email': str(data.get('parent_email', '')).strip(),
                    'parent_relationship': str(data.get('parent_relationship', 'Madre')),
                    'doc_dni_student': 1 if data.get('doc_dni_student') else 0,
                    'doc_dni_parent': 1 if data.get('doc_dni_parent') else 0,
                    'doc_birth_cert': 1 if data.get('doc_birth_cert') else 0,
                    'doc_previous_report': 1 if data.get('doc_previous_report') else 0,
                    'status': 'En Revisión',
                    'review_notes': 'Solicitud recibida. En espera de evaluación de vacante.'
                }
                supabase.table('admissions').insert(payload).execute()
            except Exception as e:
                print(f"[Supabase fallback en AdmissionModel.create]: {e}")

        # Replicar siempre en SQLite para mantener sincronía local
        db = get_db()
        cursor = db.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO admissions (
                application_code, school_id, level, grade,
                student_first_name, student_last_name, student_dni, student_birth_date,
                student_gender, student_address, has_sis,
                parent_name, parent_dni, parent_phone, parent_email, parent_relationship,
                doc_dni_student, doc_dni_parent, doc_birth_cert, doc_previous_report,
                status, review_notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'En Revisión', 'Solicitud recibida. En espera de evaluación de vacante.')
        """, (
            code,
            data['school_id'],
            data['level'],
            data['grade'],
            data['student_first_name'].strip().title(),
            data['student_last_name'].strip().title(),
            data['student_dni'].strip(),
            data['student_birth_date'],
            data.get('student_gender', 'No especificado'),
            data['student_address'].strip(),
            1 if data.get('has_sis') else 0,
            data['parent_name'].strip().title(),
            data['parent_dni'].strip(),
            data['parent_phone'].strip(),
            data.get('parent_email', '').strip(),
            data.get('parent_relationship', 'Madre'),
            1 if data.get('doc_dni_student') else 0,
            1 if data.get('doc_dni_parent') else 0,
            1 if data.get('doc_birth_cert') else 0,
            1 if data.get('doc_previous_report') else 0,
        ))
        db.commit()
        return code

    @staticmethod
    def get_by_code(code):
        """Busca una postulación por su código único de expediente."""
        formatted_code = code.strip().upper()

        if check_supabase_health():
            try:
                from models.school import SchoolModel
                supabase = get_supabase()
                res = supabase.table('admissions').select('*').eq('application_code', formatted_code).execute()
                if res.data:
                    adm = res.data[0]
                    school = SchoolModel.get_by_id(adm.get('school_id'))
                    adm['school_name'] = school.name if school else 'I.E. CIRCA'
                    adm['school_address'] = school.address if school else ''
                    adm['school_phone'] = school.phone if school else ''
                    adm['director_name'] = school.director_name if school else ''
                    return to_row_dict(adm)
                return None
            except Exception as e:
                print(f"[Supabase fallback en AdmissionModel.get_by_code]: {e}")

        # Fallback SQLite
        db = get_db()
        cursor = db.cursor()
        cursor.execute("""
            SELECT a.*, s.name as school_name, s.address as school_address, s.phone as school_phone, s.director_name
            FROM admissions a
            JOIN schools s ON a.school_id = s.id
            WHERE a.application_code = ?
        """, (formatted_code,))
        return cursor.fetchone()

    @staticmethod
    def search_by_dni_or_code(query):
        """Busca postulaciones por DNI del alumno, DNI del apoderado o Código."""
        q = query.strip()

        if check_supabase_health():
            try:
                from models.school import SchoolModel
                supabase = get_supabase()
                # PostgREST filtro OR para coincidencia exacta o código
                res = supabase.table('admissions').select('*').or_(
                    f"application_code.ilike.%{q}%,student_dni.eq.{q},parent_dni.eq.{q}"
                ).order('created_at', desc=True).execute()

                items = res.data or []
                for item in items:
                    school = SchoolModel.get_by_id(item.get('school_id'))
                    item['school_name'] = school.name if school else 'I.E. CIRCA'
                    item['school_address'] = school.address if school else ''
                return to_row_list(items)
            except Exception as e:
                print(f"[Supabase fallback en AdmissionModel.search_by_dni_or_code]: {e}")

        # Fallback SQLite
        db = get_db()
        cursor = db.cursor()
        cursor.execute("""
            SELECT a.*, s.name as school_name, s.address as school_address
            FROM admissions a
            JOIN schools s ON a.school_id = s.id
            WHERE UPPER(a.application_code) = UPPER(?) 
               OR a.student_dni = ? 
               OR a.parent_dni = ?
            ORDER BY a.created_at DESC
        """, (q, q, q))
        return cursor.fetchall()

    @staticmethod
    def get_all(school_id=None, status=None):
        """Obtiene todas las postulaciones con filtros opcionales."""
        if check_supabase_health():
            try:
                from models.school import SchoolModel
                supabase = get_supabase()
                q = supabase.table('admissions').select('*')
                if school_id:
                    q = q.eq('school_id', school_id)
                if status:
                    q = q.eq('status', status)
                res = q.order('created_at', desc=True).execute()
                items = res.data or []

                for item in items:
                    school = SchoolModel.get_by_id(item.get('school_id'))
                    item['school_name'] = school.name if school else 'I.E. CIRCA'
                return to_row_list(items)
            except Exception as e:
                print(f"[Supabase fallback en AdmissionModel.get_all]: {e}")

        # Fallback SQLite
        db = get_db()
        cursor = db.cursor()
        query = """
            SELECT a.*, s.name as school_name
            FROM admissions a
            JOIN schools s ON a.school_id = s.id
            WHERE 1=1
        """
        params = []
        if school_id:
            query += " AND a.school_id = ?"
            params.append(school_id)
        if status:
            query += " AND a.status = ?"
            params.append(status)
            
        query += " ORDER BY a.created_at DESC"
        cursor.execute(query, params)
        return cursor.fetchall()

    @staticmethod
    def update_status(admission_id, new_status, notes=None):
        """Actualiza el estado de una postulación y las notas de revisión."""
        if check_supabase_health():
            try:
                from models.school import SchoolModel
                supabase = get_supabase()
                curr_res = supabase.table('admissions').select('school_id, status').eq('id', admission_id).execute()
                if curr_res.data:
                    curr = curr_res.data[0]
                    school_id = curr.get('school_id')
                    prev_status = curr.get('status')

                    update_payload = {
                        'status': new_status,
                        'updated_at': datetime.now().isoformat()
                    }
                    if notes is not None:
                        update_payload['review_notes'] = notes

                    supabase.table('admissions').update(update_payload).eq('id', admission_id).execute()

                    # Actualización de vacantes disponibles
                    if new_status == 'Aprobada' and prev_status != 'Aprobada':
                        SchoolModel.update_vacancies(school_id, change=-1)
                    elif prev_status == 'Aprobada' and new_status != 'Aprobada':
                        SchoolModel.update_vacancies(school_id, change=1)
            except Exception as e:
                print(f"[Supabase fallback en AdmissionModel.update_status]: {e}")

        # Replicar siempre en SQLite
        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT school_id, status FROM admissions WHERE id = ?", (admission_id,))
        curr = cursor.fetchone()
        if not curr:
            return True

        school_id, prev_status = curr['school_id'], curr['status']

        cursor.execute("""
            UPDATE admissions
            SET status = ?, 
                review_notes = COALESCE(?, review_notes),
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (new_status, notes, admission_id))

        if new_status == 'Aprobada' and prev_status != 'Aprobada':
            cursor.execute("UPDATE schools SET available_vacancies = MAX(0, available_vacancies - 1) WHERE id = ?", (school_id,))
        elif prev_status == 'Aprobada' and new_status != 'Aprobada':
            cursor.execute("UPDATE schools SET available_vacancies = available_vacancies + 1 WHERE id = ?", (school_id,))

        db.commit()
        return True

    @staticmethod
    def get_metrics(school_id=None):
        """Obtiene métricas de postulaciones para el panel directivo."""
        if check_supabase_health():
            try:
                supabase = get_supabase()
                q = supabase.table('admissions').select('id, status')
                if school_id:
                    q = q.eq('school_id', school_id)
                res = q.execute()
                items = res.data or []
                metrics = {
                    'total': len(items),
                    'pending': sum(1 for a in items if a.get('status') == 'En Revisión'),
                    'approved': sum(1 for a in items if a.get('status') == 'Aprobada'),
                    'observed': sum(1 for a in items if a.get('status') == 'Observada'),
                    'enrolled': sum(1 for a in items if a.get('status') == 'Matriculado')
                }
                return to_row_dict(metrics)
            except Exception as e:
                print(f"[Supabase fallback en AdmissionModel.get_metrics]: {e}")

        # Fallback SQLite
        db = get_db()
        cursor = db.cursor()
        where_clause = "WHERE school_id = ?" if school_id else ""
        params = (school_id,) if school_id else ()

        cursor.execute(f"""
            SELECT 
                COUNT(*) as total,
                SUM(CASE WHEN status = 'En Revisión' THEN 1 ELSE 0 END) as pending,
                SUM(CASE WHEN status = 'Aprobada' THEN 1 ELSE 0 END) as approved,
                SUM(CASE WHEN status = 'Observada' THEN 1 ELSE 0 END) as observed,
                SUM(CASE WHEN status = 'Matriculado' THEN 1 ELSE 0 END) as enrolled
            FROM admissions
            {where_clause}
        """, params)
        return cursor.fetchone()
