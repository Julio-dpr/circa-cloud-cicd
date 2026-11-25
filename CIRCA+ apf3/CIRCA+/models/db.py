import os
import sqlite3
from flask import g, current_app

def _sync_school_data(db):
    """Garantiza la sincronización de columnas institucionales y los datos completos del Colegio San Martín de Porres."""
    try:
        cursor = db.cursor()
        cursor.execute("PRAGMA table_info(schools)")
        existing_cols = {row[1] for row in cursor.fetchall()}
        
        cols = [
            ("resolution", "TEXT"),
            ("association", "TEXT"),
            ("spiritual_advisor", "TEXT"),
            ("patron_saint", "TEXT"),
            ("anniversary", "TEXT"),
            ("history", "TEXT"),
            ("achievements", "TEXT")
        ]
        for col, ctype in cols:
            if col not in existing_cols:
                cursor.execute(f"ALTER TABLE schools ADD COLUMN {col} {ctype}")
                
        smp_desc = (
            "El Colegio San Martín de Porres - CIRCA, fue creado por Resolución Directoral 0879 de fecha 08 de setiembre de 1963, "
            "pertenece a la Asociación Educativa Popular \"María Madre y Maestra\" CIRCA MAS.\n\n"
            "Tiene como Supervisor y Asesor Espiritual al Rvdo. Padre Carlos S. Pozzo, colegio por convenio de régimen gratuito "
            "entre el Ministerio de Educación y la Iglesia Católica.\n\n"
            "Cuenta que en los años de 1959 lo que ahora es distrito de Alto Selva Alegre en la Av. Atlántida 401, los centros educativos "
            "existentes en aquel entonces no eran suficientes para atender a la población escolar, viendo esta necesidad nuestro supervisor "
            "Rvdo. Carlos S. Pozzo con apoyo de la Federación de Círculos Sociales Católicos, cumpliendo una acción social se crea la Escuela "
            "Primaria \"San Martín de Porres\", impartiendo una educación integral en todos los aspectos educativos teniendo como base los "
            "valores éticos, religiosos, cívicos sociales, culturales y morales siendo los pilares de la educación de nuestro Centro Educativo. "
            "Desde entonces se imparte de manera especial a la niñez de bajos recursos económicos logrando una educación óptima y de calidad.\n\n"
            "Cuando se funda nuestro colegio era un simple barracón totalmente descampado donde el viento, el polvo y la falta de servicios "
            "básicos no daban a la población escolar de aquel entonces las debidas comodidades, poco a poco con el apoyo de toda la comunidad "
            "educativa se ha logrado superar todos estos impaces brindando comodidad a los alumnos en estos aspectos y por consecuencia una "
            "educación eficaz. Por petición e iniciativa de nuestro supervisor se amplia el servicio creando el nivel secundario en el año 1966. "
            "Actualmente atiende los niveles de inicial, primaria y secundaria con metas de atención altas.\n\n"
            "Tiene como patrono a San Martín de Porres, denominado santo de la justicia social, le rendimos un cálido homenaje el 03 de "
            "noviembre de cada año, fecha que se considera aniversario de nuestro querido colegio.\n\n"
            "El Colegio San Martín de Porres, ha obtenido diferentes méritos por la alta calidad educativa y la formación que reciben nuestros alumnos."
        )

        smp_history = (
            "Cuenta que en los años de 1959 lo que ahora es distrito de Alto Selva Alegre en la Av. Atlántida 401, los centros educativos "
            "existentes en aquel entonces no eran suficientes para atender a la población escolar, viendo esta necesidad nuestro supervisor "
            "Rvdo. Carlos S. Pozzo con apoyo de la Federación de Círculos Sociales Católicos, cumpliendo una acción social se crea la Escuela "
            "Primaria \"San Martín de Porres\", impartiendo una educación integral en todos los aspectos educativos teniendo como base los "
            "valores éticos, religiosos, cívicos sociales, culturales y morales siendo los pilares de la educación de nuestro Centro Educativo. "
            "Desde entonces se imparte de manera especial a la niñez de bajos recursos económicos logrando una educación óptima y de calidad.\n\n"
            "Cuando se funda nuestro colegio era un simple barracón totalmente descampado donde el viento, el polvo y la falta de servicios "
            "básicos no daban a la población escolar de aquel entonces las debidas comodidades, poco a poco con el apoyo de toda la comunidad "
            "educativa se ha logrado superar todos estos impaces brindando comodidad a los alumnos en estos aspectos y por consecuencia una "
            "educación eficaz. Por petición e iniciativa de nuestro supervisor se amplia el servicio creando el nivel secundario en el año 1966. "
            "Actualmente atiende los niveles de inicial, primaria y secundaria con metas de atención altas."
        )

        cursor.execute("""
            UPDATE schools
            SET description = ?,
                resolution = ?,
                association = ?,
                spiritual_advisor = ?,
                patron_saint = ?,
                anniversary = ?,
                history = ?,
                achievements = ?
            WHERE code = 'SMP-ASA'
        """, (
            smp_desc,
            'Resolución Directoral 0879 de fecha 08 de setiembre de 1963',
            'Asociación Educativa Popular "María Madre y Maestra" CIRCA MAS',
            'Rvdo. Padre Carlos S. Pozzo, S.J.',
            'San Martín de Porres (Santo de la justicia social)',
            '03 de Noviembre',
            smp_history,
            'El Colegio San Martín de Porres, ha obtenido diferentes méritos por la alta calidad educativa y la formación que reciben nuestros alumnos.'
        ))

        srl_desc = (
            "La Institución Educativa Colegio Santa Rosa de Lima se encuentra en el lugar de Alto Selva Alegre, "
            "distrito de Alto Selva Alegre. Dicha institución es supeditada por la UGEL Arequipa Sur la que supervisa "
            "el servicio educativo, y esta última pertenece a la Gerencia Regional de Educación.\n\n"
            "Hace 52 años nuestra Institución Educativa Santa Rosa de Lima fue fundada por el Reverendo Padre Carlos Pozzo, "
            "el cual por su noble corazón fundó esta gran familia. Por eso todos los que conformamos CIRCA estamos agradecidos "
            "por su gesto, porque si él no hubiera creado estos colegios nosotros no tendríamos la enseñanza que tenemos ahora.\n\n"
            "En la institución Santa Rosa de Lima buscamos germinar personas capaces, con una alta autoestima, conciencia, "
            "habilidades sociales y un consciente aprendizaje académico, moral y emocional, para que puedan llegar al éxito personal "
            "y profesional dentro de una sociedad actual y cambiante.\n\n"
            "Conocemos que en el distrito de Alto Selva Alegre esta institución educativa aporta una educación de alta calidad "
            "en un ambiente de elección seguro, en donde nuestras estudiantes alcanzan su total crecimiento intelectual, moral, físico, "
            "espiritual, social y emocional.\n\n"
            "En conjunto estos factores constituyen el sistema del colegio Santa Rosa de Lima, que es una propuesta en educación "
            "metodológica orientada a conseguir lo mejor de cada alumno."
        )

        cursor.execute("""
            UPDATE schools
            SET description = ?,
                history = ?
            WHERE code = 'SRL-ASA'
        """, (
            srl_desc,
            srl_desc
        ))

        sjo_desc = (
            "La Institución Educativa \"San José Obrero\" - CIRCA, pertenece a la Asociación Educativa Popular, "
            "ASEP MARÍA, MADRE Y MAESTRA. Desde 1965, la I. E. San José Obrero - CIRCA, constituye un espacio "
            "educativo con una perspectiva humana, cristiana y académica. Nuestra propuesta educativa se dirige "
            "a formar personas íntegras, peruanos responsables y cristianos comprometidos.\n\n"
            "La Institución Educativa \"San José Obrero\" - CIRCA, pertenece a la Asociación Educativa Popular, "
            "ASEP, que brinda educación a los sectores más desfavorecidos de la sociedad; destinadas a la "
            "formación integral de la niñez y juventud arequipeña."
        )

        cursor.execute("""
            UPDATE schools
            SET description = ?,
                history = ?,
                association = ?
            WHERE code = 'SJO-ASA'
        """, (
            sjo_desc,
            sjo_desc,
            'Asociación Educativa Popular, ASEP MARÍA, MADRE Y MAESTRA'
        ))

        nsg_desc = (
            "El Colegio Nuestra Señora de Guadalupe - CIRCA, ubicado en el distrito de Alto Selva Alegre (Arequipa), "
            "nace del esfuerzo conjunto entre la comunidad local y la labor educativa promovida por el Padre Carlos Pozzo, S.J.\n\n"
            "Tras los fuertes terremotos que azotaron Arequipa en 1958 y 1960, miles de familias comenzaron a asentarse "
            "en las zonas periféricas de la ciudad, dando origen a lo que hoy es el distrito de Alto Selva Alegre. Las familias "
            "enfrentaban serias carencias de infraestructura básica y, sobre todo, de acceso a la educación para sus hijos.\n\n"
            "En 1959, el sacerdote jesuita Carlos S. Pozzo fundó la Federación de Círculos Sociales Católicos de Arequipa (CIRCA) "
            "con el objetivo de brindar ayuda social, evangelización y educación en las barriadas populares.\n\n"
            "Para atender la demanda educativa en Selva Alegre, CIRCA organizó a la población para levantar el colegio:\n\n"
            "• Faenas comunitarias: La construcción de las primeras aulas se logró mediante el trabajo solidario (minkas) de los propios vecinos del sector, guiados por la dirigencia de CIRCA y el Padre Pozzo.\n\n"
            "• Modelo de gestión: Se estableció como un colegio público de gestión privada por convenio (Estado - CIRCA), garantizando educación gratuita y accesible para la población del distrito.\n\n"
            "• Ideario educativo: Desde sus inicios, la institución centró su enseñanza en la formación académica combinada con sólidos valores cristianos, disciplina y compromiso con la comunidad.\n\n"
            "Con el paso de los años, el colegio amplió sus instalaciones y niveles de enseñanza (Inicial, Primaria y Secundaria), "
            "convirtiéndose en un pilar del desarrollo social y educativo de Alto Selva Alegre. Hoy en día, la I.E. Nuestra Señora de Guadalupe "
            "continúa formando generaciones de estudiantes bajo el lema \"Fe, Ciencia y Acción\" y los principios de la obra educativa de CIRCA en Arequipa."
        )

        cursor.execute("""
            UPDATE schools
            SET description = ?,
                history = ?,
                motto = ?,
                levels = ?
            WHERE code = 'NSG-ASA'
        """, (
            nsg_desc,
            nsg_desc,
            'Fe, Ciencia y Acción',
            'Inicial, Primaria y Secundaria'
        ))
        db.commit()
    except Exception as e:
        print(f"[DB SYNC ERROR]: {e}")

# Sincronización proactiva inmediata sobre circa.db si el archivo físico ya existe
try:
    _default_db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'database', 'circa.db')
    if os.path.exists(_default_db_path):
        _conn = sqlite3.connect(_default_db_path)
        _sync_school_data(_conn)
        _conn.close()
except Exception:
    pass

def get_db():
    """Obtiene o crea una conexión SQLite para la solicitud actual."""
    if 'db' not in g:
        g.db = sqlite3.connect(
            current_app.config['DATABASE']
        )
        g.db.row_factory = sqlite3.Row
        _sync_school_data(g.db)
    return g.db

def close_db(e=None):
    """Cierra la conexión al finalizar la solicitud."""
    db = g.pop('db', None)
    if db is not None:
        db.close()

def init_db(app):
    """Inicializa la base de datos con el esquema SQL si no existe o se requiere."""
    with app.app_context():
        db = get_db()
        with open(app.config['SCHEMA_PATH'], mode='r', encoding='utf-8') as f:
            db.cursor().executescript(f.read())
        db.commit()
