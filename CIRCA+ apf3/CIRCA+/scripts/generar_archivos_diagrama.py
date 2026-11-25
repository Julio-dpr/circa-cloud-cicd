import xml.etree.ElementTree as ET
import os

puml_content = """@startuml
skinparam handwritten false
skinparam monochrome false
skinparam packageStyle rectangle
skinparam shadowing false
skinparam defaultFontName "Segoe UI", Arial, sans-serif
skinparam defaultFontSize 11
skinparam roundCorner 10

' Paleta de colores institucional CIRCA+
!define COLOR_PADRE #15803D
!define COLOR_DOCENTE #0D9488
!define COLOR_DIRECTOR #1E3A8A
!define COLOR_ADMIN #7C3AED
!define COLOR_SISTEMA #475569

skinparam actor {
    BackgroundColor white
    BorderColor COLOR_PADRE
}

skinparam usecase {
    BackgroundColor white
    BorderColor #1E3A8A
    ArrowColor #334155
    ActorBorderColor COLOR_PADRE
}

title <size:17><b>4.2.1 DIAGRAMA DE CASOS DE USO DEL SISTEMA — CIRCA+</b></size>\\n<size:11>Sistema Integral de Gestión Educativa, Asistencia QR, Billetera Escolar y Admisión Digital (Red CIRCA ASA)</size>\\n

left to right direction

' --- ACTORES DEL SISTEMA ---
actor "Padre de Familia /\\nApoderado" as Padre <<Externo>> COLOR_PADRE
actor "Docente de Aula /\\nProfesor" as Docente <<Interno>> COLOR_DOCENTE
actor "Director de I.E. /\\nPersonal Directivo" as Director <<Interno>> COLOR_DIRECTOR
actor "Administrador /\\nTesorería CIRCA" as Admin <<Soporte TI>> COLOR_ADMIN
actor "Sistema CIRCA+\\n(Servicio Automático)" as Sistema <<Sistema>> COLOR_SISTEMA

' --- LÍMITE DEL SISTEMA ---
rectangle "Sistema Web CIRCA+" as LimiteSistema #FAFAFA;line.dashed;line:1E3A8A {

    ' 1. MÓDULO PÚBLICO Y FAMILIA
    rectangle "  <b>[ MÓDULO PÚBLICO Y FAMILIA ]</b>  " as ModFamilia #F0FDF4;line:16A34A {
        usecase "<b>UC01</b>\\nConsultar Colegios y\\nVacantes en Tiempo Real" as UC01 #FFFFFF;line:16A34A
        usecase "<b>UC02</b>\\nRegistrar Postulación /\\nMatrícula en Línea" as UC02 #FFFFFF;line:16A34A
        usecase "<b>UC03</b>\\nGenerar Ficha Oficial\\ny Ticket con QR" as UC03 #FEF3C7;line:D97706
        usecase "<b>UC04</b>\\nConsultar Estado de\\nPostulación (DNI/Código)" as UC04 #FFFFFF;line:16A34A
        usecase "<b>UC05</b>\\nRegistrar y Vincular\\nHijos (Portal Familia)" as UC05 #FFFFFF;line:16A34A
        usecase "<b>UC06</b>\\nGenerar y Descargar\\nCarnet QR Escolar" as UC06 #FFFFFF;line:16A34A
        usecase "<b>UC07</b>\\nSolicitar Recarga de\\nBilletera Escolar (Yape)" as UC07 #FFFFFF;line:16A34A
        usecase "<b>UC08</b>\\nConsultar Saldo y\\nMovimientos (Soles/Coins)" as UC08 #FFFFFF;line:16A34A
    }

    ' 2. MÓDULO DOCENTE Y CONTROL DE AULA
    rectangle "  <b>[ MÓDULO DOCENTE Y AULA ]</b>  " as ModDocente #F0FDFA;line:0D9488 {
        usecase "<b>UC09</b>\\nEscanear Carnet QR y\\nRegistrar Asistencia" as UC09 #FFFFFF;line:0D9488
        usecase "<b>UC10</b>\\nControlar Asistencia\\nManual por Aula" as UC10 #FFFFFF;line:0D9488
        usecase "<b>UC11</b>\\nPremiar Participación\\nen Clase (CIRCA Coins)" as UC11 #FFFFFF;line:0D9488
        usecase "<b>UC12</b>\\nPremiar Desempeño\\nen Talleres Escolares" as UC12 #FFFFFF;line:0D9488
        usecase "<b>UC13</b>\\nConsultar Lista de Alumnos\\ny Saldo del Aula" as UC13 #FFFFFF;line:0D9488
        usecase "<b>UC24</b>\\nEvaluar Puntualidad\\ny Horario de Corte" as UC24 #F1F5F9;line:64748B
        usecase "<b>UC25</b>\\nAcreditar CIRCA Coins\\npor Puntualidad" as UC25 #FEF3C7;line:D97706
    }

    ' 3. MÓDULO DIRECTIVO Y CONTROL ESCOLAR
    rectangle "  <b>[ MÓDULO DIRECTIVO Y CONTROL ESCOLAR ]</b>  " as ModDirectivo #EFF6FF;line:2563EB {
        usecase "<b>UC14</b>\\nVisualizar Panel Directivo\\ny Métricas de Aforo" as UC14 #FFFFFF;line:2563EB
        usecase "<b>UC15</b>\\nGestionar y Actualizar\\nEstado de Postulaciones" as UC15 #FFFFFF;line:2563EB
        usecase "<b>UC16</b>\\nAdministrar Cupo de\\nVacantes por Grado" as UC16 #FFFFFF;line:2563EB
        usecase "<b>UC17</b>\\nPublicar Circulares y\\nAvisos Oficiales" as UC17 #FFFFFF;line:2563EB
    }

    ' 4. SEGURIDAD, TESORERÍA Y CONFIGURACIÓN
    rectangle "  <b>[ SEGURIDAD, TESORERÍA Y CONFIGURACIÓN ]</b>  " as ModAdmin #FAF5FF;line:9333EA {
        usecase "<b>UC18</b>\\nIniciar Sesión /\\nAutenticar Usuario" as UC18 #FEF3C7;line:D97706
        usecase "<b>UC19</b>\\nAprobar / Rechazar\\nRecargas Yape" as UC19 #FFFFFF;line:9333EA
        usecase "<b>UC20</b>\\nGestionar Usuarios, Roles\\ny Aulas Asignadas (CRUD)" as UC20 #FFFFFF;line:9333EA
        usecase "<b>UC21</b>\\nConfigurar Reglas Coins\\ny Parámetros Yape" as UC21 #FFFFFF;line:9333EA
        usecase "<b>UC22</b>\\nConsultar Bitácora\\nde Auditoría Inmutable" as UC22 #FFFFFF;line:9333EA
        usecase "<b>UC23</b>\\nCerrar Sesión Activa" as UC23 #FEE2E2;line:DC2626
    }
}

' --- RELACIONES PADRE DE FAMILIA ---
Padre -[#15803D]-> UC01
Padre -[#15803D]-> UC02
Padre -[#15803D]-> UC04
Padre -[#15803D]-> UC05
Padre -[#15803D]-> UC06
Padre -[#15803D]-> UC07
Padre -[#15803D]-> UC08
Padre -[#D97706,dashed]-> UC18 : <<include>>

UC02 .[#D97706].> UC03 : <<include>>
UC04 .[#059669].> UC03 : <<extend>>

' --- RELACIONES DOCENTE / PROFESOR ---
Docente -[#0D9488]-> UC09
Docente -[#0D9488]-> UC10
Docente -[#0D9488]-> UC11
Docente -[#0D9488]-> UC12
Docente -[#0D9488]-> UC13
Docente -[#D97706,dashed]-> UC18 : <<include>>

UC09 .[#64748B].> UC24 : <<include>>
UC09 .[#D97706].> UC25 : <<include>>

' --- RELACIONES DIRECTOR ---
Director -[#1E3A8A]-> UC14
Director -[#1E3A8A]-> UC15
Director -[#1E3A8A]-> UC16
Director -[#1E3A8A]-> UC17
Director -[#D97706,dashed]-> UC18 : <<include>>

' --- RELACIONES ADMINISTRADOR / TESORERÍA ---
Admin -[#7C3AED]-> UC19
Admin -[#7C3AED]-> UC20
Admin -[#7C3AED]-> UC21
Admin -[#7C3AED]-> UC22
Admin -[#D97706,dashed]-> UC18 : <<include>>

UC23 .[#DC2626].> UC18 : <<extend>>

' --- RELACIONES SISTEMA AUTOMÁTICO ---
Sistema -[#475569,dashed]-> UC03
Sistema -[#475569,dashed]-> UC24
Sistema -[#475569,dashed]-> UC25

@enduml
"""

with open(r"C:\Users\Usuario\Desktop\CIRCA+\CIRCA+\docs_assets\Diagrama_Casos_Uso_Sistema.puml", "w", encoding="utf-8") as f:
    f.write(puml_content)

print("PlantUML file written successfully!")

