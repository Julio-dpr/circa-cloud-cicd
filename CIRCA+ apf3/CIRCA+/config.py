import os
from dotenv import load_dotenv

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
# Cargar variables de entorno desde .env
load_dotenv(os.path.join(BASE_DIR, '.env'))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'circa-arequipa-2026-secret-key-pozzo'
    if os.environ.get('VERCEL'):
        DATABASE = '/tmp/circa.db'
    else:
        DATABASE = os.path.join(BASE_DIR, 'database', 'circa.db')
    SCHEMA_PATH = os.path.join(BASE_DIR, 'database', 'schema.sql')
    SUPABASE_SCHEMA_PATH = os.path.join(BASE_DIR, 'database', 'supabase_schema.sql')
    DEBUG = True
    TEMPLATES_AUTO_RELOAD = True

    # Integración Supabase
    SUPABASE_URL = os.environ.get('SUPABASE_URL') or 'https://jrzdnhyfekqalygywsxg.supabase.co'
    SUPABASE_KEY = os.environ.get('SUPABASE_KEY') or 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImpyemRuaHlmZWtxYWx5Z3l3c3hnIiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTMyMzg1NDAsImV4cCI6MjEwODgxNDU0MH0.Lar8ayqknO3DhHYp05GxB7SkBQjz9JVSOLLNzRtw8uE'
    SUPABASE_PROJECT_ID = os.environ.get('SUPABASE_PROJECT_ID') or 'jrzdnhyfekqalygywsxg'
    USE_SUPABASE = os.environ.get('USE_SUPABASE', 'true').lower() in ('true', '1', 'yes')

    # Configuración de Correo Electrónico (Gmail SMTP)
    MAIL_SERVER = os.environ.get('MAIL_SERVER', 'smtp.gmail.com')
    MAIL_PORT = int(os.environ.get('MAIL_PORT', 587))
    MAIL_USE_TLS = os.environ.get('MAIL_USE_TLS', 'true').lower() in ('true', '1', 'yes')
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME', '')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD', '')
