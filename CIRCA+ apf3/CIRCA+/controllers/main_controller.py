from flask import Blueprint, render_template
from models.school import SchoolModel
from models.announcement import AnnouncementModel

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    """Página de inicio: Portada CIRCA+, colegios de Alto Selva Alegre y avisos."""
    schools = SchoolModel.get_all()
    stats = SchoolModel.get_overall_stats()
    announcements = AnnouncementModel.get_recent(limit=3)
    return render_template('index.html', schools=schools, stats=stats, announcements=announcements)

@main_bp.route('/conocenos')
def about():
    """Página institucional: La obra del Padre Carlos Pozzo y la historia de CIRCA."""
    schools = SchoolModel.get_all()
    return render_template('about.html', schools=schools)
