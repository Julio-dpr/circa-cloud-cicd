from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from models.user import UserModel
from models.audit import AuditModel

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Inicio de sesión multi-rol con soporte para credenciales y botones de acceso rápido demo."""
    if 'user_id' in session:
        role = session.get('role')
        if role == 'admin':
            return redirect(url_for('admin.dashboard'))
        elif role == 'director':
            return redirect(url_for('dashboard.overview'))
        elif role == 'docente':
            return redirect(url_for('teacher.dashboard'))
        elif role == 'padre':
            return redirect(url_for('parent.dashboard'))
        return redirect(url_for('main.index'))

    if request.method == 'POST':
        demo_role = request.form.get('demo_login')
        if demo_role == 'admin':
            user = UserModel.get_by_username('admin.circa')
        elif demo_role == 'director':
            user = UserModel.get_by_username('director.asa')
        elif demo_role == 'docente':
            user = UserModel.get_by_username('docente.asa')
        elif demo_role == 'padre':
            user = UserModel.get_by_username('padre.familia')
        else:
            username = request.form.get('username', '').strip()
            password = request.form.get('password', '').strip()
            user = UserModel.authenticate(username, password)

        if user:
            session.clear()
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['full_name'] = user['full_name']
            session['role'] = user['role']
            session['school_id'] = user.get('school_id')
            session['school_name'] = user.get('school_name')
            session['assigned_grade'] = user.get('assigned_grade')
            session['assigned_section'] = user.get('assigned_section')

            # Registrar auditoría de inicio de sesión
            AuditModel.log_action(
                user_id=user['id'],
                user_name=user['full_name'],
                user_role=user['role'],
                action='INICIO_SESION',
                target_type='Auth',
                details=f"Acceso exitoso al sistema ({user['role']})",
                ip_address=request.remote_addr
            )

            flash(f'¡Bienvenido(a), {user["full_name"]}!', 'success')

            # Redirección inteligente según el rol institucional
            if user['role'] == 'admin':
                return redirect(url_for('admin.dashboard'))
            elif user['role'] == 'director':
                return redirect(url_for('dashboard.overview'))
            elif user['role'] == 'docente':
                return redirect(url_for('teacher.dashboard'))
            elif user['role'] == 'padre':
                return redirect(url_for('parent.dashboard'))
            else:
                return redirect(url_for('main.index'))
        else:
            flash('Credenciales incorrectas o cuenta inactiva. Verifique sus datos o use los accesos demo.', 'danger')

    return render_template('auth/login.html')

@auth_bp.route('/registro-padre', methods=['GET', 'POST'])
def register_parent():
    """Permite que un padre de familia cree su cuenta en la plataforma CIRCA+."""
    if 'user_id' in session:
        return redirect(url_for('parent.dashboard'))

    if request.method == 'POST':
        full_name = request.form.get('full_name', '').strip()
        dni = request.form.get('dni', '').strip()
        phone = request.form.get('phone', '').strip()
        email = request.form.get('email', '').strip()
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        password_confirm = request.form.get('password_confirm', '').strip()

        errors = []
        if len(dni) != 8 or not dni.isdigit():
            errors.append("El DNI debe tener 8 dígitos numéricos.")
        if len(password) < 6:
            errors.append("La contraseña debe tener un mínimo de 6 caracteres.")
        if password != password_confirm:
            errors.append("Las contraseñas no coinciden.")
        if UserModel.get_by_username(username):
            errors.append("El nombre de usuario ya se encuentra registrado.")

        if errors:
            for err in errors:
                flash(err, 'danger')
            return render_template('auth/register_parent.html', form_data=request.form)

        user_id = UserModel.create(
            username=username,
            password=password,
            full_name=full_name,
            role='padre',
            dni=dni,
            phone=phone,
            email=email
        )

        AuditModel.log_action(
            user_id=user_id,
            user_name=full_name,
            user_role='padre',
            action='AUTO_REGISTRO_PADRE',
            target_type='User',
            target_id=str(user_id),
            details=f"Padre de familia registrado con DNI {dni}",
            ip_address=request.remote_addr
        )

        flash('¡Cuenta creada exitosamente! Ya puede iniciar sesión con sus credenciales.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('auth/register_parent.html')

@auth_bp.route('/logout')
def logout():
    """Cierra la sesión actual del usuario."""
    user_id = session.get('user_id')
    user_name = session.get('full_name', 'Usuario')
    user_role = session.get('role', 'anon')

    session.clear()
    flash('Has cerrado sesión correctamente.', 'info')
    return redirect(url_for('main.index'))

@auth_bp.route('/perfil', methods=['GET', 'POST'])
def profile():
    """Perfil del usuario: Permite ver sus datos personales y editar únicamente correo electrónico y número de celular."""
    if 'user_id' not in session:
        flash('Debe iniciar sesión para acceder a su perfil.', 'warning')
        return redirect(url_for('auth.login'))

    user_id = session['user_id']
    user = UserModel.get_by_id(user_id)

    if not user:
        flash('Usuario no encontrado.', 'danger')
        return redirect(url_for('main.index'))

    if request.method == 'POST':
        new_email = request.form.get('email', '').strip()
        new_phone = request.form.get('phone', '').strip()

        # Actualizar exclusivamente los datos de contacto permitidos
        UserModel.update_user_contact(user_id, email=new_email, phone=new_phone)

        # Actualizar en sesión si fuera necesario
        session['email'] = new_email
        session['phone'] = new_phone

        AuditModel.log_action(
            user_id=user_id,
            user_name=user.get('full_name', session.get('username')),
            user_role=session.get('role'),
            action='ACTUALIZAR_CONTACTO_PERFIL',
            target_type='User',
            target_id=str(user_id),
            details=f"Usuario actualizó sus datos de contacto (email: {new_email}, teléfono: {new_phone})",
            ip_address=request.remote_addr
        )

        flash('¡Tus datos de contacto (correo y celular) fueron actualizados exitosamente!', 'success')
        return redirect(url_for('auth.profile'))

    return render_template('auth/profile.html', user=user)
