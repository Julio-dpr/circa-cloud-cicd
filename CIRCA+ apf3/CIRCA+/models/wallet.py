from datetime import datetime
from models.db import get_db
from models.supabase_client import get_supabase, check_supabase_health, to_row_dict, to_row_list
from models.audit import AuditModel

class WalletModel:
    @staticmethod
    def get_yape_settings():
        """Obtiene la configuración oficial activa de Yape."""
        if check_supabase_health():
            try:
                supabase = get_supabase()
                res = supabase.table('yape_settings').select('*').order('id', desc=True).limit(1).execute()
                if res.data:
                    return to_row_dict(res.data[0])
            except Exception as e:
                print(f"[Supabase fallback en get_yape_settings]: {e}")

        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT * FROM yape_settings ORDER BY id DESC LIMIT 1")
        row = cursor.fetchone()
        return to_row_dict(dict(row)) if row else None

    @staticmethod
    def update_yape_settings(phone_number, holder_name, instructions, is_active, admin_user):
        """Actualiza la cuenta autorizada de Yape desde el panel de administración."""
        if check_supabase_health():
            try:
                supabase = get_supabase()
                supabase.table('yape_settings').update({
                    'phone_number': phone_number.strip(),
                    'holder_name': holder_name.strip(),
                    'instructions': instructions.strip(),
                    'is_active': 1 if is_active else 0
                }).order('id', desc=True).limit(1).execute()
            except Exception as e:
                print(f"[Supabase error en update_yape_settings]: {e}")

        db = get_db()
        cursor = db.cursor()
        cursor.execute("""
            UPDATE yape_settings
            SET phone_number = ?,
                holder_name = ?,
                instructions = ?,
                is_active = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = (SELECT id FROM yape_settings ORDER BY id DESC LIMIT 1)
        """, (phone_number.strip(), holder_name.strip(), instructions.strip(), 1 if is_active else 0))
        db.commit()

        AuditModel.log_action(
            user_id=admin_user['id'],
            user_name=admin_user['full_name'],
            user_role=admin_user['role'],
            action='CONFIGURAR_YAPE',
            target_type='YapeSettings',
            details=f"Actualizado número Yape a: {phone_number} (Titular: {holder_name})"
        )
        return True

    @staticmethod
    def get_money_wallet(student_id):
        """Obtiene o inicializa la billetera monetaria en soles del alumno."""
        if check_supabase_health():
            try:
                supabase = get_supabase()
                res = supabase.table('money_wallets').select('*').eq('student_id', student_id).execute()
                if res.data:
                    return to_row_dict(res.data[0])
                max_w = supabase.table('money_wallets').select('id').order('id', desc=True).limit(1).execute()
                next_w_id = (max_w.data[0]['id'] if max_w.data else 0) + 1
                supabase.table('money_wallets').insert({'id': next_w_id, 'student_id': student_id, 'balance': 0.00}).execute()
                res = supabase.table('money_wallets').select('*').eq('student_id', student_id).execute()
                if res.data:
                    return to_row_dict(res.data[0])
            except Exception as e:
                print(f"[Supabase fallback en WalletModel.get_money_wallet]: {e}")

        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT * FROM money_wallets WHERE student_id = ?", (student_id,))
        row = cursor.fetchone()
        if not row:
            cursor.execute("INSERT INTO money_wallets (student_id, balance) VALUES (?, 0.00)", (student_id,))
            db.commit()
            cursor.execute("SELECT * FROM money_wallets WHERE student_id = ?", (student_id,))
            row = cursor.fetchone()
        return to_row_dict(dict(row))

    @staticmethod
    def get_money_transactions(student_id, limit=50):
        """Retorna el historial de movimientos de dinero real (Soles) de un alumno."""
        if check_supabase_health():
            try:
                supabase = get_supabase()
                res = supabase.table('money_transactions').select('*').eq('student_id', student_id).order('id', desc=True).limit(limit).execute()
                if res.data is not None:
                    txs = res.data
                    users_res = supabase.table('users').select('id, full_name').execute()
                    u_map = {u['id']: u['full_name'] for u in (users_res.data or [])}
                    for tx in txs:
                        tx['admin_name'] = u_map.get(tx.get('admin_user_id'))
                    return to_row_list(txs)
            except Exception as e:
                print(f"[Supabase fallback en get_money_transactions]: {e}")

        db = get_db()
        cursor = db.cursor()
        cursor.execute("""
            SELECT mt.*, u.full_name as admin_name
            FROM money_transactions mt
            LEFT JOIN users u ON mt.admin_user_id = u.id
            WHERE mt.student_id = ?
            ORDER BY mt.created_at DESC
            LIMIT ?
        """, (student_id, limit))
        return to_row_list([dict(r) for r in cursor.fetchall()])

    @staticmethod
    def create_recharge_request(parent_user_id, student_id, amount, reference_code, voucher_path=None):
        """Registra una nueva solicitud de recarga por Yape (estado inicial: Pendiente) en Supabase y SQLite."""
        new_id = None
        clean_amount = float(amount)
        ref = reference_code.strip()

        if check_supabase_health():
            try:
                supabase = get_supabase()
                max_res = supabase.table('recharge_requests').select('id').order('id', desc=True).limit(1).execute()
                new_id = (max_res.data[0]['id'] if max_res.data else 0) + 1
                payload = {
                    'id': new_id,
                    'parent_user_id': parent_user_id,
                    'student_id': student_id,
                    'amount': clean_amount,
                    'reference_code': ref,
                    'voucher_path': voucher_path,
                    'status': 'Pendiente'
                }
                res = supabase.table('recharge_requests').insert(payload).execute()
                if res.data:
                    new_id = res.data[0]['id']
            except Exception as e:
                print(f"[Supabase error en create_recharge_request]: {e}")

        db = get_db()
        cursor = db.cursor()
        if new_id:
            cursor.execute("""
                INSERT OR REPLACE INTO recharge_requests (
                    id, parent_user_id, student_id, amount, reference_code, voucher_path, status
                ) VALUES (?, ?, ?, ?, ?, ?, 'Pendiente')
            """, (new_id, parent_user_id, student_id, clean_amount, ref, voucher_path))
        else:
            cursor.execute("""
                INSERT INTO recharge_requests (
                    parent_user_id, student_id, amount, reference_code, voucher_path, status
                ) VALUES (?, ?, ?, ?, ?, 'Pendiente')
            """, (parent_user_id, student_id, clean_amount, ref, voucher_path))
            new_id = cursor.lastrowid
        db.commit()
        return new_id

    @staticmethod
    def get_parent_recharges(parent_user_id):
        """Retorna todas las solicitudes de recarga enviadas por un padre de familia."""
        if check_supabase_health():
            try:
                supabase = get_supabase()
                res = supabase.table('recharge_requests').select('*').eq('parent_user_id', parent_user_id).order('id', desc=True).execute()
                if res.data is not None:
                    recharges = res.data
                    st_ids = list({r['student_id'] for r in recharges if r.get('student_id')})
                    st_map = {}
                    if st_ids:
                        st_res = supabase.table('students').select('id, first_name, last_name, dni').in_('id', st_ids).execute()
                        st_map = {s['id']: s for s in (st_res.data or [])}
                    for r in recharges:
                        st = st_map.get(r.get('student_id'), {})
                        r['student_name'] = f"{st.get('first_name', '')} {st.get('last_name', '')}".strip()
                        r['student_dni'] = st.get('dni', '')
                    return to_row_list(recharges)
            except Exception as e:
                print(f"[Supabase fallback en get_parent_recharges]: {e}")

        db = get_db()
        cursor = db.cursor()
        cursor.execute("""
            SELECT rr.*, st.first_name || ' ' || st.last_name as student_name, st.dni as student_dni
            FROM recharge_requests rr
            JOIN students st ON rr.student_id = st.id
            WHERE rr.parent_user_id = ?
            ORDER BY rr.created_at DESC
        """, (parent_user_id,))
        return to_row_list([dict(r) for r in cursor.fetchall()])

    @staticmethod
    def get_all_recharges(status=None, limit=100):
        """Lista solicitudes de recarga para el panel administrativo con filtros."""
        if check_supabase_health():
            try:
                supabase = get_supabase()
                q = supabase.table('recharge_requests').select('*')
                if status and status != 'Todas':
                    q = q.eq('status', status)
                res = q.order('id', desc=True).limit(limit).execute()
                if res.data is not None:
                    recharges = res.data
                    st_ids = list({r['student_id'] for r in recharges if r.get('student_id')})
                    p_ids = list({r['parent_user_id'] for r in recharges if r.get('parent_user_id')})
                    
                    st_map = {}
                    if st_ids:
                        st_res = supabase.table('students').select('id, first_name, last_name, dni, grade, section, school_id').in_('id', st_ids).execute()
                        st_map = {s['id']: s for s in (st_res.data or [])}

                    p_map = {}
                    if p_ids:
                        p_res = supabase.table('users').select('id, full_name, phone').in_('id', p_ids).execute()
                        p_map = {u['id']: u for u in (p_res.data or [])}

                    sc_res = supabase.table('schools').select('id, name').execute()
                    sc_map = {s['id']: s['name'] for s in (sc_res.data or [])}

                    for r in recharges:
                        st = st_map.get(r.get('student_id'), {})
                        p = p_map.get(r.get('parent_user_id'), {})
                        r['student_name'] = f"{st.get('first_name', '')} {st.get('last_name', '')}".strip()
                        r['student_dni'] = st.get('dni', '')
                        r['grade'] = st.get('grade', '')
                        r['section'] = st.get('section', '')
                        r['school_name'] = sc_map.get(st.get('school_id'), 'I.E. CIRCA')
                        r['parent_name'] = p.get('full_name', '')
                        r['parent_phone'] = p.get('phone', '')
                    return to_row_list(recharges)
            except Exception as e:
                print(f"[Supabase fallback en get_all_recharges]: {e}")

        db = get_db()
        cursor = db.cursor()
        query = """
            SELECT rr.*, 
                   st.first_name || ' ' || st.last_name as student_name, 
                   st.dni as student_dni, st.grade, st.section,
                   s.name as school_name,
                   p.full_name as parent_name, p.phone as parent_phone
            FROM recharge_requests rr
            JOIN students st ON rr.student_id = st.id
            JOIN schools s ON st.school_id = s.id
            JOIN users p ON rr.parent_user_id = p.id
            WHERE 1=1
        """
        params = []
        if status and status != 'Todas':
            query += " AND rr.status = ?"
            params.append(status)

        query += " ORDER BY rr.created_at DESC LIMIT ?"
        params.append(limit)

        cursor.execute(query, params)
        return to_row_list([dict(r) for r in cursor.fetchall()])

    @staticmethod
    def approve_recharge(recharge_id, admin_user):
        """
        Aprueba una solicitud de recarga Yape y acredita el saldo al alumno una sola vez en Supabase y SQLite.
        """
        req = None
        if check_supabase_health():
            try:
                supabase = get_supabase()
                r_res = supabase.table('recharge_requests').select('*').eq('id', recharge_id).execute()
                if r_res.data:
                    req = r_res.data[0]
            except Exception as e:
                print(f"[Supabase error obteniendo recharge_request {recharge_id}]: {e}")

        db = get_db()
        cursor = db.cursor()

        if not req:
            cursor.execute("SELECT * FROM recharge_requests WHERE id = ?", (recharge_id,))
            row = cursor.fetchone()
            if row:
                req = dict(row)

        if not req:
            return False, "Solicitud no encontrada."

        if req['status'] != 'Pendiente':
            return False, f"La solicitud ya se encuentra en estado '{req['status']}'."

        student_id = req['student_id']
        amount = float(req['amount'])

        # 1. Obtener y actualizar billetera
        wallet = WalletModel.get_money_wallet(student_id)
        new_balance = round(float(wallet.balance) + amount, 2)

        # 2. Sincronizar en Supabase
        if check_supabase_health():
            try:
                supabase = get_supabase()
                mw_res = supabase.table('money_wallets').select('id').eq('student_id', student_id).execute()
                if mw_res.data:
                    supabase.table('money_wallets').update({'balance': new_balance, 'updated_at': datetime.now().isoformat()}).eq('student_id', student_id).execute()
                else:
                    max_mw = supabase.table('money_wallets').select('id').order('id', desc=True).limit(1).execute()
                    next_mw_id = (max_mw.data[0]['id'] if max_mw.data else 0) + 1
                    supabase.table('money_wallets').insert({'id': next_mw_id, 'student_id': student_id, 'balance': new_balance}).execute()

                max_mt = supabase.table('money_transactions').select('id').order('id', desc=True).limit(1).execute()
                next_mt_id = (max_mt.data[0]['id'] if max_mt.data else 0) + 1

                supabase.table('money_transactions').insert({
                    'id': next_mt_id,
                    'wallet_id': wallet.id,
                    'student_id': student_id,
                    'amount': amount,
                    'balance_after': new_balance,
                    'transaction_type': 'RECARGA_YAPE',
                    'recharge_request_id': recharge_id,
                    'description': f"Abono Yape verificado (Op: {req['reference_code']})",
                    'admin_user_id': admin_user['id']
                }).execute()

                supabase.table('recharge_requests').update({
                    'status': 'Aprobada',
                    'verified_by_user_id': admin_user['id']
                }).eq('id', recharge_id).execute()
            except Exception as e:
                print(f"[Supabase error en approve_recharge]: {e}")

        # 3. Actualizar en SQLite
        cursor.execute("""
            UPDATE money_wallets
            SET balance = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (new_balance, wallet.id))

        cursor.execute("""
            INSERT INTO money_transactions (
                wallet_id, student_id, amount, balance_after,
                transaction_type, recharge_request_id, description, admin_user_id
            ) VALUES (?, ?, ?, ?, 'RECARGA_YAPE', ?, ?, ?)
        """, (
            wallet.id, student_id, amount, new_balance,
            recharge_id, f"Abono Yape verificado (Op: {req['reference_code']})", admin_user['id']
        ))

        cursor.execute("""
            UPDATE recharge_requests
            SET status = 'Aprobada',
                verified_by_user_id = ?,
                verified_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (admin_user['id'], recharge_id))

        AuditModel.log_action(
            user_id=admin_user['id'],
            user_name=admin_user['full_name'],
            user_role=admin_user['role'],
            action='APROBAR_RECARGA',
            target_type='RechargeRequest',
            target_id=str(recharge_id),
            details=f"Aprobada recarga de S/. {amount:.2f} para alumno ID {student_id} (Ref Yape: {req['reference_code']})"
        )

        db.commit()
        return True, new_balance

    @staticmethod
    def reject_recharge(recharge_id, admin_user, reason):
        """Rechaza una solicitud de recarga registrando el motivo en Supabase y SQLite."""
        clean_reason = reason.strip()

        if check_supabase_health():
            try:
                supabase = get_supabase()
                supabase.table('recharge_requests').update({
                    'status': 'Rechazada',
                    'rejection_reason': clean_reason,
                    'verified_by_user_id': admin_user['id']
                }).eq('id', recharge_id).execute()
            except Exception as e:
                print(f"[Supabase error en reject_recharge]: {e}")

        db = get_db()
        cursor = db.cursor()

        cursor.execute("SELECT * FROM recharge_requests WHERE id = ?", (recharge_id,))
        req = cursor.fetchone()
        if not req:
            return False, "Solicitud no encontrada."

        cursor.execute("""
            UPDATE recharge_requests
            SET status = 'Rechazada',
                rejection_reason = ?,
                verified_by_user_id = ?,
                verified_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (clean_reason, admin_user['id'], recharge_id))

        AuditModel.log_action(
            user_id=admin_user['id'],
            user_name=admin_user['full_name'],
            user_role=admin_user['role'],
            action='RECHAZAR_RECARGA',
            target_type='RechargeRequest',
            target_id=str(recharge_id),
            details=f"Rechazada recarga ID {recharge_id}. Motivo: {clean_reason}"
        )

        db.commit()
        return True, "Solicitud rechazada correctamente."

    @staticmethod
    def manual_adjustment(student_id, amount, reason, admin_user):
        """Permite al administrador realizar un ajuste monetario manual con registro de auditoría."""
        wallet = WalletModel.get_money_wallet(student_id)
        new_balance = round(float(wallet.balance) + float(amount), 2)
        if new_balance < 0:
            return False, "El saldo monetario no puede quedar en negativo."

        if check_supabase_health():
            try:
                supabase = get_supabase()
                mw_res = supabase.table('money_wallets').select('id').eq('student_id', student_id).execute()
                if mw_res.data:
                    supabase.table('money_wallets').update({'balance': new_balance, 'updated_at': datetime.now().isoformat()}).eq('student_id', student_id).execute()
                else:
                    max_mw = supabase.table('money_wallets').select('id').order('id', desc=True).limit(1).execute()
                    next_mw_id = (max_mw.data[0]['id'] if max_mw.data else 0) + 1
                    supabase.table('money_wallets').insert({'id': next_mw_id, 'student_id': student_id, 'balance': new_balance}).execute()

                max_mt = supabase.table('money_transactions').select('id').order('id', desc=True).limit(1).execute()
                next_mt_id = (max_mt.data[0]['id'] if max_mt.data else 0) + 1
                supabase.table('money_transactions').insert({
                    'id': next_mt_id,
                    'wallet_id': wallet.id,
                    'student_id': student_id,
                    'amount': float(amount),
                    'balance_after': new_balance,
                    'transaction_type': 'AJUSTE_ADMIN',
                    'description': f"Ajuste manual: {reason}",
                    'admin_user_id': admin_user['id']
                }).execute()
            except Exception as e:
                print(f"[Supabase error en manual_adjustment]: {e}")

        db = get_db()
        cursor = db.cursor()
        cursor.execute("""
            UPDATE money_wallets
            SET balance = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (new_balance, wallet.id))

        cursor.execute("""
            INSERT INTO money_transactions (
                wallet_id, student_id, amount, balance_after,
                transaction_type, description, admin_user_id
            ) VALUES (?, ?, ?, ?, 'AJUSTE_ADMIN', ?, ?)
        """, (wallet.id, student_id, float(amount), new_balance, f"Ajuste manual: {reason}", admin_user['id']))

        AuditModel.log_action(
            user_id=admin_user['id'],
            user_name=admin_user['full_name'],
            user_role=admin_user['role'],
            action='AJUSTE_DINERO',
            target_type='MoneyWallet',
            target_id=str(student_id),
            details=f"Ajuste de S/. {amount:+.2f} al alumno ID {student_id}. Motivo: {reason}. Nuevo saldo: S/. {new_balance:.2f}"
        )

        db.commit()
        return True, new_balance
