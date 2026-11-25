import io
import base64
import secrets
import qrcode
from models.db import get_db
from models.supabase_client import get_supabase, check_supabase_health, to_row_dict, to_row_list

class StudentModel:
    @staticmethod
    def generate_qr_token():
        """Genera un token aleatorio opaco y seguro para el código QR."""
        return f"circa_qr_{secrets.token_urlsafe(16)}"

    @staticmethod
    def generate_qr_base64(qr_token):
        """Genera una imagen PNG del código QR codificada en Base64 para visualización directa."""
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_M,
            box_size=8,
            border=2,
        )
        qr.add_data(qr_token)
        qr.make(fit=True)
        img = qr.make_image(fill_color="#004D20", back_color="#FFFFFF")
        
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        b64 = base64.b64encode(buf.getvalue()).decode("utf-8")
        return f"data:image/png;base64,{b64}"

    @staticmethod
    def get_by_id(student_id):
        """Obtiene el estudiante por su ID junto con el nombre del colegio y saldos."""
        if check_supabase_health():
            try:
                supabase = get_supabase()
                res = supabase.table('students').select('*').eq('id', student_id).execute()
                if res.data:
                    st = res.data[0]
                    # Enriquecer con colegio
                    sc = supabase.table('schools').select('name, code, color_accent').eq('id', st['school_id']).execute()
                    if sc.data:
                        st['school_name'] = sc.data[0].get('name')
                        st['school_code'] = sc.data[0].get('code')
                        st['color_accent'] = sc.data[0].get('color_accent')
                    # Enriquecer con billeteras
                    cw = supabase.table('coin_wallets').select('balance').eq('student_id', student_id).execute()
                    st['coin_balance'] = cw.data[0]['balance'] if cw.data else 0
                    mw = supabase.table('money_wallets').select('balance').eq('student_id', student_id).execute()
                    st['money_balance'] = float(mw.data[0]['balance']) if mw.data else 0.00
                    return to_row_dict(st)
                return None
            except Exception as e:
                print(f"[Supabase fallback en StudentModel.get_by_id]: {e}")

        db = get_db()
        cursor = db.cursor()
        cursor.execute("""
            SELECT st.*, s.name as school_name, s.code as school_code, s.color_accent,
                   cw.balance as coin_balance, mw.balance as money_balance
            FROM students st
            JOIN schools s ON st.school_id = s.id
            LEFT JOIN coin_wallets cw ON st.id = cw.student_id
            LEFT JOIN money_wallets mw ON st.id = mw.student_id
            WHERE st.id = ?
        """, (student_id,))
        row = cursor.fetchone()
        return to_row_dict(dict(row)) if row else None

    @staticmethod
    def get_by_dni(dni):
        """Busca un estudiante por su DNI (en Supabase y fallback local SQLite)."""
        clean_dni = dni.strip()
        if check_supabase_health():
            try:
                supabase = get_supabase()
                res = supabase.table('students').select('*').eq('dni', clean_dni).execute()
                if res.data:
                    st = res.data[0]
                    sc = supabase.table('schools').select('name, code').eq('id', st['school_id']).execute()
                    if sc.data:
                        st['school_name'] = sc.data[0].get('name')
                        st['school_code'] = sc.data[0].get('code')
                    return to_row_dict(st)
            except Exception as e:
                print(f"[Supabase fallback en StudentModel.get_by_dni]: {e}")

        db = get_db()
        cursor = db.cursor()
        cursor.execute("""
            SELECT st.*, s.name as school_name
            FROM students st
            JOIN schools s ON st.school_id = s.id
            WHERE st.dni = ?
        """, (clean_dni,))
        row = cursor.fetchone()
        return to_row_dict(dict(row)) if row else None

    @staticmethod
    def get_by_qr_token(qr_token):
        """Identifica al alumno a partir de su token QR opaco."""
        if not qr_token:
            return None
        token = qr_token.strip()
        if check_supabase_health():
            try:
                supabase = get_supabase()
                res = supabase.table('students').select('*').eq('qr_token', token).eq('is_active', 1).execute()
                if res.data:
                    st = res.data[0]
                    sc = supabase.table('schools').select('name, code').eq('id', st['school_id']).execute()
                    if sc.data:
                        st['school_name'] = sc.data[0].get('name')
                        st['school_code'] = sc.data[0].get('code')
                    cw = supabase.table('coin_wallets').select('balance').eq('student_id', st['id']).execute()
                    st['coin_balance'] = cw.data[0]['balance'] if cw.data else 0
                    mw = supabase.table('money_wallets').select('balance').eq('student_id', st['id']).execute()
                    st['money_balance'] = float(mw.data[0]['balance']) if mw.data else 0.00
                    return to_row_dict(st)
                return None
            except Exception as e:
                print(f"[Supabase fallback en StudentModel.get_by_qr_token]: {e}")

        db = get_db()
        cursor = db.cursor()
        cursor.execute("""
            SELECT st.*, s.name as school_name, s.code as school_code,
                   cw.balance as coin_balance, mw.balance as money_balance
            FROM students st
            JOIN schools s ON st.school_id = s.id
            LEFT JOIN coin_wallets cw ON st.id = cw.student_id
            LEFT JOIN money_wallets mw ON st.id = mw.student_id
            WHERE st.qr_token = ? AND st.is_active = 1
        """, (token,))
        row = cursor.fetchone()
        return to_row_dict(dict(row)) if row else None

    @staticmethod
    def get_by_parent(parent_user_id):
        """Obtiene la lista de hijos vinculados y verificados a un padre de familia."""
        if check_supabase_health():
            try:
                supabase = get_supabase()
                ps_res = supabase.table('parent_students').select('student_id, relationship, is_verified').eq('parent_user_id', parent_user_id).execute()
                links = ps_res.data or []
                children = []
                for link in links:
                    s_id = link['student_id']
                    st = StudentModel.get_by_id(s_id)
                    if st and st.get('is_active', 1) == 1:
                        st_dict = dict(st)
                        st_dict['relationship'] = link.get('relationship', 'Madre')
                        st_dict['is_verified'] = link.get('is_verified', 1)
                        children.append(st_dict)
                return to_row_list(children)
            except Exception as e:
                print(f"[Supabase fallback en StudentModel.get_by_parent]: {e}")

        db = get_db()
        cursor = db.cursor()
        cursor.execute("""
            SELECT st.*, s.name as school_name, s.code as school_code,
                   ps.relationship, ps.is_verified,
                   COALESCE(cw.balance, 0) as coin_balance,
                   COALESCE(mw.balance, 0.00) as money_balance
            FROM parent_students ps
            JOIN students st ON ps.student_id = st.id
            JOIN schools s ON st.school_id = s.id
            LEFT JOIN coin_wallets cw ON st.id = cw.student_id
            LEFT JOIN money_wallets mw ON st.id = mw.student_id
            WHERE ps.parent_user_id = ? AND st.is_active = 1
            ORDER BY st.first_name ASC
        """, (parent_user_id,))
        rows = cursor.fetchall()
        return to_row_list([dict(r) for r in rows])

    @staticmethod
    def get_by_school_grade_section(school_id, grade=None, section=None):
        """Retorna los alumnos de un aula específica o de todo el colegio si no se especifican grado/sección."""
        if check_supabase_health():
            try:
                supabase = get_supabase()
                q = supabase.table('students').select('*').eq('school_id', school_id).eq('is_active', 1)
                if grade and grade.lower() not in ('todos', ''):
                    q = q.eq('grade', grade)
                if section and section.lower() not in ('todos', ''):
                    q = q.eq('section', section)
                res = q.order('grade').order('section').order('last_name').execute()
                students = res.data or []
                for st in students:
                    cw = supabase.table('coin_wallets').select('balance').eq('student_id', st['id']).execute()
                    st['coin_balance'] = cw.data[0]['balance'] if cw.data else 0
                    mw = supabase.table('money_wallets').select('balance').eq('student_id', st['id']).execute()
                    st['money_balance'] = float(mw.data[0]['balance']) if mw.data else 0.00
                return to_row_list(students)
            except Exception as e:
                print(f"[Supabase fallback en StudentModel.get_by_school_grade_section]: {e}")

        db = get_db()
        cursor = db.cursor()
        query = """
            SELECT st.*, s.name as school_name,
                   COALESCE(cw.balance, 0) as coin_balance,
                   COALESCE(mw.balance, 0.00) as money_balance
            FROM students st
            JOIN schools s ON st.school_id = s.id
            LEFT JOIN coin_wallets cw ON st.id = cw.student_id
            LEFT JOIN money_wallets mw ON st.id = mw.student_id
            WHERE st.school_id = ? AND st.is_active = 1
        """
        params = [school_id]
        if grade and grade.lower() not in ('todos', ''):
            query += " AND st.grade = ?"
            params.append(grade)
        if section and section.lower() not in ('todos', ''):
            query += " AND st.section = ?"
            params.append(section)
        query += " ORDER BY st.grade ASC, st.section ASC, st.last_name ASC, st.first_name ASC"
        cursor.execute(query, params)
        rows = cursor.fetchall()
        return to_row_list([dict(r) for r in rows])

    @staticmethod
    def create_student(data, parent_user_id=None, relationship='Madre'):
        """Crea un nuevo alumno, genera su token QR, billetera de monedas y billetera monetaria."""
        first_name = data['first_name'].strip().title()
        last_name = data['last_name'].strip().title()
        dni = data['dni'].strip()
        school_id = int(data['school_id'])
        grade = data['grade'].strip()
        section = data.get('section', 'A').strip().upper()
        birth_date = data.get('birth_date')
        gender = data.get('gender', 'No especificado')

        # Si el alumno ya existe con ese DNI, vincularlo y retornar su ID
        existing = StudentModel.get_by_dni(dni)
        if existing:
            if parent_user_id:
                StudentModel.link_parent_student(parent_user_id, existing['id'], relationship)
            return existing['id']

        qr_token = StudentModel.generate_qr_token()

        if check_supabase_health():
            try:
                supabase = get_supabase()
                max_id_res = supabase.table('students').select('id').order('id', desc=True).limit(1).execute()
                next_id = (max_id_res.data[0]['id'] if max_id_res.data else 0) + 1
                student_code = f"ALU-2026-{next_id:04d}"

                payload = {
                    'id': next_id,
                    'student_code': student_code,
                    'qr_token': qr_token,
                    'first_name': first_name,
                    'last_name': last_name,
                    'dni': dni,
                    'birth_date': birth_date,
                    'gender': gender,
                    'school_id': school_id,
                    'grade': grade,
                    'section': section,
                    'is_active': 1
                }
                res = supabase.table('students').insert(payload).execute()
                if res.data:
                    student_id = res.data[0]['id']
                    try:
                        max_cw = supabase.table('coin_wallets').select('id').order('id', desc=True).limit(1).execute()
                        next_cw_id = (max_cw.data[0]['id'] if max_cw.data else 0) + 1
                        supabase.table('coin_wallets').insert({'id': next_cw_id, 'student_id': student_id, 'balance': 0}).execute()
                    except Exception as e:
                        print(f"[Supabase coin_wallet create error]: {e}")

                    try:
                        max_mw = supabase.table('money_wallets').select('id').order('id', desc=True).limit(1).execute()
                        next_mw_id = (max_mw.data[0]['id'] if max_mw.data else 0) + 1
                        supabase.table('money_wallets').insert({'id': next_mw_id, 'student_id': student_id, 'balance': 0.00}).execute()
                    except Exception as e:
                        print(f"[Supabase money_wallet create error]: {e}")

                    if parent_user_id:
                        try:
                            max_ps = supabase.table('parent_students').select('id').order('id', desc=True).limit(1).execute()
                            next_ps_id = (max_ps.data[0]['id'] if max_ps.data else 0) + 1
                            supabase.table('parent_students').insert({
                                'id': next_ps_id,
                                'parent_user_id': parent_user_id,
                                'student_id': student_id,
                                'relationship': relationship,
                                'is_verified': 1
                            }).execute()
                        except Exception as e:
                            print(f"[Supabase link_parent_student error]: {e}")

                    # Replicar en SQLite para coherencia local
                    try:
                        db = get_db()
                        cursor = db.cursor()
                        cursor.execute("""
                            INSERT OR REPLACE INTO students (
                                id, student_code, qr_token, first_name, last_name, dni,
                                birth_date, gender, school_id, grade, section, is_active
                            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
                        """, (student_id, student_code, qr_token, first_name, last_name, dni, birth_date, gender, school_id, grade, section))
                        cursor.execute("INSERT OR IGNORE INTO coin_wallets (student_id, balance) VALUES (?, 0)", (student_id,))
                        cursor.execute("INSERT OR IGNORE INTO money_wallets (student_id, balance) VALUES (?, 0.00)", (student_id,))
                        if parent_user_id:
                            cursor.execute("""
                                INSERT OR IGNORE INTO parent_students (parent_user_id, student_id, relationship, is_verified)
                                VALUES (?, ?, ?, 1)
                            """, (parent_user_id, student_id, relationship))
                        db.commit()
                    except Exception:
                        pass

                    return student_id
            except Exception as e:
                print(f"[Supabase fallback en StudentModel.create_student]: {e}")

        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT COUNT(*) FROM students")
        count = cursor.fetchone()[0] + 1
        student_code = f"ALU-2026-{count:04d}"

        try:
            cursor.execute("""
                INSERT INTO students (
                    student_code, qr_token, first_name, last_name, dni,
                    birth_date, gender, school_id, grade, section, is_active
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
            """, (student_code, qr_token, first_name, last_name, dni, birth_date, gender, school_id, grade, section))
            student_id = cursor.lastrowid
        except Exception:
            cursor.execute("SELECT id FROM students WHERE dni = ?", (dni,))
            row = cursor.fetchone()
            student_id = row[0] if row else None

        if student_id:
            cursor.execute("INSERT OR IGNORE INTO coin_wallets (student_id, balance) VALUES (?, 0)", (student_id,))
            cursor.execute("INSERT OR IGNORE INTO money_wallets (student_id, balance) VALUES (?, 0.00)", (student_id,))

            if parent_user_id:
                cursor.execute("""
                    INSERT OR IGNORE INTO parent_students (parent_user_id, student_id, relationship, is_verified)
                    VALUES (?, ?, ?, 1)
                """, (parent_user_id, student_id, relationship))

            db.commit()
        return student_id

    @staticmethod
    def link_parent_student(parent_user_id, student_id, relationship='Padre'):
        """Vincula un estudiante existente con un apoderado en parent_students."""
        if check_supabase_health():
            try:
                supabase = get_supabase()
                existing = supabase.table('parent_students').select('id').eq('parent_user_id', parent_user_id).eq('student_id', student_id).execute()
                if not existing.data:
                    max_ps = supabase.table('parent_students').select('id').order('id', desc=True).limit(1).execute()
                    next_ps_id = (max_ps.data[0]['id'] if max_ps.data else 0) + 1
                    supabase.table('parent_students').insert({
                        'id': next_ps_id,
                        'parent_user_id': parent_user_id,
                        'student_id': student_id,
                        'relationship': relationship,
                        'is_verified': 1
                    }).execute()
                return True
            except Exception as e:
                print(f"[Supabase fallback en StudentModel.link_parent_student]: {e}")

        db = get_db()
        cursor = db.cursor()
        cursor.execute("""
            INSERT OR IGNORE INTO parent_students (parent_user_id, student_id, relationship, is_verified)
            VALUES (?, ?, ?, 1)
        """, (parent_user_id, student_id, relationship))
        db.commit()
        return True

    @staticmethod
    def revoke_and_regenerate_qr(student_id):
        """Revoca el QR actual de un estudiante y genera uno nuevo."""
        new_token = StudentModel.generate_qr_token()
        if check_supabase_health():
            try:
                supabase = get_supabase()
                supabase.table('students').update({'qr_token': new_token}).eq('id', student_id).execute()
                return new_token
            except Exception as e:
                print(f"[Supabase fallback en StudentModel.revoke_and_regenerate_qr]: {e}")

        db = get_db()
        cursor = db.cursor()
        cursor.execute("UPDATE students SET qr_token = ? WHERE id = ?", (new_token, student_id))
        db.commit()
        return new_token

    @staticmethod
    def update_student(student_id, data):
        """Actualiza los datos de un estudiante en Supabase y SQLite."""
        payload = {}
        for key in ['first_name', 'last_name', 'dni', 'birth_date', 'gender', 'school_id', 'grade', 'section', 'is_active']:
            if key in data and data[key] is not None:
                payload[key] = data[key]

        if check_supabase_health():
            try:
                supabase = get_supabase()
                supabase.table('students').update(payload).eq('id', student_id).execute()
            except Exception as e:
                print(f"[Supabase error en update_student]: {e}")

        db = get_db()
        cursor = db.cursor()
        fields = []
        vals = []
        for k, v in payload.items():
            fields.append(f"{k} = ?")
            vals.append(v)
        if fields:
            vals.append(student_id)
            cursor.execute(f"UPDATE students SET {', '.join(fields)} WHERE id = ?", vals)
            db.commit()
        return True

    @staticmethod
    def delete_student(student_id):
        """Desactiva o elimina un estudiante en Supabase y SQLite."""
        if check_supabase_health():
            try:
                supabase = get_supabase()
                supabase.table('students').update({'is_active': 0}).eq('id', student_id).execute()
            except Exception as e:
                print(f"[Supabase error en delete_student]: {e}")

        db = get_db()
        cursor = db.cursor()
        cursor.execute("UPDATE students SET is_active = 0 WHERE id = ?", (student_id,))
        db.commit()
        return True
