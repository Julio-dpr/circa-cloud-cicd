import sys
from app import create_app

app = create_app()

if __name__ == '__main__':
    print("=" * 65)
    print("  INICIANDO SISTEMA CIRCA+ (Alto Selva Alegre, Arequipa)")
    print("  Arquitectura: MVC en Python (Flask + SQLite)")
    print(f"  Servidor local: http://127.0.0.1:5050")
    print(f"  En red local (mismo WiFi): http://192.168.15.80:5050")
    print("=" * 65)
    app.run(host='0.0.0.0', port=5050, debug=True)

