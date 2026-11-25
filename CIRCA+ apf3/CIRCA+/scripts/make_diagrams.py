import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, Ellipse, Rectangle, ConnectionPatch

# Ensure output directory
output_dir = os.path.join(os.path.dirname(__file__), '..', 'docs_assets')
os.makedirs(output_dir, exist_ok=True)

# Set writable MPLCONFIGDIR to avoid warnings
os.environ['MPLCONFIGDIR'] = os.path.join(output_dir, '.mpl_cache')
os.makedirs(os.environ['MPLCONFIGDIR'], exist_ok=True)

# CIRCA Colors
C_DARK_GREEN = "#004D20"
C_LIGHT_GREEN = "#E8F5E9"
C_BORDER_GREEN = "#2E7D32"
C_GOLD = "#F59E0B"
C_LIGHT_GOLD = "#FEF3C7"
C_BLUE = "#1E40AF"
C_LIGHT_BLUE = "#DBEAFE"
C_GRAY_BG = "#F8FAFC"
C_TEXT = "#1E293B"

# ==============================================================================
# DIAGRAMA 1: CONTEXTO DE CASO DE USO DEL NEGOCIO (BUSINESS CONTEXT DIAGRAM)
# ==============================================================================
def generate_business_context_diagram():
    fig, ax = plt.subplots(figsize=(14, 9), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')
    fig.patch.set_facecolor('#FFFFFF')

    # Title
    ax.text(50, 96, "DIAGRAMA DE CONTEXTO DE CASO DE USO DEL NEGOCIO (CIRCA+)",
            fontsize=15, fontweight='bold', color=C_DARK_GREEN, ha='center', va='center')
    ax.text(50, 93, "Límite del Negocio: Asociación Educativa Popular 'María Madre y Maestra' CIRCA MAS - Alto Selva Alegre",
            fontsize=10, fontstyle='italic', color='#64748B', ha='center', va='center')

    # Business Boundary Box
    business_box = FancyBboxPatch((28, 8), 44, 80, boxstyle="round,pad=1.5",
                                  facecolor=C_LIGHT_GREEN, edgecolor=C_BORDER_GREEN, linewidth=2.5, linestyle='--')
    ax.add_patch(business_box)
    ax.text(50, 85, "EMPRESA / RED EDUCATIVA CIRCA", fontsize=12, fontweight='bold', color=C_DARK_GREEN, ha='center')

    # Business Use Cases (Ellipses inside Boundary)
    bucs = [
        (50, 75, "CUN-01: Proceso de Admisión\ny Matrícula Escolar"),
        (50, 60, "CUN-02: Gestión Diaria de\nAsistencia y Puntualidad"),
        (50, 45, "CUN-03: Reconocimiento del Mérito\ny Esfuerzo (CIRCA Coins)"),
        (50, 30, "CUN-04: Recaudación y Saldo\nEscolar Digital (Yape)"),
        (50, 15, "CUN-05: Difusión Institucional\ny Comunicación Pastoral")
    ]

    for x, y, text in bucs:
        ellipse = Ellipse((x, y), 34, 9, facecolor='#FFFFFF', edgecolor=C_BORDER_GREEN, linewidth=1.8, zorder=3)
        ax.add_patch(ellipse)
        ax.text(x, y, text, fontsize=9, fontweight='bold', color=C_TEXT, ha='center', va='center', zorder=4)

    # Business Actors (Left and Right)
    actors = [
        # (x, y, label, role_type)
        (10, 75, "Padre de Familia /\nApoderado", "Externo"),
        (10, 45, "Estudiante\n(Alumnado)", "Beneficiario"),
        (10, 20, "Comunidad / Vecinos\nde Selva Alegre", "Externo"),
        (90, 75, "Director de I.E.\n(Gestión Directiva)", "Interno"),
        (90, 50, "Docente de Aula /\nTutor de Grado", "Interno"),
        (90, 25, "Tesorería CIRCA /\nAdministración General", "Interno"),
        (90, 8, "MINEDU / UGEL\nArequipa Sur", "Regulador")
    ]

    for x, y, label, rtype in actors:
        # Draw stickman-like actor representation or clean card
        color_fill = C_LIGHT_GOLD if rtype == "Externo" else (C_LIGHT_BLUE if rtype == "Interno" else "#F1F5F9")
        color_border = C_GOLD if rtype == "Externo" else (C_BLUE if rtype == "Interno" else "#94A3B8")
        
        box = FancyBboxPatch((x - 8, y - 5), 16, 10, boxstyle="round,pad=0.6",
                             facecolor=color_fill, edgecolor=color_border, linewidth=1.5, zorder=3)
        ax.add_patch(box)
        ax.text(x, y + 1, "👤 " + label, fontsize=8.5, fontweight='bold', color=C_TEXT, ha='center', va='center', zorder=4)
        ax.text(x, y - 3.2, f"[{rtype}]", fontsize=7.5, color='#64748B', ha='center', va='center', zorder=4)

    # Connections (Arrows / Lines)
    connections = [
        ((18, 75), (33, 75)), # Padre -> Matricula
        ((18, 73), (33, 30)), # Padre -> Recaudacion
        ((18, 45), (33, 60)), # Alumno -> Asistencia
        ((18, 45), (33, 45)), # Alumno -> Reconocimiento
        ((18, 20), (33, 72)), # Vecinos -> Admision
        ((82, 75), (67, 75)), # Director -> Matricula
        ((82, 73), (67, 15)), # Director -> Difusion
        ((82, 50), (67, 60)), # Docente -> Asistencia
        ((82, 48), (67, 45)), # Docente -> Reconocimiento
        ((82, 25), (67, 30)), # Administracion -> Recaudacion
        ((82, 8), (67, 73))   # UGEL -> Matricula
    ]

    for start, end in connections:
        ax.annotate("", xy=end, xytext=start,
                    arrowprops=dict(arrowstyle="-|>", color="#475569", lw=1.3, shrinkA=3, shrinkB=3), zorder=2)

    path = os.path.join(output_dir, 'diagrama_contexto_negocio.png')
    plt.tight_layout()
    plt.savefig(path, bbox_inches='tight')
    plt.close()
    print("Generado:", path)

# ==============================================================================
# DIAGRAMA 2: CASOS DE USO DEL SISTEMA (SYSTEM USE CASE DIAGRAM)
# ==============================================================================
def generate_system_use_case_diagram():
    fig, ax = plt.subplots(figsize=(15, 11), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')
    fig.patch.set_facecolor('#FFFFFF')

    # Title
    ax.text(50, 97, "DIAGRAMA DE CASOS DE USO DEL SISTEMA SOFTWARE (CIRCA+)",
            fontsize=15, fontweight='bold', color=C_DARK_GREEN, ha='center', va='center')
    ax.text(50, 94, "Plataforma Web Integral: Módulos de Matrícula, Asistencia QR, CIRCA Coins, Billetera Digital y Administración",
            fontsize=9.5, fontstyle='italic', color='#64748B', ha='center', va='center')

    # System Boundary
    sys_box = FancyBboxPatch((24, 4), 52, 87, boxstyle="round,pad=1.5",
                             facecolor='#FAFAFA', edgecolor=C_DARK_GREEN, linewidth=2.5)
    ax.add_patch(sys_box)
    ax.text(50, 89, "SISTEMA CIRCA+ (LÍMITE DEL SOFTWARE)", fontsize=11, fontweight='bold', color=C_DARK_GREEN, ha='center')

    # Actors Left: Padre y Docente
    actors_left = [
        (10, 72, "Padre de Familia", ["Consultar Matrícula", "Registrar/Vincular Hijos", "Solicitar Recarga Yape", "Ver Credencial QR"]),
        (10, 28, "Docente de Aula", ["Escanear Asistencia QR", "Registrar Asistencia Manual", "Premiar Participación (Coins)", "Registrar Taller Escolar"])
    ]
    for x, y, title, _ in actors_left:
        box = FancyBboxPatch((x - 8, y - 6), 16, 12, boxstyle="round,pad=0.8",
                             facecolor=C_LIGHT_GOLD, edgecolor=C_GOLD, linewidth=2, zorder=3)
        ax.add_patch(box)
        ax.text(x, y + 2, "👤", fontsize=16, ha='center', va='center', zorder=4)
        ax.text(x, y - 2.5, title, fontsize=9, fontweight='bold', color=C_TEXT, ha='center', va='center', zorder=4)

    # Actors Right: Director y Admin
    actors_right = [
        (90, 72, "Director de Colegio", ["Aprobar/Observar Matrículas", "Emitir Comunicados Oficiales", "Supervisar Puntualidad"]),
        (90, 28, "Administrador General", ["Gestionar Cuentas y Roles", "Aprobar Recargas Yape", "Configurar Parámetros Yape", "Auditar Movimientos"])
    ]
    for x, y, title, _ in actors_right:
        box = FancyBboxPatch((x - 8, y - 6), 16, 12, boxstyle="round,pad=0.8",
                             facecolor=C_LIGHT_BLUE, edgecolor=C_BLUE, linewidth=2, zorder=3)
        ax.add_patch(box)
        ax.text(x, y + 2, "👤", fontsize=16, ha='center', va='center', zorder=4)
        ax.text(x, y - 2.5, title, fontsize=9, fontweight='bold', color=C_TEXT, ha='center', va='center', zorder=4)

    # Use Cases (System)
    cases = [
        # (x, y, id, title)
        (37, 81, "CU-01", "Postular y Consultar\nMatrícula Online"),
        (63, 81, "CU-02", "Evaluar Postulación\ny Gestionar Vacantes"),
        (37, 69, "CU-03", "Registrar y Vincular\nHijo (Credencial QR)"),
        (63, 69, "CU-04", "Emitir y Publicar\nComunicados Escolares"),
        (37, 56, "CU-05", "Registrar Asistencia\nvía Escáner QR"),
        (63, 56, "CU-06", "Otorgar CIRCA Coins\npor Participación"),
        (37, 43, "CU-07", "Solicitar Recarga de\nBilletera (Voucher Yape)"),
        (63, 43, "CU-08", "Verificar y Aprobar\nRecarga Yape"),
        (37, 30, "CU-09", "Registrar Asistencia\nManual por Aula"),
        (63, 30, "CU-10", "Asignar Docente a\nNivel, Grado y Sección"),
        (37, 17, "CU-11", "Consultar Saldos e\nHistorial de Monedas"),
        (63, 17, "CU-12", "Administrar Cuentas\ny Seguridad (Reset Clave)"),
        (50, 8, "CU-13", "Registrar Auditoría\nde Transacciones")
    ]

    case_coords = {}
    for x, y, cuid, title in cases:
        ellipse = Ellipse((x, y), 23, 7.5, facecolor='#FFFFFF', edgecolor='#334155', linewidth=1.5, zorder=3)
        ax.add_patch(ellipse)
        ax.text(x, y + 1, f"«{cuid}»", fontsize=7, fontweight='bold', color=C_DARK_GREEN, ha='center', va='center', zorder=4)
        ax.text(x, y - 1.2, title, fontsize=7.5, color=C_TEXT, ha='center', va='center', zorder=4)
        case_coords[cuid] = (x, y)

    # Actor -> Use Case Associations
    lines = [
        # Padre (18, 72)
        ((18, 74), case_coords["CU-01"]),
        ((18, 72), case_coords["CU-03"]),
        ((18, 70), case_coords["CU-07"]),
        ((18, 68), case_coords["CU-11"]),
        # Docente (18, 28)
        ((18, 32), case_coords["CU-05"]),
        ((18, 30), case_coords["CU-06"]),
        ((18, 28), case_coords["CU-09"]),
        ((18, 26), case_coords["CU-11"]),
        # Director (82, 72)
        ((82, 74), case_coords["CU-02"]),
        ((82, 72), case_coords["CU-04"]),
        ((82, 70), case_coords["CU-09"]),
        # Admin (82, 28)
        ((82, 32), case_coords["CU-08"]),
        ((82, 30), case_coords["CU-10"]),
        ((82, 28), case_coords["CU-12"]),
        ((82, 24), case_coords["CU-13"])
    ]

    for start, end in lines:
        ax.plot([start[0], end[0]], [start[1], end[1]], color='#94A3B8', linestyle='-', linewidth=1.2, zorder=2)

    # <<include>> and <<extend>> relationships
    # CU-05 (Asistencia QR) <<include>> CU-06 / Premio puntualidad
    ax.annotate("«include»\nPuntualidad", xy=(51.5, 56), xytext=(48.5, 56),
                arrowprops=dict(arrowstyle="->", color=C_BORDER_GREEN, lw=1.2, ls="--"),
                fontsize=6.5, color=C_BORDER_GREEN, ha='center', va='bottom', zorder=4)

    # CU-08 (Aprobar recarga) <<include>> CU-13 (Auditoria)
    ax.annotate("«include»", xy=(56, 12), xytext=(63, 39),
                arrowprops=dict(arrowstyle="->", color="#64748B", lw=1.2, ls="--"),
                fontsize=6.5, color="#64748B", ha='center', va='center', zorder=4)

    path = os.path.join(output_dir, 'diagrama_casos_uso_sistema.png')
    plt.tight_layout()
    plt.savefig(path, bbox_inches='tight')
    plt.close()
    print("Generado:", path)

# ==============================================================================
# DIAGRAMA 3: CLASES DEL SISTEMA (CLASS DIAGRAM)
# ==============================================================================
def generate_class_diagram():
    fig, ax = plt.subplots(figsize=(16, 12), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')
    fig.patch.set_facecolor('#FFFFFF')

    # Title
    ax.text(50, 98, "DIAGRAMA DE CLASES DEL SISTEMA CIRCA+ (ARQUITECTURA MVC)",
            fontsize=15, fontweight='bold', color=C_DARK_GREEN, ha='center', va='center')
    ax.text(50, 95.5, "Entidades del Modelo de Dominio, Atributos, Operaciones y Relaciones de Persistencia Dual (Supabase & SQLite)",
            fontsize=9.5, fontstyle='italic', color='#64748B', ha='center', va='center')

    # Helper function to draw UML Class Box
    def draw_class(x, y, width, height, title, attributes, methods, header_color=C_DARK_GREEN):
        # Outer box
        rect = FancyBboxPatch((x, y), width, height, boxstyle="round,pad=0.2",
                              facecolor="#FFFFFF", edgecolor=header_color, linewidth=1.8, zorder=3)
        ax.add_patch(rect)
        # Header banner
        header_h = height * 0.18
        header_rect = FancyBboxPatch((x, y + height - header_h), width, header_h, boxstyle="round,pad=0.1",
                                     facecolor=header_color, edgecolor=header_color, linewidth=1, zorder=4)
        ax.add_patch(header_rect)
        ax.text(x + width/2, y + height - header_h/2, title, fontsize=9.5, fontweight='bold', color='#FFFFFF', ha='center', va='center', zorder=5)

        # Attribute section
        attr_y = y + height - header_h - 2
        for attr in attributes:
            ax.text(x + 1, attr_y, attr, fontsize=7, color="#1E293B", va='top', zorder=5)
            attr_y -= 2.1

        # Divider line
        div_y = y + (len(methods) * 2.2) + 1.5
        ax.plot([x, x + width], [div_y, div_y], color=header_color, lw=1, zorder=4)

        # Methods section
        method_y = div_y - 1.5
        for m in methods:
            ax.text(x + 1, method_y, m, fontsize=7, color="#0F766E", va='top', zorder=5)
            method_y -= 2.1

    # Class 1: UserModel
    draw_class(
        x=3, y=55, width=22, height=35,
        title="UserModel",
        attributes=[
            "- id: int [PK]",
            "- username: str",
            "- password_hash: str",
            "- full_name: str",
            "- role: Enum(admin, docente, padre, director)",
            "- school_id: int [FK]",
            "- dni: str",
            "- phone: str",
            "- assigned_grade: str",
            "- assigned_section: str",
            "- is_active: int"
        ],
        methods=[
            "+ authenticate(u, p): User",
            "+ create(data): int",
            "+ get_by_username(u): User",
            "+ update_user(id, data): bool",
            "+ toggle_user_status(id, s): bool",
            "+ reset_password(id, p): bool",
            "+ delete_user(id): bool"
        ],
        header_color="#1E3A8A"
    )

    # Class 2: SchoolModel
    draw_class(
        x=28, y=70, width=20, height=22,
        title="SchoolModel",
        attributes=[
            "- id: int [PK]",
            "- name: str",
            "- code: str (SMP-ASA)",
            "- address: str",
            "- phone: str",
            "- director_name: str",
            "- available_vacancies: int"
        ],
        methods=[
            "+ get_all(): List[School]",
            "+ get_by_id(id): School",
            "+ update_vacancies(id, c): bool"
        ],
        header_color="#047857"
    )

    # Class 3: StudentModel
    draw_class(
        x=51, y=52, width=23, height=38,
        title="StudentModel",
        attributes=[
            "- id: int [PK]",
            "- student_code: str",
            "- qr_token: str [Unique]",
            "- first_name: str",
            "- last_name: str",
            "- dni: str [Unique]",
            "- birth_date: date",
            "- gender: str",
            "- school_id: int [FK]",
            "- grade: str",
            "- section: str ('A','B','C')",
            "- is_active: int"
        ],
        methods=[
            "+ generate_qr_token(): str",
            "+ get_by_id(id): Student",
            "+ get_by_dni(dni): Student",
            "+ get_by_qr_token(t): Student",
            "+ get_by_parent(pid): List",
            "+ get_by_school_grade_section(): List",
            "+ create_student(data): int",
            "+ link_parent_student(pid, sid): bool"
        ],
        header_color="#004D20"
    )

    # Class 4: CoinWallet & CoinsModel
    draw_class(
        x=77, y=55, width=20, height=34,
        title="CoinsModel",
        attributes=[
            "- wallet_id: int [PK]",
            "- student_id: int [FK]",
            "- balance: int",
            "- rule_key: str",
            "- cutoff_time: str ('08:00')",
            "- daily_limit: int"
        ],
        methods=[
            "+ get_wallet(sid): Wallet",
            "+ get_rule(key): Rule",
            "+ update_rule(id, val): bool",
            "+ award_attendance_coins(): int",
            "+ award_class_participation(): bool",
            "+ award_workshop_participation(): bool",
            "+ get_transactions(sid): List"
        ],
        header_color="#B45309"
    )

    # Class 5: AttendanceModel
    draw_class(
        x=3, y=8, width=22, height=38,
        title="AttendanceModel",
        attributes=[
            "- id: int [PK]",
            "- student_id: int [FK]",
            "- school_id: int [FK]",
            "- teacher_user_id: int [FK]",
            "- grade: str",
            "- section: str",
            "- date: date",
            "- arrival_time: time",
            "- status: Enum(Presente, Tardanza, Falta)",
            "- is_punctual: int",
            "- scan_method: str ('QR', 'Manual')",
            "- coins_awarded: int"
        ],
        methods=[
            "+ record_qr_scan(token, teacher): dict",
            "+ record_single(data): bool",
            "+ get_by_filters(sch, g, s, d): List",
            "+ get_student_history(sid): List",
            "+ get_daily_summary(sch, d): dict",
            "+ get_punctuality_stats(): dict"
        ],
        header_color="#4338CA"
    )

    # Class 6: WalletModel (MoneyWallet)
    draw_class(
        x=28, y=8, width=22, height=38,
        title="WalletModel",
        attributes=[
            "- id: int [PK]",
            "- student_id: int [FK]",
            "- balance: float (Soles)",
            "- parent_user_id: int [FK]",
            "- amount: float",
            "- reference_code: str (Yape)",
            "- voucher_path: str",
            "- status: Enum(Pendiente, Aprobada, Rechazada)"
        ],
        methods=[
            "+ get_money_wallet(sid): Wallet",
            "+ create_recharge_request(): int",
            "+ approve_recharge(rid, admin): bool",
            "+ reject_recharge(rid, admin, r): bool",
            "+ manual_adjustment(sid, amt): bool",
            "+ get_parent_recharges(pid): List",
            "+ get_all_recharges(status): List"
        ],
        header_color="#0369A1"
    )

    # Class 7: AdmissionModel
    draw_class(
        x=53, y=8, width=21, height=36,
        title="AdmissionModel",
        attributes=[
            "- id: int [PK]",
            "- application_code: str [Unique]",
            "- school_id: int [FK]",
            "- level: str",
            "- grade: str",
            "- student_dni: str",
            "- parent_dni: str",
            "- status: Enum(En Revisión, Aprobada, Observada, Matriculado)",
            "- review_notes: str"
        ],
        methods=[
            "+ generate_next_code(): str",
            "+ create(data): str",
            "+ get_by_code(code): Admission",
            "+ update_status(id, st, n): bool",
            "+ get_all(filters): List",
            "+ get_metrics(school_id): dict"
        ],
        header_color="#BE185D"
    )

    # Class 8: AnnouncementModel & AuditModel
    draw_class(
        x=77, y=8, width=20, height=36,
        title="AnnouncementModel & Audit",
        attributes=[
            "- announcement_id: int [PK]",
            "- school_id: int [FK]",
            "- title: str",
            "- category: str",
            "- priority: Enum(Normal, Urgente, Destacado)",
            "- author: str",
            "- audit_id: int [PK]",
            "- user_id: int [FK]",
            "- action: str",
            "- target_type: str"
        ],
        methods=[
            "+ create(data): int",
            "+ get_recent(limit, sch): List",
            "+ update(id, data): bool",
            "+ delete(id): bool",
            "+ log_action(uid, act, dt): bool",
            "+ get_logs(limit): List"
        ],
        header_color="#475569"
    )

    # UML Relationship Lines
    # School -> Student (1 to N)
    ax.annotate("1..* tiene", xy=(51, 75), xytext=(48, 75),
                arrowprops=dict(arrowstyle="<-", color="#0F172A", lw=1.5), fontsize=7, color="#0F172A")
    # School -> User (1 to N)
    ax.annotate("1..* asigna", xy=(25, 75), xytext=(28, 75),
                arrowprops=dict(arrowstyle="->", color="#0F172A", lw=1.5), fontsize=7, color="#0F172A")
    # Student -> CoinsModel (1 to 1)
    ax.annotate("1:1 billetera", xy=(77, 72), xytext=(74, 72),
                arrowprops=dict(arrowstyle="->", color="#0F172A", lw=1.5), fontsize=7, color="#0F172A")
    # Student -> Attendance (1 to N)
    ax.annotate("1..* asiste", xy=(15, 55), xytext=(55, 52),
                arrowprops=dict(arrowstyle="->", color="#0F172A", lw=1.2, ls="--"), fontsize=7, color="#0F172A")
    # Student -> WalletModel (1 to 1)
    ax.annotate("1:1 saldo real", xy=(38, 46), xytext=(55, 52),
                arrowprops=dict(arrowstyle="->", color="#0F172A", lw=1.2, ls="--"), fontsize=7, color="#0F172A")
    # User(Padre) -> Student (1 to N via parent_students)
    ax.annotate("1..* apoderado de", xy=(51, 62), xytext=(25, 62),
                arrowprops=dict(arrowstyle="->", color="#0F172A", lw=1.5), fontsize=7, color="#0F172A")

    path = os.path.join(output_dir, 'diagrama_clases_sistema.png')
    plt.tight_layout()
    plt.savefig(path, bbox_inches='tight')
    plt.close()
    print("Generado:", path)

if __name__ == '__main__':
    generate_business_context_diagram()
    generate_system_use_case_diagram()
    generate_class_diagram()

