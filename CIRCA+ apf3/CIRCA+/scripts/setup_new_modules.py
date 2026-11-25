"""
Script de actualización de la base de datos CIRCA+ para los nuevos módulos:
1. Asistencia QR personal del alumno
2. Portal de Padres y Perfil del Alumno
3. Monedas CIRCA Coins (Puntualidad, Participación en clase, Talleres)
4. Billetera de dinero y Recargas Yape con aprobación administrativa
5. Gestión Administrativa de Usuarios y Auditoría
"""
import sys
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

import os
import sqlite3
import secrets
from werkzeug.security import generate_password_hash

def setup_database():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    db_path = os.path.join(base_dir, 'database', 'circa.db')

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    print("[1/6] Actualizando tabla users...")
    cursor.execute("PRAGMA table_info(users)")
    user_cols = {row[1] for row in cursor.fetchall()}
    if 'assigned_grade' not in user_cols:
        cursor.execute("ALTER TABLE users ADD COLUMN assigned_grade TEXT")
    if 'assigned_section' not in user_cols:
        cursor.execute("ALTER TABLE users ADD COLUMN assigned_section TEXT")
    if 'email' not in user_cols:
        cursor.execute("ALTER TABLE users ADD COLUMN email TEXT")
    if 'is_active' not in user_cols:
        cursor.execute("ALTER TABLE users ADD COLUMN is_active INTEGER DEFAULT 1")
    if 'last_login' not in user_cols:
        cursor.execute("ALTER TABLE users ADD COLUMN last_login TIMESTAMP")
    if 'created_at' not in user_cols:
        cursor.execute("ALTER TABLE users ADD COLUMN created_at TIMESTAMP")
        cursor.execute("UPDATE users SET created_at = datetime('now') WHERE created_at IS NULL")

    print("[2/6] Creando tablas de Estudiantes y Vinculacion Padre-Alumno...")
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_code TEXT UNIQUE NOT NULL,
        qr_token TEXT UNIQUE NOT NULL,
        first_name TEXT NOT NULL,
        last_name TEXT NOT NULL,
        dni TEXT UNIQUE NOT NULL,
        birth_date TEXT,
        gender TEXT,
        school_id INTEGER NOT NULL REFERENCES schools(id),
        grade TEXT NOT NULL,
        section TEXT NOT NULL DEFAULT 'A',
        photo_url TEXT,
        is_active INTEGER DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS parent_students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        parent_user_id INTEGER NOT NULL REFERENCES users(id),
        student_id INTEGER NOT NULL REFERENCES students(id),
        relationship TEXT DEFAULT 'Madre',
        is_verified INTEGER DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(parent_user_id, student_id)
    );
    """)

    print("[3/6] Actualizando tabla attendance para escaneo QR y registro detallado...")
    cursor.execute("PRAGMA table_info(attendance)")
    att_cols = {row[1] for row in cursor.fetchall()}
    if 'student_id' not in att_cols:
        cursor.execute("ALTER TABLE attendance ADD COLUMN student_id INTEGER REFERENCES students(id)")
    if 'teacher_user_id' not in att_cols:
        cursor.execute("ALTER TABLE attendance ADD COLUMN teacher_user_id INTEGER REFERENCES users(id)")
    if 'is_punctual' not in att_cols:
        cursor.execute("ALTER TABLE attendance ADD COLUMN is_punctual INTEGER DEFAULT 1")
    if 'arrival_time' not in att_cols:
        cursor.execute("ALTER TABLE attendance ADD COLUMN arrival_time TEXT")
    if 'scan_method' not in att_cols:
        cursor.execute("ALTER TABLE attendance ADD COLUMN scan_method TEXT DEFAULT 'QR'")
    if 'coins_awarded' not in att_cols:
        cursor.execute("ALTER TABLE attendance ADD COLUMN coins_awarded INTEGER DEFAULT 0")

    print("[4/6] Creando tablas de CIRCA Coins, Talleres y Participacion...")
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS coin_rules (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        rule_key TEXT UNIQUE NOT NULL,
        rule_name TEXT NOT NULL,
        amount INTEGER NOT NULL,
        daily_limit INTEGER DEFAULT 1,
        punctuality_cutoff_time TEXT DEFAULT '08:00',
        is_active INTEGER DEFAULT 1,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS coin_wallets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER UNIQUE NOT NULL REFERENCES students(id),
        balance INTEGER DEFAULT 0,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS coin_transactions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        wallet_id INTEGER NOT NULL REFERENCES coin_wallets(id),
        student_id INTEGER NOT NULL REFERENCES students(id),
        teacher_user_id INTEGER REFERENCES users(id),
        transaction_type TEXT NOT NULL,
        amount INTEGER NOT NULL,
        balance_after INTEGER NOT NULL,
        reason TEXT NOT NULL,
        reference_id INTEGER,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS workshops (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        school_id INTEGER REFERENCES schools(id),
        title TEXT NOT NULL,
        description TEXT,
        instructor_name TEXT,
        default_coins INTEGER DEFAULT 10,
        is_active INTEGER DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS workshop_participations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        workshop_id INTEGER NOT NULL REFERENCES workshops(id),
        student_id INTEGER NOT NULL REFERENCES students(id),
        teacher_user_id INTEGER NOT NULL REFERENCES users(id),
        coins_awarded INTEGER NOT NULL DEFAULT 10,
        notes TEXT,
        date DATE NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(workshop_id, student_id, date)
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS class_participations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER NOT NULL REFERENCES students(id),
        teacher_user_id INTEGER NOT NULL REFERENCES users(id),
        subject TEXT NOT NULL,
        coins_awarded INTEGER NOT NULL,
        reason TEXT NOT NULL,
        date DATE NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    print("[5/6] Creando tablas de Billetera de Dinero, Recargas Yape y Auditoria...")
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS yape_settings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        phone_number TEXT NOT NULL,
        holder_name TEXT NOT NULL,
        qr_image_url TEXT,
        instructions TEXT,
        is_active INTEGER DEFAULT 1,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS money_wallets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER UNIQUE NOT NULL REFERENCES students(id),
        balance REAL DEFAULT 0.00,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS recharge_requests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        parent_user_id INTEGER NOT NULL REFERENCES users(id),
        student_id INTEGER NOT NULL REFERENCES students(id),
        amount REAL NOT NULL,
        reference_code TEXT NOT NULL,
        voucher_path TEXT,
        status TEXT DEFAULT 'Pendiente',
        rejection_reason TEXT,
        verified_by_user_id INTEGER REFERENCES users(id),
        verified_at TIMESTAMP,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS money_transactions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        wallet_id INTEGER NOT NULL REFERENCES money_wallets(id),
        student_id INTEGER NOT NULL REFERENCES students(id),
        amount REAL NOT NULL,
        balance_after REAL NOT NULL,
        transaction_type TEXT NOT NULL,
        recharge_request_id INTEGER REFERENCES recharge_requests(id),
        description TEXT NOT NULL,
        admin_user_id INTEGER REFERENCES users(id),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS audit_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER REFERENCES users(id),
        user_name TEXT NOT NULL,
        user_role TEXT NOT NULL,
        action TEXT NOT NULL,
        target_type TEXT NOT NULL,
        target_id TEXT,
        details TEXT,
        ip_address TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    print("[6/6] Poblando datos semilla necesarios (Roles, Reglas, Talleres, Yape)...")
    pwd_hash = generate_password_hash('circa2026')

    # 1. Asegurar usuarios con los 4 roles
    # Admin
    cursor.execute("SELECT id FROM users WHERE username = 'admin.circa'")
    if not cursor.fetchone():
        cursor.execute("""
            INSERT INTO users (username, password_hash, full_name, role, school_id, dni, phone, email, is_active)
            VALUES ('admin.circa', ?, 'Ing. Carlos Spallarossa (Admin General)', 'admin', NULL, '10293847', '959111222', 'admin@circa-aqp.edu.pe', 1)
        """, (pwd_hash,))
        print("  [OK] Usuario Admin creado: admin.circa / circa2026")

    # Docente
    cursor.execute("SELECT id FROM users WHERE username = 'docente.asa'")
    if not cursor.fetchone():
        cursor.execute("""
            INSERT INTO users (username, password_hash, full_name, role, school_id, assigned_grade, assigned_section, dni, phone, email, is_active)
            VALUES ('docente.asa', ?, 'Prof. Marcos Valdivia Paredes', 'docente', 1, '1° de Primaria', 'A', '29487654', '958223344', 'marcos.valdivia@circa-aqp.edu.pe', 1)
        """, (pwd_hash,))
        print("  [OK] Usuario Docente creado: docente.asa / circa2026")

    # 2. Configuración Yape inicial
    cursor.execute("SELECT COUNT(*) FROM yape_settings")
    if cursor.fetchone()[0] == 0:
        cursor.execute("""
            INSERT INTO yape_settings (phone_number, holder_name, qr_image_url, instructions, is_active)
            VALUES ('959 123 456', 'CIRCA MAS - Arequipa Tesorería', 'img/yape_qr_circa.png', '1. Realiza tu abono mediante la App Yape al 959123456 a nombre de CIRCA MAS.\n2. Guarda la captura o código de operación.\n3. Registra tu solicitud en este portal indicando el monto y código de referencia.', 1)
        """)
        print("  [OK] Configuracion de Yape inicializada.")

    # 3. Reglas de CIRCA Coins iniciales
    rules = [
        ('early_attendance', 'Asistencia Temprana y Puntual', 5, 1, '08:00'),
        ('class_participation_default', 'Participación Destacada en Aula', 3, 5, '23:59'),
        ('workshop_default', 'Participación en Taller Escolar', 10, 2, '23:59')
    ]
    for key, name, amt, limit, cutoff in rules:
        cursor.execute("SELECT id FROM coin_rules WHERE rule_key = ?", (key,))
        if not cursor.fetchone():
            cursor.execute("""
                INSERT INTO coin_rules (rule_key, rule_name, amount, daily_limit, punctuality_cutoff_time, is_active)
                VALUES (?, ?, ?, ?, ?, 1)
            """, (key, name, amt, limit, cutoff))
    print("  [OK] Reglas de CIRCA Coins inicializadas.")

    # 4. Talleres iniciales
    sample_workshops = [
        (1, 'Taller de Robótica y Ciencias San Martín', 'Desarrollo de proyectos STEAM, pensamiento computacional y robótica básica.', 'Prof. Marcos Valdivia Paredes', 10),
        (1, 'Banda de Música y Orquesta CIRCA', 'Formación instrumental, marcha escolar y repertorio musical institucional.', 'Maestro Carlos Ramos', 15),
        (1, 'Pastoral y Valores Juveniles Padre Pozzo', 'Formación humana, servicio solidario y catequesis comunitaria.', 'Hna. María Elena Quispe V.', 10),
        (1, 'Academia Deportiva y Atletismo', 'Entrenamiento deportivo, fútbol, vóley y disciplina física.', 'Prof. Jorge Delgado', 10)
    ]
    for s_id, title, desc, inst, coins in sample_workshops:
        cursor.execute("SELECT id FROM workshops WHERE title = ?", (title,))
        if not cursor.fetchone():
            cursor.execute("""
                INSERT INTO workshops (school_id, title, description, instructor_name, default_coins, is_active)
                VALUES (?, ?, ?, ?, ?, 1)
            """, (s_id, title, desc, inst, coins))
    print("  [OK] Talleres escolares inicializados.")

    # 5. Estudiantes iniciales (con tokens QR únicos y seguros)
    sample_students = [
        ('ALU-2026-0001', 'Mateo André', 'Mamani Quispe', '72839102', '2019-04-12', 'Masculino', 1, '1° de Primaria', 'A'),
        ('ALU-2026-0002', 'Camila Belén', 'Torres Prado', '73019284', '2019-06-18', 'Femenino', 1, '1° de Primaria', 'A'),
        ('ALU-2026-0003', 'Joaquín Alonso', 'Cáceres Mendoza', '74928190', '2019-02-25', 'Masculino', 1, '1° de Primaria', 'A'),
        ('ALU-2026-0004', 'Valeria Nicole', 'Ríos Gómez', '75019283', '2019-08-14', 'Femenino', 1, '1° de Primaria', 'A'),
        ('ALU-2026-0005', 'Fabricio David', 'Paredes Linares', '71829304', '2019-03-30', 'Masculino', 1, '1° de Primaria', 'A')
    ]

    for code, fname, lname, dni, bdate, gender, s_id, grade, sec in sample_students:
        cursor.execute("SELECT id FROM students WHERE dni = ?", (dni,))
        row = cursor.fetchone()
        if not row:
            qr_token = f"circa_qr_{secrets.token_urlsafe(16)}"
            cursor.execute("""
                INSERT INTO students (student_code, qr_token, first_name, last_name, dni, birth_date, gender, school_id, grade, section, is_active)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
            """, (code, qr_token, fname, lname, dni, bdate, gender, s_id, grade, sec))
            student_id = cursor.lastrowid
        else:
            student_id = row['id']

        # Billetera Coins
        cursor.execute("SELECT id FROM coin_wallets WHERE student_id = ?", (student_id,))
        if not cursor.fetchone():
            initial_coins = 25 if dni == '72839102' else 15
            cursor.execute("INSERT INTO coin_wallets (student_id, balance) VALUES (?, ?)", (student_id, initial_coins))
            wallet_id = cursor.lastrowid
            cursor.execute("""
                INSERT INTO coin_transactions (wallet_id, student_id, transaction_type, amount, balance_after, reason)
                VALUES (?, ?, 'ASISTENCIA_TEMPRANA', ?, ?, 'Puntualidad acumulada en la semana de bienvenida')
            """, (wallet_id, student_id, initial_coins, initial_coins))

        # Billetera Dinero (Soles)
        cursor.execute("SELECT id FROM money_wallets WHERE student_id = ?", (student_id,))
        if not cursor.fetchone():
            initial_money = 15.00 if dni == '72839102' else 0.00
            cursor.execute("INSERT INTO money_wallets (student_id, balance) VALUES (?, ?)", (student_id, initial_money))
            m_wallet_id = cursor.lastrowid
            if initial_money > 0:
                cursor.execute("""
                    INSERT INTO money_transactions (wallet_id, student_id, amount, balance_after, transaction_type, description)
                    VALUES (?, ?, ?, ?, 'RECARGA_YAPE', 'Recarga inicial para refrigerio / cafetin')
                """, (m_wallet_id, student_id, initial_money, initial_money))

    # 6. Vincular a Mateo André con la cuenta de padre.familia (Gladys Esperanza Mamani)
    cursor.execute("SELECT id FROM users WHERE username = 'padre.familia'")
    padre_user = cursor.fetchone()
    cursor.execute("SELECT id FROM students WHERE dni = '72839102'")
    mateo_student = cursor.fetchone()

    if padre_user and mateo_student:
        cursor.execute("""
            SELECT id FROM parent_students 
            WHERE parent_user_id = ? AND student_id = ?
        """, (padre_user['id'], mateo_student['id']))
        if not cursor.fetchone():
            cursor.execute("""
                INSERT INTO parent_students (parent_user_id, student_id, relationship, is_verified)
                VALUES (?, ?, 'Madre', 1)
            """, (padre_user['id'], mateo_student['id']))
            print("  [OK] Alumno Mateo Andre vinculado exitosamente a padre.familia.")

    conn.commit()
    conn.close()
    print("\n[EXITO] Base de datos actualizada con los 4 roles y nuevos modulos.")

if __name__ == '__main__':
    setup_database()
