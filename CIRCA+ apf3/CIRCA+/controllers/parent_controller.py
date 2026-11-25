import os
from werkzeug.utils import secure_filename
from flask import Blueprint, render_template, request, redirect, url_for, session, flash, current_app
from models.student import StudentModel
from models.attendance import AttendanceModel
from models.coins import CoinsModel
from models.wallet import WalletModel
from models.school import SchoolModel

parent_bp = Blueprint('parent', __name__, url_prefix='/padre')

def require_parent():
    """Validador de acceso para rol padre de familia o administrador."""
    if 'user_id' not in session or session.get('role') not in ('padre', 'admin'):
        return False
    if session.get('username'):
        from models.user import UserModel
        u = UserModel.get_by_username(session['username'])
        if u and u['id'] != session.get('user_id'):
            session['user_id'] = u['id']
    return True

@parent_bp.route('/')
def dashboard():
    """Panel principal del padre de familia con vista general de sus hijos."""
    if not require_parent():
        flash('Debe iniciar sesión como Padre de Familia.', 'warning')
        return redirect(url_for('auth.login'))

    # Sincronización automática de ID de sesión si hubo reconciliación en Supabase
    if session.get('username'):
        from models.user import UserModel
        u = UserModel.get_by_username(session['username'])
        if u and u['id'] != session.get('user_id'):
            session['user_id'] = u['id']

    parent_id = session['user_id']
    children = StudentModel.get_by_parent(parent_id)

    # Si tiene hijos, generar el QR en base64 para cada uno
    children_with_qr = []
    for ch in children:
        ch_dict = dict(ch)
        ch_dict['qr_image_b64'] = StudentModel.generate_qr_base64(ch['qr_token'])
        children_with_qr.append(ch_dict)

    yape_settings = WalletModel.get_yape_settings()

    return render_template(
        'padre/dashboard.html',
        children=children_with_qr,
        yape_settings=yape_settings
    )

@parent_bp.route('/hijo/<int:student_id>')
def child_profile(student_id):
    """
    Ficha integral del estudiante para el padre:
    - Credencial con código QR personal descargable e imprimible
    - Asistencia y puntualidad
    - Billetera CIRCA Coins (recompensas educativas)
    - Billetera monetaria en Soles y recargas Yape
    """
    if not require_parent():
        flash('Acceso no autorizado.', 'danger')
        return redirect(url_for('auth.login'))

    parent_id = session['user_id']
    student = StudentModel.get_by_id(student_id)
    if not student:
        flash('Estudiante no encontrado.', 'danger')
        return redirect(url_for('parent.dashboard'))

    # Validación de seguridad: el padre solo puede ver a sus propios hijos verificados (salvo admin)
    if session.get('role') != 'admin':
        parent_children = StudentModel.get_by_parent(parent_id)
        allowed_ids = [c['id'] for c in parent_children]
        if student_id not in allowed_ids:
            flash('Acceso restringido: No tiene permisos sobre el perfil de este alumno.', 'danger')
            return redirect(url_for('parent.dashboard'))

    # Generar QR en Base64
    qr_b64 = StudentModel.generate_qr_base64(student['qr_token'])

    # Datos de asistencia, monedas y dinero
    attendance_history = AttendanceModel.get_student_history(student_id, limit=30)
    coin_wallet = CoinsModel.get_wallet(student_id)
    coin_transactions = CoinsModel.get_transactions(student_id, limit=30)
    money_wallet = WalletModel.get_money_wallet(student_id)
    money_transactions = WalletModel.get_money_transactions(student_id, limit=30)
    yape_settings = WalletModel.get_yape_settings()

    return render_template(
        'padre/child_profile.html',
        student=student,
        qr_b64=qr_b64,
        attendance_history=attendance_history,
        coin_wallet=coin_wallet,
        coin_transactions=coin_transactions,
        money_wallet=money_wallet,
        money_transactions=money_transactions,
        yape_settings=yape_settings
    )

@parent_bp.route('/hijo/<int:student_id>/recargar', methods=['GET', 'POST'])
def recharge_yape(student_id):
    """Formulario para que el padre registre un abono realizado por Yape."""
    if not require_parent():
        flash('Acceso no autorizado.', 'danger')
        return redirect(url_for('auth.login'))

    student = StudentModel.get_by_id(student_id)
    if not student:
        flash('Estudiante no encontrado.', 'danger')
        return redirect(url_for('parent.dashboard'))

    yape_settings = WalletModel.get_yape_settings()
    if not yape_settings or not yape_settings.is_active:
        flash('Las recargas por Yape se encuentran temporalmente desactivadas por el Administrador.', 'warning')
        return redirect(url_for('parent.child_profile', student_id=student_id))

    if request.method == 'POST':
        amount = request.form.get('amount', type=float)
        reference_code = request.form.get('reference_code', '').strip()

        if not amount or amount <= 0:
            flash('Debe ingresar un monto válido mayor a S/. 0.00.', 'danger')
            return redirect(url_for('parent.recharge_yape', student_id=student_id))

        if not reference_code or len(reference_code) < 4:
            flash('Debe ingresar el número de operación o referencia del Yape.', 'danger')
            return redirect(url_for('parent.recharge_yape', student_id=student_id))

        # Manejo de comprobante opcional
        voucher_filename = None
        if 'voucher' in request.files:
            file = request.files['voucher']
            if file and file.filename:
                filename = secure_filename(file.filename)
                upload_folder = os.path.join(current_app.static_folder, 'uploads', 'vouchers')
                os.makedirs(upload_folder, exist_ok=True)
                voucher_path = os.path.join(upload_folder, filename)
                file.save(voucher_path)
                voucher_filename = f"uploads/vouchers/{filename}"

        # Registrar la solicitud
        WalletModel.create_recharge_request(
            parent_user_id=session['user_id'],
            student_id=student_id,
            amount=amount,
            reference_code=reference_code,
            voucher_path=voucher_filename
        )

        flash(f'¡Solicitud de recarga por S/. {amount:.2f} enviada correctamente! Se encuentra en estado "Pendiente de verificación" por Administración.', 'success')
        return redirect(url_for('parent.child_profile', student_id=student_id))

    return render_template(
        'padre/recharge_form.html',
        student=student,
        yape_settings=yape_settings
    )

@parent_bp.route('/hijos/nuevo', methods=['GET', 'POST'])
def register_child():
    """Permite al padre de familia registrar a un nuevo hijo en la Red CIRCA."""
    if not require_parent():
        flash('Acceso no autorizado.', 'danger')
        return redirect(url_for('auth.login'))

    schools = SchoolModel.get_all()

    if request.method == 'POST':
        first_name = request.form.get('first_name', '').strip()
        last_name = request.form.get('last_name', '').strip()
        dni = request.form.get('dni', '').strip()
        birth_date = request.form.get('birth_date')
        gender = request.form.get('gender')
        school_id = request.form.get('school_id')
        grade = request.form.get('grade')
        section = request.form.get('section', 'A')
        relationship = request.form.get('relationship', 'Madre')

        # Verificar si el estudiante ya existe en la Red CIRCA
        existing_student = StudentModel.get_by_dni(dni)
        if existing_student:
            parent_children = StudentModel.get_by_parent(session['user_id'])
            if any(str(c['id']) == str(existing_student['id']) for c in parent_children):
                flash(f"El alumno {existing_student.get('first_name')} {existing_student.get('last_name')} ya se encuentra vinculado a tu cuenta familiar.", "info")
                return redirect(url_for('parent.child_profile', student_id=existing_student['id']))
            else:
                StudentModel.link_parent_student(session['user_id'], existing_student['id'], relationship=relationship)
                flash(f"¡El alumno {existing_student.get('first_name')} {existing_student.get('last_name')} (DNI {dni}) ya estaba registrado en el sistema escolar y ha sido vinculado exitosamente a tu cuenta!", "success")
                return redirect(url_for('parent.child_profile', student_id=existing_student['id']))

        errors = []
        if not first_name or not last_name:
            errors.append("Nombres y apellidos son obligatorios.")
        if len(dni) != 8 or not dni.isdigit():
            errors.append("El DNI del estudiante debe tener 8 dígitos numéricos.")
        if not school_id or not grade:
            errors.append("Debe seleccionar el colegio y grado.")

        if errors:
            for err in errors:
                flash(err, 'danger')
            return render_template('padre/register_child.html', schools=schools, form_data=request.form)

        try:
            student_id = StudentModel.create_student({
                'first_name': first_name,
                'last_name': last_name,
                'dni': dni,
                'birth_date': birth_date,
                'gender': gender,
                'school_id': school_id,
                'grade': grade,
                'section': section
            }, parent_user_id=session['user_id'], relationship=relationship)

            if student_id:
                flash(f'¡Hijo(a) {first_name} registrado(a) exitosamente! Se generó su Credencial y Código QR oficial.', 'success')
                return redirect(url_for('parent.child_profile', student_id=student_id))
            else:
                flash('Ocurrió un inconveniente al registrar al alumno. Por favor verifica los datos.', 'danger')
                return redirect(url_for('parent.dashboard'))
        except Exception as e:
            flash(f'El alumno con DNI {dni} ya se encuentra registrado en el sistema.', 'warning')
            return redirect(url_for('parent.dashboard'))

    return render_template('padre/register_child.html', schools=schools)

