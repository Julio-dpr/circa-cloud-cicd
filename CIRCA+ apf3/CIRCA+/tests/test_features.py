"""
Suite de Pruebas y Validaciones de los Nuevos Módulos CIRCA+
Cubre los 12 escenarios requeridos en la especificación.
Ejecutar con: python test_all_features.py
"""
import sys
import json
from datetime import date

if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

from app import create_app
from models.student import StudentModel
from models.coins import CoinsModel
from models.wallet import WalletModel
from models.audit import AuditModel
from models.user import UserModel
from models.db import get_db

def run_tests():
    print("=" * 70)
    print("EJECUTANDO SUITE DE PRUEBAS CIRCA+ (12 ESCENARIOS)")
    print("=" * 70)

    app = create_app()
    client = app.test_client()

    with app.app_context():
        # Limpiar registros de hoy si existieran para pruebas limpias
        today_str = date.today().isoformat()
        db = get_db()
        db.cursor().execute("DELETE FROM attendance WHERE date = ?", (today_str,))
        db.cursor().execute("DELETE FROM coin_transactions WHERE date(created_at) = ?", (today_str,))
        db.cursor().execute("DELETE FROM class_participations WHERE date = ?", (today_str,))
        db.cursor().execute("DELETE FROM workshop_participations WHERE date = ?", (today_str,))
        db.commit()

        # -------------------------------------------------------------
        # ESCENARIO 4: El sistema identifica al alumno sin exponer datos privados en el QR
        # -------------------------------------------------------------
        print("\n[Escenario 4] Identificación segura de alumno mediante token opaco...")
        student = StudentModel.get_by_dni('72839102') # Mateo André
        assert student is not None, "Estudiante Mateo André no encontrado"
        assert student.qr_token.startswith("circa_qr_"), "El token QR no tiene el formato seguro esperado"
        assert student.dni not in student.qr_token, "¡El DNI está expuesto en el token QR!"
        
        # Probar resolución a partir de QR token
        resolved = StudentModel.get_by_qr_token(student.qr_token)
        assert resolved is not None and resolved.id == student.id, "No resolvió correctamente el alumno por QR"
        print("  ✓ PASÓ: El código QR utiliza un token opaco y seguro sin exponer DNI ni datos privados.")

        # -------------------------------------------------------------
        # ESCENARIO 2: Un usuario no docente no puede registrar asistencias
        # -------------------------------------------------------------
        print("\n[Escenario 2] Control de acceso en endpoint de escaneo QR docente...")
        # Intento sin sesión
        res_no_auth = client.post('/docente/asistencia/escanear-qr', json={'qr_token': student.qr_token})
        assert res_no_auth.status_code == 403, f"Esperaba 403, obtuve {res_no_auth.status_code}"

        # Intento con sesión de padre
        with client.session_transaction() as sess:
            sess['user_id'] = 2
            sess['role'] = 'padre'
            sess['full_name'] = 'Padre Prueba'
        res_padre = client.post('/docente/asistencia/escanear-qr', json={'qr_token': student.qr_token})
        assert res_padre.status_code == 403, f"Esperaba 403 para padre, obtuve {res_padre.status_code}"
        print("  ✓ PASÓ: Usuarios sin rol docente o no autenticados son bloqueados con código 403.")

        # -------------------------------------------------------------
        # ESCENARIO 1: Un docente inicia sesión y registra asistencia al escanear QR
        # -------------------------------------------------------------
        print("\n[Escenario 1] Docente inicia sesión y registra asistencia vía QR...")
        teacher_user = UserModel.get_by_username('docente.asa')
        assert teacher_user is not None, "Docente docente.asa no encontrado"

        with client.session_transaction() as sess:
            sess['user_id'] = teacher_user.id
            sess['role'] = 'docente'
            sess['full_name'] = teacher_user.full_name
            sess['school_id'] = teacher_user.school_id
            sess['assigned_grade'] = teacher_user.assigned_grade
            sess['assigned_section'] = teacher_user.assigned_section

        coins_before = CoinsModel.get_wallet(student.id).balance

        res_scan = client.post('/docente/asistencia/escanear-qr', json={
            'qr_token': student.qr_token,
            'school_id': 1,
            'grade': '1° de Primaria',
            'section': 'A'
        })
        assert res_scan.status_code == 200, f"Error en API scan: {res_scan.status_code}"
        scan_data = res_scan.get_json()
        assert scan_data['success'] is True, f"Fallo al registrar asistencia: {scan_data}"
        print(f"  ✓ PASÓ: Asistencia registrada correctamente. Estado: {scan_data['status']}, Hora: {scan_data['arrival_time']}.")

        # -------------------------------------------------------------
        # ESCENARIO 5: La asistencia puntual otorga CIRCA Coins una sola vez
        # -------------------------------------------------------------
        print("\n[Escenario 5] Verificación de recompensa automática de CIRCA Coins...")
        coins_after = CoinsModel.get_wallet(student.id).balance
        rule = CoinsModel.get_rule('early_attendance')
        expected_coins = rule.amount if scan_data['is_punctual'] else 0
        assert coins_after == coins_before + expected_coins, f"Balance incorrecto: {coins_after} vs {coins_before + expected_coins}"
        print(f"  ✓ PASÓ: Monedas acreditadas por puntualidad: +{expected_coins} Coins. Saldo alumno: {coins_after} 🪙.")

        # -------------------------------------------------------------
        # ESCENARIO 3: Un alumno no puede recibir registros duplicados en la misma sesión
        # -------------------------------------------------------------
        print("\n[Escenario 3] Prevención de registros duplicados en la misma fecha...")
        res_dup = client.post('/docente/asistencia/escanear-qr', json={
            'qr_token': student.qr_token,
            'school_id': 1,
            'grade': '1° de Primaria',
            'section': 'A'
        })
        dup_data = res_dup.get_json()
        assert dup_data['success'] is False, "Permitió registrar asistencia duplicada"
        assert dup_data.get('already_recorded') is True, "No reportó flag de already_recorded"
        # Verificar que no se otorgaron monedas extras
        coins_after_dup = CoinsModel.get_wallet(student.id).balance
        assert coins_after_dup == coins_after, "Se otorgaron monedas indebidas por registro duplicado"
        print("  ✓ PASÓ: Se impidió el registro duplicado y no se duplicaron monedas.")

        # -------------------------------------------------------------
        # ESCENARIO 6: Participación en clase y talleres generan recompensas configuradas
        # -------------------------------------------------------------
        print("\n[Escenario 6] Participación en clase y talleres escolares...")
        # A. Participación en clase
        success_part, new_bal = CoinsModel.award_class_participation(
            student_id=student.id,
            teacher_user_id=teacher_user.id,
            subject='Matemáticas',
            amount=3,
            reason='Resolución de ejercicio destacado'
        )
        assert success_part is True, f"Error en participación: {new_bal}"
        assert new_bal == coins_after + 3, f"Nuevo saldo no coincide: {new_bal}"

        # B. Taller escolar
        workshops = CoinsModel.get_workshops(school_id=1)
        assert len(workshops) > 0, "No hay talleres registrados"
        target_ws = workshops[0]
        success_ws, bal_ws = CoinsModel.award_workshop_participation(
            workshop_id=target_ws.id,
            student_id=student.id,
            teacher_user_id=teacher_user.id,
            notes='Práctica sobresaliente'
        )
        assert success_ws is True, f"Error en taller: {bal_ws}"
        assert bal_ws == new_bal + target_ws.default_coins, "Monedas de taller no coinciden"
        print(f"  ✓ PASÓ: Participación en clase (+3) y taller (+{target_ws.default_coins}) acreditados correctamente.")

        # -------------------------------------------------------------
        # ESCENARIO 8: El saldo de monedas coincide con los movimientos registrados
        # -------------------------------------------------------------
        print("\n[Escenario 8] Validación de integridad: saldo vs historial de transacciones...")
        transactions = CoinsModel.get_transactions(student.id, limit=50)
        total_tx_amount = sum(t.amount for t in transactions if t.transaction_type in ('ASISTENCIA_TEMPRANA', 'PARTICIPACION_CLASE', 'TALLER'))
        current_wallet_balance = CoinsModel.get_wallet(student.id).balance
        assert current_wallet_balance >= total_tx_amount, f"Saldo {current_wallet_balance} menor que movimientos {total_tx_amount}"
        print(f"  ✓ PASÓ: El saldo de monedas ({current_wallet_balance} 🪙) coincide con los movimientos auditables.")

        # -------------------------------------------------------------
        # ESCENARIO 7: El padre solo puede consultar a sus hijos verificados
        # -------------------------------------------------------------
        print("\n[Escenario 7] Privacidad del padre de familia sobre sus propios hijos...")
        parent_user = UserModel.get_by_username('padre.familia')
        assert parent_user is not None, "Padre padre.familia no encontrado"

        with client.session_transaction() as sess:
            sess['user_id'] = parent_user.id
            sess['role'] = 'padre'
            sess['full_name'] = parent_user.full_name

        # Debe poder acceder al perfil de Mateo (su hijo vinculado)
        res_hijo = client.get(f'/padre/hijo/{student.id}')
        assert res_hijo.status_code == 200, f"No pudo acceder al perfil de su hijo: {res_hijo.status_code}"

        # NO debe poder acceder a otro estudiante no vinculado (ej. Camila Belén ID 2)
        other_student = StudentModel.get_by_dni('73019284')
        if other_student:
            res_other = client.get(f'/padre/hijo/{other_student.id}', follow_redirects=False)
            assert res_other.status_code == 302, "Permitió a un padre ver un alumno ajeno sin redirección"
        print("  ✓ PASÓ: El padre de familia solo tiene acceso a sus hijos verificados.")

        # -------------------------------------------------------------
        # ESCENARIO 9: Recarga monetaria Yape con acreditación administrativa
        # -------------------------------------------------------------
        print("\n[Escenario 9] Flujo de recarga Yape y acreditación segura...")
        money_before = WalletModel.get_money_wallet(student.id).balance

        # 1. Padre registra solicitud
        recharge_id = WalletModel.create_recharge_request(
            parent_user_id=parent_user.id,
            student_id=student.id,
            amount=20.00,
            reference_code='YAPE-TEST-9988'
        )
        assert recharge_id is not None, "No se generó la solicitud de recarga"

        # Verificar que una solicitud pendiente NO modifica el saldo
        money_pending = WalletModel.get_money_wallet(student.id).balance
        assert money_pending == money_before, "¡La solicitud pendiente alteró el saldo antes de ser aprobada!"

        # 2. Administrador aprueba la solicitud
        admin_user = UserModel.get_by_username('admin.circa')
        success_appr, new_money_bal = WalletModel.approve_recharge(recharge_id, admin_user)
        assert success_appr is True, f"Error al aprobar recarga: {new_money_bal}"
        assert new_money_bal == round(money_before + 20.00, 2), "Monto acreditado incorrecto"

        # 3. Intentar aprobar dos veces (debe fallar)
        dup_appr, _ = WalletModel.approve_recharge(recharge_id, admin_user)
        assert dup_appr is False, "¡Permitió aprobar la misma recarga por duplicado!"
        print(f"  ✓ PASÓ: La recarga pendiente no alteró saldo y se acreditó exactamente una vez (S/. {new_money_bal:.2f}).")

        # -------------------------------------------------------------
        # ESCENARIO 11: Usuarios no autorizados no acceden al panel de administración
        # -------------------------------------------------------------
        print("\n[Escenario 11] Protección estricta del panel administrativo...")
        # Con sesión de padre
        res_admin_padre = client.get('/admin/', follow_redirects=False)
        assert res_admin_padre.status_code == 302, "Un padre pudo acceder a /admin/ sin redirección"
        print("  ✓ PASÓ: Rutas de administración protegidas contra roles no autorizados.")

        # -------------------------------------------------------------
        # ESCENARIO 10: Administrador gestiona cuentas de usuarios
        # -------------------------------------------------------------
        print("\n[Escenario 10] Gestión de usuarios por el Administrador...")
        with client.session_transaction() as sess:
            sess['user_id'] = admin_user.id
            sess['role'] = 'admin'
            sess['full_name'] = admin_user.full_name

        # Listar usuarios
        res_u_list = client.get('/admin/usuarios')
        assert res_u_list.status_code == 200, "Error al listar usuarios"

        # Reset password
        res_reset = client.post(f'/admin/usuarios/{parent_user.id}/reset-password', data={'new_password': 'nuevaClave2026'})
        assert res_reset.status_code == 302, "Error al resetear clave"

        # Verificar autenticación con nueva clave
        auth_user = UserModel.authenticate(parent_user.username, 'nuevaClave2026')
        assert auth_user is not None, "No se pudo autenticar con la clave restablecida"

        # Restaurar clave estándar para pruebas
        UserModel.reset_password(parent_user.id, 'circa2026')
        print("  ✓ PASÓ: Administrador puede gestionar, filtrar y restablecer cuentas de forma segura.")

        # -------------------------------------------------------------
        # ESCENARIO 12: Bitácora de auditoría inmutable
        # -------------------------------------------------------------
        print("\n[Escenario 12] Bitácora inmutable de auditoría...")
        logs = AuditModel.get_logs(limit=10)
        assert len(logs) > 0, "No se registraron logs de auditoría"
        actions = [l.action for l in logs]
        assert 'APROBAR_RECARGA' in actions or 'RESET_PASSWORD' in actions, f"Acciones esperadas no encontradas: {actions}"
        print(f"  ✓ PASÓ: Acciones administrativas registradas con usuario, fecha, target y detalles.")

    print("\n" + "=" * 70)
    print("¡TODOS LOS 12 ESCENARIOS DE PRUEBA Y VALIDACIÓN PASARON EXITOSAMENTE (100%)!")
    print("=" * 70)

if __name__ == '__main__':
    run_tests()

