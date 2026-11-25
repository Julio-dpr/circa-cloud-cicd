from models.db import get_db
from models.supabase_client import get_supabase, check_supabase_health, to_row_dict, to_row_list

class AnnouncementModel:
    @staticmethod
    def get_recent(limit=10, school_id=None):
        """Obtiene los comunicados oficiales más recientes (generales y del colegio especificado)."""
        if check_supabase_health():
            try:
                from models.school import SchoolModel
                supabase = get_supabase()
                q = supabase.table('announcements').select('*')
                if school_id:
                    q = q.or_(f"school_id.is.null,school_id.eq.{school_id}")
                
                res = q.order('created_at', desc=True).limit(limit * 2).execute()
                items = res.data or []

                # Ordenar por prioridad ('Destacado' = 1, 'Urgente' = 2, otros = 3) y fecha desc
                def priority_weight(item):
                    p = item.get('priority')
                    if p == 'Destacado':
                        return (1, item.get('created_at') or '')
                    if p == 'Urgente':
                        return (2, item.get('created_at') or '')
                    return (3, item.get('created_at') or '')

                items.sort(key=priority_weight)
                items = items[:limit]

                for item in items:
                    if item.get('school_id'):
                        school = SchoolModel.get_by_id(item.get('school_id'))
                        item['school_name'] = school.name if school else None
                    else:
                        item['school_name'] = None

                return to_row_list(items)
            except Exception as e:
                print(f"[Supabase fallback en AnnouncementModel.get_recent]: {e}")

        # Fallback SQLite
        db = get_db()
        cursor = db.cursor()
        if school_id:
            cursor.execute("""
                SELECT a.*, s.name as school_name
                FROM announcements a
                LEFT JOIN schools s ON a.school_id = s.id
                WHERE a.school_id IS NULL OR a.school_id = ?
                ORDER BY 
                    CASE WHEN a.priority = 'Destacado' THEN 1 
                         WHEN a.priority = 'Urgente' THEN 2 
                         ELSE 3 END,
                    a.created_at DESC
                LIMIT ?
            """, (school_id, limit))
        else:
            cursor.execute("""
                SELECT a.*, s.name as school_name
                FROM announcements a
                LEFT JOIN schools s ON a.school_id = s.id
                ORDER BY 
                    CASE WHEN a.priority = 'Destacado' THEN 1 
                         WHEN a.priority = 'Urgente' THEN 2 
                         ELSE 3 END,
                    a.created_at DESC
                LIMIT ?
            """, (limit,))
        return cursor.fetchall()

    @staticmethod
    def get_by_id(announcement_id):
        """Obtiene un comunicado específico por su ID."""
        if check_supabase_health():
            try:
                from models.school import SchoolModel
                supabase = get_supabase()
                res = supabase.table('announcements').select('*').eq('id', announcement_id).execute()
                if res.data:
                    ann = res.data[0]
                    if ann.get('school_id'):
                        s = SchoolModel.get_by_id(ann['school_id'])
                        ann['school_name'] = s.name if s else None
                    return to_row_dict(ann)
            except Exception as e:
                print(f"[Supabase fallback en AnnouncementModel.get_by_id]: {e}")

        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT * FROM announcements WHERE id = ?", (announcement_id,))
        row = cursor.fetchone()
        return to_row_dict(dict(row)) if row else None

    @staticmethod
    def create(data):
        """Crea un nuevo comunicado institucional en Supabase y SQLite."""
        school_id_val = int(data['school_id']) if data.get('school_id') else None
        new_id = None
        payload = {
            'school_id': school_id_val,
            'title': str(data['title']).strip(),
            'category': str(data.get('category', 'General')),
            'content': str(data['content']).strip(),
            'priority': str(data.get('priority', 'Normal')),
            'author': str(data.get('author', 'Dirección Institucional'))
        }

        if check_supabase_health():
            try:
                supabase = get_supabase()
                max_ann = supabase.table('announcements').select('id').order('id', desc=True).limit(1).execute()
                new_id = (max_ann.data[0]['id'] if max_ann.data else 0) + 1
                payload['id'] = new_id
                res = supabase.table('announcements').insert(payload).execute()
                if res.data:
                    new_id = res.data[0].get('id')
            except Exception as e:
                print(f"[Supabase fallback en AnnouncementModel.create]: {e}")

        db = get_db()
        cursor = db.cursor()
        if new_id:
            cursor.execute("""
                INSERT OR REPLACE INTO announcements (id, school_id, title, category, content, priority, author)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (new_id, school_id_val, payload['title'], payload['category'], payload['content'], payload['priority'], payload['author']))
        else:
            cursor.execute("""
                INSERT INTO announcements (school_id, title, category, content, priority, author)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (school_id_val, payload['title'], payload['category'], payload['content'], payload['priority'], payload['author']))
            new_id = cursor.lastrowid
        db.commit()
        return new_id

    @staticmethod
    def update(announcement_id, data):
        """Actualiza un comunicado institucional en Supabase y SQLite."""
        payload = {
            'school_id': int(data['school_id']) if data.get('school_id') else None,
            'title': str(data['title']).strip(),
            'category': str(data.get('category', 'General')),
            'content': str(data['content']).strip(),
            'priority': str(data.get('priority', 'Normal'))
        }
        if check_supabase_health():
            try:
                supabase = get_supabase()
                supabase.table('announcements').update(payload).eq('id', announcement_id).execute()
            except Exception as e:
                print(f"[Supabase error en AnnouncementModel.update]: {e}")

        db = get_db()
        cursor = db.cursor()
        cursor.execute("""
            UPDATE announcements
            SET school_id = ?, title = ?, category = ?, content = ?, priority = ?
            WHERE id = ?
        """, (payload['school_id'], payload['title'], payload['category'], payload['content'], payload['priority'], announcement_id))
        db.commit()
        return True

    @staticmethod
    def delete(announcement_id):
        """Elimina un comunicado institucional en Supabase y SQLite."""
        if check_supabase_health():
            try:
                supabase = get_supabase()
                supabase.table('announcements').delete().eq('id', announcement_id).execute()
            except Exception as e:
                print(f"[Supabase error en AnnouncementModel.delete]: {e}")

        db = get_db()
        cursor = db.cursor()
        cursor.execute("DELETE FROM announcements WHERE id = ?", (announcement_id,))
        db.commit()
        return True
