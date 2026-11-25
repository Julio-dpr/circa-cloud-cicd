import os
import time
from config import Config
from supabase import create_client, Client

_supabase_client = None
_last_health_check = 0
_cached_available = None

class RowDict(dict):
    """
    Diccionario compatible con acceso por atributo (obj.prop) y por clave (obj['prop']),
    emulando el comportamiento de sqlite3.Row y adaptado para Supabase.
    """
    def __getattr__(self, key):
        try:
            return self[key]
        except KeyError:
            return None

    def __setattr__(self, key, value):
        self[key] = value

def get_supabase() -> Client:
    """Retorna la instancia singleton del cliente Supabase."""
    global _supabase_client
    if _supabase_client is None:
        url = Config.SUPABASE_URL
        key = Config.SUPABASE_KEY
        if url and key:
            _supabase_client = create_client(url, key)
    return _supabase_client

def check_supabase_health(force=False) -> bool:
    """
    Verifica si Supabase está activo, accesible y con las tablas creadas.
    Cachea el resultado para no saturar con llamadas de red en cada request.
    """
    global _last_health_check, _cached_available
    now = time.time()
    cache_ttl = 30 if _cached_available is True else 5
    if not force and _cached_available is not None and (now - _last_health_check) < cache_ttl:
        return _cached_available

    _last_health_check = now
    if not getattr(Config, 'USE_SUPABASE', True):
        _cached_available = False
        return False

    client = get_supabase()
    if not client:
        _cached_available = False
        return False

    try:
        # Intenta una consulta rápida a la tabla schools
        res = client.table('schools').select('id').limit(1).execute()
        _cached_available = True
        return True
    except Exception as e:
        _cached_available = False
        return False

def to_row_dict(data):
    """Convierte un dict a RowDict o None si es None."""
    if data is None:
        return None
    return RowDict(data)

def to_row_list(data_list):
    """Convierte una lista de dicts a lista de RowDicts."""
    if not data_list:
        return []
    return [RowDict(item) for item in data_list]
