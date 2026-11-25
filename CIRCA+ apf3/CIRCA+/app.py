import os
from flask import Flask, session
from config import Config
from models.db import close_db, init_db
from models.supabase_client import check_supabase_health

def create_app(config_class=Config):
    """Fábrica de la aplicación Flask CIRCA+ (Patrón MVC)."""
    app = Flask(__name__, 
                template_folder=os.path.join(os.path.dirname(__file__), 'views', 'templates'),
                static_folder=os.path.join(os.path.dirname(__file__), 'static'))
    app.config.from_object(config_class)

    # Registrar el cierre de la conexión de base de datos SQLite
    app.teardown_appcontext(close_db)

    # Inicializar la base de datos local SQLite si no existe (mantiene respaldo offline)
    try:
        if not os.path.exists(app.config['DATABASE']):
            os.makedirs(os.path.dirname(app.config['DATABASE']), exist_ok=True)
            init_db(app)
    except Exception as e:
        print(f"Nota: Base de datos local SQLite no inicializada ({e}). Operando con Supabase.")

    # Inyección de variables globales en plantillas Jinja2
    @app.context_processor
    def inject_global_context():
        return {
            'app_name': 'CIRCA+',
            'app_subtitle': 'Red de Colegios Católicos de Arequipa (Piloto Alto Selva Alegre)',
            'current_user': {
                'is_authenticated': 'user_id' in session,
                'id': session.get('user_id'),
                'username': session.get('username'),
                'full_name': session.get('full_name'),
                'role': session.get('role'),
                'school_id': session.get('school_id'),
                'school_name': session.get('school_name'),
                'assigned_grade': session.get('assigned_grade'),
                'assigned_section': session.get('assigned_section')
            },
            'supabase_config': {
                'url': app.config.get('SUPABASE_URL'),
                'key': app.config.get('SUPABASE_KEY'),
                'project_id': app.config.get('SUPABASE_PROJECT_ID'),
                'is_connected': check_supabase_health()
            }
        }

    # Registrar Controladores (Blueprints)
    from controllers.main_controller import main_bp
    from controllers.school_controller import school_bp
    from controllers.admission_controller import admission_bp
    from controllers.uniform_controller import uniform_bp
    from controllers.auth_controller import auth_bp
    from controllers.dashboard_controller import dashboard_bp
    from controllers.teacher_controller import teacher_bp
    from controllers.parent_controller import parent_bp
    from controllers.admin_controller import admin_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(school_bp)
    app.register_blueprint(admission_bp)
    app.register_blueprint(uniform_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(teacher_bp)
    app.register_blueprint(parent_bp)
    app.register_blueprint(admin_bp)

    return app

# Instancia global requerida por Vercel y entornos WSGI
app = create_app()

if __name__ == '__main__':
    app.run(debug=True, port=5000)
