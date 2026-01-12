from psycopg import sql
from db_singleton import DbSingleton

def listar_pacientes():
    pool = DbSingleton.get_pool()
    with pool.connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT id_paciente, nombre, apellido, cedula, telefono, email
                FROM paciente
                ORDER BY apellido, nombre
            """)
            return cur.fetchall()

def crear_paciente(nombre, apellido, cedula, telefono, email):
    pool = DbSingleton.get_pool()
    with pool.connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO paciente (nombre, apellido, cedula, telefono, email)
                VALUES (%s, %s, %s, %s, %s)
            """, (nombre, apellido, cedula, telefono, email))
