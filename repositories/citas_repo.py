from db_singleton import DbSingleton

def agenda():
    pool = DbSingleton.get_pool()
    conn = pool.getconn()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT c.id_cita, c.fecha, c.hora,
                       (p.nombre || ' ' || p.apellido) AS paciente,
                       (m.nombre || ' ' || m.apellido) AS medico,
                       COALESCE(co.numero_consultorio,'-') AS consultorio,
                       c.estado,
                       COALESCE(c.motivo_consulta,'-') AS motivo
                FROM cita_medica c
                JOIN paciente p ON p.id_paciente = c.paciente_id
                JOIN medico m ON m.id_medico = c.medico_id
                LEFT JOIN consultorio co ON co.id_consultorio = c.consultorio_id
                ORDER BY c.fecha DESC, c.hora DESC
            """)
            return cur.fetchall()
    finally:
        pool.putconn(conn)

def existe_choque_medico(medico_id: int, fecha: str, hora: str) -> bool:
    pool = DbSingleton.get_pool()
    conn = pool.getconn()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT COUNT(1)
                FROM cita_medica
                WHERE medico_id = %s
                  AND fecha = %s
                  AND hora = %s
                  AND estado <> 'CANCELADA'
            """, (medico_id, fecha, hora))
            return cur.fetchone()[0] > 0
    finally:
        pool.putconn(conn)

def crear_cita(data: dict):
    if existe_choque_medico(int(data["medico_id"]), data["fecha"], data["hora"]):
        raise ValueError("Ya existe una cita para ese médico en esa fecha y hora.")

    pool = DbSingleton.get_pool()
    conn = pool.getconn()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO cita_medica (paciente_id, medico_id, consultorio_id, fecha, hora, motivo_consulta, estado, observaciones)
                    VALUES (%(paciente_id)s,%(medico_id)s,%(consultorio_id)s,%(fecha)s,%(hora)s,%(motivo_consulta)s,%(estado)s,%(observaciones)s)
                """, data)
    finally:
        pool.putconn(conn)
