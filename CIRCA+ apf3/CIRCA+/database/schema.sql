-- =====================================================================
-- ESQUEMA COMPLETO DE BASE DE DATOS CIRCA+ (SQLITE)
-- Piloto Oficial: Red de Colegios Católicos de Arequipa (Alto Selva Alegre)
-- Incluye: Asistencia QR, Monedas CIRCA Coins, Billeteras Yape y Auditoría
-- =====================================================================

DROP TABLE IF EXISTS audit_logs;
DROP TABLE IF EXISTS money_transactions;
DROP TABLE IF EXISTS recharge_requests;
DROP TABLE IF EXISTS money_wallets;
DROP TABLE IF EXISTS class_participations;
DROP TABLE IF EXISTS workshop_participations;
DROP TABLE IF EXISTS workshops;
DROP TABLE IF EXISTS coin_transactions;
DROP TABLE IF EXISTS coin_wallets;
DROP TABLE IF EXISTS coin_rules;
DROP TABLE IF EXISTS yape_settings;
DROP TABLE IF EXISTS attendance;
DROP TABLE IF EXISTS announcements;
DROP TABLE IF EXISTS admissions;
DROP TABLE IF EXISTS parent_students;
DROP TABLE IF EXISTS students;
DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS schools;

-- 1. Tabla de Colegios CIRCA
CREATE TABLE schools (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    district TEXT NOT NULL DEFAULT 'Alto Selva Alegre',
    address TEXT NOT NULL,
    levels TEXT NOT NULL,
    shifts TEXT NOT NULL,
    phone TEXT,
    email TEXT,
    description TEXT,
    total_vacancies INTEGER DEFAULT 60,
    available_vacancies INTEGER DEFAULT 45,
    director_name TEXT,
    motto TEXT,
    color_accent TEXT DEFAULT '#007A33',
    resolution TEXT,
    association TEXT,
    spiritual_advisor TEXT,
    patron_saint TEXT,
    anniversary TEXT,
    history TEXT,
    achievements TEXT
);

-- 2. Tabla de Usuarios y Roles (admin, director, docente, padre)
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    full_name TEXT NOT NULL,
    role TEXT NOT NULL, -- 'admin', 'director', 'docente', 'padre'
    school_id INTEGER REFERENCES schools(id),
    dni TEXT,
    phone TEXT,
    email TEXT,
    assigned_grade TEXT,
    assigned_section TEXT,
    is_active INTEGER DEFAULT 1,
    last_login TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 3. Tabla de Estudiantes (con Token QR Único Opaco)
CREATE TABLE students (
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

-- 4. Tabla de Vinculación Verificada Padre - Alumno
CREATE TABLE parent_students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    parent_user_id INTEGER NOT NULL REFERENCES users(id),
    student_id INTEGER NOT NULL REFERENCES students(id),
    relationship TEXT DEFAULT 'Madre',
    is_verified INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(parent_user_id, student_id)
);

-- 5. Tabla de Postulaciones y Admisión
CREATE TABLE admissions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    application_code TEXT UNIQUE NOT NULL,
    school_id INTEGER NOT NULL REFERENCES schools(id),
    level TEXT NOT NULL,
    grade TEXT NOT NULL,
    student_first_name TEXT NOT NULL,
    student_last_name TEXT NOT NULL,
    student_dni TEXT NOT NULL,
    student_birth_date TEXT NOT NULL,
    student_gender TEXT,
    student_address TEXT NOT NULL,
    has_sis INTEGER DEFAULT 1,
    parent_name TEXT NOT NULL,
    parent_dni TEXT NOT NULL,
    parent_phone TEXT NOT NULL,
    parent_email TEXT,
    parent_relationship TEXT DEFAULT 'Madre',
    doc_dni_student INTEGER DEFAULT 1,
    doc_dni_parent INTEGER DEFAULT 1,
    doc_birth_cert INTEGER DEFAULT 1,
    doc_previous_report INTEGER DEFAULT 1,
    status TEXT DEFAULT 'En Revisión',
    review_notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 6. Tabla de Comunicados Oficiales
CREATE TABLE announcements (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    school_id INTEGER REFERENCES schools(id),
    title TEXT NOT NULL,
    category TEXT NOT NULL,
    content TEXT NOT NULL,
    priority TEXT DEFAULT 'Normal',
    author TEXT NOT NULL DEFAULT 'Dirección General CIRCA',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 7. Tabla de Asistencia Escolar con soporte QR y Puntualidad
CREATE TABLE attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER REFERENCES students(id),
    school_id INTEGER NOT NULL REFERENCES schools(id),
    teacher_user_id INTEGER REFERENCES users(id),
    grade TEXT NOT NULL,
    section TEXT NOT NULL DEFAULT 'A',
    student_name TEXT NOT NULL,
    student_dni TEXT NOT NULL,
    status TEXT NOT NULL, -- 'Presente', 'Tardanza', 'Falta Justificada', 'Falta Injustificada'
    is_punctual INTEGER DEFAULT 1,
    arrival_time TEXT,
    date DATE NOT NULL,
    scan_method TEXT DEFAULT 'QR',
    coins_awarded INTEGER DEFAULT 0,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 8. Configuración de Cuenta Oficial de Yape
CREATE TABLE yape_settings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    phone_number TEXT NOT NULL,
    holder_name TEXT NOT NULL,
    qr_image_url TEXT,
    instructions TEXT,
    is_active INTEGER DEFAULT 1,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 9. Reglas Dinámicas de CIRCA Coins
CREATE TABLE coin_rules (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    rule_key TEXT UNIQUE NOT NULL,
    rule_name TEXT NOT NULL,
    amount INTEGER NOT NULL,
    daily_limit INTEGER DEFAULT 1,
    punctuality_cutoff_time TEXT DEFAULT '08:00',
    is_active INTEGER DEFAULT 1,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 10. Billetera de CIRCA Coins del Estudiante
CREATE TABLE coin_wallets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER UNIQUE NOT NULL REFERENCES students(id),
    balance INTEGER DEFAULT 0,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 11. Historial de Transacciones de CIRCA Coins
CREATE TABLE coin_transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    wallet_id INTEGER NOT NULL REFERENCES coin_wallets(id),
    student_id INTEGER NOT NULL REFERENCES students(id),
    teacher_user_id INTEGER REFERENCES users(id),
    transaction_type TEXT NOT NULL, -- 'ASISTENCIA_TEMPRANA', 'PARTICIPACION_CLASE', 'TALLER', 'AJUSTE'
    amount INTEGER NOT NULL,
    balance_after INTEGER NOT NULL,
    reason TEXT NOT NULL,
    reference_id INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 12. Talleres Escolares Extracurriculares
CREATE TABLE workshops (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    school_id INTEGER REFERENCES schools(id),
    title TEXT NOT NULL,
    description TEXT,
    instructor_name TEXT,
    default_coins INTEGER DEFAULT 10,
    is_active INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 13. Participación en Talleres
CREATE TABLE workshop_participations (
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

-- 14. Participación en Clase
CREATE TABLE class_participations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL REFERENCES students(id),
    teacher_user_id INTEGER NOT NULL REFERENCES users(id),
    subject TEXT NOT NULL,
    coins_awarded INTEGER NOT NULL,
    reason TEXT NOT NULL,
    date DATE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 15. Billetera de Dinero Real (Soles) del Estudiante
CREATE TABLE money_wallets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER UNIQUE NOT NULL REFERENCES students(id),
    balance REAL DEFAULT 0.00,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 16. Solicitudes de Recarga por Yape (Aprobación Administrativa)
CREATE TABLE recharge_requests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    parent_user_id INTEGER NOT NULL REFERENCES users(id),
    student_id INTEGER NOT NULL REFERENCES students(id),
    amount REAL NOT NULL,
    reference_code TEXT NOT NULL,
    voucher_path TEXT,
    status TEXT DEFAULT 'Pendiente', -- 'Pendiente', 'Aprobada', 'Rechazada'
    rejection_reason TEXT,
    verified_by_user_id INTEGER REFERENCES users(id),
    verified_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 17. Historial de Transacciones Monetarias
CREATE TABLE money_transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    wallet_id INTEGER NOT NULL REFERENCES money_wallets(id),
    student_id INTEGER NOT NULL REFERENCES students(id),
    amount REAL NOT NULL,
    balance_after REAL NOT NULL,
    transaction_type TEXT NOT NULL, -- 'RECARGA_YAPE', 'AJUSTE_ADMIN', 'CONSUMO'
    recharge_request_id INTEGER REFERENCES recharge_requests(id),
    description TEXT NOT NULL,
    admin_user_id INTEGER REFERENCES users(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 18. Bitácora de Auditoría Inmutable
CREATE TABLE audit_logs (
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
