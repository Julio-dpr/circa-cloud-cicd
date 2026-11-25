from flask import Blueprint, render_template, request, redirect, url_for, flash
from models.school import SchoolModel
from models.admission import AdmissionModel

admission_bp = Blueprint('admission', __name__, url_prefix='/admision')

@admission_bp.route('/postular', methods=['GET', 'POST'])
def apply():
    """Formulario de postulación y matrícula online para colegios CIRCA de ASA."""
    if request.method == 'POST':
        school_id = request.form.get('school_id')
        level = request.form.get('level')
        grade = request.form.get('grade')
        student_first_name = request.form.get('student_first_name')
        student_last_name = request.form.get('student_last_name')
        student_dni = request.form.get('student_dni', '').strip()
        student_birth_date = request.form.get('student_birth_date')
        student_gender = request.form.get('student_gender')
        student_address = request.form.get('student_address')
        has_sis = request.form.get('has_sis') == 'on'
        
        parent_name = request.form.get('parent_name')
        parent_dni = request.form.get('parent_dni', '').strip()
        parent_phone = request.form.get('parent_phone', '').strip()
        parent_email = request.form.get('parent_email')
        parent_relationship = request.form.get('parent_relationship', 'Madre')
        
        doc_dni_student = request.form.get('doc_dni_student') == 'on'
        doc_dni_parent = request.form.get('doc_dni_parent') == 'on'
        doc_birth_cert = request.form.get('doc_birth_cert') == 'on'
        doc_previous_report = request.form.get('doc_previous_report') == 'on'

        # Validaciones básicas
        errors = []
        if not school_id or not level or not grade:
            errors.append("Debe seleccionar un colegio, nivel y grado educativo.")
        if not student_first_name or not student_last_name:
            errors.append("Los nombres y apellidos del estudiante son obligatorios.")
        if len(student_dni) != 8 or not student_dni.isdigit():
            errors.append("El DNI del estudiante debe tener exactamente 8 dígitos numéricos.")
        if len(parent_dni) != 8 or not parent_dni.isdigit():
            errors.append("El DNI del apoderado debe tener 8 dígitos numéricos.")
        if not parent_phone or len(parent_phone) < 9:
            errors.append("Ingrese un número de teléfono de contacto válido (mínimo 9 dígitos).")

        if errors:
            for err in errors:
                flash(err, 'danger')
            schools = SchoolModel.get_all()
            return render_template('admissions/form.html', schools=schools, selected_school_id=school_id, form_data=request.form)

        # Crear la postulación
        code = AdmissionModel.create({
            'school_id': int(school_id),
            'level': level,
            'grade': grade,
            'student_first_name': student_first_name,
            'student_last_name': student_last_name,
            'student_dni': student_dni,
            'student_birth_date': student_birth_date,
            'student_gender': student_gender,
            'student_address': student_address,
            'has_sis': has_sis,
            'parent_name': parent_name,
            'parent_dni': parent_dni,
            'parent_phone': parent_phone,
            'parent_email': parent_email,
            'parent_relationship': parent_relationship,
            'doc_dni_student': doc_dni_student,
            'doc_dni_parent': doc_dni_parent,
            'doc_birth_cert': doc_birth_cert,
            'doc_previous_report': doc_previous_report
        })

        flash(f'¡Postulación registrada con éxito! Tu código único de seguimiento es {code}.', 'success')
        return redirect(url_for('admission.ticket', code=code))

    # GET Request
    selected_school_id = request.args.get('colegio', type=int)
    schools = SchoolModel.get_all()
    return render_template('admissions/form.html', schools=schools, selected_school_id=selected_school_id)

@admission_bp.route('/ticket/<string:code>')
def ticket(code):
    """Muestra la Ficha Oficial de Postulación / Matrícula generada lista para imprimir."""
    admission = AdmissionModel.get_by_code(code)
    if not admission:
        flash(f'No se encontró ninguna postulación con el código {code}.', 'warning')
        return redirect(url_for('admission.track'))
    return render_template('admissions/ticket.html', admission=admission)

@admission_bp.route('/estado', methods=['GET'])
def track():
    """Buscador público del estado de postulación por código o DNI."""
    query = request.args.get('q', '').strip()
    results = []
    has_searched = False
    if query:
        has_searched = True
        results = AdmissionModel.search_by_dni_or_code(query)
    return render_template('admissions/track.html', query=query, results=results, has_searched=has_searched)
