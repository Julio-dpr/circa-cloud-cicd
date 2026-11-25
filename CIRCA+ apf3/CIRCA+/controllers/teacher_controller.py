import csv
import io
from datetime import date, datetime
from flask import Blueprint, render_template, request, redirect, url_for, session, flash, jsonify, Response
from models.school import SchoolModel
from models.student import StudentModel
from models.attendance import AttendanceModel
from models.coins import CoinsModel
from models.audit import AuditModel
from models.user import UserModel
from services.email_service import send_report_email

teacher_bp = Blueprint('teacher', __name__, url_prefix='/docente')

def require_teacher():
    """Validador de acceso para rol docente (permite también admin y director para supervisión)."""
    if 'user_id' not in session or session.get('role') not in ('docente', 'admin', 'director'):
        return False
    return True

@teacher_bp.route('/')
def dashboard():
    """Panel principal del docente: Resumen de aula, asistencias y accesos rápidos."""
    if not require_teacher():
        flash('Debe iniciar sesión como Docente para acceder a este panel.', 'warning')
        return redirect(url_for('auth.login'))

    user_school_id = session.get('school_id') or 1
    grade = session.get('assigned_grade') or '1° de Primaria'
    section = session.get('assigned_section') or 'A'
    today_str = date.today().isoformat()

    schools = SchoolModel.get_all()
    school = SchoolModel.get_by_id(user_school_id)
    students = StudentModel.get_by_school_grade_section(user_school_id, grade, section)
    attendance_records = AttendanceModel.get_by_filters(user_school_id, grade, section, today_str)
    records_dict = {r['student_dni']: r for r in attendance_records}
    daily_summary = AttendanceModel.get_daily_summary(user_school_id, today_str)
    rule = CoinsModel.get_rule('early_attendance')

    return render_template(
        'docente/dashboard.html',
        school=school,
        schools=schools,
        grade=grade,
        section=section,
        today=today_str,
        students=students,
        records_dict=records_dict,
        daily_summary=daily_summary,
        rule=rule
    )

@teacher_bp.route('/asistencia')
def attendance():
    """Módulo de asistencia con Escáner de Cámara QR y lista interactiva."""
    if not require_teacher():
        flash('Acceso restringido a personal docente.', 'danger')
        return redirect(url_for('auth.login'))

    user_school_id = request.args.get('colegio', default=session.get('school_id') or 1, type=int)
    grade = request.args.get('grado', default=session.get('assigned_grade') or '1° de Primaria')
    section = request.args.get('seccion', default=session.get('assigned_section') or 'A')
    today_str = date.today().isoformat()

    schools = SchoolModel.get_all()
    school = SchoolModel.get_by_id(user_school_id)
    students = StudentModel.get_by_school_grade_section(user_school_id, grade, section)
    attendance_records = AttendanceModel.get_by_filters(user_school_id, grade, section, today_str)
    records_dict = {r['student_dni']: r for r in attendance_records}
    daily_summary = AttendanceModel.get_daily_summary(user_school_id, today_str)
    rule = CoinsModel.get_rule('early_attendance')

    return render_template(
        'docente/attendance.html',
        school=school,
        schools=schools,
        selected_school_id=user_school_id,
        selected_grade=grade,
        selected_section=section,
        today=today_str,
        students=students,
        records_dict=records_dict,
        daily_summary=daily_summary,
        rule=rule
    )

@teacher_bp.route('/asistencia/escanear-qr', methods=['POST'])
def scan_qr_api():
    """
    API JSON invocada por el lector de cámara del navegador al capturar un código QR.
    Identifica de forma opaca al alumno, determina puntualidad y premia con monedas.
    """
    if not require_teacher():
        return jsonify({'success': False, 'message': 'No autorizado'}), 403

    data = request.get_json() or {}
    qr_token = data.get('qr_token', '').strip()
    school_id = data.get('school_id') or session.get('school_id')
    grade = data.get('grade') or session.get('assigned_grade')
    section = data.get('section') or session.get('assigned_section')

    if not qr_token:
        return jsonify({'success': False, 'message': 'Token QR vacío o inválido.'}), 400

    teacher_user = {
        'id': session['user_id'],
        'full_name': session['full_name'],
        'role': session['role']
    }

    result = AttendanceModel.record_qr_scan(
        qr_token=qr_token,
        teacher_user=teacher_user,
        school_id=school_id,
        grade=grade,
        section=section
    )

    return jsonify(result)

@teacher_bp.route('/participacion', methods=['GET', 'POST'])
def participation():
    """Registro de participación en clase bonificada con CIRCA Coins."""
    if not require_teacher():
        flash('Acceso restringido a docentes.', 'danger')
        return redirect(url_for('auth.login'))

    user_school_id = session.get('school_id') or 1
    grade = session.get('assigned_grade') or '1° de Primaria'
    section = session.get('assigned_section') or 'A'

    if request.method == 'POST':
        student_id = request.form.get('student_id', type=int)
        subject = request.form.get('subject', '').strip()
        amount = request.form.get('amount', default=3, type=int)
        reason = request.form.get('reason', '').strip()

        if not student_id or not subject or not reason:
            flash('Todos los campos son obligatorios para premiar la participación.', 'warning')
            return redirect(url_for('teacher.participation'))

        success, msg = CoinsModel.award_class_participation(
            student_id=student_id,
            teacher_user_id=session['user_id'],
            subject=subject,
            amount=amount,
            reason=reason
        )

        if success:
            st = StudentModel.get_by_id(student_id)
            flash(f'¡Se otorgaron +{amount} CIRCA Coins a {st.first_name} {st.last_name} por su participación en {subject}!', 'success')
        else:
            flash(f'No se pudo registrar la participación: {msg}', 'danger')

        return redirect(url_for('teacher.participation'))

    students = StudentModel.get_by_school_grade_section(user_school_id, grade, section)
    rule = CoinsModel.get_rule('class_participation_default')

    return render_template(
        'docente/participation.html',
        students=students,
        grade=grade,
        section=section,
        rule=rule
    )

@teacher_bp.route('/talleres', methods=['GET', 'POST'])
def workshops():
    """Registro de participación y desempeño en talleres escolares con recompensa de monedas."""
    if not require_teacher():
        flash('Acceso restringido a docentes.', 'danger')
        return redirect(url_for('auth.login'))

    user_school_id = session.get('school_id') or 1
    workshops_list = CoinsModel.get_workshops(user_school_id)
    students = StudentModel.get_by_school_grade_section(user_school_id, '1° de Primaria', 'A')

    if request.method == 'POST':
        workshop_id = request.form.get('workshop_id', type=int)
        student_id = request.form.get('student_id', type=int)
        notes = request.form.get('notes', '').strip()

        success, res = CoinsModel.award_workshop_participation(
            workshop_id=workshop_id,
            student_id=student_id,
            teacher_user_id=session['user_id'],
            notes=notes
        )

        if success:
            st = StudentModel.get_by_id(student_id)
            flash(f'¡Participación en taller registrada exitosamente para {st.first_name}! Monedas acreditadas.', 'success')
        else:
            flash(f'Aviso: {res}', 'warning')

        return redirect(url_for('teacher.workshops'))

    return render_template(
        'docente/workshops.html',
        workshops=workshops_list,
        students=students
    )

@teacher_bp.route('/reporte/descargar')
def download_report():
    """Descarga el reporte de asistencia del aula actual en formato Excel (CSV)."""
    if not require_teacher():
        flash('Acceso no autorizado.', 'warning')
        return redirect(url_for('auth.login'))

    user_school_id = session.get('school_id') or 1
    grade = session.get('assigned_grade') or '1° de Primaria'
    section = session.get('assigned_section') or 'A'
    today_str = date.today().isoformat()

    students = StudentModel.get_by_school_grade_section(user_school_id, grade, section)
    attendance_records = AttendanceModel.get_by_filters(user_school_id, grade, section, today_str)
    records_dict = {r['student_dni']: r for r in attendance_records}

    # Crear el archivo CSV en memoria
    output = io.StringIO()
    writer = csv.writer(output)

    # 1. Encabezados de la tabla
    writer.writerow(['Código', 'DNI', 'Apellidos y Nombres', 'Estado de Asistencia', 'Hora de Registro', 'Fecha'])

    # 2. Filas con los datos de los alumnos
    for st in students:
        dni = st.get('dni', '')
        codigo = st.get('student_code', '')
        nombre = f"{st.get('last_name', '')}, {st.get('first_name', '')}"
        rec = records_dict.get(dni)
        estado = rec.get('status', 'Sin Registro') if rec else 'Sin Registro'
        hora = rec.get('arrival_time', '--:--:--') if rec and rec.get('arrival_time') else '--:--:--'
        writer.writerow([codigo, dni, nombre, estado, hora, today_str])

    # Codificación UTF-8 con BOM para que abra perfecto con tildes y eñes en Microsoft Excel
    csv_bytes = output.getvalue().encode('utf-8-sig')

    nombre_archivo = f"Asistencia_{grade.replace(' ', '_')}_{section}_{today_str}.csv"

    # Enviar reporte al correo del docente si está registrado
    user_id = session.get('user_id')
    user = UserModel.get_by_id(user_id) if user_id else None
    user_email = user.get('email') if user else None
    docente_nombre = user.get('full_name') if user else session.get('full_name', 'Docente')

    if user_email:
        enviado, err = send_report_email(
            to_email=user_email,
            subject=f"📊 Reporte de Asistencia - {grade} {section} ({today_str})",
            recipient_name=docente_nombre,
            grade=grade,
            section=section,
            date_str=today_str,
            attachment_bytes=csv_bytes,
            attachment_filename=nombre_archivo
        )
        if enviado:
            print(f"[Email Éxito]: Reporte enviado correctamente a {user_email}")
        else:
            print(f"[Email Advertencia]: No se pudo enviar el correo ({err})")
    else:
        print("[Email Info]: El docente en sesión no tiene un correo asignado en su cuenta.")

    return Response(
        csv_bytes,
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename={nombre_archivo}"}
    )


