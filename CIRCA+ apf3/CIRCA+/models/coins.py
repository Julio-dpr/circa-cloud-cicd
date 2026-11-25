from datetime import date, datetime
from models.db import get_db
from models.supabase_client import get_supabase, check_supabase_health, to_row_dict, to_row_list

class CoinsModel:
    @staticmethod
    def get_rule(rule_key):
        """Obtiene la configuración de una regla de monedas."""
        if check_supabase_health():
            try:
                supabase = get_supabase()
                res = supabase.table('coin_rules').select('*').eq('rule_key', rule_key).eq('is_active', 1).execute()
                if res.data:
                    return to_row_dict(res.data[0])
            except Exception as e:
                print(f"[Supabase fallback en CoinsModel.get_rule]: {e}")

        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT * FROM coin_rules WHERE rule_key = ? AND is_active = 1", (rule_key,))
        row = cursor.fetchone()
        return to_row_dict(dict(row)) if row else None

    @staticmethod
    def get_all_rules():
        """Obtiene todas las reglas de recompensa de monedas."""
        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT * FROM coin_rules ORDER BY id ASC")
        return to_row_list([dict(r) for r in cursor.fetchall()])

    @staticmethod
    def update_rule(rule_id, amount, cutoff_time=None, daily_limit=None):
        """Actualiza el valor y parámetros de una regla de monedas."""
        if check_supabase_health():
            try:
                supabase = get_supabase()
                payload = {'amount': amount}
                if cutoff_time: payload['punctuality_cutoff_time'] = cutoff_time
                if daily_limit: payload['daily_limit'] = daily_limit
                supabase.table('coin_rules').update(payload).eq('id', rule_id).execute()
            except Exception as e:
                print(f"[Supabase error en update_rule]: {e}")

        db = get_db()
        cursor = db.cursor()
        cursor.execute("""
            UPDATE coin_rules 
            SET amount = ?,
                punctuality_cutoff_time = COALESCE(?, punctuality_cutoff_time),
                daily_limit = COALESCE(?, daily_limit),
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (amount, cutoff_time, daily_limit, rule_id))
        db.commit()

    @staticmethod
    def get_wallet(student_id):
        """Obtiene o inicializa la billetera de CIRCA Coins de un alumno."""
        if check_supabase_health():
            try:
                supabase = get_supabase()
                res = supabase.table('coin_wallets').select('*').eq('student_id', student_id).execute()
                if res.data:
                    return to_row_dict(res.data[0])
                max_w = supabase.table('coin_wallets').select('id').order('id', desc=True).limit(1).execute()
                next_w_id = (max_w.data[0]['id'] if max_w.data else 0) + 1
                supabase.table('coin_wallets').insert({'id': next_w_id, 'student_id': student_id, 'balance': 0}).execute()
                res = supabase.table('coin_wallets').select('*').eq('student_id', student_id).execute()
                if res.data:
                    return to_row_dict(res.data[0])
            except Exception as e:
                print(f"[Supabase fallback en CoinsModel.get_wallet]: {e}")

        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT * FROM coin_wallets WHERE student_id = ?", (student_id,))
        row = cursor.fetchone()
        if not row:
            cursor.execute("INSERT INTO coin_wallets (student_id, balance) VALUES (?, 0)", (student_id,))
            db.commit()
            cursor.execute("SELECT * FROM coin_wallets WHERE student_id = ?", (student_id,))
            row = cursor.fetchone()
        return to_row_dict(dict(row))

    @staticmethod
    def get_transactions(student_id, limit=50):
        """Retorna el historial de movimientos de CIRCA Coins de un alumno."""
        if check_supabase_health():
            try:
                supabase = get_supabase()
                res = supabase.table('coin_transactions').select('*').eq('student_id', student_id).order('id', desc=True).limit(limit).execute()
                if res.data:
                    return to_row_list(res.data)
            except Exception as e:
                print(f"[Supabase fallback en CoinsModel.get_transactions]: {e}")

        db = get_db()
        cursor = db.cursor()
        cursor.execute("""
            SELECT ct.*, u.full_name as teacher_name
            FROM coin_transactions ct
            LEFT JOIN users u ON ct.teacher_user_id = u.id
            WHERE ct.student_id = ?
            ORDER BY ct.created_at DESC
            LIMIT ?
        """, (student_id, limit))
        return to_row_list([dict(r) for r in cursor.fetchall()])

    @staticmethod
    def award_attendance_coins(student_id, teacher_user_id, attendance_id, is_punctual):
        """
        Otorga automáticamente CIRCA Coins por asistencia temprana.
        Garantiza que solo se entregue 1 vez por día si llegó puntual.
        """
        if not is_punctual:
            return 0

        rule = CoinsModel.get_rule('early_attendance')
        if not rule or rule.amount <= 0:
            return 0

        today_str = date.today().isoformat()
        db = get_db()
        cursor = db.cursor()

        # Verificar si ya recibió monedas por asistencia en esta fecha
        cursor.execute("""
            SELECT id FROM coin_transactions
            WHERE student_id = ? 
              AND transaction_type = 'ASISTENCIA_TEMPRANA'
              AND date(created_at) = ?
        """, (student_id, today_str))
        if cursor.fetchone():
            return 0

        # Obtener billetera
        wallet = CoinsModel.get_wallet(student_id)
        new_balance = wallet.balance + rule.amount

        # Sincronizar en Supabase
        if check_supabase_health():
            try:
                supabase = get_supabase()
                cw_res = supabase.table('coin_wallets').select('id').eq('student_id', student_id).execute()
                if cw_res.data:
                    supabase.table('coin_wallets').update({'balance': new_balance, 'updated_at': datetime.now().isoformat()}).eq('student_id', student_id).execute()
                else:
                    max_w = supabase.table('coin_wallets').select('id').order('id', desc=True).limit(1).execute()
                    next_w_id = (max_w.data[0]['id'] if max_w.data else 0) + 1
                    supabase.table('coin_wallets').insert({'id': next_w_id, 'student_id': student_id, 'balance': new_balance}).execute()

                max_tx = supabase.table('coin_transactions').select('id').order('id', desc=True).limit(1).execute()
                next_tx_id = (max_tx.data[0]['id'] if max_tx.data else 0) + 1
                supabase.table('coin_transactions').insert({
                    'id': next_tx_id,
                    'wallet_id': wallet.id,
                    'student_id': student_id,
                    'teacher_user_id': teacher_user_id,
                    'transaction_type': 'ASISTENCIA_TEMPRANA',
                    'amount': rule.amount,
                    'balance_after': new_balance,
                    'reason': 'Puntualidad en ingreso escolar',
                    'reference_id': attendance_id
                }).execute()
            except Exception as e:
                print(f"[Supabase error en award_attendance_coins]: {e}")

        # Actualizar saldo y registrar movimiento en SQLite
        cursor.execute("""
            UPDATE coin_wallets
            SET balance = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (new_balance, wallet.id))

        cursor.execute("""
            INSERT INTO coin_transactions (
                wallet_id, student_id, teacher_user_id, transaction_type,
                amount, balance_after, reason, reference_id
            ) VALUES (?, ?, ?, 'ASISTENCIA_TEMPRANA', ?, ?, 'Puntualidad en ingreso escolar', ?)
        """, (wallet.id, student_id, teacher_user_id, rule.amount, new_balance, attendance_id))

        # Marcar en attendance las monedas otorgadas
        cursor.execute("UPDATE attendance SET coins_awarded = ? WHERE id = ?", (rule.amount, attendance_id))
        db.commit()

        return rule.amount

    @staticmethod
    def award_class_participation(student_id, teacher_user_id, subject, amount, reason):
        """Registra una participación en clase y otorga CIRCA Coins."""
        today_str = date.today().isoformat()
        db = get_db()
        cursor = db.cursor()

        # Validar límite diario de participaciones
        rule = CoinsModel.get_rule('class_participation_default')
        limit = rule.daily_limit if rule else 5

        cursor.execute("""
            SELECT COUNT(*) FROM class_participations
            WHERE student_id = ? AND date = ?
        """, (student_id, today_str))
        count_today = cursor.fetchone()[0]

        if count_today >= limit:
            return False, f"El alumno ya alcanzó el límite diario de {limit} participaciones bonificadas."

        # Registrar participación en SQLite
        cursor.execute("""
            INSERT INTO class_participations (
                student_id, teacher_user_id, subject, coins_awarded, reason, date
            ) VALUES (?, ?, ?, ?, ?, ?)
        """, (student_id, teacher_user_id, subject, amount, reason, today_str))
        part_id = cursor.lastrowid

        # Obtener billetera
        wallet = CoinsModel.get_wallet(student_id)
        new_balance = wallet.balance + amount

        # Sincronizar en Supabase Cloud
        if check_supabase_health():
            try:
                supabase = get_supabase()
                cw_res = supabase.table('coin_wallets').select('id').eq('student_id', student_id).execute()
                if cw_res.data:
                    supabase.table('coin_wallets').update({'balance': new_balance, 'updated_at': datetime.now().isoformat()}).eq('student_id', student_id).execute()
                else:
                    max_w = supabase.table('coin_wallets').select('id').order('id', desc=True).limit(1).execute()
                    next_w_id = (max_w.data[0]['id'] if max_w.data else 0) + 1
                    supabase.table('coin_wallets').insert({'id': next_w_id, 'student_id': student_id, 'balance': new_balance}).execute()

                max_tx = supabase.table('coin_transactions').select('id').order('id', desc=True).limit(1).execute()
                next_tx_id = (max_tx.data[0]['id'] if max_tx.data else 0) + 1
                supabase.table('coin_transactions').insert({
                    'id': next_tx_id,
                    'wallet_id': wallet.id,
                    'student_id': student_id,
                    'teacher_user_id': teacher_user_id,
                    'transaction_type': 'PARTICIPACION_CLASE',
                    'amount': amount,
                    'balance_after': new_balance,
                    'reason': f"Participación en {subject}: {reason}",
                    'reference_id': part_id
                }).execute()

                max_cp = supabase.table('class_participations').select('id').order('id', desc=True).limit(1).execute()
                next_cp_id = (max_cp.data[0]['id'] if max_cp.data else 0) + 1
                supabase.table('class_participations').insert({
                    'id': next_cp_id,
                    'student_id': student_id,
                    'teacher_user_id': teacher_user_id,
                    'subject': subject,
                    'coins_awarded': amount,
                    'reason': reason,
                    'date': today_str
                }).execute()
            except Exception as e:
                print(f"[Supabase error en award_class_participation]: {e}")

        # Actualizar en SQLite
        cursor.execute("""
            UPDATE coin_wallets
            SET balance = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (new_balance, wallet.id))

        cursor.execute("""
            INSERT INTO coin_transactions (
                wallet_id, student_id, teacher_user_id, transaction_type,
                amount, balance_after, reason, reference_id
            ) VALUES (?, ?, ?, 'PARTICIPACION_CLASE', ?, ?, ?, ?)
        """, (wallet.id, student_id, teacher_user_id, amount, new_balance, f"Participación en {subject}: {reason}", part_id))

        db.commit()
        return True, new_balance

    @staticmethod
    def get_workshops(school_id=None):
        """Lista los talleres escolares activos."""
        db = get_db()
        cursor = db.cursor()
        if school_id:
            cursor.execute("""
                SELECT w.*, s.name as school_name
                FROM workshops w
                LEFT JOIN schools s ON w.school_id = s.id
                WHERE (w.school_id IS NULL OR w.school_id = ?) AND w.is_active = 1
                ORDER BY w.title ASC
            """, (school_id,))
        else:
            cursor.execute("""
                SELECT w.*, s.name as school_name
                FROM workshops w
                LEFT JOIN schools s ON w.school_id = s.id
                WHERE w.is_active = 1
                ORDER BY w.title ASC
            """)
        return to_row_list([dict(r) for r in cursor.fetchall()])

    @staticmethod
    def award_workshop_participation(workshop_id, student_id, teacher_user_id, notes=None):
        """Registra la asistencia y desempeño en un taller escolar premiando con CIRCA Coins."""
        today_str = date.today().isoformat()
        db = get_db()
        cursor = db.cursor()

        # Obtener datos del taller
        cursor.execute("SELECT * FROM workshops WHERE id = ?", (workshop_id,))
        workshop = cursor.fetchone()
        if not workshop:
            return False, "Taller no encontrado."

        coins = workshop['default_coins']

        # Evitar recompensar 2 veces el mismo taller en la misma fecha
        cursor.execute("""
            SELECT id FROM workshop_participations
            WHERE workshop_id = ? AND student_id = ? AND date = ?
        """, (workshop_id, student_id, today_str))
        if cursor.fetchone():
            return False, "Ya se registró la participación del alumno en este taller el día de hoy."

        cursor.execute("""
            INSERT INTO workshop_participations (
                workshop_id, student_id, teacher_user_id, coins_awarded, notes, date
            ) VALUES (?, ?, ?, ?, ?, ?)
        """, (workshop_id, student_id, teacher_user_id, coins, notes, today_str))
        wp_id = cursor.lastrowid

        wallet = CoinsModel.get_wallet(student_id)
        new_balance = wallet.balance + coins

        if check_supabase_health():
            try:
                supabase = get_supabase()
                cw_res = supabase.table('coin_wallets').select('id').eq('student_id', student_id).execute()
                if cw_res.data:
                    supabase.table('coin_wallets').update({'balance': new_balance, 'updated_at': datetime.now().isoformat()}).eq('student_id', student_id).execute()
                else:
                    max_w = supabase.table('coin_wallets').select('id').order('id', desc=True).limit(1).execute()
                    next_w_id = (max_w.data[0]['id'] if max_w.data else 0) + 1
                    supabase.table('coin_wallets').insert({'id': next_w_id, 'student_id': student_id, 'balance': new_balance}).execute()

                max_tx = supabase.table('coin_transactions').select('id').order('id', desc=True).limit(1).execute()
                next_tx_id = (max_tx.data[0]['id'] if max_tx.data else 0) + 1
                supabase.table('coin_transactions').insert({
                    'id': next_tx_id,
                    'wallet_id': wallet.id,
                    'student_id': student_id,
                    'teacher_user_id': teacher_user_id,
                    'transaction_type': 'TALLER',
                    'amount': coins,
                    'balance_after': new_balance,
                    'reason': f"Taller: {workshop['title']}",
                    'reference_id': wp_id
                }).execute()

                max_wp = supabase.table('workshop_participations').select('id').order('id', desc=True).limit(1).execute()
                next_wp_id = (max_wp.data[0]['id'] if max_wp.data else 0) + 1
                supabase.table('workshop_participations').insert({
                    'id': next_wp_id,
                    'workshop_id': workshop_id,
                    'student_id': student_id,
                    'teacher_user_id': teacher_user_id,
                    'coins_awarded': coins,
                    'notes': notes,
                    'date': today_str
                }).execute()
            except Exception as e:
                print(f"[Supabase error en award_workshop_participation]: {e}")

        cursor.execute("""
            UPDATE coin_wallets
            SET balance = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (new_balance, wallet.id))

        cursor.execute("""
            INSERT INTO coin_transactions (
                wallet_id, student_id, teacher_user_id, transaction_type,
                amount, balance_after, reason, reference_id
            ) VALUES (?, ?, ?, 'TALLER', ?, ?, ?, ?)
        """, (wallet.id, student_id, teacher_user_id, coins, new_balance, f"Taller: {workshop['title']}", wp_id))

        db.commit()
        return True, new_balance

