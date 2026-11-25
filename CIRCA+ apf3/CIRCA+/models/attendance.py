from datetime import date, datetime
from models.db import get_db
from models.supabase_client import get_supabase, check_supabase_health, to_row_dict, to_row_list
from models.student import StudentModel
from models.coins import CoinsModel

class AttendanceModel:
    @staticmethod
    def get_sample_class_students():
        """Lista representativa de estudiantes para el registro interactivo de asistencia."""
        return [
            {'name': 'Mateo André Mamani Quispe', 'dni': '72839102'},
            {'name': 'Camila Belén Torres Prado', 'dni': '73019284'},
            {'name': 'Joaquín Alonso Cáceres Mendoza', 'dni': '74928190'},
            {'name': 'Valeria Nicole Ríos Gómez', 'dni': '75019283'},
            {'name': 'Fabricio David Paredes Linares', 'dni': '71829304'},
            {'name': 'María Pía Quispe Condori', 'dni': '76451298'},
            {'name': 'Álvaro Sebastián Coaguila Vera', 'dni': '77890123'},
            {'name': 'Daniela Fernanda Apaza Zegarra', 'dni': '78912345'}
        ]

    @staticmethod
    def record_qr_scan(qr_token, teacher_user, school_id=None, grade=None, section=None):
        """
        Escanea el QR personal del alumno, identifica al estudiante de forma opaca y segura,
        evalúa la puntualidad y genera automáticamente las CIRCA Coins correspondientes.
        """
        student = StudentModel.get_by_qr_token(qr_token)
        if not student:
            return {'success': False, 'message': 'Código QR no reconocido o estudiante inactivo.'}

        # Validar si el docente tiene filtro de colegio/grado/sección
        target_school_id = school_id or student.school_id
        target_grade = grade or student.grade
        target_section = section or student.section

        now = datetime.now()
        target_date = now.strftime('%Y-%m-%d')
        arrival_time = now.strftime('%H:%M:%S')

        # Verificar si ya existe registro de asistencia para este alumno en la fecha
        existing = None
        if check_supabase_health():
            try:
                supabase = get_supabase()
                res = supabase.table('attendance').select('*').eq('student_id', student.id).eq('date', target_date).execute()
                if res.data:
                    existing = res.data[0]
            except Exception as e:
                print(f"[Supabase check attendance error]: {e}")

        db = get_db()
        cursor = db.cursor()

        if not existing:
            cursor.execute("""
                SELECT * FROM attendance
                WHERE (student_dni = ? OR student_id = ?) AND date = ?
            """, (student.dni, student.id, target_date))
            row = cursor.fetchone()
            if row:
                existing = dict(row)

        if existing:
            return {
                'success': False,
                'already_recorded': True,
                'message': f"El alumno {student.first_name} {student.last_name} ya fue registrado hoy a las {existing.get('arrival_time') or 'hora previa'}.",
                'student': student,
                'existing_record': to_row_dict(existing)
            }

        # Evaluar puntualidad con la regla de horarios
        rule = CoinsModel.get_rule('early_attendance')
        cutoff = rule.punctuality_cutoff_time if rule else '08:00'
        cutoff_full = f"{cutoff}:00" if len(cutoff) == 5 else cutoff
        is_punctual = 1 if arrival_time <= cutoff_full else 0
        status = 'Presente' if is_punctual else 'Tardanza'

        student_full_name = f"{student.first_name} {student.last_name}"
        att_id = None

        if check_supabase_health():
            try:
                supabase = get_supabase()
                max_att = supabase.table('attendance').select('id').order('id', desc=True).limit(1).execute()
                att_id = (max_att.data[0]['id'] if max_att.data else 0) + 1
                payload = {
                    'id': att_id,
                    'student_id': student.id,
                    'school_id': target_school_id,
                    'teacher_user_id': teacher_user['id'],
                    'grade': target_grade,
                    'section': target_section,
                    'student_name': student_full_name,
                    'student_dni': student.dni,
                    'status': status,
                    'is_punctual': is_punctual,
                    'arrival_time': arrival_time,
                    'date': target_date,
                    'scan_method': 'QR',
                    'coins_awarded': 0,
                    'notes': 'Registro mediante escaneo de credencial QR'
                }
                supabase.table('attendance').insert(payload).execute()
            except Exception as e:
                print(f"[Supabase insert attendance error]: {e}")

        if att_id:
            cursor.execute("""
                INSERT OR REPLACE INTO attendance (
                    id, student_id, school_id, teacher_user_id, grade, section,
                    student_name, student_dni, status, is_punctual, arrival_time,
                    date, scan_method, coins_awarded, notes
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'QR', 0, ?)
            """, (
                att_id, student.id, target_school_id, teacher_user['id'], target_grade, target_section,
                student_full_name, student.dni, status,
                is_punctual, arrival_time, target_date,
                'Registro mediante escaneo de credencial QR'
            ))
        else:
            cursor.execute("""
                INSERT INTO attendance (
                    student_id, school_id, teacher_user_id, grade, section,
                    student_name, student_dni, status, is_punctual, arrival_time,
                    date, scan_method, coins_awarded, notes
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'QR', 0, ?)
            """, (
                student.id, target_school_id, teacher_user['id'], target_grade, target_section,
                student_full_name, student.dni, status,
                is_punctual, arrival_time, target_date,
                'Registro mediante escaneo de credencial QR'
            ))
            att_id = cursor.lastrowid
        db.commit()

        # Otorgar CIRCA Coins si llegó puntual
        coins_awarded = 0
        if is_punctual:
            coins_awarded = CoinsModel.award_attendance_coins(
                student_id=student.id,
                teacher_user_id=teacher_user['id'],
                attendance_id=att_id,
                is_punctual=True
            )

        updated_student = StudentModel.get_by_id(student.id)

        return {
            'success': True,
            'student': updated_student,
            'status': status,
            'is_punctual': bool(is_punctual),
            'arrival_time': arrival_time,
            'date': target_date,
            'coins_awarded': coins_awarded,
            'message': f"¡Asistencia de {student.first_name} registrada exitosamente como {status}!"
        }

    @staticmethod
    def get_by_filters(school_id, grade=None, section=None, target_date=None):
        """Consulta registros de asistencia para una fecha, aula y colegio determinado (admite todos los grados/secciones si no se especifican)."""
        if not target_date:
            target_date = date.today().isoformat()

        if check_supabase_health():
            try:
                supabase = get_supabase()
                q = supabase.table('attendance').select('*').eq('school_id', school_id).eq('date', target_date)
                if grade and grade.lower() not in ('todos', ''):
                    q = q.eq('grade', grade)
                if section and section.lower() not in ('todos', ''):
                    q = q.eq('section', section)
                res = q.order('grade').order('section').order('student_name').execute()
                if res.data is not None:
                    return to_row_list(res.data)
            except Exception as e:
                print(f"[Supabase fallback en get_by_filters]: {e}")

        db = get_db()
        cursor = db.cursor()
        query = """
            SELECT a.*, st.student_code, st.photo_url
            FROM attendance a
            LEFT JOIN students st ON a.student_id = st.id
            WHERE a.school_id = ? AND a.date = ?
        """
        params = [school_id, target_date]
        if grade and grade.lower() not in ('todos', ''):
            query += " AND a.grade = ?"
            params.append(grade)
        if section and section.lower() not in ('todos', ''):
            query += " AND a.section = ?"
            params.append(section)
        query += " ORDER BY a.grade ASC, a.section ASC, a.student_name ASC"
        cursor.execute(query, params)
        return to_row_list([dict(r) for r in cursor.fetchall()])

    @staticmethod
    def get_student_history(student_id, limit=60):
        """Obtiene el historial de asistencia y puntualidad de un estudiante para el padre de familia."""
        if check_supabase_health():
            try:
                supabase = get_supabase()
                res = supabase.table('attendance').select('*').eq('student_id', student_id).order('date', desc=True).limit(limit).execute()
                if res.data is not None:
                    records = res.data
                    sc_res = supabase.table('schools').select('id, name').execute()
                    sc_map = {s['id']: s['name'] for s in (sc_res.data or [])}
                    u_res = supabase.table('users').select('id, full_name').execute()
                    u_map = {u['id']: u['full_name'] for u in (u_res.data or [])}
                    for r in records:
                        r['school_name'] = sc_map.get(r.get('school_id'), 'I.E. CIRCA')
                        r['teacher_name'] = u_map.get(r.get('teacher_user_id'), 'Docente')
                    return to_row_list(records)
            except Exception as e:
                print(f"[Supabase fallback en get_student_history]: {e}")

        db = get_db()
        cursor = db.cursor()
        cursor.execute("""
            SELECT a.*, s.name as school_name, u.full_name as teacher_name
            FROM attendance a
            JOIN schools s ON a.school_id = s.id
            LEFT JOIN users u ON a.teacher_user_id = u.id
            WHERE a.student_id = ? OR a.student_dni = (SELECT dni FROM students WHERE id = ?)
            ORDER BY a.date DESC, a.arrival_time DESC
            LIMIT ?
        """, (student_id, student_id, limit))
        return to_row_list([dict(r) for r in cursor.fetchall()])

    @staticmethod
    def record_single(school_id, grade, section, student_name, student_dni, status, target_date, notes=None):
        """Inserta o actualiza el registro de asistencia manual de un estudiante en Supabase y SQLite."""
        st_id = None
        st = StudentModel.get_by_dni(student_dni)
        if st:
            st_id = st.get('id')

        if check_supabase_health():
            try:
                supabase = get_supabase()
                existing_res = supabase.table('attendance').select('id').eq('school_id', school_id).eq('student_dni', student_dni).eq('date', target_date).execute()
                if existing_res.data:
                    supabase.table('attendance').update({
                        'status': status,
                        'notes': notes
                    }).eq('id', existing_res.data[0]['id']).execute()
                else:
                    max_att = supabase.table('attendance').select('id').order('id', desc=True).limit(1).execute()
                    new_id = (max_att.data[0]['id'] if max_att.data else 0) + 1
                    supabase.table('attendance').insert({
                        'id': new_id,
                        'school_id': school_id,
                        'student_id': st_id,
                        'grade': grade,
                        'section': section,
                        'student_name': student_name,
                        'student_dni': student_dni,
                        'status': status,
                        'date': target_date,
                        'scan_method': 'Manual',
                        'notes': notes
                    }).execute()
            except Exception as e:
                print(f"[Supabase error en record_single]: {e}")

        db = get_db()
        cursor = db.cursor()
        cursor.execute("""
            SELECT id FROM attendance
            WHERE school_id = ? AND student_dni = ? AND date = ?
        """, (school_id, student_dni, target_date))
        existing = cursor.fetchone()

        if existing:
            cursor.execute("""
                UPDATE attendance
                SET status = ?, notes = COALESCE(?, notes)
                WHERE id = ?
            """, (status, notes, existing['id']))
        else:
            cursor.execute("""
                INSERT INTO attendance (
                    school_id, student_id, grade, section, student_name, student_dni,
                    status, date, scan_method, notes
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'Manual', ?)
            """, (school_id, st_id, grade, section, student_name, student_dni, status, target_date, notes))

        db.commit()

    @staticmethod
    def get_daily_summary(school_id, target_date=None):
        """Retorna el conteo de Presentes, Tardanzas y Faltas de un colegio en una fecha."""
        if not target_date:
            target_date = date.today().isoformat()

        if check_supabase_health():
            try:
                supabase = get_supabase()
                res = supabase.table('attendance').select('status').eq('school_id', school_id).eq('date', target_date).execute()
                if res.data is not None:
                    records = res.data
                    summary = {
                        'total_recorded': len(records),
                        'presents': sum(1 for r in records if r.get('status') == 'Presente'),
                        'lates': sum(1 for r in records if r.get('status') == 'Tardanza'),
                        'excused': sum(1 for r in records if r.get('status') == 'Falta Justificada'),
                        'unexcused': sum(1 for r in records if r.get('status') == 'Falta Injustificada')
                    }
                    return to_row_dict(summary)
            except Exception as e:
                print(f"[Supabase fallback en get_daily_summary]: {e}")

        db = get_db()
        cursor = db.cursor()
        cursor.execute("""
            SELECT 
                COUNT(*) as total_recorded,
                SUM(CASE WHEN status = 'Presente' THEN 1 ELSE 0 END) as presents,
                SUM(CASE WHEN status = 'Tardanza' THEN 1 ELSE 0 END) as lates,
                SUM(CASE WHEN status = 'Falta Justificada' THEN 1 ELSE 0 END) as excused,
                SUM(CASE WHEN status = 'Falta Injustificada' THEN 1 ELSE 0 END) as unexcused
            FROM attendance
            WHERE school_id = ? AND date = ?
        """, (school_id, target_date))
        row = cursor.fetchone()
        return to_row_dict(dict(row)) if row else None

    @staticmethod
    def get_school_punctuality_stats(school_id=None):
        """Estadísticas institucionales de asistencia para el Director y Administrador."""
        if check_supabase_health():
            try:
                supabase = get_supabase()
                q = supabase.table('attendance').select('status, coins_awarded')
                if school_id:
                    q = q.eq('school_id', school_id)
                res = q.execute()
                if res.data is not None:
                    records = res.data
                    stats = {
                        'total_attendance_records': len(records),
                        'total_present': sum(1 for r in records if r.get('status') == 'Presente'),
                        'total_tardy': sum(1 for r in records if r.get('status') == 'Tardanza'),
                        'total_coins_awarded': sum((r.get('coins_awarded') or 0) for r in records)
                    }
                    return to_row_dict(stats)
            except Exception as e:
                print(f"[Supabase fallback en get_school_punctuality_stats]: {e}")

        db = get_db()
        cursor = db.cursor()
        where_clause = "WHERE school_id = ?" if school_id else ""
        params = (school_id,) if school_id else ()

        cursor.execute(f"""
            SELECT 
                COUNT(*) as total_attendance_records,
                SUM(CASE WHEN status = 'Presente' THEN 1 ELSE 0 END) as total_present,
                SUM(CASE WHEN status = 'Tardanza' THEN 1 ELSE 0 END) as total_tardy,
                SUM(coins_awarded) as total_coins_awarded
            FROM attendance
            {where_clause}
        """, params)
        row = cursor.fetchone()
        return to_row_dict(dict(row)) if row else None
