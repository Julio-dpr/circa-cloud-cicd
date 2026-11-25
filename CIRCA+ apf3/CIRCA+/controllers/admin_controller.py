from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from models.user import UserModel
from models.student import StudentModel
from models.school import SchoolModel
from models.coins import CoinsModel
from models.wallet import WalletModel
from models.audit import AuditModel

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

def require_admin():
    """Validador estricto para acceso exclusivo al rol Administrador General."""
    if 'user_id' not in session or session.get('role') != 'admin':
        return False
    return True

@admin_bp.route('/')
def dashboard():
    """Panel central de control administrativo de la Red CIRCA+."""
    if not require_admin():
        flash('Acceso restringido: Se requieren privilegios de Administrador del Sistema.', 'danger')
        return redirect(url_for('auth.login'))

    stats = UserModel.get_system_stats()
    recent_recharges = WalletModel.get_all_recharges(status='Pendiente', limit=5)
    recent_audit = AuditModel.get_logs(limit=8)
    yape_settings = WalletModel.get_yape_settings()

    return render_template(
        'admin/dashboard.html',
        stats=stats,
        pending_recharges=recent_recharges,
        recent_audit=recent_audit,
        yape_settings=yape_settings
    )

@admin_bp.route('/usuarios')
def users_list():
    """Gestión integral de cuentas de usuarios: Docentes, Padres, Directores y Administradores."""
    if not require_admin():
        flash('Acceso restringido.', 'danger')
        return redirect(url_for('auth.login'))

    role_filter = request.args.get('rol')
    school_filter = request.args.get('colegio', type=int)
    search_query = request.args.get('q')

    users = UserModel.get_all_users(role=role_filter, school_id=school_filter, query=search_query)
    schools = SchoolModel.get_all()

    return render_template(
        'admin/users.html',
        users=users,
        schools=schools,
        selected_role=role_filter,
        selected_school_id=school_filter,
        search_query=search_query
    )

@admin_bp.route('/usuarios/crear', methods=['POST'])
def create_user():
    """Crea una nueva cuenta de Docente, Director o Padre desde el panel administrativo."""
    if not require_admin():
        flash('Acceso no autorizado.', 'danger')
        return redirect(url_for('auth.login'))

    username = request.form.get('username', '').strip()
    password = request.form.get('password', '').strip()
    full_name = request.form.get('full_name', '').strip()
    role = request.form.get('role', '').strip()
    school_id = request.form.get('school_id', type=int)
    assigned_grade = request.form.get('assigned_grade')
    assigned_section = request.form.get('assigned_section')
    dni = request.form.get('dni', '').strip()
    phone = request.form.get('phone', '').strip()
    email = request.form.get('email', '').strip()

    if not username or not password or not full_name or not role:
        flash('Todos los campos marcados son obligatorios.', 'danger')
        return redirect(url_for('admin.users_list'))

    if UserModel.get_by_username(username):
        flash('El nombre de usuario ya está en uso. Elija otro identificador.', 'danger')
        return redirect(url_for('admin.users_list'))

    new_id = UserModel.create(
        username=username,
        password=password,
        full_name=full_name,
        role=role,
        school_id=school_id,
        dni=dni,
        phone=phone,
        email=email,
        assigned_grade=assigned_grade,
        assigned_section=assigned_section
    )

    AuditModel.log_action(
        user_id=session['user_id'],
        user_name=session['full_name'],
        user_role='admin',
        action='CREAR_USUARIO',
        target_type='User',
        target_id=str(new_id),
        details=f"Creado usuario '{username}' con rol '{role}' para '{full_name}'"
    )

    flash(f'¡Usuario {full_name} ({role}) creado exitosamente!', 'success')
    return redirect(url_for('admin.users_list', rol=role))

@admin_bp.route('/usuarios/<int:user_id>/editar', methods=['POST'])
def edit_user(user_id):
    """Actualiza datos administrativos de un usuario."""
    if not require_admin():
        flash('Acceso no autorizado.', 'danger')
        return redirect(url_for('auth.login'))

    data = {
        'full_name': request.form.get('full_name', '').strip(),
        'username': request.form.get('username', '').strip(),
        'dni': request.form.get('dni', '').strip(),
        'phone': request.form.get('phone', '').strip(),
        'email': request.form.get('email', '').strip(),
        'school_id': request.form.get('school_id', type=int) if request.form.get('school_id') else None,
        'assigned_grade': request.form.get('assigned_grade'),
        'assigned_section': request.form.get('assigned_section'),
        'role': request.form.get('role')
    }

    UserModel.update_user(user_id, data)

    # Actualizar contraseña si se ingresó una nueva
    new_password = request.form.get('password', '').strip()
    if new_password:
        UserModel.reset_password(user_id, new_password)

    AuditModel.log_action(
        user_id=session['user_id'],
        user_name=session['full_name'],
        user_role='admin',
        action='EDITAR_USUARIO',
        target_type='User',
        target_id=str(user_id),
        details=f"Modificados datos administrativos de usuario ID {user_id}"
    )

    flash('Datos del usuario actualizados correctamente.', 'success')
    return redirect(request.referrer or url_for('admin.users_list'))

@admin_bp.route('/usuarios/<int:user_id>/estado', methods=['POST'])
def toggle_user_status(user_id):
    """Bloquea o desbloquea el acceso de una cuenta."""
    if not require_admin():
        flash('Acceso no autorizado.', 'danger')
        return redirect(url_for('auth.login'))

    new_status = request.form.get('is_active', type=int)
    UserModel.toggle_user_status(user_id, new_status)

    action_label = "DESBLOQUEAR_USUARIO" if new_status == 1 else "BLOQUEAR_USUARIO"
    AuditModel.log_action(
        user_id=session['user_id'],
        user_name=session['full_name'],
        user_role='admin',
        action=action_label,
        target_type='User',
        target_id=str(user_id),
        details=f"Estado de cuenta cambiado a {'Activo' if new_status == 1 else 'Bloqueado'}"
    )

    flash(f"Estado de la cuenta actualizado a {'Activo' if new_status == 1 else 'Bloqueado'}.", 'info')
    return redirect(request.referrer or url_for('admin.users_list'))

@admin_bp.route('/usuarios/<int:user_id>/reset-password', methods=['POST'])
def reset_password(user_id):
    """Restablece la contraseña de una cuenta a una clave temporal segura."""
    if not require_admin():
        flash('Acceso no autorizado.', 'danger')
        return redirect(url_for('auth.login'))

    new_pwd = request.form.get('new_password', 'circa2026').strip()
    UserModel.reset_password(user_id, new_pwd)

    AuditModel.log_action(
        user_id=session['user_id'],
        user_name=session['full_name'],
        user_role='admin',
        action='RESET_PASSWORD',
        target_type='User',
        target_id=str(user_id),
        details=f"Restablecimiento de credencial para usuario ID {user_id}"
    )

    flash(f'Contraseña restablecida correctamente. La nueva clave provisional es: {new_pwd}', 'success')
    return redirect(request.referrer or url_for('admin.users_list'))

@admin_bp.route('/usuarios/<int:user_id>/eliminar', methods=['POST'])
def delete_user(user_id):
    """Elimina definitivamente una cuenta de usuario."""
    if not require_admin():
        flash('Acceso no autorizado.', 'danger')
        return redirect(url_for('auth.login'))

    if user_id == session.get('user_id'):
        flash('No puedes eliminar tu propia cuenta de Administrador.', 'warning')
        return redirect(url_for('admin.users_list'))

    target_user = UserModel.get_by_id(user_id)
    if not target_user:
        flash('Usuario no encontrado.', 'danger')
        return redirect(url_for('admin.users_list'))

    UserModel.delete_user(user_id)

    AuditModel.log_action(
        user_id=session['user_id'],
        user_name=session['full_name'],
        user_role='admin',
        action='ELIMINAR_USUARIO',
        target_type='User',
        target_id=str(user_id),
        details=f"Eliminado usuario '{target_user.username}' ({target_user.full_name}) con rol '{target_user.role}'"
    )

    flash(f"Usuario {target_user.full_name} eliminado correctamente.", 'success')
    return redirect(request.referrer or url_for('admin.users_list'))

@admin_bp.route('/recargas')
def recharges_queue():
    """Bandeja de verificación y aprobación de solicitudes de recarga Yape."""
    if not require_admin():
        flash('Acceso no autorizado.', 'danger')
        return redirect(url_for('auth.login'))

    status_filter = request.args.get('estado', default='Pendiente')
    recharges = WalletModel.get_all_recharges(status=status_filter if status_filter != 'Todas' else None)
    yape_settings = WalletModel.get_yape_settings()

    return render_template(
        'admin/recharges.html',
        recharges=recharges,
        selected_status=status_filter,
        yape_settings=yape_settings
    )

@admin_bp.route('/recargas/<int:recharge_id>/aprobar', methods=['POST'])
def approve_recharge(recharge_id):
    """Aprueba la recarga tras verificar el abono real en Yape y acredita el dinero al alumno."""
    if not require_admin():
        flash('Acceso no autorizado.', 'danger')
        return redirect(url_for('auth.login'))

    admin_user = {
        'id': session['user_id'],
        'full_name': session['full_name'],
        'role': session['role']
    }

    success, res = WalletModel.approve_recharge(recharge_id, admin_user)
    if success:
        flash(f'¡Recarga aprobada exitosamente! El saldo del alumno ha sido acreditado (Nuevo saldo: S/. {res:.2f}).', 'success')
    else:
        flash(f'Error al procesar la aprobación: {res}', 'danger')

    return redirect(url_for('admin.recharges_queue'))

@admin_bp.route('/recargas/<int:recharge_id>/rechazar', methods=['POST'])
def reject_recharge(recharge_id):
    """Rechaza una solicitud de recarga registrando el motivo de observación."""
    if not require_admin():
        flash('Acceso no autorizado.', 'danger')
        return redirect(url_for('auth.login'))

    reason = request.form.get('reason', 'Operación no localizada en los movimientos de cuenta Yape.')
    admin_user = {
        'id': session['user_id'],
        'full_name': session['full_name'],
        'role': session['role']
    }

    success, msg = WalletModel.reject_recharge(recharge_id, admin_user, reason)
    if success:
        flash('La solicitud de recarga ha sido marcada como Rechazada.', 'info')
    else:
        flash(f'Error al rechazar: {msg}', 'danger')

    return redirect(url_for('admin.recharges_queue'))

@admin_bp.route('/configuracion-yape', methods=['GET', 'POST'])
def yape_configuration():
    """Configuración del número de Yape, titular e instrucciones para los padres de familia."""
    if not require_admin():
        flash('Acceso no autorizado.', 'danger')
        return redirect(url_for('auth.login'))

    if request.method == 'POST':
        phone_number = request.form.get('phone_number', '').strip()
        holder_name = request.form.get('holder_name', '').strip()
        instructions = request.form.get('instructions', '').strip()
        is_active = request.form.get('is_active') == 'on'

        admin_user = {
            'id': session['user_id'],
            'full_name': session['full_name'],
            'role': session['role']
        }

        WalletModel.update_yape_settings(phone_number, holder_name, instructions, is_active, admin_user)
        flash('¡Configuración de cuenta Yape actualizada satisfactoriamente!', 'success')
        return redirect(url_for('admin.yape_configuration'))

    yape_settings = WalletModel.get_yape_settings()
    return render_template('admin/yape_config.html', yape_settings=yape_settings)

@admin_bp.route('/alumnos')
def students_list():
    """Gestión de estudiantes, tokens QR, estado y credenciales."""
    if not require_admin():
        flash('Acceso no autorizado.', 'danger')
        return redirect(url_for('auth.login'))

    school_filter = request.args.get('colegio', type=int)
    schools = SchoolModel.get_all()
    # Obtenemos todos los estudiantes de la Red
    students = StudentModel.get_by_school_grade_section(school_filter or 1, '1° de Primaria', 'A')

    return render_template(
        'admin/students.html',
        students=students,
        schools=schools,
        selected_school_id=school_filter
    )

@admin_bp.route('/alumnos/<int:student_id>/regenerar-qr', methods=['POST'])
def regenerate_qr(student_id):
    """Revoca el QR anterior si fue extraviado o comprometido y genera uno nuevo."""
    if not require_admin():
        flash('Acceso no autorizado.', 'danger')
        return redirect(url_for('auth.login'))

    new_token = StudentModel.revoke_and_regenerate_qr(student_id)
    st = StudentModel.get_by_id(student_id)

    AuditModel.log_action(
        user_id=session['user_id'],
        user_name=session['full_name'],
        user_role='admin',
        action='REVOCAR_QR',
        target_type='Student',
        target_id=str(student_id),
        details=f"Token QR revocado y regenerado para el alumno {st.first_name} {st.last_name}"
    )

    flash(f'¡Código QR revocado y regenerado exitosamente para {st.first_name} {st.last_name}!', 'success')
    return redirect(request.referrer or url_for('admin.students_list'))

@admin_bp.route('/reglas-coins', methods=['GET', 'POST'])
def coin_rules():
    """Configuración dinámica de recompensas y horarios de puntualidad para CIRCA Coins."""
    if not require_admin():
        flash('Acceso no autorizado.', 'danger')
        return redirect(url_for('auth.login'))

    if request.method == 'POST':
        rule_id = request.form.get('rule_id', type=int)
        amount = request.form.get('amount', type=int)
        cutoff_time = request.form.get('punctuality_cutoff_time')
        daily_limit = request.form.get('daily_limit', type=int)

        CoinsModel.update_rule(rule_id, amount, cutoff_time, daily_limit)

        AuditModel.log_action(
            user_id=session['user_id'],
            user_name=session['full_name'],
            user_role='admin',
            action='CONFIGURAR_REGLA_COINS',
            target_type='CoinRule',
            target_id=str(rule_id),
            details=f"Actualizada regla de monedas ID {rule_id}: {amount} monedas (Corte: {cutoff_time})"
        )

        flash('Regla de recompensa de CIRCA Coins actualizada.', 'success')
        return redirect(url_for('admin.coin_rules'))

    rules = CoinsModel.get_all_rules()
    return render_template('admin/coin_rules.html', rules=rules)

@admin_bp.route('/auditoria')
def audit_logs():
    """Bitácora inmutable de auditoría de todas las acciones administrativas relevantes."""
    if not require_admin():
        flash('Acceso no autorizado.', 'danger')
        return redirect(url_for('auth.login'))

    role_filter = request.args.get('rol')
    action_filter = request.args.get('accion')
    logs = AuditModel.get_logs(limit=150, role_filter=role_filter, action_filter=action_filter)

    return render_template(
        'admin/audit.html',
        logs=logs,
        selected_role=role_filter,
        selected_action=action_filter
    )

