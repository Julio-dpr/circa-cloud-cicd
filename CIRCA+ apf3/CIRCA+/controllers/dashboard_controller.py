from datetime import date
from flask import Blueprint, render_template, request, redirect, url_for, session, flash, Response
from models.school import SchoolModel
from models.admission import AdmissionModel
from models.attendance import AttendanceModel
from models.announcement import AnnouncementModel
from models.coins import CoinsModel
from models.student import StudentModel
from models.user import UserModel
from models.db import get_db
from services.excel_service import generate_general_attendance_excel
from services.email_service import send_general_report_email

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

@dashboard_bp.route('/asistencia')
def attendance():
    """Supervisión directiva de asistencia escolar: Consulta y monitoreo institucional por grado, sección y fecha."""
    if not require_director():
        flash('Debe iniciar sesión como Director para acceder a la supervisión de asistencia.', 'warning')
        return redirect(url_for('auth.login'))

    schools = SchoolModel.get_all()
    user_school_id = session.get('school_id') or 1
    selected_school_id = request.args.get('colegio', default=user_school_id, type=int)
    selected_grade = request.args.get('grado', default='').strip()
    selected_section = request.args.get('seccion', default='').strip()
    selected_status = request.args.get('estado', default='').strip()
    selected_date = request.args.get('fecha', default=date.today().isoformat()).strip()

    # Obtener alumnos según los filtros seleccionados
    students = StudentModel.get_by_school_grade_section(selected_school_id, selected_grade, selected_section)

    # Obtener registros de asistencia correspondientes guardados por los docentes
    existing_records = AttendanceModel.get_by_filters(
        selected_school_id, selected_grade, selected_section, selected_date
    )
    records_dict = {r['student_dni']: r for r in existing_records}

    # Resumen y nómina de supervisión
    supervision_list = []
    summary_counts = {
        'total': len(students),
        'presents': 0,
        'lates': 0,
        'excused': 0,
        'unexcused': 0,
        'unrecorded': 0
    }

    for idx, st in enumerate(students, 1):
        dni = st.get('dni', '')
        rec = records_dict.get(dni)
        st_grade = st.get('grade') or selected_grade or '—'
        st_section = st.get('section') or selected_section or 'A'

        if rec:
            status = rec.get('status', 'Presente')
            arrival_time = rec.get('arrival_time', '--:--')
            notes = rec.get('notes', '')
        else:
            status = 'Sin Registro'
            arrival_time = '--:--'
            notes = ''

        # Conteo para métricas
        if status in ('Presente', 'Puntual', 'Temprano'):
            summary_counts['presents'] += 1
        elif status == 'Tardanza':
            summary_counts['lates'] += 1
        elif status == 'Falta Justificada':
            summary_counts['excused'] += 1
        elif status in ('Falta Injustificada', 'Falta', 'Inasistencia'):
            summary_counts['unexcused'] += 1
        else:
            summary_counts['unrecorded'] += 1

        # Filtro opcional por estado
        if selected_status and selected_status.lower() != 'todos':
            if selected_status == 'Presente' and status not in ('Presente', 'Puntual', 'Temprano'):
                continue
            elif selected_status == 'Tardanza' and status != 'Tardanza':
                continue
            elif selected_status == 'Falta' and not (status.startswith('Falta') or status in ('Inasistencia',)):
                continue
            elif selected_status == 'Sin Registro' and status != 'Sin Registro':
                continue

        supervision_list.append({
            'num': idx,
            'id': st.get('id'),
            'student_code': st.get('student_code', '—'),
            'dni': dni,
            'name': f"{st.get('last_name', '')}, {st.get('first_name', '')}",
            'grade': st_grade,
            'section': st_section,
            'status': status,
            'arrival_time': arrival_time,
            'notes': notes
        })

    # Catálogo institucional de grados disponibles para filtrar
    available_grades = [
        'Inicial 3 Años', 'Inicial 4 Años', 'Inicial 5 Años',
        '1° de Primaria', '2° de Primaria', '3° de Primaria', '4° de Primaria', '5° de Primaria', '6° de Primaria',
        '1° de Secundaria', '2° de Secundaria', '3° de Secundaria', '4° de Secundaria', '5° de Secundaria'
    ]

    return render_template(
        'dashboard/attendance.html',
        schools=schools,
        selected_school_id=selected_school_id,
        selected_grade=selected_grade,
        selected_section=selected_section,
        selected_status=selected_status,
        selected_date=selected_date,
        available_grades=available_grades,
        students=supervision_list,
        summary=summary_counts
    )

@dashboard_bp.route('/asistencia/reporte-general')
def download_general_attendance_report():
    """
    Descarga el reporte institucional completo de asistencia de todo el colegio en formato Excel nativo (.xlsx)
    ordenado cronológicamente por grado y sección, y remite automáticamente una copia al correo electrónico del Director.
    """
    if not require_director():
        flash('Debe iniciar sesión como Director o Personal Directivo para descargar el reporte institucional.', 'warning')
        return redirect(url_for('auth.login'))

    user_school_id = session.get('school_id') or 1
    school_id = request.args.get('colegio', default=user_school_id, type=int)
    target_date = request.args.get('fecha', default=date.today().isoformat()).strip()

    # Obtener nombre del colegio
    school = SchoolModel.get_by_id(school_id)
    school_name = school.get('name', 'I.E. CIRCA') if school else 'I.E. CIRCA'

    # Obtener la nómina completa de todos los alumnos del colegio
    students = StudentModel.get_by_school_grade_section(school_id)

    # Obtener los registros de asistencia de todos los alumnos para la fecha
    attendance_records = AttendanceModel.get_by_filters(school_id, target_date=target_date)
    records_dict = {r['student_dni']: r for r in attendance_records}

    # Generar el archivo Excel ordenado por grado y sección
    excel_bytes = generate_general_attendance_excel(school_name, target_date, students, records_dict)

    # Identificar al director para enviarle el archivo por correo electrónico
    current_user_obj = UserModel.get_by_id(session.get('user_id'))
    director_email = current_user_obj.get('email') if current_user_obj else None
    director_name = session.get('full_name', 'Director(a)')

    safe_school_name = school_name.replace(' ', '_').replace('.', '').replace('°', 'to')
    filename = f"Reporte_General_Asistencia_{safe_school_name}_{target_date}.xlsx"

    # Enviar al correo electrónico del director
    if director_email and director_email.strip():
        try:
            send_general_report_email(
                to_email=director_email.strip(),
                recipient_name=director_name,
                school_name=school_name,
                date_str=target_date,
                total_students=len(students),
                attachment_bytes=excel_bytes,
                attachment_filename=filename
            )
        except Exception as e:
            print(f"[Aviso]: No se pudo remitir el correo al director ({director_email}): {e}")

    # Retornar la descarga directa en el navegador
    return Response(
        excel_bytes,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        headers={
            'Content-Disposition': f'attachment; filename="{filename}"'
        }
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
