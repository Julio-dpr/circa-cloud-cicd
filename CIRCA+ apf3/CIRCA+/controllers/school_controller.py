from flask import Blueprint, render_template, abort
from models.school import SchoolModel

school_bp = Blueprint('school', __name__, url_prefix='/colegios')

@school_bp.route('/')
def list_schools():
    """Muestra el catálogo de los 4 colegios de Alto Selva Alegre con vacantes."""
    schools = SchoolModel.get_all()
    stats = SchoolModel.get_overall_stats()
    return render_template('schools/list.html', schools=schools, stats=stats)

@school_bp.route('/<int:school_id>')
def detail(school_id):
    """Muestra la ficha detallada de un colegio en específico."""
    school = SchoolModel.get_by_id(school_id)
    if not school:
        abort(404, description="Colegio no encontrado")
    return render_template('schools/detail.html', school=school)
