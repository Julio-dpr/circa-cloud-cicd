"""
Pruebas integrales de operaciones CRUD por Rol en CIRCA+ (Dual Supabase & SQLite)
"""
import sys
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

from app import create_app
from models.user import UserModel
from models.student import StudentModel
from models.wallet import WalletModel
from models.coins import CoinsModel
from models.announcement import AnnouncementModel
from models.admission import AdmissionModel

def test_all_crud():
    app = create_app()
    with app.app_context():
        print("=" * 60)
        print("VERIFICANDO CRUD POR ROL: ADMIN, DOCENTE, PADRE, DIRECTOR")
        print("=" * 60)

        # -------------------------------------------------------------
        # 1. ROL ADMINISTRADOR - CRUD USUARIOS
        # -------------------------------------------------------------
        print("\n[1] ADMIN: CRUD Usuarios...")
        test_uname = "docente.test_crud"
        # Limpiar si existía
        existing = UserModel.get_by_username(test_uname)
        if existing:
            UserModel.delete_user(existing.id)

        # Create
        new_u_id = UserModel.create(
            username=test_uname,
            password="testPassword123",
            full_name="Profesor Test CRUD",
            role="docente",
            school_id=1,
            assigned_grade="2° de Primaria",
            assigned_section="A"
        )
        assert new_u_id is not None, "Error al crear usuario docente"
        print(f"  ✓ CREATE: Creado docente con ID {new_u_id}")

        # Read
        u = UserModel.get_by_id(new_u_id)
        assert u is not None and u.username == test_uname, "Error al leer usuario creado"
        print(f"  ✓ READ: Leído usuario {u.full_name} ({u.role})")

        # Update
        UserModel.update_user(new_u_id, {
            'full_name': 'Profesor Test Actualizado',
            'assigned_grade': '3° de Primaria',
            'assigned_section': 'B',
            'school_id': 1
        })
        u_updated = UserModel.get_by_id(new_u_id)
        assert u_updated.assigned_grade == '3° de Primaria' and u_updated.assigned_section == 'B', "Error al actualizar usuario"
        print(f"  ✓ UPDATE: Aula actualizada a {u_updated.assigned_grade} '{u_updated.assigned_section}'")

        # Toggle status & Reset Password
        UserModel.toggle_user_status(new_u_id, 0)
        assert UserModel.get_by_id(new_u_id).is_active == 0, "Error al bloquear usuario"
        UserModel.toggle_user_status(new_u_id, 1)
        assert UserModel.get_by_id(new_u_id).is_active == 1, "Error al reactivar usuario"
        UserModel.reset_password(new_u_id, "circa2026")
        print("  ✓ TOGGLE & RESET: Bloqueo/desbloqueo y restablecimiento exitoso")

        # Delete
        UserModel.delete_user(new_u_id)
        assert UserModel.get_by_username(test_uname) is None, "Error al eliminar usuario"
        print("  ✓ DELETE: Usuario eliminado correctamente")

        # -------------------------------------------------------------
        # 2. ROL PADRE - CRUD HIJOS Y RECARGAS
        # -------------------------------------------------------------
        print("\n[2] PADRE: Registro de Hijo y Solicitud de Recarga...")
        parent = UserModel.get_by_username("hugopapa@gmail.com")
        if not parent:
            p_id = UserModel.create(
                username="hugopapa@gmail.com",
                password="circa2026",
                full_name="Hugo Huallpa Velasquez",
                role="padre",
                school_id=1
            )
            parent = UserModel.get_by_id(p_id)

        # Create child
        test_dni = "99887766"
        st_existing = StudentModel.get_by_dni(test_dni)
        if st_existing:
            st_id = st_existing.id
        else:
            st_id = StudentModel.create_student({
                'first_name': 'Testito',
                'last_name': 'Huallpa Test',
                'dni': test_dni,
                'school_id': 1,
                'grade': '1° de Primaria',
                'section': 'A'
            }, parent_user_id=parent.id, relationship='Padre')

        assert st_id is not None, "Error al registrar hijo"
        print(f"  ✓ CREATE ESTUDIANTE: Hijo ID {st_id} vinculado al padre {parent.id}")

        # Read parent's children
        my_children = StudentModel.get_by_parent(parent.id)
        child_ids = [c.id for c in my_children]
        assert st_id in child_ids, f"El hijo ID {st_id} no aparece en la lista del padre"
        print(f"  ✓ READ HIJOS: Padre tiene {len(my_children)} hijo(s) vinculados correctamente")

        # Create recharge request
        initial_money = WalletModel.get_money_wallet(st_id).balance
        rec_id = WalletModel.create_recharge_request(
            parent_user_id=parent.id,
            student_id=st_id,
            amount=20.0,
            reference_code="YAPE-TEST-999"
        )
        assert rec_id is not None, "Error al crear solicitud de recarga"
        print(f"  ✓ CREATE RECARGA: Solicitud ID {rec_id} enviada por S/. 20.00")

        # -------------------------------------------------------------
        # 3. ROL ADMIN - APROBACIÓN DE RECARGA
        # -------------------------------------------------------------
        print("\n[3] ADMIN: Aprobación de Recarga Yape...")
        admin = UserModel.get_by_username("admin.circa")
        ok, new_bal = WalletModel.approve_recharge(rec_id, {
            'id': admin.id,
            'full_name': admin.full_name,
            'role': admin.role
        })
        assert ok is True, f"Error al aprobar recarga: {new_bal}"
        assert round(new_bal, 2) == round(initial_money + 20.0, 2), "El saldo acreditado no coincide"
        
        # Verify wallet fetched directly
        verified_w = WalletModel.get_money_wallet(st_id)
        assert verified_w.balance == new_bal, "El saldo verificado en get_money_wallet no coincide"
        print(f"  ✓ UPDATE SALDO: Recarga aprobada. Saldo nuevo verificado: S/. {verified_w.balance:.2f}")

        # -------------------------------------------------------------
        # 4. ROL DOCENTE - ASISTENCIA Y PARTICIPACIÓN (CIRCA COINS)
        # -------------------------------------------------------------
        print("\n[4] DOCENTE: Otorgar Puntos de Participación...")
        docente = UserModel.get_by_username("docente.asa")
        coin_w_before = CoinsModel.get_wallet(st_id).balance

        ok_coins, new_coin_bal = CoinsModel.award_class_participation(
            student_id=st_id,
            teacher_user_id=docente.id,
            subject="Matemática",
            amount=3,
            reason="Resolvió ejercicio de fracciones"
        )
        assert ok_coins is True, f"Fallo al premiar participación: {new_coin_bal}"
        assert new_coin_bal == coin_w_before + 3, "Saldo de monedas no incrementó en +3"

        # Verificar que get_by_school_grade_section muestra el saldo actualizado
        class_students = StudentModel.get_by_school_grade_section(1, '1° de Primaria', 'A')
        matching_st = next((s for s in class_students if s.id == st_id), None)
        assert matching_st is not None, "Alumno no aparece en la lista de su aula"
        assert matching_st.coin_balance == new_coin_bal, f"Saldo en lista de aula ({matching_st.coin_balance}) no coincide con billetera ({new_coin_bal})"
        print(f"  ✓ PARTICIPACIÓN DOCENTE: +3 CIRCA Coins otorgadas. Saldo en aula: {matching_st.coin_balance} 🪙")

        # -------------------------------------------------------------
        # 5. ROL DIRECTOR - CRUD COMUNICADOS Y ADMISIONES
        # -------------------------------------------------------------
        print("\n[5] DIRECTOR: CRUD Comunicados...")
        # Create
        ann_id = AnnouncementModel.create({
            'school_id': 1,
            'title': 'Comunicado de Prueba CRUD',
            'category': 'Académico',
            'content': 'Contenido del comunicado de prueba.',
            'priority': 'Destacado',
            'author': 'Dirección CIRCA'
        })
        assert ann_id is not None, "Error al crear comunicado"
        print(f"  ✓ CREATE COMUNICADO: Creado ID {ann_id}")

        # Read
        ann = AnnouncementModel.get_by_id(ann_id)
        assert ann is not None and ann.title == 'Comunicado de Prueba CRUD', "Error al leer comunicado"
        print(f"  ✓ READ COMUNICADO: '{ann.title}' ({ann.priority})")

        # Update
        AnnouncementModel.update(ann_id, {
            'school_id': 1,
            'title': 'Comunicado Actualizado CRUD',
            'category': 'Urgente',
            'content': 'Contenido modificado exitosamente.',
            'priority': 'Urgente'
        })
        ann_up = AnnouncementModel.get_by_id(ann_id)
        assert ann_up.title == 'Comunicado Actualizado CRUD', "Error al actualizar comunicado"
        print(f"  ✓ UPDATE COMUNICADO: '{ann_up.title}'")

        # Delete
        AnnouncementModel.delete(ann_id)
        assert AnnouncementModel.get_by_id(ann_id) is None, "Error al eliminar comunicado"
        print("  ✓ DELETE COMUNICADO: Eliminado correctamente")

        print("\n" + "=" * 60)
        print("¡TODAS LAS PRUEBAS CRUD POR ROL PASARON SATISFACTORIAMENTE (100%)!")
        print("=" * 60)

if __name__ == '__main__':
    test_all_crud()

