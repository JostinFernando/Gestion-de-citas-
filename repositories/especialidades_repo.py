from db_singleton import DbSingleton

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
