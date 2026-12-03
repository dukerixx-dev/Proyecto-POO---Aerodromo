import sqlite3

#instanciaciones
con_base_datos = sqlite3.connect("mvc/data/base_datos.db")
cur_base_datos = con_base_datos.cursor()

#Inicio sesion
def crear_tabla_sesion():
    cur_base_datos.execute("""
        CREATE TABLE IF NOT EXISTS sesion 
        (cargo TEXT, rut TEXT, password TEXT)
    """)
    con_base_datos.commit()

def insertar_sesion_tabla(sesiones):
    insrt_sesion = """
        INSERT INTO sesion (cargo, rut, password)
        VALUES (?,?,?)
    """
    cur_base_datos.executemany(insrt_sesion, sesiones)
    con_base_datos.commit()

def __eliminar_allelementos_sesion():
    cur_base_datos.execute("DELETE FROM sesion")
    con_base_datos.commit()

#Metodos de pago
def crear_tabla_metodo_debito():
    cur_base_datos.execute("""
        CREATE TABLE IF NOT EXISTS metodo_de_pago (
        tipo TEXT,
        nombre_completo TEXT,
        rut TEXT,
        numero_tarjeta INTEGER,
        fecha_vencimiento TEXT,
        cvv INTEGER,
        clave INTEGER
        )
    """)
    con_base_datos.commit()
# debito
def insertar_metodo_debito_tabla(debitos):
    """
    inserta metodos de pago 'debito' en la base de datos "metodo_de_pago.db"

    args:
        debitos: Una lista de tuplas, donde cada tupla contiene los datos del metodo de pago 'debito'
    
    return:
        Void
    """
    insrt_debito = """
        INSERT INTO metodo_de_pago (tipo, rut, clave)
        VALUES (?,?,?)
    """
    cur_base_datos.executemany(insrt_debito, debitos)
    con_base_datos.commit()
# credito
def insertar_metodo_credito_tabla(creditos):
    """
        inserta metodos de pago 'credito' en la base de datos "metodo_de_pago.db"
    
        args:
            debitos: Una lista de tuplas, donde cada tupla contiene los datos del metodo de pago 'credito'
        
        return:
            Void
    """
    insrt_creditos = """
        INSERT INTO metodo_de_pago (tipo, nombre_completo, numero_tarjeta, fecha_vencimiento, cvv, clave)
        VALUES (?,?,?,?,?,?)
    """
    cur_base_datos.executemany(insrt_creditos, creditos)
    con_base_datos.commit()
    
def __eliminar_allelementos_metodo_de_pago():
    cur_base_datos.execute("DELETE FROM metodo_de_pago")
    con_base_datos.commit()

#ejemplo de insertacion de datos a la base de datos
sesiones = [
    ('personal', '11111111-1', '6767'),
    ('gerente', '11111111-1', '6767'),
    ('personal', '30686957-4', 'xdxd')
]


cur_base_datos.execute("SELECT * FROM sesion")
print(cur_base_datos.fetchall())




