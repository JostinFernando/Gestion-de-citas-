from db_singleton import DbSingleton

def pacientes_combo():
    pool = DbSingleton.get_pool()
    conn = pool.getconn()
    try:
        with conn.cursor() as cur:
            cur.execute("""SELECT id_paciente, nombre || ' ' || apellido FROM paciente ORDER BY nombre, apellido""")
            return cur.fetchall()
    finally:
        pool.putconn(conn)

def medicos_combo():
    pool = DbSingleton.get_pool()
    conn = pool.getconn()
    try:
        with conn.cursor() as cur:
            cur.execute("""SELECT id_medico, nombre || ' ' || apellido FROM medico ORDER BY nombre, apellido""")
            return cur.fetchall()
    finally:
        pool.putconn(conn)

def consultorios_combo():
    pool = DbSingleton.get_pool()
    conn = pool.getconn()
    try:
        with conn.cursor() as cur:
            cur.execute("""SELECT id_consultorio, numero_consultorio FROM consultorio ORDER BY numero_consultorio""")
            return cur.fetchall()
    finally:
        pool.putconn(conn)
