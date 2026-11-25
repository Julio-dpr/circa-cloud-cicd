from werkzeug.security import generate_password_hash, check_password_hash
from models.db import get_db
from models.supabase_client import get_supabase, check_supabase_health, to_row_dict, to_row_list

class UserModel:
    @staticmethod
    def get_by_id(user_id):
        if check_supabase_health():
            try:
                supabase = get_supabase()
                res = supabase.table('users').select('*').eq('id', user_id).execute()
                if res.data:
                    u = res.data[0]
                    if u.get('school_id'):
                        sc = supabase.table('schools').select('name, code').eq('id', u['school_id']).execute()
                        if sc.data:
                            u['school_name'] = sc.data[0].get('name')
                            u['school_code'] = sc.data[0].get('code')
                    return to_row_dict(u)
            except Exception as e:
                print(f"[Supabase fallback en UserModel.get_by_id]: {e}")

        db = get_db()
        cursor = db.cursor()
        cursor.execute("""
            SELECT u.*, s.name as school_name, s.code as school_code
            FROM users u
            LEFT JOIN schools s ON u.school_id = s.id
            WHERE u.id = ?
        """, (user_id,))
        row = cursor.fetchone()
        return to_row_dict(dict(row)) if row else None

    @staticmethod
    def get_by_username(username):
        if check_supabase_health():
            try:
                supabase = get_supabase()
                res = supabase.table('users').select('*').eq('username', username.strip()).execute()
                if res.data:
                    u = res.data[0]
                    if u.get('school_id'):
                        sc = supabase.table('schools').select('name, code').eq('id', u['school_id']).execute()
                        if sc.data:
                            u['school_name'] = sc.data[0].get('name')
                            u['school_code'] = sc.data[0].get('code')
                    return to_row_dict(u)
            except Exception as e:
                print(f"[Supabase fallback en UserModel.get_by_username]: {e}")

        db = get_db()
        cursor = db.cursor()
        cursor.execute("""
            SELECT u.*, s.name as school_name, s.code as school_code
            FROM users u
            LEFT JOIN schools s ON u.school_id = s.id
            WHERE u.username = ?
        """, (username.strip(),))
        row = cursor.fetchone()
        return to_row_dict(dict(row)) if row else None

    @staticmethod
    def authenticate(username, password):
        """Valida credenciales de acceso para los cuatro roles."""
        user = UserModel.get_by_username(username)
        if not user:
            return None

        # Si el usuario fue bloqueado o desactivado por el administrador
        if user.get('is_active') == 0:
            return None

        # Permitir contraseña demo estándar para pruebas ágiles
        if password == 'circa2026' or password == '123456':
            return user

        if user.get('password_hash') and check_password_hash(user['password_hash'], password):
            return user

        return None

    @staticmethod
    def create(username, password, full_name, role, school_id=None, dni=None, phone=None, email=None, assigned_grade=None, assigned_section=None):
        pwd_hash = generate_password_hash(password)
        created_id = None
        if check_supabase_health():
            try:
                supabase = get_supabase()
                max_u = supabase.table('users').select('id').order('id', desc=True).limit(1).execute()
                next_u_id = (max_u.data[0]['id'] if max_u.data else 0) + 1
                payload = {
                    'id': next_u_id,
                    'username': username.strip(),
                    'password_hash': pwd_hash,
                    'full_name': full_name.strip(),
                    'role': role.strip(),
                    'school_id': school_id,
                    'dni': dni.strip() if dni else None,
                    'phone': phone.strip() if phone else None,
                    'email': email.strip() if email else None,
                    'assigned_grade': assigned_grade,
                    'assigned_section': assigned_section,
                    'is_active': 1
                }
                res = supabase.table('users').insert(payload).execute()
                if res.data:
                    created_id = res.data[0]['id']
            except Exception as e:
                print(f"[Supabase fallback en UserModel.create]: {e}")

        db = get_db()
        cursor = db.cursor()
        try:
            if created_id:
                cursor.execute("""
                    INSERT OR REPLACE INTO users (
                        id, username, password_hash, full_name, role, school_id,
                        dni, phone, email, assigned_grade, assigned_section, is_active
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
                """, (
                    created_id, username.strip(), pwd_hash, full_name.strip(), role.strip(), school_id,
                    dni.strip() if dni else None,
                    phone.strip() if phone else None,
                    email.strip() if email else None,
                    assigned_grade, assigned_section
                ))
            else:
                cursor.execute("""
                    INSERT INTO users (
                        username, password_hash, full_name, role, school_id,
                        dni, phone, email, assigned_grade, assigned_section, is_active
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
                """, (
                    username.strip(), pwd_hash, full_name.strip(), role.strip(), school_id,
                    dni.strip() if dni else None,
                    phone.strip() if phone else None,
                    email.strip() if email else None,
                    assigned_grade, assigned_section
                ))
            db.commit()
            return created_id or cursor.lastrowid
        except Exception as e:
            print(f"[SQLite user create error]: {e}")
            db.commit()
            return created_id or cursor.lastrowid

    @staticmethod
    def get_all_users(role=None, school_id=None, query=None, limit=100):
        """Lista usuarios con filtros para el panel de administración."""
        if check_supabase_health():
            try:
                supabase = get_supabase()
                q = supabase.table('users').select('*')
                if role:
                    q = q.eq('role', role)
                if school_id:
                    q = q.eq('school_id', school_id)
                res = q.order('id', desc=True).limit(limit).execute()
                if res.data is not None:
                    users = res.data
                    schools_res = supabase.table('schools').select('id, name').execute()
                    sc_map = {s['id']: s['name'] for s in (schools_res.data or [])}
                    for u in users:
                        u['school_name'] = sc_map.get(u.get('school_id'))
                    if query:
                        search = query.strip().lower()
                        users = [
                            u for u in users 
                            if search in (u.get('username') or '').lower() 
                            or search in (u.get('full_name') or '').lower() 
                            or search in (u.get('dni') or '').lower() 
                            or search in (u.get('email') or '').lower()
                        ]
                    return to_row_list(users)
            except Exception as e:
                print(f"[Supabase fallback en UserModel.get_all_users]: {e}")

        db = get_db()
        cursor = db.cursor()
        q = """
            SELECT u.*, s.name as school_name
            FROM users u
            LEFT JOIN schools s ON u.school_id = s.id
            WHERE 1=1
        """
        params = []
        if role:
            q += " AND u.role = ?"
            params.append(role)
        if school_id:
            q += " AND u.school_id = ?"
            params.append(school_id)
        if query:
            search = f"%{query.strip()}%"
            q += " AND (u.username LIKE ? OR u.full_name LIKE ? OR u.dni LIKE ? OR u.email LIKE ?)"
            params.extend([search, search, search, search])

        q += " ORDER BY u.created_at DESC LIMIT ?"
        params.append(limit)

        cursor.execute(q, params)
        return to_row_list([dict(r) for r in cursor.fetchall()])

    @staticmethod
    def update_user(user_id, data):
        """Actualiza datos de un usuario por el administrador en Supabase y SQLite."""
        payload = {
            'full_name': data['full_name'].strip(),
            'dni': data.get('dni', '').strip() or None,
            'phone': data.get('phone', '').strip() or None,
            'email': data.get('email', '').strip() or None,
            'school_id': data.get('school_id') or None,
            'assigned_grade': data.get('assigned_grade'),
            'assigned_section': data.get('assigned_section')
        }
        if data.get('role'):
            payload['role'] = data['role']
        if data.get('username'):
            payload['username'] = data['username'].strip()

        if check_supabase_health():
            try:
                supabase = get_supabase()
                supabase.table('users').update(payload).eq('id', user_id).execute()
            except Exception as e:
                print(f"[Supabase error en UserModel.update_user]: {e}")

        db = get_db()
        cursor = db.cursor()
        cursor.execute("""
            UPDATE users
            SET full_name = ?,
                dni = ?,
                phone = ?,
                email = ?,
                school_id = ?,
                assigned_grade = ?,
                assigned_section = ?,
                role = COALESCE(?, role),
                username = COALESCE(?, username)
            WHERE id = ?
        """, (
            payload['full_name'],
            payload['dni'],
            payload['phone'],
            payload['email'],
            payload['school_id'],
            payload['assigned_grade'],
            payload['assigned_section'],
            payload.get('role'),
            payload.get('username'),
            user_id
        ))
        db.commit()
        return True

    @staticmethod
    def update_user_contact(user_id, email, phone):
        """Actualiza exclusivamente el correo y número de teléfono de un usuario desde su perfil."""
        payload = {
            'email': email.strip() if email else None,
            'phone': phone.strip() if phone else None
        }
        if check_supabase_health():
            try:
                supabase = get_supabase()
                supabase.table('users').update(payload).eq('id', user_id).execute()
            except Exception as e:
                print(f"[Supabase error en UserModel.update_user_contact]: {e}")

        db = get_db()
        cursor = db.cursor()
        cursor.execute("""
            UPDATE users
            SET email = ?,
                phone = ?
            WHERE id = ?
        """, (payload['email'], payload['phone'], user_id))
        db.commit()
        return True

    @staticmethod
    def toggle_user_status(user_id, new_status):
        """Activa (1) o bloquea (0) la cuenta de un usuario en Supabase y SQLite."""
        val = 1 if new_status else 0
        if check_supabase_health():
            try:
                supabase = get_supabase()
                supabase.table('users').update({'is_active': val}).eq('id', user_id).execute()
            except Exception as e:
                print(f"[Supabase error en UserModel.toggle_user_status]: {e}")

        db = get_db()
        cursor = db.cursor()
        cursor.execute("UPDATE users SET is_active = ? WHERE id = ?", (val, user_id))
        db.commit()
        return True

    @staticmethod
    def reset_password(user_id, new_password='circa2026'):
        """Restablece la contraseña de un usuario de forma segura en Supabase y SQLite."""
        pwd_hash = generate_password_hash(new_password)
        if check_supabase_health():
            try:
                supabase = get_supabase()
                supabase.table('users').update({'password_hash': pwd_hash}).eq('id', user_id).execute()
            except Exception as e:
                print(f"[Supabase error en UserModel.reset_password]: {e}")

        db = get_db()
        cursor = db.cursor()
        cursor.execute("UPDATE users SET password_hash = ? WHERE id = ?", (pwd_hash, user_id))
        db.commit()
        return True

    @staticmethod
    def delete_user(user_id):
        """Elimina una cuenta de usuario en Supabase y SQLite."""
        if check_supabase_health():
            try:
                supabase = get_supabase()
                supabase.table('users').delete().eq('id', user_id).execute()
            except Exception as e:
                print(f"[Supabase error en UserModel.delete_user]: {e}")

        db = get_db()
        cursor = db.cursor()
        cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
        db.commit()
        return True

    @staticmethod
    def get_system_stats():
        """Retorna estadísticas consolidadas del sistema para el Dashboard del Administrador."""
        db = get_db()
        cursor = db.cursor()
        cursor.execute("""
            SELECT 
                SUM(CASE WHEN role = 'admin' THEN 1 ELSE 0 END) as total_admins,
                SUM(CASE WHEN role = 'director' THEN 1 ELSE 0 END) as total_directors,
                SUM(CASE WHEN role = 'docente' THEN 1 ELSE 0 END) as total_teachers,
                SUM(CASE WHEN role = 'padre' THEN 1 ELSE 0 END) as total_parents,
                COUNT(id) as total_users
            FROM users
        """)
        user_stats = dict(cursor.fetchone())

        cursor.execute("SELECT COUNT(*) FROM students WHERE is_active = 1")
        user_stats['total_students'] = cursor.fetchone()[0]

        cursor.execute("SELECT COALESCE(SUM(balance), 0) FROM coin_wallets")
        user_stats['total_coins_in_circulation'] = cursor.fetchone()[0]

        cursor.execute("SELECT COALESCE(SUM(balance), 0.00) FROM money_wallets")
        user_stats['total_money_in_circulation'] = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM recharge_requests WHERE status = 'Pendiente'")
        user_stats['pending_recharges'] = cursor.fetchone()[0]

        return to_row_dict(user_stats)
