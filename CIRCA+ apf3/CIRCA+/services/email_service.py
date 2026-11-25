import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from config import Config

def send_report_email(to_email: str, subject: str, recipient_name: str, grade: str, section: str, date_str: str, attachment_bytes: bytes, attachment_filename: str):
    """
    Envía el reporte de asistencia escolar por correo electrónico vía Gmail SMTP con el archivo CSV adjunto.
    Retorna una tupla: (True, None) si el envío fue exitoso, o (False, error_msg) en caso de fallo.
    """
    if not Config.MAIL_USERNAME or not Config.MAIL_PASSWORD:
        return False, "Credenciales de correo no configuradas (MAIL_USERNAME / MAIL_PASSWORD en .env)."

    if not to_email or not to_email.strip():
        return False, "El docente no tiene una dirección de correo válida configurada."

    try:
        msg = MIMEMultipart()
        msg['From'] = f"CIRCA+ Notificaciones <{Config.MAIL_USERNAME}>"
        msg['To'] = to_email.strip()
        msg['Subject'] = subject

        html_body = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <style>
                body {{ font-family: 'Segoe UI', Arial, sans-serif; background-color: #f8fafc; margin: 0; padding: 20px; color: #334155; }}
                .container {{ max-width: 600px; margin: 0 auto; background: #ffffff; border-radius: 12px; overflow: hidden; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1); border: 1px solid #e2e8f0; }}
                .header {{ background: #15803d; color: #ffffff; padding: 25px 20px; text-align: center; }}
                .header h1 {{ margin: 0; font-size: 22px; font-weight: 800; letter-spacing: 0.5px; }}
                .header p {{ margin: 6px 0 0 0; opacity: 0.9; font-size: 13px; }}
                .content {{ padding: 25px 20px; }}
                .card {{ background: #f8fafc; border-left: 4px solid #15803d; padding: 14px 18px; border-radius: 6px; margin: 20px 0; border-top: 1px solid #e2e8f0; border-right: 1px solid #e2e8f0; border-bottom: 1px solid #e2e8f0; }}
                .card-item {{ margin: 7px 0; font-size: 14px; color: #1e293b; }}
                .badge {{ display: inline-block; background: #dcfce7; color: #166534; padding: 4px 10px; border-radius: 20px; font-size: 12px; font-weight: bold; margin-bottom: 12px; }}
                .footer {{ background: #f1f5f9; padding: 16px; text-align: center; font-size: 12px; color: #64748b; border-top: 1px solid #e2e8f0; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>CIRCA+</h1>
                    <p>Red de Colegios Católicos de Arequipa</p>
                </div>
                <div class="content">
                    <span class="badge">📎 Reporte Adjunto</span>
                    <p>Estimado(a) <strong>{recipient_name}</strong>,</p>
                    <p>Adjunto a este mensaje encontrarás el reporte oficial de asistencia escolar que solicitaste desde tu panel docente.</p>
                    
                    <div class="card">
                        <div class="card-item"><strong>📅 Fecha:</strong> {date_str}</div>
                        <div class="card-item"><strong>🏫 Aula:</strong> {grade} - Sección "{section}"</div>
                        <div class="card-item"><strong>📊 Formato:</strong> Archivo Excel / CSV ({attachment_filename})</div>
                    </div>

                    <p style="font-size: 13px; color: #64748b; line-height: 1.5;">
                        Este archivo incluye los códigos de alumno, DNI, nombres completos, estado de asistencia y la hora exacta de registro por escaneo QR.
                    </p>
                </div>
                <div class="footer">
                    Sistema de Gestión Escolar CIRCA+ &bull; Notificación Automática
                </div>
            </div>
        </body>
        </html>
        """
        msg.attach(MIMEText(html_body, 'html', 'utf-8'))

        # Asegurar nombre de archivo limpio y sin caracteres conflictivos para clientes de correo (ej. cambiar ° por to)
        safe_filename = attachment_filename.replace('°', 'to').replace(' ', '_')

        # Adjuntar archivo Excel nativo (.xlsx) con el tipo MIME correcto
        part = MIMEBase('application', 'vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        part.set_payload(attachment_bytes)
        encoders.encode_base64(part)
        part.add_header('Content-Disposition', 'attachment', filename=safe_filename)
        part.set_param('name', safe_filename)
        msg.attach(part)

        # Conectar al servidor SMTP de Gmail
        server = smtplib.SMTP(Config.MAIL_SERVER, Config.MAIL_PORT, timeout=12)
        if Config.MAIL_USE_TLS:
            server.starttls()
        server.login(Config.MAIL_USERNAME, Config.MAIL_PASSWORD)
        server.sendmail(Config.MAIL_USERNAME, [to_email.strip()], msg.as_string())
        server.quit()

        return True, None
    except Exception as e:
        return False, str(e)

def send_general_report_email(to_email: str, recipient_name: str, school_name: str, date_str: str, total_students: int, attachment_bytes: bytes, attachment_filename: str):
    """
    Envía el reporte general consolidado de toda la asistencia del colegio al correo electrónico del Director(a)
    con el archivo Excel nativo (.xlsx) adjunto.
    """
    if not Config.MAIL_USERNAME or not Config.MAIL_PASSWORD:
        return False, "Credenciales de correo no configuradas en .env."

    if not to_email or not to_email.strip():
        return False, "El Director no tiene un correo electrónico válido registrado."

    try:
        msg = MIMEMultipart()
        msg['From'] = f"CIRCA+ Institucional <{Config.MAIL_USERNAME}>"
        msg['To'] = to_email.strip()
        msg['Subject'] = f"📊 Reporte General de Asistencia Escolar - {school_name} ({date_str})"

        html_body = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <style>
                body {{ font-family: 'Segoe UI', Arial, sans-serif; background-color: #f8fafc; margin: 0; padding: 20px; color: #334155; }}
                .container {{ max-width: 620px; margin: 0 auto; background: #ffffff; border-radius: 12px; overflow: hidden; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1); border: 1px solid #e2e8f0; }}
                .header {{ background: #15803d; color: #ffffff; padding: 25px 20px; text-align: center; }}
                .header h1 {{ margin: 0; font-size: 22px; font-weight: 800; letter-spacing: 0.5px; }}
                .header p {{ margin: 6px 0 0 0; opacity: 0.9; font-size: 13px; }}
                .content {{ padding: 25px 22px; }}
                .card {{ background: #f8fafc; border-left: 4px solid #15803d; padding: 16px 20px; border-radius: 6px; margin: 20px 0; border-top: 1px solid #e2e8f0; border-right: 1px solid #e2e8f0; border-bottom: 1px solid #e2e8f0; }}
                .card-item {{ margin: 8px 0; font-size: 14px; color: #1e293b; }}
                .badge {{ display: inline-block; background: #dcfce7; color: #166534; padding: 4px 12px; border-radius: 20px; font-size: 12px; font-weight: bold; margin-bottom: 12px; }}
                .footer {{ background: #f1f5f9; padding: 16px; text-align: center; font-size: 12px; color: #64748b; border-top: 1px solid #e2e8f0; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>CIRCA+ &bull; RED DE COLEGIOS CATÓLICOS</h1>
                    <p>Supervisión y Dirección Institucional</p>
                </div>
                <div class="content">
                    <span class="badge">📊 Reporte Consolidado Adjunto</span>
                    <p>Estimado(a) Director(a) <strong>{recipient_name}</strong>,</p>
                    <p>Adjunto a este mensaje encontrará el consolidado general oficial de asistencia de todos los alumnos de la institución, ordenado cronológicamente por grados y secciones.</p>
                    
                    <div class="card">
                        <div class="card-item"><strong>🏫 Colegio:</strong> {school_name}</div>
                        <div class="card-item"><strong>📅 Fecha de Control:</strong> {date_str}</div>
                        <div class="card-item"><strong>👥 Total Alumnos en Nómina:</strong> {total_students} estudiantes</div>
                        <div class="card-item"><strong>📑 Formato:</strong> Archivo Microsoft Excel Nativo (.xlsx)</div>
                        <div class="card-item"><strong>📁 Archivo:</strong> {attachment_filename}</div>
                    </div>

                    <p style="font-size: 13px; color: #64748b; line-height: 1.5;">
                        El archivo Excel adjunto incluye el ordenamiento institucional por Inicial, Primaria y Secundaria (secciones A, B y C), códigos de estudiante, DNI, nombres, estado y hora exacta de registro por escaneo QR.
                    </p>
                </div>
                <div class="footer">
                    Sistema de Gestión Escolar CIRCA+ &bull; Despacho Directivo
                </div>
            </div>
        </body>
        </html>
        """
        msg.attach(MIMEText(html_body, 'html', 'utf-8'))

        safe_filename = attachment_filename.replace('°', 'to').replace(' ', '_')

        part = MIMEBase('application', 'vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        part.set_payload(attachment_bytes)
        encoders.encode_base64(part)
        part.add_header('Content-Disposition', 'attachment', filename=safe_filename)
        part.set_param('name', safe_filename)
        msg.attach(part)

        server = smtplib.SMTP(Config.MAIL_SERVER, Config.MAIL_PORT, timeout=12)
        if Config.MAIL_USE_TLS:
            server.starttls()
        server.login(Config.MAIL_USERNAME, Config.MAIL_PASSWORD)
        server.sendmail(Config.MAIL_USERNAME, [to_email.strip()], msg.as_string())
        server.quit()

        return True, None
    except Exception as e:
        return False, str(e)
