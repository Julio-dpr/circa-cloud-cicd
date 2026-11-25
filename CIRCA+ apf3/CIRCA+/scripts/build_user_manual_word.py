# -*- coding: utf-8 -*-
"""
Script generador del Manual de Usuario Oficial CIRCA+ en formato Microsoft Word (.docx).
Incluye portada corporativa, formato tipográfico estilizado, tablas comparativas,
cajas de alerta institucional y guía detallada paso a paso para los 4 roles del sistema.
"""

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
    """Establece el color de fondo hexadecimal de una celda de tabla."""
    tcPr = cell._element.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=100, bottom=100, left=140, right=140):
    """Establece márgenes de celda (padding interno) en dxa."""
    tcPr = cell._element.get_or_add_tcPr()
    tcMar = parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="{top}" w:type="dxa"/><w:bottom w:w="{bottom}" w:type="dxa"/><w:left w:w="{left}" w:type="dxa"/><w:right w:w="{right}" w:type="dxa"/></w:tcMar>')
    tcPr.append(tcMar)

def add_header_styled(doc, text, level=1):
    """Agrega encabezados jerárquicos con paleta institucional CIRCA+."""
    p = doc.add_paragraph()
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.bold = True
    
    if level == 1:
        p.paragraph_format.space_before = Pt(22)
        p.paragraph_format.space_after = Pt(8)
        run.font.size = Pt(16)
        run.font.color.rgb = RGBColor(0, 77, 32) # Dark Green CIRCA
    elif level == 2:
        p.paragraph_format.space_before = Pt(14)
        p.paragraph_format.space_after = Pt(6)
        run.font.size = Pt(13)
        run.font.color.rgb = RGBColor(22, 101, 52) # Medium Green
    elif level == 3:
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(4)
        run.font.size = Pt(11)
        run.font.color.rgb = RGBColor(180, 83, 9) # Amber Gold
    return p

def add_callout(doc, text, title="💡 NOTA / RECOMENDACIÓN:", border_color="15803D", bg_color="F0FDF4"):
    """Crea una caja decorativa con borde izquierdo de color para destacar notas importantes."""
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    tbl.columns[0].width = Inches(6.5)
    
    cell = tbl.rows[0].cells[0]
    set_cell_background(cell, bg_color)
    set_cell_margins(cell, top=120, bottom=120, left=180, right=180)
    
    # Borde izquierdo grueso
    tcPr = cell._element.get_or_add_tcPr()
    borders = parse_xml(f"""
        <w:tcBorders {nsdecls('w')}>
            <w:left w:val="single" w:sz="24" w:space="0" w:color="{border_color}"/>
            <w:top w:val="none"/>
            <w:right w:val="none"/>
            <w:bottom w:val="none"/>
        </w:tcBorders>
    """)
    tcPr.append(borders)
    
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    
    r_title = p.add_run(f"{title} ")
    r_title.bold = True
    r_title.font.size = Pt(9.5)
    r_title.font.color.rgb = RGBColor(21, 128, 61) if border_color == "15803D" else RGBColor(180, 83, 9)
    
    r_text = p.add_run(text)
    r_text.font.size = Pt(9.5)
    r_text.font.color.rgb = RGBColor(51, 65, 85)
    
    doc.add_paragraph().paragraph_format.space_after = Pt(6)

def create_table_styled(doc, headers, rows_data, col_widths=None):
    """Crea una tabla con cabecera verde institucional y filas alternadas cebra."""
    table = doc.add_table(rows=len(rows_data) + 1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    # Cabecera
    hdr_cells = table.rows[0].cells
    for i, header_text in enumerate(headers):
        hdr_cells[i].text = header_text
        set_cell_background(hdr_cells[i], "15803D")
        set_cell_margins(hdr_cells[i], top=120, bottom=120, left=140, right=140)
        p = hdr_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for r in p.runs:
            r.font.bold = True
            r.font.size = Pt(9.5)
            r.font.color.rgb = RGBColor(255, 255, 255)

    # Filas de datos
    for r_idx, row_values in enumerate(rows_data):
        row_cells = table.rows[r_idx + 1].cells
        bg_color = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, cell_value in enumerate(row_values):
            row_cells[c_idx].text = str(cell_value)
            set_cell_background(row_cells[c_idx], bg_color)
            set_cell_margins(row_cells[c_idx], top=90, bottom=90, left=120, right=120)
            p = row_cells[c_idx].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            for r in p.runs:
                r.font.size = Pt(9)
                r.font.color.rgb = RGBColor(30, 41, 59)

    if col_widths:
        for row in table.rows:
            for idx, width in enumerate(col_widths):
                row.cells[idx].width = Inches(width)

    doc.add_paragraph().paragraph_format.space_after = Pt(6)
    return table

def add_step_item(doc, num, title, description):
    """Agrega un paso metodológico con formato legible."""
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.2)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(3)
    
    r_num = p.add_run(f"Paso {num}: {title}. ")
    r_num.bold = True
    r_num.font.color.rgb = RGBColor(21, 128, 61)
    
    r_desc = p.add_run(description)
    r_desc.font.size = Pt(10)
    r_desc.font.color.rgb = RGBColor(51, 65, 85)

def build_user_manual():
    doc = Document()

    # Márgenes de 2.54 cm (1 pulgada)
    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)

    # Estilo base Calibri
    style_normal = doc.styles['Normal']
    font = style_normal.font
    font.name = 'Calibri'
    font.size = Pt(10)
    font.color.rgb = RGBColor(51, 65, 85)

    # ==========================================
    # 1. PORTADA CORPORATIVA ELEGANTE
    # ==========================================
    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_before = Pt(40)

    p_badge = doc.add_paragraph()
    p_badge.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_b = p_badge.add_run("FEDERACIÓN C.I.R.C.A. AREQUIPA • GESTIÓN ESCOLAR INTELIGENTE")
    r_b.bold = True
    r_b.font.size = Pt(10.5)
    r_b.font.color.rgb = RGBColor(180, 83, 9)

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(12)
    p_title.paragraph_format.space_after = Pt(8)
    r_title = p_title.add_run("MANUAL DE USUARIO\nSISTEMA INTEGRAL CIRCA+")
    r_title.bold = True
    r_title.font.size = Pt(28)
    r_title.font.color.rgb = RGBColor(0, 77, 32)

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_after = Pt(30)
    r_sub = p_sub.add_run(
        "Guía Práctica y Operativa por Roles:\n"
        "Administrador Central, Director Institucional, Docente de Aula y Padre de Familia\n"
        "Control de Asistencia QR, Monedas CIRCA Coins, Recargas Yape y Reportes Oficiales en Excel"
    )
    r_sub.font.size = Pt(11.5)
    r_sub.font.italic = True
    r_sub.font.color.rgb = RGBColor(71, 85, 105)

    # Cuadro de metadatos de la versión
    meta_data = [
        ["Sistema / Versión", "CIRCA+ Plataforma de Gestión Escolar v2.6"],
        ["Ámbito de Aplicación", "Red de Colegios Católicos CIRCA (Alto Selva Alegre, Arequipa)"],
        ["Institución Piloto", "I.E. San Martín de Porres (CIRCA) - SMP-ASA"],
        ["Arquitectura", "Python 3.13, Flask, Supabase Cloud (PostgreSQL) y SQLite Dual"],
        ["Fecha de Publicación", "Noviembre 2026"],
        ["Clasificación", "Documento Oficial de Capacitación y Soporte a Usuarios"]
    ]
    create_table_styled(doc, ["Parámetro Institucional", "Detalle de Implementación"], meta_data, [2.5, 4.0])

    doc.add_page_break()

    # ==========================================
    # 2. ÍNDICE DE CONTENIDOS
    # ==========================================
    add_header_styled(doc, "ÍNDICE GENERAL DEL MANUAL", level=1)
    
    index_items = [
        ("Capítulo 1: Presentación y Objetivos del Sistema CIRCA+", "Pág. 3"),
        ("Capítulo 2: Acceso a la Plataforma y Seguridad de la Cuenta", "Pág. 4"),
        ("Capítulo 3: Módulo de Perfil de Usuario ('Mi Perfil')", "Pág. 5"),
        ("Capítulo 4: Manual del Administrador General ('admin.circa')", "Pág. 6"),
        ("Capítulo 5: Manual del Director Institucional ('director.asa')", "Pág. 9"),
        ("Capítulo 6: Manual del Docente de Aula ('docente.asa')", "Pág. 12"),
        ("Capítulo 7: Manual del Padre de Familia ('padre.familia')", "Pág. 15"),
        ("Capítulo 8: Preguntas Frecuentes (FAQ) y Soporte Técnico", "Pág. 18")
    ]
    create_table_styled(doc, ["Sección / Capítulo", "Referencia"], index_items, [5.2, 1.3])

    doc.add_paragraph().paragraph_format.space_after = Pt(10)

    # ==========================================
    # CAPÍTULO 1: PRESENTACIÓN Y OBJETIVOS
    # ==========================================
    add_header_styled(doc, "CAPÍTULO 1: PRESENTACIÓN Y OBJETIVOS DEL SISTEMA", level=1)
    p_desc = doc.add_paragraph(
        "CIRCA+ es la plataforma integral de gestión escolar y formación en valores diseñada para la Red de Colegios Católicos "
        "de Arequipa, fundada bajo el ideario educativo y social del Rvdo. Padre Carlos S. Pozzo S.J. "
        "El sistema combina innovación tecnológica ágil con los principios de justicia, puntualidad, transparencia y corresponsabilidad "
        "educativa entre la dirección, los maestros y las familias."
    )
    p_desc.paragraph_format.space_after = Pt(8)

    add_header_styled(doc, "1.1. Objetivos Principales de la Solución", level=2)
    obj_data = [
        ["Puntualidad Escolar Digital", "Registro de ingreso escolar en tiempo real mediante credenciales QR personales, reemplazando listas manuales y evitando errores o retrasos."],
        ["Gamificación Educativa (CIRCA Coins)", "Sistema de incentivos formativos donde los alumnos ganan monedas escolares por llegar a tiempo, participar en clase y unirse a talleres."],
        ["Inclusión Financiera Transparente (Yape)", "Billetera digital en Soles que permite a los padres recargar saldo seguro mediante Yape para el cafetín y refrigerios escolares."],
        ["Supervisión Directiva en Tiempo Real", "Herramientas de monitoreo para directores, reportes consolidables en Excel y canales oficiales de comunicados escolares."]
    ]
    create_table_styled(doc, ["Pilar Funcional", "Descripción y Beneficio Institucional"], obj_data, [2.3, 4.2])

    add_header_styled(doc, "1.2. Los 4 Roles del Sistema", level=2)
    roles_table = [
        ["Administrador Central", "admin.circa", "Gestión de usuarios, auditoría, parámetros de hora de ingreso, reglas de monedas y aprobación de recargas Yape."],
        ["Director Institucional", "director.asa", "Supervisión de asistencia de todo el colegio, descarga de reportes Excel consolidado, dictamen de vacantes y comunicados."],
        ["Docente de Aula", "docente.asa", "Toma de asistencia con lector QR por cámara web, registro manual justificado, premiación de CIRCA Coins y reporte de su aula."],
        ["Padre de Familia", "padre.familia", "Consulta de asistencia de hijos, descarga de QR en PNG, impresión de carnet en PDF, billeteras de monedas y recargas Yape."]
    ]
    create_table_styled(doc, ["Rol Institucional", "Usuario Típico", "Alcance y Responsabilidades Principales"], roles_table, [1.8, 1.4, 3.3])

    add_callout(
        doc,
        "La contraseña universal estándar para las cuentas demostrativas y de evaluación es 'circa2026' (o alternativamente '123456').",
        title="🔑 CONTRASEÑA DE ACCESO DEMO:",
        border_color="B45309",
        bg_color="FEF3C7"
    )

    doc.add_page_break()

    # ==========================================
    # CAPÍTULO 2: ACCESO Y SEGURIDAD
    # ==========================================
    add_header_styled(doc, "CAPÍTULO 2: ACCESO A LA PLATAFORMA Y SEGURIDAD", level=1)
    
    doc.add_paragraph(
        "El acceso a CIRCA+ se realiza a través de cualquier navegador web moderno (Google Chrome, Microsoft Edge, Mozilla Firefox o Safari) "
        "tanto desde computadoras de escritorio, laptops, tablets o teléfonos móviles inteligentes."
    )

    add_header_styled(doc, "2.1. Procedimiento de Inicio de Sesión", level=2)
    add_step_item(doc, 1, "Abrir el navegador", "Ingrese a la dirección web oficial de la institución (ejemplo: https://circacolegio.vercel.app/login).")
    add_step_item(doc, 2, "Ingresar credenciales", "Escriba su Usuario o Correo Electrónico Institucional y su Contraseña en los campos correspondientes.")
    add_step_item(doc, 3, "Iniciar Sesión", "Haga clic en el botón verde '🔐 Iniciar Sesión'. El sistema detectará su rol y lo redirigirá inmediatamente a su panel correspondiente.")

    add_callout(
        doc,
        "Por motivos de seguridad, la pantalla de inicio de sesión solo solicita Usuario y Contraseña oficiales. Se han retirado los botones directos de prueba rápida para evitar accesos indebidos de personas ajenas.",
        title="🔒 SEGURIDAD EN EL INGRESO:"
    )

    # ==========================================
    # CAPÍTULO 3: MÓDULO MI PERFIL
    # ==========================================
    add_header_styled(doc, "CAPÍTULO 3: MÓDULO DE PERFIL DE USUARIO ('MI PERFIL')", level=1)
    
    doc.add_paragraph(
        "Todos los usuarios autenticados (sin importar si son Administradores, Directores, Docentes o Padres de Familia) "
        "cuentan con acceso a su sección personal para verificar su información y mantener actualizados sus canales de comunicación."
    )

    add_header_styled(doc, "3.1. Cómo ingresar a 'Mi Perfil'", level=2)
    doc.add_paragraph(
        "1. En la barra superior de navegación (navbar), ubique el botón con el ícono de usuario: '👤 Mi Perfil'.\n"
        "2. Al hacer clic, se abrirá la vista con sus datos personales, su rol institucional, su DNI y colegio asignado."
    )

    add_header_styled(doc, "3.2. Edición de Datos de Contacto (Correo y Teléfono)", level=2)
    doc.add_paragraph(
        "Para garantizar que los reportes automáticos en Excel y las notificaciones oficiales lleguen a su buzón:\n"
        "• Modifique el campo 'Correo Electrónico Institucional / Personal'.\n"
        "• Ingrese o actualice su número de teléfono o celular móvil (9 dígitos).\n"
        "• Haga clic en el botón verde '💾 Guardar Cambios en Mi Perfil'."
    )
    
    add_callout(
        doc,
        "Por integridad institucional, los campos de Nombres, DNI, Rol y Colegio no son editables por el propio usuario; si requiere una rectificación en esos datos, comuníquese con el Administrador General.",
        title="⚠️ RESTRICCIÓN DE INTEGRIDAD:",
        border_color="B45309",
        bg_color="FEF3C7"
    )

    doc.add_page_break()

    # ==========================================
    # CAPÍTULO 4: ADMINISTRADOR GENERAL
    # ==========================================
    add_header_styled(doc, "CAPÍTULO 4: MANUAL DEL ADMINISTRADOR GENERAL ('admin.circa')", level=1)
    doc.add_paragraph(
        "El Administrador Central tiene la máxima jerarquía operativa dentro de CIRCA+. Su responsabilidad abarca la supervisión de "
        "cuentas, la definición de horarios de ingreso escolar, la gestión del sistema de monedas y la auditoría del sistema."
    )

    add_header_styled(doc, "4.1. Panel de Control y Métricas", level=2)
    doc.add_paragraph(
        "Al ingresar con la cuenta 'admin.circa', el panel presenta tarjetas de métricas en tiempo real:\n"
        "• Alumnos registrados con credencial QR activa.\n"
        "• Docentes habilitados con lector QR de aula.\n"
        "• Cuentas de padres de familia vinculadas.\n"
        "• Total de CIRCA Coins otorgadas por puntualidad y talleres.\n"
        "• Saldo total en Soles acumulado en las billeteras escolares."
    )

    add_header_styled(doc, "4.2. Gestión de Usuarios y Roles (Creación y Edición)", level=2)
    doc.add_paragraph(
        "Desde la opción '👥 Gestión de Usuarios', el administrador puede auditar todas las cuentas del sistema:\n"
        "• Crear Nuevo Usuario: Pulsar el botón verde '+ Nuevo Usuario'. Permite registrar el Usuario, Nombre Completo, DNI, Teléfono, "
        "Correo Electrónico, Rol asignado (Docente, Director, Padre o Admin) y contraseña inicial.\n"
        "• Editar Datos de Usuario: En la columna 'Acciones' de la tabla, hacer clic en el botón '✏️ Editar'. Se abre una ventana modal "
        "donde es posible modificar nombres, correo electrónico institucional, teléfono, estado activo/bloqueado y asignar colegio y aula específica."
    )

    add_header_styled(doc, "4.3. Configuración de Hora de Ingreso Escolar y Puntualidad", level=2)
    doc.add_paragraph(
        "Para definir la hora oficial de ingreso escolar que rige el escaneo de QR de todo el colegio:\n"
        "1. En el panel principal del Administrador, pulse la tarjeta con el ícono de engranaje: 'Reglas CIRCA Coins'.\n"
        "2. En la tarjeta 'Asistencia Temprana y Puntual', ubique el recuadro verde destacado: '⏰ Hora Límite de Ingreso Escolar'.\n"
        "3. Utilice el selector amigable: elija la Hora (01 a 12), los Minutos (de 5 en 5) y pulse el botón del turno: '[ AM ]' o '[ PM ]'.\n"
        "4. Alternativamente, puede pulsar cualquiera de los botones de acceso rápido predefinidos: '07:45 AM', '08:00 AM', '08:15 AM' o '08:30 AM'.\n"
        "5. Revise la previsualización ('Hora seleccionada: 08:00 AM') y haga clic en '💾 Actualizar Parámetros'."
    )

    add_callout(
        doc,
        "Cualquier alumno que sea escaneado por su docente antes o exactamente a esta hora límite ganará asistencia 'Presente' y sus CIRCA Coins de incentivo. Todo escaneo registrado después de esta hora será clasificado automáticamente como 'Tardanza' (0 monedas).",
        title="⏰ EFECTO INMEDIATO EN ASISTENCIA:"
    )

    add_header_styled(doc, "4.4. Aprobación y Rechazo de Recargas Yape", level=2)
    doc.add_paragraph(
        "Desde la sección 'Recargas Yape', el administrador revisa los abonos reportados por los padres de familia:\n"
        "• Cada solicitud muestra el nombre del padre, el alumno beneficiario, el monto en Soles y el código de operación o captura del comprobante.\n"
        "• Botón 'Aprobar': Acredita inmediatamente el saldo en la billetera del estudiante y genera un registro de auditoría.\n"
        "• Botón 'Rechazar': Cancela la solicitud con una nota aclaratoria para el padre de familia."
    )

    add_header_styled(doc, "4.5. Bitácora de Auditoría del Sistema", level=2)
    doc.add_paragraph(
        "Cada acción crítica (inicio de sesión, cambio de hora de ingreso, edición de usuario, abono de Yape, regeneración de QR) "
        "se registra de forma inmutable con fecha, hora, dirección IP, usuario ejecutor y descripción exacta para garantizar total transparencia."
    )

    doc.add_page_break()

    # ==========================================
    # CAPÍTULO 5: DIRECTOR INSTITUCIONAL
    # ==========================================
    add_header_styled(doc, "CAPÍTULO 5: MANUAL DEL DIRECTOR INSTITUCIONAL ('director.asa')", level=1)
    doc.add_paragraph(
        "El perfil directivo está diseñado para la supervisión global, el liderazgo institucional, la publicación de normas y el dictamen "
        "de postulaciones. Se le ha retirado la carga de marcar asistencia aula por aula para enfocarse en la supervisión analítica de todo el colegio."
    )

    add_header_styled(doc, "5.1. Gestión y Dictamen de Vacantes y Admisiones", level=2)
    doc.add_paragraph(
        "En la pantalla principal del Director se listan las solicitudes de matrícula y traslado recibidas:\n"
        "• El director puede filtrar por estado: 'En Evaluación', 'Aprobadas' u 'Observadas'.\n"
        "• Para dictaminar, selecciona la postulación y elige la resolución: 'Aprobada' (asigna vacante formal) u 'Observada' (solicita subsanación de documentos al padre)."
    )

    add_header_styled(doc, "5.2. Publicación de Comunicados Oficiales y Circulares", level=2)
    doc.add_paragraph(
        "1. En la parte superior derecha, pulse el botón verde '📢 Publicar Comunicado'.\n"
        "2. Complete el formulario con: Título de la Circular, Categoría (Académica, Pastoral, Matrícula, Urgente), Prioridad y Contenido del mensaje.\n"
        "3. Al guardar, el comunicado aparecerá automáticamente en el portal de los padres de familia y docentes del colegio."
    )

    add_header_styled(doc, "5.3. Supervisión y Control Diario de Asistencia", level=2)
    doc.add_paragraph(
        "Desde la tarjeta 'Supervisión de Asistencia Escolar y Puntualidad', pulse 'Ver Control Diario &rarr;'.\n"
        "Esta vista presenta un monitor integral de asistencia con filtros combinados:\n"
        "• Filtro por Colegio CIRCA: Permite supervisar la sede a su cargo.\n"
        "• Filtro por Grado Escolar: Inicial (3, 4 y 5 años), Primaria (1° al 6°) y Secundaria (1° al 5°), o 'Todos los Grados'.\n"
        "• Filtro por Sección: Sección A, B, C o 'Todas las Secciones'.\n"
        "• Filtro por Estado: Puntuales, Tardanzas, Inasistencias o Sin Registro aún.\n"
        "• Filtro por Fecha: Permite auditar el día de hoy o cualquier fecha histórica del calendario escolar."
    )

    add_header_styled(doc, "5.4. Descarga del Reporte General en Excel y Envío al Correo", level=2)
    doc.add_paragraph(
        "Para obtener el consolidado oficial de asistencia institucional:\n"
        "1. En el encabezado del panel directivo o en la pantalla de supervisión, haga clic en el botón verde:\n"
        "   👉 '📥 Descargar Reporte General (Excel)'.\n"
        "2. El sistema realiza dos acciones automáticas simultáneas:\n"
        "   a) Descarga en su navegador un archivo Microsoft Excel nativo (.xlsx) con diseño profesional.\n"
        "   b) Remite automáticamente una copia oficial idéntica al correo electrónico del Director registrado en su perfil.\n"
        "3. El archivo Excel generado contiene:\n"
        "   • Encabezado con título verde CIRCA y fecha de control.\n"
        "   • Resumen consolidado: total alumnos en nómina, puntuales, tardanzas e inasistencias.\n"
        "   • Tabla ordenada estrictamente por: Grado Escolar (Inicial &rarr; Primaria &rarr; Secundaria), Sección (A, B, C) y Apellidos.\n"
        "   • Columnas: N°, Grado, Sección, Código de Alumno, DNI, Apellidos y Nombres, Estado de Asistencia (con colores), Hora exacta de registro QR, Fecha y Observaciones."
    )

    add_callout(
        doc,
        "Asegúrese de tener configurado su correo electrónico personal o institucional en 'Mi Perfil' para que la copia automática del reporte Excel llegue siempre a su bandeja de entrada.",
        title="📧 COPIA DIRECTIVA AUTOMÁTICA:"
    )

    doc.add_page_break()

    # ==========================================
    # CAPÍTULO 6: DOCENTE DE AULA
    # ==========================================
    add_header_styled(doc, "CAPÍTULO 6: MANUAL DEL DOCENTE DE AULA ('docente.asa')", level=1)
    doc.add_paragraph(
        "El docente es el responsable operativo de registrar la asistencia de los estudiantes a su cargo cada mañana y de fomentar "
        "la participación estudiantil mediante el otorgamiento de monedas educativas CIRCA Coins."
    )

    add_header_styled(doc, "6.1. Control de Asistencia mediante Lector QR por Cámara", level=2)
    doc.add_paragraph(
        "1. En el panel docente, ingrese a la sección 'Control de Asistencia QR'.\n"
        "2. El sistema solicitará permiso para acceder a la cámara de su dispositivo (computadora con webcam, laptop o teléfono celular).\n"
        "3. Cada alumno aproxima su credencial o fotocheck escolar frente al lente de la cámara.\n"
        "4. El lector reconoce el código QR en milisegundos:\n"
        "   • Si el ingreso ocurre antes o a la hora límite (ej. 08:00 AM): El sistema emite un aviso sonoro positivo y registra 'Puntual / Presente', asignando automáticamente las CIRCA Coins correspondientes.\n"
        "   • Si el ingreso ocurre pasada la hora límite: Registra 'Tardanza' (0 monedas).\n"
        "   • Si el alumno ya había sido registrado hoy: El sistema previene duplicados y notifica que la asistencia ya fue grabada."
    )

    add_header_styled(doc, "6.2. Registro Manual y Justificación de Faltas", level=2)
    doc.add_paragraph(
        "Si un alumno olvidó su credencial física o presenta una justificación médica:\n"
        "• En la nómina del aula, ubique al alumno y seleccione en el menú desplegable su estado: 'Presente', 'Tardanza', 'Falta Justificada' o 'Falta Injustificada'.\n"
        "• Puede ingresar un texto aclaratorio en la casilla 'Observaciones' (ejemplo: 'Cita médica certificada').\n"
        "• Haga clic en '💾 Guardar Registro Manual'."
    )

    add_header_styled(doc, "6.3. Asignación de Monedas por Participación y Talleres", level=2)
    doc.add_paragraph(
        "Durante el desarrollo de las clases o al finalizar actividades extracurriculares (música, deporte, pastoral):\n"
        "• Seleccione al estudiante y el motivo del reconocimiento ('Participación Destacada en Aula' o 'Participación en Taller').\n"
        "• Pulse 'Otorgar Monedas'. El saldo del estudiante se actualizará inmediatamente y el padre de familia podrá visualizar el logro en su portal."
    )

    add_header_styled(doc, "6.4. Descarga del Reporte de Asistencia del Aula en Excel", level=2)
    doc.add_paragraph(
        "Al finalizar la jornada escolar, el docente puede pulsar '📥 Descargar Asistencia en Excel' para obtener la planilla "
        "oficial en formato .xlsx de su sección o enviarla a su correo electrónico para su archivo pedagógico personal."
    )

    doc.add_page_break()

    # ==========================================
    # CAPÍTULO 7: PADRE DE FAMILIA
    # ==========================================
    add_header_styled(doc, "CAPÍTULO 7: MANUAL DEL PADRE DE FAMILIA ('padre.familia')", level=1)
    doc.add_paragraph(
        "El portal de familias permite a los padres acompañar activamente la formación de sus hijos, monitorear su puntualidad en tiempo real, "
        "obtener sus credenciales QR y recargar su billetera escolar para el refrigerio mediante Yape."
    )

    add_header_styled(doc, "7.1. Registro de Nueva Cuenta de Padre de Familia", level=2)
    doc.add_paragraph(
        "Si es un padre nuevo en la institución:\n"
        "1. En la pantalla de login, haga clic en el enlace verde: 'Crear cuenta de Padre'.\n"
        "2. Complete sus datos: Nombres, Apellidos, DNI, Número Celular, Correo Electrónico y defina su contraseña segura.\n"
        "3. Al registrarse, iniciará sesión automáticamente y podrá vincular los perfiles de sus hijos mediante su DNI o código escolar."
    )

    add_header_styled(doc, "7.2. Perfil Escolar del Hijo y Credencial Oficial QR", level=2)
    doc.add_paragraph(
        "Al hacer clic en el nombre o tarjeta de su hijo, se abre su perfil escolar completo. En esta vista encontrará dos opciones fundamentales para la credencial:"
    )
    
    add_step_item(doc, "A", "Descargar Imagen QR (.PNG)", "Haga clic en el botón verde '📥 Descargar QR (PNG)' para guardar directamente el archivo de imagen del código QR en alta calidad en su teléfono o computadora. Este archivo puede imprimirlo o guardarlo en su galería.")
    add_step_item(doc, "B", "Guardar Carnet Completo en PDF / Imprimir", "Haga clic en el botón '🖨️ Guardar Carnet PDF'. Se abrirá el visor de impresión con la credencial oficial (con escudo de CIRCA, grado, sección y datos del alumno) perfectamente centrada. Elija 'Guardar como PDF' para archivarla o imprimirla en papel carulina para plastificar.")

    add_header_styled(doc, "7.3. Consulta de Billeteras Escolares", level=2)
    doc.add_paragraph(
        "El perfil muestra dos billeteras independientes con propósitos claros:\n"
        "• Billetera CIRCA Coins (🪙): Saldo de monedas educativas ganadas por el alumno por puntualidad y buen desempeño. No representan dinero real; son puntos de incentivo y canje escolar.\n"
        "• Billetera de Dinero en Soles (S/.): Saldo monetario disponible para que el alumno compre en el cafetín o fotocopiadora escolar sin necesidad de portar monedas físicas ni dinero en efectivo en el colegio."
    )

    add_header_styled(doc, "7.4. Cómo Recargar Saldo con Yape", level=2)
    doc.add_paragraph(
        "1. En el perfil de su hijo, pulse el botón morado '🟣 Recargar Saldo Yape'.\n"
        "2. La pantalla le mostrará el número oficial de Yape y el titular autorizado de la institución.\n"
        "3. Desde su aplicación Yape en su celular, realice la transferencia del monto deseado (ejemplo: S/. 10.00 o S/. 20.00).\n"
        "4. En el formulario web de CIRCA+, ingrese el monto transferido, el número de celular emisor y adjunte la captura del comprobante o código de operación.\n"
        "5. Pulse 'Enviar Solicitud de Recarga'. En breve, la administración verificará el abono y el saldo quedará disponible en la cuenta del estudiante."
    )

    doc.add_page_break()

    # ==========================================
    # CAPÍTULO 8: PREGUNTAS FRECUENTES (FAQ)
    # ==========================================
    add_header_styled(doc, "CAPÍTULO 8: PREGUNTAS FRECUENTES Y SOPORTE", level=1)
    
    faq_data = [
        [
            "¿Qué ocurre si el alumno olvida su credencial QR física?",
            "El docente de aula puede registrar la asistencia de forma manual desde su nómina digital, seleccionando 'Presente' y guardando la justificación sin perjudicar la puntualidad del alumno."
        ],
        [
            "¿Por qué mi reporte en Excel no me llega al correo?",
            "Verifique que en 'Mi Perfil' tenga registrado un correo electrónico válido. Asimismo, revise la carpeta de 'Spam' o 'Correo no deseado' de su proveedor (Gmail, Outlook) y marque los correos de CIRCA+ como 'Remitente Seguro'."
        ],
        [
            "¿Cómo cambio la hora de ingreso escolar si hay horario de invierno?",
            "El Administrador General ingresa a 'Reglas CIRCA Coins', modifica el selector de hora (por ejemplo de 08:00 AM a 08:30 AM) y pulsa 'Actualizar Parámetros'. La regla se aplica instantáneamente en toda la red."
        ],
        [
            "¿El código QR expone información privada del menor?",
            "No. Los códigos QR de CIRCA+ son tokens criptográficos opacos. Si un tercero no autorizado escanea el código con una cámara convencional, no podrá acceder a datos personales ni bancarios del menor."
        ],
        [
            "¿Qué hacer si una recarga de Yape no figura acreditada?",
            "Asegúrese de haber completado el formulario de notificación de recarga en el portal. Las solicitudes son validadas por el área de tesorería y administración central en horario hábil escolar."
        ]
    ]
    create_table_styled(doc, ["Pregunta Frecuente", "Orientación y Solución Oficial"], faq_data, [2.5, 4.0])

    doc.add_paragraph().paragraph_format.space_after = Pt(25)

    # Firma institucional
    p_sign = doc.add_paragraph()
    p_sign.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r_s = p_sign.add_run(
        "FEDERACIÓN C.I.R.C.A. AREQUIPA\n"
        "Dirección General de Educación Popular Católica\n"
        "Manual Oficial de Usuario — Versión 2.6 (2026)"
    )
    r_s.font.size = Pt(10)
    r_s.font.bold = True
    r_s.font.color.rgb = RGBColor(21, 128, 61)

    # Rutas de guardado
    output_docx_project = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'Manual_de_Usuario_CIRCA_Plus.docx'))
    doc.save(output_docx_project)
    
    # También guardar una copia en el directorio raíz del espacio de trabajo (Desktop/CIRCA YUP)
    workspace_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
    output_docx_root = os.path.join(workspace_root, 'Manual_de_Usuario_CIRCA_Plus.docx')
    try:
        doc.save(output_docx_root)
        print("[COPIA RAIZ GUARDADA EN]:", output_docx_root)
    except Exception as e:
        print("[Aviso]:", e)

    print("[DOCUMENTO PRINCIPAL GUARDADO EN]:", output_docx_project)
    return output_docx_project

if __name__ == '__main__':
    build_user_manual()
