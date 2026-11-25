import os
import sys
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import parse_xml, OxmlElement
from docx.oxml.ns import nsdecls, qn

def set_cell_background(cell, hex_color):
    """Establece el color de fondo de una celda de tabla."""
    tcPr = cell._element.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    """Establece márgenes internos de una celda."""
    tcPr = cell._element.get_or_add_tcPr()
    tcMar = parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="{top}" w:type="dxa"/><w:bottom w:w="{bottom}" w:type="dxa"/><w:left w:w="{left}" w:type="dxa"/><w:right w:w="{right}" w:type="dxa"/></w:tcMar>')
    tcPr.append(tcMar)

def add_header_styled(doc, text, level=1):
    """Agrega un encabezado estilizado con colores institucionales CIRCA."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(16 if level == 1 else 12)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    
    run = p.add_run(text)
    run.bold = True
    if level == 1:
        run.font.size = Pt(16)
        run.font.color.rgb = RGBColor(0, 77, 32) # Dark Green
        # Add decorative bottom border or line
        p.paragraph_format.space_before = Pt(20)
    elif level == 2:
        run.font.size = Pt(13)
        run.font.color.rgb = RGBColor(30, 64, 175) # Navy Blue
    else:
        run.font.size = Pt(11)
        run.font.color.rgb = RGBColor(180, 83, 9) # Amber Gold
    return p

def create_table_styled(doc, headers, rows_data, col_widths=None):
    """Crea una tabla con diseño corporativo elegante."""
    table = doc.add_table(rows=len(rows_data) + 1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    # Header Row
    hdr_cells = table.rows[0].cells
    for i, header_text in enumerate(headers):
        hdr_cells[i].text = header_text
        set_cell_background(hdr_cells[i], "004D20")
        set_cell_margins(hdr_cells[i], top=120, bottom=120, left=140, right=140)
        p = hdr_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for r in p.runs:
            r.font.bold = True
            r.font.size = Pt(9.5)
            r.font.color.rgb = RGBColor(255, 255, 255)

    # Data Rows
    for r_idx, row_values in enumerate(rows_data):
        row_cells = table.rows[r_idx + 1].cells
        bg_color = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, cell_value in enumerate(row_values):
            row_cells[c_idx].text = str(cell_value)
            set_cell_background(row_cells[c_idx], bg_color)
            set_cell_margins(row_cells[c_idx], top=90, bottom=90, left=130, right=130)
            p = row_cells[c_idx].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            for r in p.runs:
                r.font.size = Pt(9)
                r.font.color.rgb = RGBColor(30, 41, 59)

    # Set Widths if specified
    if col_widths:
        for row in table.rows:
            for idx, width in enumerate(col_widths):
                row.cells[idx].width = Inches(width)

    doc.add_paragraph().paragraph_format.space_after = Pt(8)
    return table

def build_full_documentation():
    doc = Document()

    # Configure Margins (Normal: 1 inch = 2.54 cm)
    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)

    # Base Font Configuration
    style_normal = doc.styles['Normal']
    font = style_normal.font
    font.name = 'Calibri'
    font.size = Pt(10.5)
    font.color.rgb = RGBColor(30, 41, 59)

    # =========================================================================
    # PORTADA CORPORATIVA
    # =========================================================================
    p_inst = doc.add_paragraph()
    p_inst.paragraph_format.space_before = Pt(20)
    p_inst.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_inst = p_inst.add_run("RED DE COLEGIOS CATÓLICOS CIRCA — AREQUIPA\nASOCIACIÓN EDUCATIVA POPULAR \"MARÍA MADRE Y MAESTRA\" CIRCA MAS\nDISTRITO DE ALTO SELVA ALEGRE")
    r_inst.font.size = Pt(11)
    r_inst.font.bold = True
    r_inst.font.color.rgb = RGBColor(0, 77, 32)

    doc.add_paragraph().paragraph_format.space_after = Pt(30)

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_title = p_title.add_run("DOCUMENTO DE ARQUITECTURA DE SOFTWARE,\nCASOS DE USO Y MODELO DE CLASES")
    r_title.font.size = Pt(22)
    r_title.font.bold = True
    r_title.font.color.rgb = RGBColor(0, 77, 32)

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_sub = p_sub.add_run("Plataforma Integral CIRCA+: Admisión Escolar, Control de Asistencia QR,\nBilletera Digital Educativa y Reconocimiento al Mérito (CIRCA Coins)")
    r_sub.font.size = Pt(13)
    r_sub.font.italic = True
    r_sub.font.color.rgb = RGBColor(71, 85, 105)

    doc.add_paragraph().paragraph_format.space_after = Pt(120)

    # Metadata Box
    p_meta = doc.add_paragraph()
    p_meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_meta = p_meta.add_run("Proyecto: Sistema de Gestión Académica y Operativa CIRCA MAS\nVersión del Documento: 2.4 (Edición Oficial 2026)\nArquitectura: MVC en Python (Flask) + Sincronización Dual (Supabase Cloud & SQLite Local)\nFecha de Emisión: Noviembre de 2026\nArequipa, Perú")
    r_meta.font.size = Pt(10)
    r_meta.font.color.rgb = RGBColor(100, 116, 139)

    doc.add_page_break()

    # =========================================================================
    # TABLA DE CONTENIDO / ÍNDICE
    # =========================================================================
    add_header_styled(doc, "ÍNDICE DE CONTENIDOS", level=1)
    
    indice_items = [
        ("1. INTRODUCCIÓN Y ALCANCE DEL SISTEMA", "Propósito, objetivos institucionales y visión de transformación digital."),
        ("2. DIAGRAMA DE CONTEXTO DE CASO DE USO DEL NEGOCIO (CUN)", "Límite del negocio CIRCA, procesos misionales y actores organizacionales."),
        ("3. DIAGRAMA DE CASOS DE USO DEL SISTEMA (CUS)", "Frontera del software, roles de usuario, casos de uso e interacciones UML."),
        ("4. ESPECIFICACIÓN DETALLADA DE CASOS DE USO", "Fichas técnicas formales CU-01 al CU-06 con flujos primarios, alternos y reglas."),
        ("5. DIAGRAMA DE CLASES DEL SISTEMA Y MODELO DE DOMINIO", "Estructura orientada a objetos, atributos, métodos, multiplicidades y dependencias."),
        ("6. ARQUITECTURA DE PERSISTENCIA Y SINCRONIZACIÓN EN TIEMPO REAL", "Mecanismo Dual-Write (Supabase PostgreSQL + SQLite local) y resiliencia de datos.")
    ]

    create_table_styled(doc, ["Capítulo / Sección", "Descripción del Contenido"], indice_items, [2.5, 4.0])

    # =========================================================================
    # CAPÍTULO 1: INTRODUCCIÓN Y ALCANCE
    # =========================================================================
    add_header_styled(doc, "1. INTRODUCCIÓN Y ALCANCE DEL SISTEMA", level=1)

    p_intro = doc.add_paragraph()
    p_intro.add_run(
        "El presente documento técnico establece la especificación arquitectónica y funcional de la plataforma CIRCA+, "
        "desarrollada para modernizar y potenciar la gestión académica, formativa y administrativa de los colegios pertenecientes "
        "a la Red de Círculos Católicos de Arequipa (CIRCA) en el distrito de Alto Selva Alegre: San Martín de Porres, Santa Rosa de Lima, "
        "San José Obrero y Nuestra Señora de Guadalupe.\n\n"
        "La solución articula cuatro pilares de innovación educativa:"
    )

    pilares = [
        ("1. Control de Asistencia y Puntualidad con Credencial QR Opaco: ", "Automatiza el ingreso de los estudiantes a través de lectores de cámara web y escaneo de códigos QR criptográficamente seguros, eliminando el fraude de suplantación y registrando la hora exacta de llegada."),
        ("2. Economía Conductual y Mérito Escolar (CIRCA Coins): ", "Otorga automáticamente recompensas virtuales por puntualidad temprana, participación sobresaliente en el aula de clases y asistencia a talleres extracurriculares de robótica, música y catequesis."),
        ("3. Billetera Digital Escolar e Integración Yape: ", "Habilita a los padres de familia la recarga oficial de saldos para cafetines y compras escolares mediante transferencias móviles verificadas y aprobadas por Tesorería."),
        ("4. Gestión Integral Multirrol con Persistencia Dual en Tiempo Real: ", "Consolida las operaciones de Administradores, Directores, Docentes y Padres mediante una arquitectura basada en Flask MVC conectada en vivo con Supabase Cloud (PostgreSQL) y respaldo local SQLite.")
    ]
    for title, desc in pilares:
        p_item = doc.add_paragraph()
        p_item.paragraph_format.left_indent = Inches(0.25)
        p_item.paragraph_format.space_after = Pt(4)
        r_t = p_item.add_run(title)
        r_t.bold = True
        r_t.font.color.rgb = RGBColor(0, 77, 32)
        p_item.add_run(desc)

    # =========================================================================
    # CAPÍTULO 2: DIAGRAMA DE CONTEXTO DE CASO DE USO DEL NEGOCIO
    # =========================================================================
    add_header_styled(doc, "2. DIAGRAMA DE CONTEXTO DE CASO DE USO DEL NEGOCIO (CUN)", level=1)
    
    doc.add_paragraph(
        "El Diagrama de Contexto de Caso de Uso del Negocio delimita las fronteras operativas y misionales de la Red Educativa CIRCA, "
        "identificando cómo los actores externos (padres, estudiantes, comunidad) interactúan con los procesos de negocio de la organización "
        "y cómo intervienen los roles internos (directores, profesores, tesorería) y regulatorios (UGEL/MINEDU)."
    )

    # Insert Image 1
    img1_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'docs_assets', 'diagrama_contexto_negocio.png'))
    if os.path.exists(img1_path):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(8)
        p_img.paragraph_format.space_after = Pt(4)
        run_img = p_img.add_run()
        run_img.add_picture(img1_path, width=Inches(6.2))
        
        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r_cap = p_cap.add_run("Figura 1: Diagrama de Contexto de Caso de Uso del Negocio (CIRCA MAS)")
        r_cap.font.size = Pt(8.5)
        r_cap.font.italic = True
        r_cap.font.color.rgb = RGBColor(100, 116, 139)

    add_header_styled(doc, "2.1. Descripción de Actores del Negocio", level=2)
    business_actors_data = [
        ["Padre de Familia / Apoderado", "Actor Externo", "Representante legal del estudiante. Solicita matrícula, recarga saldo de billetera escolar y hace seguimiento del rendimiento y asistencia."],
        ["Estudiante (Alumnado)", "Beneficiario Directo", "Asiste a clases portando su carnet QR, participa en actividades curriculares y acumula CIRCA Coins."],
        ["Comunidad de Selva Alegre", "Actor Externo", "Familias locales que postulan por primera vez a vacantes educativas gratuitas por convenio."],
        ["Director de Institución Educativa", "Actor Interno", "Autoridad directiva del colegio. Evalúa expedientes de matrícula, asigna vacantes y emite directivas oficiales."],
        ["Docente de Aula / Tutor", "Actor Interno", "Responsable pedagógico. Realiza el pase de lista vía QR, premia el mérito y registra asistencias a talleres."],
        ["Tesorería General CIRCA", "Actor Interno", "Administración central. Valida ingresos económicos por Yape, gestiona cuentas y audita el flujo de dinero."],
        ["MINEDU / UGEL Arequipa Sur", "Ente Regulador", "Supervisa el cumplimiento de las metas de atención, convenios educativos de régimen gratuito y normativas de asistencia escolar."]
    ]
    create_table_styled(doc, ["Actor del Negocio", "Tipo", "Responsabilidad Principal en la Red CIRCA"], business_actors_data, [1.8, 1.2, 3.5])

    add_header_styled(doc, "2.2. Procesos de Negocio Misionales (CUN)", level=2)
    bucs_data = [
        ["CUN-01: Proceso de Admisión y Matrícula Escolar", "Permite la captación, evaluación socioeconómica y adjudicación transparente de vacantes para los niveles Inicial, Primaria y Secundaria."],
        ["CUN-02: Gestión Diaria de Asistencia y Puntualidad", "Controla la presencia de los estudiantes en los planteles, diferenciando llegadas puntuales, tardanzas y justificaciones."],
        ["CUN-03: Reconocimiento del Mérito y Esfuerzo", "Estrategia pedagógica que estimula la disciplina y excelencia mediante la asignación y canje de la moneda educativa virtual CIRCA Coins."],
        ["CUN-04: Recaudación y Saldo Escolar Digital", "Facilita la canalización de fondos familiares para el refrigerio y útiles escolares mediante medios de pago digitales (Yape) sin manejo de efectivo por menores."],
        ["CUN-05: Difusión Institucional y Comunicación Pastoral", "Transmite circulares, comunicados y cronogramas de fe, ciencia y acción a toda la comunidad escolar."]
    ]
    create_table_styled(doc, ["Caso de Uso del Negocio (CUN)", "Propósito Estratégico Organizacional"], bucs_data, [2.3, 4.2])

    doc.add_page_break()

    # =========================================================================
    # CAPÍTULO 3: DIAGRAMA DE CASOS DE USO DEL SISTEMA
    # =========================================================================
    add_header_styled(doc, "3. DIAGRAMA DE CASOS DE USO DEL SISTEMA (CUS)", level=1)

    doc.add_paragraph(
        "El Diagrama de Casos de Uso del Sistema delimita el comportamiento funcional del software informático CIRCA+, "
        "definiendo con precisión los servicios que la aplicación web expone a los cuatro perfiles de usuario autorizados "
        "(Administrador, Director, Docente y Padre de Familia) y sus relaciones de inclusión («include»)."
    )

    # Insert Image 2
    img2_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'docs_assets', 'diagrama_casos_uso_sistema.png'))
    if os.path.exists(img2_path):
        p_img2 = doc.add_paragraph()
        p_img2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img2.paragraph_format.space_before = Pt(8)
        p_img2.paragraph_format.space_after = Pt(4)
        run_img2 = p_img2.add_run()
        run_img2.add_picture(img2_path, width=Inches(6.3))
        
        p_cap2 = doc.add_paragraph()
        p_cap2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r_cap2 = p_cap2.add_run("Figura 2: Diagrama de Casos de Uso del Software Informático CIRCA+")
        r_cap2.font.size = Pt(8.5)
        r_cap2.font.italic = True
        r_cap2.font.color.rgb = RGBColor(100, 116, 139)

    add_header_styled(doc, "3.1. Matriz de Trazabilidad: Actores vs Casos de Uso del Sistema", level=2)
    matrix_data = [
        ["CU-01: Postular y Consultar Matrícula", "Público / Padre", "Registro de expediente digital y consulta de estado con DNI."],
        ["CU-02: Evaluar Postulación y Vacantes", "Director", "Aprobación, observación o rechazo de admisión con descuento automático de vacante."],
        ["CU-03: Registrar y Vincular Hijo", "Padre", "Asociación del estudiante a la cuenta familiar y generación del carnet QR."],
        ["CU-04: Emitir y Publicar Comunicados", "Director", "Difusión de circulares oficiales con priorización (Destacado/Urgente)."],
        ["CU-05: Registrar Asistencia Escolar QR", "Docente", "Captura por cámara web, validación de corte horario y premiación («include» CU-06)."],
        ["CU-06: Premiar Participación en Clase", "Docente", "Asignación de +1 a +5 CIRCA Coins por intervenciones o respuestas destacadas."],
        ["CU-07: Solicitar Recarga de Billetera Yape", "Padre", "Envío de solicitud monetaria adjuntando código de operación y comprobante."],
        ["CU-08: Verificar y Aprobar Recarga", "Administrador", "Validación contra extracto bancario y acreditación de saldo en soles («include» CU-13)."],
        ["CU-09: Registrar Asistencia Manual", "Docente / Director", "Pase de lista tradicional por contingencia de aula o falta de dispositivo."],
        ["CU-10: Asignar Docente a Aula", "Administrador", "Configuración de nivel (Primaria/Secundaria), grado y sección asignada (A, B, C)."],
        ["CU-11: Consultar Saldos e Historial", "Padre / Docente", "Visualización de saldo de monedas, soles y auditoría de transacciones."],
        ["CU-12: Administrar Cuentas de Usuario", "Administrador", "CRUD completo de personal: creación, edición, reseteo de clave y baja."],
        ["CU-13: Bitácora de Auditoría Inmutable", "Administrador (Auto)", "Registro cronológico de autor, acción, entidad modificada y detalles."]
    ]
    create_table_styled(doc, ["Código y Caso de Uso", "Actor(es) Principal(es)", "Alcance Funcional en el Software"], matrix_data, [2.3, 1.4, 2.8])

    doc.add_page_break()

    # =========================================================================
    # CAPÍTULO 4: ESPECIFICACIÓN DETALLADA DE CASOS DE USO
    # =========================================================================
    add_header_styled(doc, "4. ESPECIFICACIÓN DETALLADA DE CASOS DE USO", level=1)
    
    doc.add_paragraph(
        "A continuación se presenta la documentación formal estandarizada (IEEE 830 / RUP) de los seis casos de uso "
        "críticos que sustentan la lógica de negocio y operativa de la plataforma CIRCA+."
    )

    # -------------------------------------------------------------
    # CU-01
    # -------------------------------------------------------------
    add_header_styled(doc, "4.1. CU-01: Postulación y Admisión Escolar Online", level=2)
    cu1_spec = [
        ["Código / Nombre", "CU-01: Postulación y Admisión Escolar Online"],
        ["Actores", "Padre de Familia / Apoderado (Principal), Director de Colegio (Secundario)"],
        ["Propósito", "Registrar la postulación de un nuevo alumno para solicitar vacante en uno de los colegios CIRCA."],
        ["Precondiciones", "1. Existir vacantes disponibles en el colegio, nivel y grado solicitado.\n2. Contar con los números de DNI del postulante y del apoderado."],
        ["Flujo Principal", (
            "1. El apoderado ingresa al portal web público y selecciona 'Postular a Matrícula'.\n"
            "2. El sistema muestra el formulario interactivo solicitando datos del colegio, nivel, grado, alumno y apoderado.\n"
            "3. El apoderado completa el formulario, marca las declaraciones juradas y presiona 'Enviar Postulación'.\n"
            "4. El sistema genera un código único de expediente correlativo (ej: CIRCA-2026-ASA-0005).\n"
            "5. El sistema persiste la solicitud en estado 'En Revisión' simultáneamente en Supabase Cloud y SQLite.\n"
            "6. El sistema emite la constancia digital con código QR de seguimiento para descarga o impresión."
        )],
        ["Flujos Alternos", (
            "4a. El DNI del estudiante ya registra postulación activa:\n"
            "    4a1. El sistema notifica al usuario y muestra el estado actual del expediente existente.\n"
            "2a. No existen vacantes disponibles:\n"
            "    2a1. El sistema advierte que la postulación entrará a lista de espera institucional."
        )],
        ["Postcondiciones", "Se crea un nuevo registro en la tabla 'admissions' con estado 'En Revisión' y se reserva el expediente."]
    ]
    create_table_styled(doc, ["Elemento de Especificación", "Detalle Técnico y Funcional"], cu1_spec, [2.0, 4.5])

    # -------------------------------------------------------------
    # CU-02
    # -------------------------------------------------------------
    add_header_styled(doc, "4.2. CU-02: Control y Registro de Asistencia Escolar mediante Código QR", level=2)
    cu2_spec = [
        ["Código / Nombre", "CU-02: Control y Registro de Asistencia Escolar mediante Código QR"],
        ["Actores", "Docente de Aula (Iniciador), Estudiante (Portador QR), Sistema (Automático)"],
        ["Propósito", "Identificar de forma opaca al estudiante en la puerta o salón, evaluar su puntualidad y premiarlo."],
        ["Precondiciones", "1. Docente autenticado con rol 'docente', 'admin' o 'director'.\n2. Estudiante activo con código QR asignado."],
        ["Flujo Principal", (
            "1. El docente accede al módulo 'Lector y Control de Asistencia QR'.\n"
            "2. La cámara web del dispositivo se activa y entra en estado de escucha activa de códigos.\n"
            "3. El estudiante presenta su credencial física frente al lente.\n"
            "4. El escáner extrae el token opaco seguro (ej: 'circa_qr_AbC123...') y lo envía vía POST JSON al servidor.\n"
            "5. El sistema resuelve el ID del alumno sin exponer datos sensibles y obtiene la hora exacta del servidor.\n"
            "6. El sistema compara la hora de escaneo con la regla institucional de corte (ej: '08:00 AM').\n"
            "7. Si la hora <= límite, se marca 'Presente' (is_punctual=1); si no, se clasifica como 'Tardanza' (is_punctual=0).\n"
            "8. Si llegó puntual, el sistema acredita automáticamente +5 CIRCA Coins en su billetera virtual («include»).\n"
            "9. El sistema sincroniza la asistencia en Supabase Cloud y SQLite y retorna el feedback en pantalla con sonido."
        )],
        ["Flujos Alternos", (
            "5a. El código QR ya fue escaneado el mismo día:\n"
            "    5a1. El sistema rechaza el duplicado indicando: 'El alumno ya fue registrado hoy a las HH:MM:SS'.\n"
            "4a. Código QR dañado o ilegible:\n"
            "    4a1. El docente utiliza el menú desplegable del simulador manual para registrar al alumno por lista."
        )],
        ["Postcondiciones", "Registro en tabla 'attendance' creado, contador del aula incrementado y saldo actualizado en 'coin_wallets'."]
    ]
    create_table_styled(doc, ["Elemento de Especificación", "Detalle Técnico y Funcional"], cu2_spec, [2.0, 4.5])

    # -------------------------------------------------------------
    # CU-03
    # -------------------------------------------------------------
    add_header_styled(doc, "4.3. CU-03: Premiación por Participación en Clase (CIRCA Coins)", level=2)
    cu3_spec = [
        ["Código / Nombre", "CU-03: Premiación por Participación en Clase (CIRCA Coins)"],
        ["Actores", "Docente de Aula (Principal), Estudiante (Beneficiario)"],
        ["Propósito", "Reconocer en tiempo real intervenciones destacadas, trabajo en equipo o respuestas correctas en clase."],
        ["Precondiciones", "1. Docente autenticado con aula asignada.\n2. Alumno registrado en el grado y sección correspondiente."],
        ["Flujo Principal", (
            "1. El docente ingresa a la pestaña 'Premiar Participación en Clase'.\n"
            "2. El sistema lista únicamente a los estudiantes de su grado y sección mostrando su saldo actual de monedas.\n"
            "3. El docente selecciona al estudiante (ej: 'Advíncula, Luis - Saldo actual: 3 Coins').\n"
            "4. El docente ingresa la materia (ej: 'Matemática'), la cantidad de monedas (+1 a +5) y el motivo pedagógico.\n"
            "5. El docente presiona 'Otorgar Recompensa al Alumno'.\n"
            "6. El sistema valida que el estudiante no haya superado el límite diario (máximo 5 bonificaciones/día).\n"
            "7. El sistema ejecuta un Upsert en Supabase Cloud incrementando 'coin_wallets.balance' en +N.\n"
            "8. El sistema inserta el registro histórico en 'coin_transactions' y 'class_participations' con ID correlativo.\n"
            "9. Se replica la operación en SQLite local y se emite mensaje de confirmación de éxito en pantalla."
        )],
        ["Flujos Alternos", (
            "6a. El alumno ya alcanzó el tope de 5 participaciones bonificadas en la fecha:\n"
            "    6a1. El sistema cancela la entrega y emite advertencia: 'Límite diario alcanzado para este alumno'."
        )],
        ["Postcondiciones", "Saldo de monedas actualizado inmediatamente en la vista del docente y en el perfil del padre de familia."]
    ]
    create_table_styled(doc, ["Elemento de Especificación", "Detalle Técnico y Funcional"], cu3_spec, [2.0, 4.5])

    # -------------------------------------------------------------
    # CU-04
    # -------------------------------------------------------------
    add_header_styled(doc, "4.4. CU-04: Solicitud y Acreditación de Saldo Digital vía Yape", level=2)
    cu4_spec = [
        ["Código / Nombre", "CU-04: Solicitud y Acreditación de Saldo Digital vía Yape"],
        ["Actores", "Padre de Familia (Iniciador), Administrador General / Tesorería (Verificador)"],
        ["Propósito", "Abonar saldo en soles a la cuenta escolar del menor mediante transferencia Yape verificada."],
        ["Precondiciones", "1. Padre de familia con sesión iniciada y al menos un hijo vinculado a su cuenta.\n2. Cuenta oficial Yape activa en el sistema."],
        ["Flujo Principal", (
            "1. El padre ingresa a 'Mis Hijos & Saldo Escolar' y pulsa 'Recargar Saldo por Yape'.\n"
            "2. El sistema presenta el número oficial autorizado (959 123 456 - CIRCA MAS Tesorería) y las instrucciones.\n"
            "3. El padre efectúa el pago en su app Yape, ingresa en la web el monto (S/.) y el código de operación del voucher.\n"
            "4. El sistema crea la solicitud con estado 'Pendiente' en Supabase y SQLite (sin alterar saldo monetario).\n"
            "5. El Administrador accede a su panel administrativo en '/admin/recargas' y filtra las pendientes.\n"
            "6. El Administrador corrobora el ingreso real en el aplicativo financiero de la institución.\n"
            "7. El Administrador presiona 'Aprobar Abono'.\n"
            "8. El sistema actualiza 'recharge_requests.status = Aprobada', calcula 'nuevo_saldo = saldo_actual + monto'.\n"
            "9. El sistema acredita 'money_wallets.balance', crea el movimiento en 'money_transactions' y audita la acción."
        )],
        ["Flujos Alternos", (
            "6a. La operación no existe o el monto no coincide:\n"
            "    6a1. El Administrador pulsa 'Rechazar', especifica el motivo y el sistema notifica el estado observado al padre."
        )],
        ["Postcondiciones", "Saldo disponible en soles (S/.) incrementado en la billetera monetaria del estudiante."]
    ]
    create_table_styled(doc, ["Elemento de Especificación", "Detalle Técnico y Funcional"], cu4_spec, [2.0, 4.5])

    # -------------------------------------------------------------
    # CU-05
    # -------------------------------------------------------------
    add_header_styled(doc, "4.5. CU-05: Administración de Cuentas y Asignación Docente", level=2)
    cu5_spec = [
        ["Código / Nombre", "CU-05: Administración de Cuentas y Asignación Docente"],
        ["Actores", "Administrador General del Sistema"],
        ["Propósito", "Gestionar el ciclo de vida de usuarios (CRUD) y configurar las aulas a cargo de los docentes."],
        ["Precondiciones", "Sesión iniciada exclusivamente con la cuenta maestra 'admin.circa'."],
        ["Flujo Principal", (
            "1. El administrador ingresa a '/admin/usuarios'.\n"
            "2. El sistema presenta la grilla de usuarios con filtros por rol (Admin, Docente, Padre, Director) y colegio.\n"
            "3. Para crear: El admin presiona 'Crear Nuevo Usuario', selecciona rol, ingresa nombres, DNI, teléfono y credencial.\n"
            "4. Si el rol es 'Docente', el sistema despliega el selector dinámico de Nivel (Primaria/Secundaria) y Grado/Sección (A, B, C).\n"
            "5. El sistema calcula 'max(id) + 1' e inserta atómicamente en la tabla 'users' de Supabase Cloud y SQLite local.\n"
            "6. El administrador puede modificar el aula asignada presionando el botón '🏫 Aula' en la fila del docente.\n"
            "7. El administrador puede restablecer claves a 'circa2026', bloquear el acceso o eliminar la cuenta ('🗑️ Quitar')."
        )],
        ["Flujos Alternos", (
            "3a. El nombre de usuario ya existe en Supabase o SQLite:\n"
            "    3a1. El sistema alerta: 'El nombre de usuario ya está en uso. Elija otro identificador' y previene duplicados."
        )],
        ["Postcondiciones", "Usuario registrado, modificado o retirado de la base de datos cloud y local con registro en auditoría."]
    ]
    create_table_styled(doc, ["Elemento de Especificación", "Detalle Técnico y Funcional"], cu5_spec, [2.0, 4.5])

    # -------------------------------------------------------------
    # CU-06
    # -------------------------------------------------------------
    add_header_styled(doc, "4.6. CU-06: Emisión y Difusión de Comunicados Oficiales Institucionales", level=2)
    cu6_spec = [
        ["Código / Nombre", "CU-06: Emisión y Difusión de Comunicados Oficiales Institucionales"],
        ["Actores", "Director de Colegio (Emisor), Comunidad Educativa (Receptores)"],
        ["Propósito", "Publicar circulares, avisos pastorales y directivas escolares clasificadas por nivel de urgencia."],
        ["Precondiciones", "Usuario autenticado con rol 'director' o 'admin'."],
        ["Flujo Principal", (
            "1. El Director ingresa al panel en '/dashboard/comunicados'.\n"
            "2. Completa el formulario indicando colegio destino (o circular general), título, categoría, prioridad y texto.\n"
            "3. Selecciona la prioridad: 'Normal', 'Urgente' o 'Destacado'.\n"
            "4. Presiona 'Publicar Comunicado Oficial'.\n"
            "5. El sistema persiste el comunicado con 'next_id' en la tabla 'announcements' en Supabase Cloud y SQLite.\n"
            "6. El comunicado aparece de inmediato en la página principal pública y en los paneles de los padres de familia."
        )],
        ["Flujos Alternos", (
            "2a. Título o contenido en blanco:\n"
            "    2a1. El sistema detiene el guardado y exige el llenado de los campos mandatorios."
        )],
        ["Postcondiciones", "Comunicado visible en tiempo real para todos los destinatarios de la red escolar."]
    ]
    create_table_styled(doc, ["Elemento de Especificación", "Detalle Técnico y Funcional"], cu6_spec, [2.0, 4.5])

    doc.add_page_break()

    # =========================================================================
    # CAPÍTULO 5: DIAGRAMA DE CLASES DEL SISTEMA
    # =========================================================================
    add_header_styled(doc, "5. DIAGRAMA DE CLASES DEL SISTEMA Y MODELO DE DOMINIO", level=1)
    
    doc.add_paragraph(
        "El Diagrama de Clases del Sistema modela la estructura lógica orientada a objetos de la capa del Modelo (M en MVC). "
        "Define las entidades del dominio escolar, sus atributos tipificados, métodos operacionales y las relaciones "
        "de cardinalidad que garantizan la consistencia de datos entre Supabase Cloud y la base local."
    )

    # Insert Image 3
    img3_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'docs_assets', 'diagrama_clases_sistema.png'))
    if os.path.exists(img3_path):
        p_img3 = doc.add_paragraph()
        p_img3.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img3.paragraph_format.space_before = Pt(8)
        p_img3.paragraph_format.space_after = Pt(4)
        run_img3 = p_img3.add_run()
        run_img3.add_picture(img3_path, width=Inches(6.4))
        
        p_cap3 = doc.add_paragraph()
        p_cap3.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r_cap3 = p_cap3.add_run("Figura 3: Diagrama de Clases del Sistema Informático CIRCA+ (Arquitectura MVC)")
        r_cap3.font.size = Pt(8.5)
        r_cap3.font.italic = True
        r_cap3.font.color.rgb = RGBColor(100, 116, 139)

    add_header_styled(doc, "5.1. Diccionario de Clases y Responsabilidades del Dominio", level=2)
    classes_desc = [
        ["UserModel", "Gestiona la identidad, credenciales con scrypt, roles institucionales (admin, docente, padre, director) y asignación académica de aulas."],
        ["StudentModel", "Representa la ficha del alumno matriculado, genera el token QR criptográfico opaco y administra la vinculación con apoderados."],
        ["SchoolModel", "Modela los colegios de la Red CIRCA en Alto Selva Alegre, sus vacantes por nivel educativo y directores asignados."],
        ["AttendanceModel", "Controla los registros diarios de asistencia por QR o manual, computa la puntualidad y dispara la bonificación por horario."],
        ["CoinsModel", "Gobierna la economía educativa virtual: reglas de corte, límites diarios de participación y balance en 'coin_wallets'."],
        ["WalletModel", "Maneja la billetera en moneda nacional (Soles), solicitudes de abono Yape, verificación administrativa y movimientos auditables."],
        ["AdmissionModel", "Gestiona el ciclo de vida de las postulaciones de matrícula, correlativos únicos y mutación del estado de vacantes."],
        ["AnnouncementModel", "Encapsula las publicaciones de circulares institucionales con ordenamiento heurístico por prioridad."],
        ["AuditModel", "Garantiza la trazabilidad inmutable de todas las acciones de modificación sobre usuarios, fondos y configuraciones críticas."]
    ]
    create_table_styled(doc, ["Clase del Dominio", "Responsabilidad Principal en la Arquitectura"], classes_desc, [1.8, 4.7])

    add_header_styled(doc, "5.2. Relaciones y Cardinalidades del Modelo", level=2)
    rels_data = [
        ["SchoolModel (1) ───< (N) StudentModel", "Un colegio CIRCA alberga a múltiples estudiantes matriculados en sus diversos grados."],
        ["SchoolModel (1) ───< (N) UserModel", "Un colegio agrupa a docentes y a un director asignado."],
        ["UserModel [Padre] (1) ───< (N) StudentModel", "Un padre de familia puede registrar y representar a uno o varios hijos en el sistema."],
        ["StudentModel (1) ─── (1) CoinWallet", "Cada estudiante posee exactamente una billetera de CIRCA Coins para reconocimiento."],
        ["StudentModel (1) ─── (1) MoneyWallet", "Cada estudiante posee exactamente una billetera monetaria en soles para uso en cafetines."],
        ["StudentModel (1) ───< (N) AttendanceModel", "Un estudiante acumula múltiples registros cronológicos de asistencia durante el año lectivo."],
        ["UserModel [Docente] (1) ───< (N) AttendanceModel", "Un docente es el autor firmante de los registros de asistencia de su aula asignada."]
    ]
    create_table_styled(doc, ["Relación entre Entidades", "Regla de Cardinalidad y Semántica del Negocio"], rels_data, [2.5, 4.0])

    doc.add_page_break()

    # =========================================================================
    # CAPÍTULO 6: ARQUITECTURA DE PERSISTENCIA DUAL
    # =========================================================================
    add_header_styled(doc, "6. ARQUITECTURA DE PERSISTENCIA Y SINCRONIZACIÓN EN TIEMPO REAL", level=1)
    
    doc.add_paragraph(
        "Para garantizar alta disponibilidad en las escuelas de Alto Selva Alegre —donde pueden presentarse intermitencias "
        "en el servicio de internet—, CIRCA+ implementa una arquitectura híbrida de **Persistencia Dual (Cloud & Local)**:"
    )

    p_sync1 = doc.add_paragraph()
    p_sync1.paragraph_format.left_indent = Inches(0.25)
    r_s1 = p_sync1.add_run("• Supabase Cloud (PostgreSQL en la Nube): ")
    r_s1.bold = True
    p_sync1.add_run("Es el repositorio central de verdad. Todas las operaciones de creación (POST), edición (UPDATE) y eliminación (DELETE) calculan dinámicamente el próximo identificador seguro con 'max(id) + 1' para prevenir colisiones de secuencias.")

    p_sync2 = doc.add_paragraph()
    p_sync2.paragraph_format.left_indent = Inches(0.25)
    r_s2 = p_sync2.add_run("• SQLite Local Replicado ('circa.db'): ")
    r_s2.bold = True
    p_sync2.add_run("Almacena una réplica idéntica en el servidor local. Si se produce un corte de enlace de red, las consultas de lectura y registro de asistencia continúan operando con latencia cero.")

    p_sync3 = doc.add_paragraph()
    p_sync3.paragraph_format.left_indent = Inches(0.25)
    r_s3 = p_sync3.add_run("• Mecanismo de Autocuración (Self-Healing Cache): ")
    r_s3.bold = True
    p_sync3.add_run("El cliente de base de datos evalúa periódicamente la disponibilidad del clúster con un tiempo de reintento ágil (5 segundos en caídas), reconectando y reanudando la sincronización en tiempo real sin requerir reinicios manuales.")

    doc.add_paragraph().paragraph_format.space_after = Pt(20)

    # Concluding signature box
    p_end = doc.add_paragraph()
    p_end.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r_end = p_end.add_run("Documentación generada formalmente para la Red de Colegios Católicos CIRCA.\nArequipa — Perú, Noviembre 2026.")
    r_end.font.size = Pt(9.5)
    r_end.font.italic = True
    r_end.font.color.rgb = RGBColor(100, 116, 139)

    # Save to Word Document
    output_docx = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'Documentacion_CIRCA_Plus.docx'))
    doc.save(output_docx)
    print("DOCUMENTO WORD GENERADO EXITOSAMENTE EN:", output_docx)
    return output_docx

if __name__ == '__main__':
    build_full_documentation()

