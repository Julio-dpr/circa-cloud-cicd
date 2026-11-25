from flask import Blueprint, render_template
from models.uniform import UniformModel

uniform_bp = Blueprint('uniform', __name__, url_prefix='/uniformes')

@uniform_bp.route('/')
def catalog():
    """Catálogo visual e interactivo de los uniformes oficiales de la Red CIRCA."""
    uniforms = UniformModel.get_all_uniforms()
    stores = UniformModel.get_authorized_stores()
    return render_template('uniforms/catalog.html', uniforms=uniforms, stores=stores)
