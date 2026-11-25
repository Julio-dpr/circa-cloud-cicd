import xml.etree.ElementTree as ET

def generate_drawio():
    xml_content = """<?xml version="1.0" encoding="UTF-8"?>
<mxfile host="app.diagrams.net" agent="CIRCA+ Assistant" version="24.7.5">
  <diagram name="Casos de Uso del Sistema CIRCA+" id="circa-system-usecases">
    <mxGraphModel dx="1600" dy="1200" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="1650" pageHeight="1300" background="#FFFFFF" math="0" shadow="0">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />

        <!-- TITULO PRINCIPAL -->
        <mxCell id="title_main" value="&lt;b&gt;&lt;font style=&quot;font-size: 22px; color: #1E3A8A;&quot;&gt;4.2.1 DIAGRAMA DE CASOS DE USO DEL SISTEMA — CIRCA+&lt;/font&gt;&lt;/b&gt;&lt;br&gt;&lt;font style=&quot;font-size: 13px; color: #475569;&quot;&gt;Sistema Integral de Gestión Educativa, Asistencia QR, Billetera Escolar y Admisión Digital — Red CIRCA (Alto Selva Alegre, Arequipa)&lt;/font&gt;" style="text;html=1;align=center;verticalAlign=middle;whiteSpace=wrap;rounded=0;" vertex="1" parent="1">
          <mxGeometry x="380" y="20" width="880" height="50" as="geometry" />
        </mxCell>

        <!-- CONTENEDOR DEL SISTEMA -->
        <mxCell id="system_boundary" value="&lt;b style=&quot;font-size: 15px; color: #1E3A8A;&quot;&gt;Sistema Web CIRCA+&lt;/b&gt;" style="rounded=1;whiteSpace=wrap;html=1;dashed=1;dashPattern=8 8;strokeWidth=2;fillColor=#FAFAFA;strokeColor=#1E3A8A;verticalAlign=top;align=left;spacingLeft=25;spacingTop=15;" vertex="1" parent="1">
          <mxGeometry x="270" y="80" width="1100" height="1140" as="geometry" />
        </mxCell>

        <!-- ============================================== -->
        <!-- MODULO 1: PUBLICO Y FAMILIA (VERDE)            -->
        <!-- ============================================== -->
        <mxCell id="mod_publico" value="&lt;b style=&quot;color: #15803D; font-size: 13px;&quot;&gt;[ MÓDULO PÚBLICO Y FAMILIA ]&lt;/b&gt;" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#F0FDF4;strokeColor=#16A34A;strokeWidth=1.5;verticalAlign=top;align=left;spacingLeft=15;spacingTop=10;" vertex="1" parent="system_boundary">
          <mxGeometry x="30" y="50" width="500" height="490" as="geometry" />
        </mxCell>

        <mxCell id="uc01" value="&lt;b&gt;UC01&lt;/b&gt;&lt;br&gt;Consultar Colegios y&lt;br&gt;Vacantes en Tiempo Real" style="ellipse;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#16A34A;strokeWidth=1.5;fontSize=11;fontColor=#0F172A;" vertex="1" parent="mod_publico">
          <mxGeometry x="30" y="40" width="180" height="60" as="geometry" />
        </mxCell>

        <mxCell id="uc02" value="&lt;b&gt;UC02&lt;/b&gt;&lt;br&gt;Registrar Postulación /&lt;br&gt;Matrícula en Línea" style="ellipse;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#16A34A;strokeWidth=1.5;fontSize=11;fontColor=#0F172A;" vertex="1" parent="mod_publico">
          <mxGeometry x="30" y="125" width="180" height="60" as="geometry" />
        </mxCell>

        <mxCell id="uc03" value="&lt;b&gt;UC03&lt;/b&gt;&lt;br&gt;Generar Ficha Oficial y&lt;br&gt;Ticket con Código QR" style="ellipse;whiteSpace=wrap;html=1;fillColor=#FEF3C7;strokeColor=#D97706;strokeWidth=1.8;fontSize=11;fontColor=#92400E;" vertex="1" parent="mod_publico">
          <mxGeometry x="290" y="170" width="180" height="65" as="geometry" />
        </mxCell>

        <mxCell id="uc04" value="&lt;b&gt;UC04&lt;/b&gt;&lt;br&gt;Consultar Estado de&lt;br&gt;Postulación (DNI/Código)" style="ellipse;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#16A34A;strokeWidth=1.5;fontSize=11;fontColor=#0F172A;" vertex="1" parent="mod_publico">
          <mxGeometry x="30" y="210" width="180" height="60" as="geometry" />
        </mxCell>

        <mxCell id="uc05" value="&lt;b&gt;UC05&lt;/b&gt;&lt;br&gt;Registrar y Vincular Hijos&lt;br&gt;(Portal Familia)" style="ellipse;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#16A34A;strokeWidth=1.5;fontSize=11;fontColor=#0F172A;" vertex="1" parent="mod_publico">
          <mxGeometry x="30" y="295" width="180" height="55" as="geometry" />
        </mxCell>

        <mxCell id="uc06" value="&lt;b&gt;UC06&lt;/b&gt;&lt;br&gt;Generar y Descargar&lt;br&gt;Carnet QR Escolar" style="ellipse;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#16A34A;strokeWidth=1.5;fontSize=11;fontColor=#0F172A;" vertex="1" parent="mod_publico">
          <mxGeometry x="290" y="295" width="180" height="55" as="geometry" />
        </mxCell>

        <mxCell id="uc07" value="&lt;b&gt;UC07&lt;/b&gt;&lt;br&gt;Solicitar Recarga de&lt;br&gt;Billetera Escolar (Yape)" style="ellipse;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#16A34A;strokeWidth=1.5;fontSize=11;fontColor=#0F172A;" vertex="1" parent="mod_publico">
          <mxGeometry x="30" y="380" width="180" height="60" as="geometry" />
        </mxCell>

        <mxCell id="uc08" value="&lt;b&gt;UC08&lt;/b&gt;&lt;br&gt;Consultar Saldos y&lt;br&gt;Movimientos (Soles/Coins)" style="ellipse;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#16A34A;strokeWidth=1.5;fontSize=11;fontColor=#0F172A;" vertex="1" parent="mod_publico">
          <mxGeometry x="290" y="380" width="180" height="60" as="geometry" />
        </mxCell>

        <!-- ============================================== -->
        <!-- MODULO 2: DOCENTE Y CONTROL DE AULA (TEAL)     -->
        <!-- ============================================== -->
        <mxCell id="mod_docente" value="&lt;b style=&quot;color: #0D9488; font-size: 13px;&quot;&gt;[ MÓDULO DOCENTE Y CONTROL DE AULA ]&lt;/b&gt;" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#F0FDFA;strokeColor=#0D9488;strokeWidth=1.5;verticalAlign=top;align=left;spacingLeft=15;spacingTop=10;" vertex="1" parent="system_boundary">
          <mxGeometry x="30" y="565" width="500" height="540" as="geometry" />
        </mxCell>

        <mxCell id="uc09" value="&lt;b&gt;UC09&lt;/b&gt;&lt;br&gt;Escanear Carnet QR y&lt;br&gt;Registrar Asistencia" style="ellipse;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#0D9488;strokeWidth=1.8;fontSize=11;fontColor=#0F172A;" vertex="1" parent="mod_docente">
          <mxGeometry x="30" y="45" width="180" height="65" as="geometry" />
        </mxCell>

        <mxCell id="uc10" value="&lt;b&gt;UC10&lt;/b&gt;&lt;br&gt;Controlar Asistencia&lt;br&gt;Manual por Aula" style="ellipse;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#0D9488;strokeWidth=1.5;fontSize=11;fontColor=#0F172A;" vertex="1" parent="mod_docente">
          <mxGeometry x="30" y="145" width="180" height="55" as="geometry" />
        </mxCell>

        <mxCell id="uc11" value="&lt;b&gt;UC11&lt;/b&gt;&lt;br&gt;Premiar Participación&lt;br&gt;en Clase (CIRCA Coins)" style="ellipse;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#0D9488;strokeWidth=1.5;fontSize=11;fontColor=#0F172A;" vertex="1" parent="mod_docente">
          <mxGeometry x="30" y="235" width="180" height="60" as="geometry" />
        </mxCell>

        <mxCell id="uc12" value="&lt;b&gt;UC12&lt;/b&gt;&lt;br&gt;Premiar Desempeño en&lt;br&gt;Talleres Escolares" style="ellipse;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#0D9488;strokeWidth=1.5;fontSize=11;fontColor=#0F172A;" vertex="1" parent="mod_docente">
          <mxGeometry x="30" y="330" width="180" height="55" as="geometry" />
        </mxCell>

        <mxCell id="uc13" value="&lt;b&gt;UC13&lt;/b&gt;&lt;br&gt;Consultar Lista de Alumnos&lt;br&gt;y Saldo del Aula" style="ellipse;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#0D9488;strokeWidth=1.5;fontSize=11;fontColor=#0F172A;" vertex="1" parent="mod_docente">
          <mxGeometry x="30" y="420" width="180" height="60" as="geometry" />
        </mxCell>

        <mxCell id="uc24" value="&lt;b&gt;UC24&lt;/b&gt;&lt;br&gt;Evaluar Puntualidad y&lt;br&gt;Horario de Corte" style="ellipse;whiteSpace=wrap;html=1;fillColor=#F1F5F9;strokeColor=#64748B;strokeWidth=1.5;fontSize=11;fontColor=#334155;" vertex="1" parent="mod_docente">
          <mxGeometry x="290" y="35" width="180" height="55" as="geometry" />
        </mxCell>

        <mxCell id="uc25" value="&lt;b&gt;UC25&lt;/b&gt;&lt;br&gt;Acreditar CIRCA Coins&lt;br&gt;por Puntualidad" style="ellipse;whiteSpace=wrap;html=1;fillColor=#FEF3C7;strokeColor=#D97706;strokeWidth=1.5;fontSize=11;fontColor=#92400E;" vertex="1" parent="mod_docente">
          <mxGeometry x="290" y="105" width="180" height="55" as="geometry" />
        </mxCell>

        <!-- ============================================== -->
        <!-- MODULO 3: DIRECTIVO Y CONTROL ESCOLAR (AZUL)   -->
        <!-- ============================================== -->
        <mxCell id="mod_directivo" value="&lt;b style=&quot;color: #1E3A8A; font-size: 13px;&quot;&gt;[ MÓDULO DIRECTIVO Y CONTROL ESCOLAR ]&lt;/b&gt;" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#EFF6FF;strokeColor=#2563EB;strokeWidth=1.5;verticalAlign=top;align=left;spacingLeft=15;spacingTop=10;" vertex="1" parent="system_boundary">
          <mxGeometry x="570" y="50" width="500" height="490" as="geometry" />
        </mxCell>

        <mxCell id="uc14" value="&lt;b&gt;UC14&lt;/b&gt;&lt;br&gt;Visualizar Panel Directivo&lt;br&gt;y Métricas de Aforo" style="ellipse;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#2563EB;strokeWidth=1.5;fontSize=11;fontColor=#0F172A;" vertex="1" parent="mod_directivo">
          <mxGeometry x="290" y="45" width="180" height="60" as="geometry" />
        </mxCell>

        <mxCell id="uc15" value="&lt;b&gt;UC15&lt;/b&gt;&lt;br&gt;Gestionar y Actualizar&lt;br&gt;Estado de Postulaciones" style="ellipse;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#2563EB;strokeWidth=1.5;fontSize=11;fontColor=#0F172A;" vertex="1" parent="mod_directivo">
          <mxGeometry x="290" y="150" width="180" height="65" as="geometry" />
        </mxCell>

        <mxCell id="uc16" value="&lt;b&gt;UC16&lt;/b&gt;&lt;br&gt;Administrar Cupo de&lt;br&gt;Vacantes por Grado" style="ellipse;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#2563EB;strokeWidth=1.5;fontSize=11;fontColor=#0F172A;" vertex="1" parent="mod_directivo">
          <mxGeometry x="290" y="260" width="180" height="60" as="geometry" />
        </mxCell>

        <mxCell id="uc17" value="&lt;b&gt;UC17&lt;/b&gt;&lt;br&gt;Publicar Circulares y&lt;br&gt;Avisos Oficiales" style="ellipse;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#2563EB;strokeWidth=1.5;fontSize=11;fontColor=#0F172A;" vertex="1" parent="mod_directivo">
          <mxGeometry x="290" y="370" width="180" height="60" as="geometry" />
        </mxCell>

        <!-- ============================================== -->
        <!-- MODULO 4: TESORERIA Y SEGURIDAD (MORADO)       -->
        <!-- ============================================== -->
        <mxCell id="mod_admin" value="&lt;b style=&quot;color: #7C3AED; font-size: 13px;&quot;&gt;[ SEGURIDAD, TESORERÍA Y CONFIGURACIÓN ]&lt;/b&gt;" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#FAF5FF;strokeColor=#9333EA;strokeWidth=1.5;verticalAlign=top;align=left;spacingLeft=15;spacingTop=10;" vertex="1" parent="system_boundary">
          <mxGeometry x="570" y="565" width="500" height="540" as="geometry" />
        </mxCell>

        <mxCell id="uc18" value="&lt;b&gt;UC18&lt;/b&gt;&lt;br&gt;Iniciar Sesión /&lt;br&gt;Autenticar Usuario" style="ellipse;whiteSpace=wrap;html=1;fillColor=#FEF3C7;strokeColor=#D97706;strokeWidth=1.8;fontSize=11;fontColor=#92400E;" vertex="1" parent="mod_admin">
          <mxGeometry x="40" y="45" width="180" height="60" as="geometry" />
        </mxCell>

        <mxCell id="uc19" value="&lt;b&gt;UC19&lt;/b&gt;&lt;br&gt;Aprobar / Rechazar&lt;br&gt;Recargas Yape" style="ellipse;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#9333EA;strokeWidth=1.5;fontSize=11;fontColor=#0F172A;" vertex="1" parent="mod_admin">
          <mxGeometry x="290" y="145" width="180" height="60" as="geometry" />
        </mxCell>

        <mxCell id="uc20" value="&lt;b&gt;UC20&lt;/b&gt;&lt;br&gt;Gestionar Usuarios, Roles&lt;br&gt;y Aulas Asignadas (CRUD)" style="ellipse;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#9333EA;strokeWidth=1.5;fontSize=11;fontColor=#0F172A;" vertex="1" parent="mod_admin">
          <mxGeometry x="290" y="240" width="180" height="65" as="geometry" />
        </mxCell>

        <mxCell id="uc21" value="&lt;b&gt;UC21&lt;/b&gt;&lt;br&gt;Configurar Reglas Coins&lt;br&gt;y Parámetros Yape" style="ellipse;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#9333EA;strokeWidth=1.5;fontSize=11;fontColor=#0F172A;" vertex="1" parent="mod_admin">
          <mxGeometry x="290" y="340" width="180" height="60" as="geometry" />
        </mxCell>

        <mxCell id="uc22" value="&lt;b&gt;UC22&lt;/b&gt;&lt;br&gt;Consultar Bitácora&lt;br&gt;de Auditoría Inmutable" style="ellipse;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#9333EA;strokeWidth=1.5;fontSize=11;fontColor=#0F172A;" vertex="1" parent="mod_admin">
          <mxGeometry x="290" y="435" width="180" height="60" as="geometry" />
        </mxCell>

        <mxCell id="uc23" value="&lt;b&gt;UC23&lt;/b&gt;&lt;br&gt;Cerrar Sesión Activa" style="ellipse;whiteSpace=wrap;html=1;fillColor=#FEE2E2;strokeColor=#DC2626;strokeWidth=1.5;fontSize=11;fontColor=#991B1B;" vertex="1" parent="mod_admin">
          <mxGeometry x="40" y="150" width="160" height="50" as="geometry" />
        </mxCell>

        <!-- ============================================== -->
        <!-- ACTORES                                        -->
        <!-- ============================================== -->

        <!-- ACTOR 1: PADRE DE FAMILIA -->
        <mxCell id="actor_padre" value="&lt;b&gt;Padre de Familia /&lt;br&gt;Apoderado&lt;/b&gt;&lt;br&gt;&lt;font style=&quot;font-size: 10px; color: #15803D;&quot;&gt;(Usuario Externo)&lt;/font&gt;" style="shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;outlineConnect=0;fillColor=#FFFFFF;strokeColor=#15803D;strokeWidth=2;fontSize=12;" vertex="1" parent="1">
          <mxGeometry x="90" y="240" width="55" height="100" as="geometry" />
        </mxCell>

        <!-- ACTOR 2: DOCENTE DE AULA -->
        <mxCell id="actor_docente" value="&lt;b&gt;Docente de Aula /&lt;br&gt;Profesor&lt;/b&gt;&lt;br&gt;&lt;font style=&quot;font-size: 10px; color: #0D9488;&quot;&gt;(Usuario Interno)&lt;/font&gt;" style="shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;outlineConnect=0;fillColor=#FFFFFF;strokeColor=#0D9488;strokeWidth=2;fontSize=12;" vertex="1" parent="1">
          <mxGeometry x="90" y="780" width="55" height="100" as="geometry" />
        </mxCell>

        <!-- ACTOR 3: DIRECTOR -->
        <mxCell id="actor_director" value="&lt;b&gt;Director de I.E. /&lt;br&gt;Personal Directivo&lt;/b&gt;&lt;br&gt;&lt;font style=&quot;font-size: 10px; color: #1E3A8A;&quot;&gt;(Gestión Directiva)&lt;/font&gt;" style="shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;outlineConnect=0;fillColor=#FFFFFF;strokeColor=#1E3A8A;strokeWidth=2;fontSize=12;" vertex="1" parent="1">
          <mxGeometry x="1470" y="240" width="55" height="100" as="geometry" />
        </mxCell>

        <!-- ACTOR 4: ADMINISTRADOR -->
        <mxCell id="actor_admin" value="&lt;b&gt;Administrador General /&lt;br&gt;Tesorería CIRCA&lt;/b&gt;&lt;br&gt;&lt;font style=&quot;font-size: 10px; color: #7C3AED;&quot;&gt;(Soporte TI / Finanzas)&lt;/font&gt;" style="shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;outlineConnect=0;fillColor=#FFFFFF;strokeColor=#7C3AED;strokeWidth=2;fontSize=12;" vertex="1" parent="1">
          <mxGeometry x="1470" y="800" width="55" height="100" as="geometry" />
        </mxCell>

        <!-- ACTOR 5: SISTEMA AUTOMATICO -->
        <mxCell id="actor_sistema" value="&lt;b&gt;Sistema CIRCA+&lt;/b&gt;&lt;br&gt;&lt;font style=&quot;font-size: 10px; color: #475569;&quot;&gt;(Servicio Automático)&lt;/font&gt;" style="shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;outlineConnect=0;fillColor=#FFFFFF;strokeColor=#475569;strokeWidth=2;fontSize=12;" vertex="1" parent="1">
          <mxGeometry x="780" y="1235" width="50" height="90" as="geometry" />
        </mxCell>

        <!-- ============================================== -->
        <!-- CONECTORES: PADRE DE FAMILIA                   -->
        <!-- ============================================== -->
        <mxCell id="edge_p_uc01" style="edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;entryX=0;entryY=0.5;entryDx=0;entryDy=0;strokeColor=#16A34A;strokeWidth=1.5;" edge="1" parent="1" source="actor_padre" target="uc01">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>
        <mxCell id="edge_p_uc02" style="edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;entryX=0;entryY=0.5;entryDx=0;entryDy=0;strokeColor=#16A34A;strokeWidth=1.5;" edge="1" parent="1" source="actor_padre" target="uc02">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>
        <mxCell id="edge_p_uc04" style="edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;entryX=0;entryY=0.5;entryDx=0;entryDy=0;strokeColor=#16A34A;strokeWidth=1.5;" edge="1" parent="1" source="actor_padre" target="uc04">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>
        <mxCell id="edge_p_uc05" style="edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;entryX=0;entryY=0.5;entryDx=0;entryDy=0;strokeColor=#16A34A;strokeWidth=1.5;" edge="1" parent="1" source="actor_padre" target="uc05">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>
        <mxCell id="edge_p_uc06" style="edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;entryX=0;entryY=0.5;entryDx=0;entryDy=0;strokeColor=#16A34A;strokeWidth=1.5;" edge="1" parent="1" source="actor_padre" target="uc06">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>
        <mxCell id="edge_p_uc07" style="edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;entryX=0;entryY=0.5;entryDx=0;entryDy=0;strokeColor=#16A34A;strokeWidth=1.5;" edge="1" parent="1" source="actor_padre" target="uc07">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>
        <mxCell id="edge_p_uc08" style="edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;entryX=0;entryY=0.5;entryDx=0;entryDy=0;strokeColor=#16A34A;strokeWidth=1.5;" edge="1" parent="1" source="actor_padre" target="uc08">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>

        <!-- INCLUDES & EXTENDS EN FAMILIA -->
        <mxCell id="rel_inc_uc02_uc03" value="&amp;laquo;include&amp;raquo;" style="edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;dashed=1;strokeColor=#D97706;strokeWidth=1.5;fontSize=10;fontColor=#D97706;" edge="1" parent="1" source="uc02" target="uc03">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>
        <mxCell id="rel_ext_uc04_uc03" value="&amp;laquo;extend&amp;raquo;" style="edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;dashed=1;strokeColor=#10B981;strokeWidth=1.5;fontSize=10;fontColor=#059669;" edge="1" parent="1" source="uc04" target="uc03">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>

        <!-- ============================================== -->
        <!-- CONECTORES: DOCENTE / PROFESOR                 -->
        <!-- ============================================== -->
        <mxCell id="edge_d_uc09" style="edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;entryX=0;entryY=0.5;entryDx=0;entryDy=0;strokeColor=#0D9488;strokeWidth=1.5;" edge="1" parent="1" source="actor_docente" target="uc09">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>
        <mxCell id="edge_d_uc10" style="edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;entryX=0;entryY=0.5;entryDx=0;entryDy=0;strokeColor=#0D9488;strokeWidth=1.5;" edge="1" parent="1" source="actor_docente" target="uc10">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>
        <mxCell id="edge_d_uc11" style="edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;entryX=0;entryY=0.5;entryDx=0;entryDy=0;strokeColor=#0D9488;strokeWidth=1.5;" edge="1" parent="1" source="actor_docente" target="uc11">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>
        <mxCell id="edge_d_uc12" style="edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;entryX=0;entryY=0.5;entryDx=0;entryDy=0;strokeColor=#0D9488;strokeWidth=1.5;" edge="1" parent="1" source="actor_docente" target="uc12">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>
        <mxCell id="edge_d_uc13" style="edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;entryX=0;entryY=0.5;entryDx=0;entryDy=0;strokeColor=#0D9488;strokeWidth=1.5;" edge="1" parent="1" source="actor_docente" target="uc13">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>

        <!-- INCLUDES DE ASISTENCIA QR -->
        <mxCell id="rel_inc_uc09_uc24" value="&amp;laquo;include&amp;raquo;" style="edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;dashed=1;strokeColor=#64748B;strokeWidth=1.5;fontSize=10;fontColor=#475569;" edge="1" parent="1" source="uc09" target="uc24">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>
        <mxCell id="rel_inc_uc09_uc25" value="&amp;laquo;include&amp;raquo;" style="edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;dashed=1;strokeColor=#D97706;strokeWidth=1.5;fontSize=10;fontColor=#D97706;" edge="1" parent="1" source="uc09" target="uc25">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>

        <!-- ============================================== -->
        <!-- CONECTORES: DIRECTOR                           -->
        <!-- ============================================== -->
        <mxCell id="edge_dir_uc14" style="edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;entryX=1;entryY=0.5;entryDx=0;entryDy=0;strokeColor=#2563EB;strokeWidth=1.5;" edge="1" parent="1" source="actor_director" target="uc14">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>
        <mxCell id="edge_dir_uc15" style="edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;entryX=1;entryY=0.5;entryDx=0;entryDy=0;strokeColor=#2563EB;strokeWidth=1.5;" edge="1" parent="1" source="actor_director" target="uc15">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>
        <mxCell id="edge_dir_uc16" style="edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;entryX=1;entryY=0.5;entryDx=0;entryDy=0;strokeColor=#2563EB;strokeWidth=1.5;" edge="1" parent="1" source="actor_director" target="uc16">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>
        <mxCell id="edge_dir_uc17" style="edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;entryX=1;entryY=0.5;entryDx=0;entryDy=0;strokeColor=#2563EB;strokeWidth=1.5;" edge="1" parent="1" source="actor_director" target="uc17">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>

        <!-- ============================================== -->
        <!-- CONECTORES: ADMINISTRADOR                      -->
        <!-- ============================================== -->
        <mxCell id="edge_adm_uc19" style="edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;entryX=1;entryY=0.5;entryDx=0;entryDy=0;strokeColor=#9333EA;strokeWidth=1.5;" edge="1" parent="1" source="actor_admin" target="uc19">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>
        <mxCell id="edge_adm_uc20" style="edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;entryX=1;entryY=0.5;entryDx=0;entryDy=0;strokeColor=#9333EA;strokeWidth=1.5;" edge="1" parent="1" source="actor_admin" target="uc20">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>
        <mxCell id="edge_adm_uc21" style="edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;entryX=1;entryY=0.5;entryDx=0;entryDy=0;strokeColor=#9333EA;strokeWidth=1.5;" edge="1" parent="1" source="actor_admin" target="uc21">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>
        <mxCell id="edge_adm_uc22" style="edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;entryX=1;entryY=0.5;entryDx=0;entryDy=0;strokeColor=#9333EA;strokeWidth=1.5;" edge="1" parent="1" source="actor_admin" target="uc22">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>

        <!-- AUTENTICACION Y LOGOUT -->
        <mxCell id="edge_auth_doc" style="edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;dashed=1;strokeColor=#D97706;strokeWidth=1.2;" edge="1" parent="1" source="actor_docente" target="uc18">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>
        <mxCell id="edge_auth_dir" style="edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;dashed=1;strokeColor=#D97706;strokeWidth=1.2;" edge="1" parent="1" source="actor_director" target="uc18">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>
        <mxCell id="edge_auth_adm" style="edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;dashed=1;strokeColor=#D97706;strokeWidth=1.2;" edge="1" parent="1" source="actor_admin" target="uc18">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>
        <mxCell id="rel_ext_uc23_uc18" value="&amp;laquo;extend&amp;raquo;" style="edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;dashed=1;strokeColor=#DC2626;strokeWidth=1.2;fontSize=10;fontColor=#DC2626;" edge="1" parent="1" source="uc23" target="uc18">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>

        <!-- CONECTORES SISTEMA AUTOMATICO -->
        <mxCell id="edge_sis_uc03" style="edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;dashed=1;strokeColor=#475569;strokeWidth=1.5;" edge="1" parent="1" source="actor_sistema" target="uc03">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>
        <mxCell id="edge_sis_uc24" style="edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;dashed=1;strokeColor=#475569;strokeWidth=1.5;" edge="1" parent="1" source="actor_sistema" target="uc24">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>
        <mxCell id="edge_sis_uc25" style="edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;dashed=1;strokeColor=#475569;strokeWidth=1.5;" edge="1" parent="1" source="actor_sistema" target="uc25">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>

      </root>
    </mxGraphModel>
  </diagram>
</mxfile>"""
    
    out_path = r"C:\Users\Usuario\Desktop\CIRCA+\CIRCA+\docs_assets\Diagrama_Casos_Uso_Sistema.drawio"
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(xml_content.strip())
    print(f"Draw.io XML successfully saved to {out_path}")

if __name__ == "__main__":
    generate_drawio()

