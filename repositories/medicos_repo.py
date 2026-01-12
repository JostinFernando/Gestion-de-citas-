from db_singleton import DbSingleton

def listar_medicos():
    pool = DbSingleton.get_pool()
    conn = pool.getconn()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT m.id_medico, m.nombre, m.apellido,
                       COALESCE(e.nombre_especialidad,'-') AS especialidad,
                       m.registro_profesional, m.telefono, m.email
                FROM medico m
                LEFT JOIN especialidad e ON e.id_especialidad = m.especialidad_id
                ORDER BY m.id_medico DESC
            """)
            return cur.fetchall()
    finally:
        pool.putconn(conn)

def crear_medico(data: dict):
    pool = DbSingleton.get_pool()
    conn = pool.getconn()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO medico (nombre, apellido, especialidad_id, registro_profesional, telefono, email, horario_trabajo)
                    VALUES (%(nombre)s,%(apellido)s,%(especialidad_id)s,%(registro_profesional)s,%(telefono)s,%(email)s,%(horario_trabajo)s)
                """, data)
                
    finally:
        pool.putconn(conn)
        
        
def listar_especialidades():
    pool = DbSingleton.get_pool()
    conn = pool.getconn()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT id_especialidad, nombre_especialidad
                FROM especialidad
                ORDER BY nombre_especialidad
            """)
            return cur.fetchall()
    finally:
        pool.putconn(conn)

