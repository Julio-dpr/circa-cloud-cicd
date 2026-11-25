"""
Script de diagnóstico y prueba de la integración de Supabase en CIRCA+.
Ejecutar con: python test_supabase.py
"""
import sys

# Asegurar encoding UTF-8 en consola Windows
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

from config import Config
from models.supabase_client import get_supabase, check_supabase_health

def run_diagnostics():
    print("=" * 60)
    print("DIAGNOSTICO DE INTEGRACION SUPABASE — CIRCA+")
    print("=" * 60)
    print(f"Proyecto Supabase ID : {Config.SUPABASE_PROJECT_ID}")
    print(f"Supabase URL         : {Config.SUPABASE_URL}")
    print(f"USE_SUPABASE Flag    : {Config.USE_SUPABASE}")
    print(f"Anon Key configurada : {'SI (Longitud: ' + str(len(Config.SUPABASE_KEY)) + ')' if Config.SUPABASE_KEY else 'NO'}")
    print("-" * 60)

    print("1. Inicializando cliente Supabase...")
    try:
        supabase = get_supabase()
        if supabase:
            print("   [OK] Cliente Supabase inicializado correctamente.")
        else:
            print("   [ERROR] No se pudo inicializar el cliente.")
            return
    except Exception as e:
        print(f"   [ERROR]: {e}")
        return

    print("\n2. Verificando estado de las tablas en Supabase:")
    tables = ['schools', 'admissions', 'users', 'attendance', 'announcements']
    tables_found = 0

    for table in tables:
        try:
            res = supabase.table(table).select('id').limit(1).execute()
            count = len(res.data) if res.data is not None else 0
            print(f"   [OK] Tabla '{table}': ACTIVA (conectada)")
            tables_found += 1
        except Exception as e:
            msg = str(e)
            if 'PGRST205' in msg or 'Could not find the table' in msg:
                print(f"   [PENDIENTE] Tabla '{table}': No creada aun en Supabase")
            elif '401' in msg or 'JWT' in msg:
                print(f"   [ERROR] Tabla '{table}': Error de autenticacion (revisar anon key)")
            else:
                print(f"   [ALERTA] Tabla '{table}': {msg}")

    print("\n3. Estado global de la conexion:")
    health = check_supabase_health(force=True)
    if health:
        print("   [ACTIVO] CONEXION TOTALMENTE OPERATIVA CON SUPABASE CLOUD")
        print("   La aplicacion esta leyendo y escribiendo directamente en Supabase.")
    else:
        print("   [MODO SEGURO] MODO DE CONTINGENCIA LOCAL (SQLite) ACTIVO")
        print("   Las tablas deben crearse en Supabase para sincronizar en la nube.")
        print("\n   PASOS PARA COMPLETAR LA ACTIVACION EN 1 MINUTO:")
        print("   1. Abre el panel de Supabase: https://supabase.com/dashboard/project/jrzdnhyfekqalygywsxg")
        print("   2. Haz clic en la seccion 'SQL Editor' (icono de consola SQL en la barra lateral).")
        print("   3. Copia el contenido del archivo generado: database/supabase_schema.sql")
        print("   4. Pegalo en el editor y haz clic en 'RUN'.")
        print("   5. Vuelve a ejecutar: python test_supabase.py")
    print("=" * 60)

if __name__ == '__main__':
    run_diagnostics()
