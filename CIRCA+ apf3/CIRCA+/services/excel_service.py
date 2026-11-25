import io
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

def generate_attendance_excel(school_name: str, grade: str, section: str, date_str: str, students: list, records_dict: dict) -> bytes:
    """
    Genera un archivo Excel nativo (.xlsx) estilizado profesionalmente con la información
    de asistencia escolar de la Red CIRCA+.
    """
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Reporte Asistencia"

    # Habilitar cuadrícula visible
    ws.views.sheetView[0].showGridLines = True

    # Paleta de colores institucionales CIRCA+
    primary_green = "15803D"
    header_green = "166534"
    sub_bg = "F0FDF4"
    border_gray = "CBD5E1"

    # Estilos de borde
    thin_border = Border(
        left=Side(style='thin', color=border_gray),
        right=Side(style='thin', color=border_gray),
        top=Side(style='thin', color=border_gray),
        bottom=Side(style='thin', color=border_gray)
    )

    # 1. TÍTULO PRINCIPAL (Fila 1)
    ws.merge_cells("A1:G1")
    title_cell = ws["A1"]
    title_cell.value = "CIRCA+ • RED DE COLEGIOS CATÓLICOS DE AREQUIPA"
    title_cell.font = Font(name="Segoe UI", size=14, bold=True, color="FFFFFF")
    title_cell.fill = PatternFill(start_color=primary_green, end_color=primary_green, fill_type="solid")
    title_cell.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 36

    # 2. SUBTÍTULO CON DETALLES DEL AULA (Fila 2)
    ws.merge_cells("A2:G2")
    sub_cell = ws["A2"]
    sub_cell.value = f"Colegio: {school_name}  |  Aula: {grade} - Sección \"{section}\"  |  Fecha: {date_str}"
    sub_cell.font = Font(name="Segoe UI", size=10, bold=True, color="166534")
    sub_cell.fill = PatternFill(start_color=sub_bg, end_color=sub_bg, fill_type="solid")
    sub_cell.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[2].height = 24

    # Fila 3 vacía de separación
    ws.row_dimensions[3].height = 10

    # 3. ENCABEZADOS DE COLUMNAS (Fila 4)
    headers = [
        "N°",
        "Código Alumno",
        "DNI",
        "Apellidos y Nombres",
        "Estado de Asistencia",
        "Hora de Registro",
        "Fecha"
    ]
    ws.append(headers)
    ws.row_dimensions[4].height = 26

    header_font = Font(name="Segoe UI", size=10, bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color=header_green, end_color=header_green, fill_type="solid")

    for col_idx in range(1, 8):
        cell = ws.cell(row=4, column=col_idx)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = thin_border

    # 4. FILAS DE DATOS DE ESTUDIANTES
    row_num = 5
    for idx, st in enumerate(students, 1):
        dni = st.get('dni', '')
        codigo = st.get('student_code', '')
        nombre = f"{st.get('last_name', '')}, {st.get('first_name', '')}"
        rec = records_dict.get(dni)
        estado = rec.get('status', 'Sin Registro') if rec else 'Sin Registro'
        hora = rec.get('arrival_time', '--:--:--') if rec and rec.get('arrival_time') else '--:--:--'

        row_data = [idx, codigo, dni, nombre, estado, hora, date_str]
        ws.append(row_data)

        ws.row_dimensions[row_num].height = 20

        # Estilo cebra ligero
        bg_color = "F8FAFC" if row_num % 2 == 0 else "FFFFFF"
        row_fill = PatternFill(start_color=bg_color, end_color=bg_color, fill_type="solid")

        for col_idx in range(1, 8):
            cell = ws.cell(row=row_num, column=col_idx)
            cell.font = Font(name="Segoe UI", size=10)
            cell.fill = row_fill
            cell.border = thin_border

            # Alineaciones específicas
            if col_idx in (1, 2, 3, 6, 7):
                cell.alignment = Alignment(horizontal="center", vertical="center")
            elif col_idx == 4:
                cell.alignment = Alignment(horizontal="left", vertical="center")
            elif col_idx == 5:
                # Color según estado
                cell.alignment = Alignment(horizontal="center", vertical="center")
                if estado in ('Puntual', 'Presente', 'Temprano'):
                    cell.font = Font(name="Segoe UI", size=10, bold=True, color="15803D")
                elif estado == 'Tardanza':
                    cell.font = Font(name="Segoe UI", size=10, bold=True, color="B45309")
                elif estado in ('Falta', 'Inasistencia'):
                    cell.font = Font(name="Segoe UI", size=10, bold=True, color="B91C1C")
                else:
                    cell.font = Font(name="Segoe UI", size=10, italic=True, color="64748B")

        row_num += 1

    # Ajuste automático del ancho de columnas para que no se corten los textos
    min_widths = [6, 16, 12, 32, 22, 18, 14]
    for col_idx, min_w in enumerate(min_widths, 1):
        col_letter = get_column_letter(col_idx)
        max_len = min_w
        for row in range(4, row_num):
            val = ws.cell(row=row, column=col_idx).value
            if val:
                max_len = max(max_len, len(str(val)) + 3)
        ws.column_dimensions[col_letter].width = max_len

    output = io.BytesIO()
    wb.save(output)
    return output.getvalue()
