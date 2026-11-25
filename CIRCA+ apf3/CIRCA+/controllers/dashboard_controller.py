from datetime import date
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from models.school import SchoolModel
from models.admission import AdmissionModel
from models.attendance import AttendanceModel
from models.announcement import AnnouncementModel
from models.coins import CoinsModel
from models.student import StudentModel
from models.db import get_db

dashboard_bp = Blueprint('dashboard', __name__, url_prefix='/dashboard')

def require_director():
    """Validador de sesión para rol director o administrador."""
    if 'user_id' not in session or session.get('role') not in ('director', 'admin'):
        return False
    return True

@dashboard_bp.route('/')
def overview():
    """Panel principal de gestión directiva: Admisiones, Puntualidad Escolar y CIRCA Coins."""
    if not require_director():
        flash('Debe iniciar sesión como Director o Personal Directivo de CIRCA para ingresar a este panel.', 'warning')
        return redirect(url_for('auth.login'))

    user_school_id = session.get('school_id')
    school_filter = request.args.get('colegio', default=user_school_id, type=int) if request.args.get('colegio') is not None else user_school_id
    status_filter = request.args.get('estado')

    schools = SchoolModel.get_all()
    metrics = AdmissionModel.get_metrics(school_filter)
    admissions = AdmissionModel.get_all(school_id=school_filter, status=status_filter)
    
    # Reportes y estadísticas institucionales para el Director
    punctuality_stats = AttendanceModel.get_school_punctuality_stats(school_filter)
    
    # Participaciones recientes en talleres escolares
    db = get_db()
    cursor = db.cursor()
    cursor.execute("""
        SELECT wp.*, w.title as workshop_title, st.first_name || ' ' || st.last_name as student_name,
               u.full_name as teacher_name
        FROM workshop_participations wp
        JOIN workshops w ON wp.workshop_id = w.id
        JOIN students st ON wp.student_id = st.id
        JOIN users u ON wp.teacher_user_id = u.id
        WHERE (? IS NULL OR st.school_id = ?)
        ORDER BY wp.created_at DESC LIMIT 6
    """, (school_filter, school_filter))
    recent_workshops = cursor.fetchall()

    return render_template(
        'dashboard/overview.html',
        schools=schools,
        admissions=admissions,
        metrics=metrics,
        selected_school_id=school_filter,
        selected_status=status_filter,
        punctuality_stats=punctuality_stats,
        recent_workshops=recent_workshops
    )

@dashboard_bp.route('/postulacion/<int:admission_id>/actualizar', methods=['POST'])
def update_admission_status(admission_id):
    """Actualiza el estado de una postulación (Aprobada, Observada, Matriculado)."""
    if not require_director():
        flash('Acceso no autorizado.', 'danger')
        return redirect(url_for('auth.login'))

    new_status = request.form.get('status')
    notes = request.form.get('notes')

    success = AdmissionModel.update_status(admission_id, new_status, notes)
    if success:
        flash(f'La postulación ha sido actualizada al estado "{new_status}" satisfactoriamente.', 'success')
    else:
        flash('Ocurrió un error al actualizar la postulación.', 'danger')

    return redirect(request.referrer or url_for('dashboard.overview'))

@dashboard_bp.route('/asistencia', methods=['GET', 'POST'])
def attendance():
    """Control diario de asistencia escolar interactivo por aula y fecha."""
    if not require_director():
        flash('Debe iniciar sesión como Director para acceder al control de asistencia.', 'warning')
        return redirect(url_for('auth.login'))

    schools = SchoolModel.get_all()
    selected_school_id = request.args.get('colegio', default=session.get('school_id') or 1, type=int)
    selected_grade = request.args.get('grado', default='1° de Primaria')
    selected_section = request.args.get('seccion', default='A')
    selected_date = request.args.get('fecha', default=date.today().isoformat())

    # Obtener registros existentes para esa fecha y aula
    existing_records = AttendanceModel.get_by_filters(
        selected_school_id, selected_grade, selected_section, selected_date
    )
    records_dict = {r['student_dni']: r for r in existing_records}

    # Lista de estudiantes registrados en el aula
    students = StudentModel.get_by_school_grade_section(selected_school_id, selected_grade, selected_section)
    if not students:
        base_students = AttendanceModel.get_sample_class_students()
    else:
        base_students = [{'name': f"{s.last_name}, {s.first_name}", 'dni': s.dni} for s in students]

    # Procesar formulario de guardado
    if request.method == 'POST':
        for student in base_students:
            dni = student['dni']
            status = request.form.get(f'status_{dni}', 'Presente')
            notes = request.form.get(f'notes_{dni}', '')
            AttendanceModel.record_single(
                selected_school_id, selected_grade, selected_section,
                student['name'], dni, status, selected_date, notes
            )
        flash('¡Asistencia del día guardada correctamente!', 'success')
        return redirect(url_for('dashboard.attendance', 
                                colegio=selected_school_id, 
                                grado=selected_grade, 
                                seccion=selected_section, 
                                fecha=selected_date))

    # Resumen estadístico del día
    daily_summary = AttendanceModel.get_daily_summary(selected_school_id, selected_date)

    return render_template(
        'dashboard/attendance.html',
        schools=schools,
        selected_school_id=selected_school_id,
        selected_grade=selected_grade,
        selected_section=selected_section,
        selected_date=selected_date,
        students=base_students,
        records_dict=records_dict,
        daily_summary=daily_summary
    )

@dashboard_bp.route('/comunicados', methods=['GET', 'POST'])
def announcements():
    """Gestión y emisión de circulares y comunicados institucionales."""
    if not require_director():
        flash('Acceso exclusivo para directores.', 'warning')
        return redirect(url_for('auth.login'))

    schools = SchoolModel.get_all()

    if request.method == 'POST':
        school_id = request.form.get('school_id')
        title = request.form.get('title')
        category = request.form.get('category')
        content = request.form.get('content')
        priority = request.form.get('priority', 'Normal')
        author = session.get('full_name', 'Dirección CIRCA')

        if not title or not content:
            flash('El título y contenido del comunicado son requeridos.', 'danger')
        else:
            AnnouncementModel.create({
                'school_id': int(school_id) if school_id else None,
                'title': title,
                'category': category,
                'content': content,
                'priority': priority,
                'author': author
            })
            flash('¡Comunicado oficial publicado con éxito para la comunidad CIRCA!', 'success')
            return redirect(url_for('dashboard.announcements'))

    recent_announcements = AnnouncementModel.get_recent(limit=20)
    return render_template('dashboard/notices.html', schools=schools, announcements=recent_announcements)
