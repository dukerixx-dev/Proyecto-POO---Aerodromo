import sqlite3, Main

#instanciaciones
con_sesion = sqlite3.connect("databases/sesion.db")
cur_sesion = con_sesion.cursor()

con_met_pago = sqlite3.connect("databases/metodo_de_pago.db")
cur_met_pago = con_met_pago.cursor()

#Inicio sesion
def crear_tabla_sesion():
    cur_sesion.execute("""
        CREATE TABLE IF NOT EXISTS sesion 
        (cargo TEXT, rut TEXT, password TEXT)
    """)
    con_sesion.commit()

def insertar_sesion_tabla(sesiones):
    insrt_sesion = """
        INSERT INTO sesion (cargo, rut, password)
        VALUES (?,?,?)
    """
    cur_sesion.executemany(insrt_sesion, sesiones)
    con_sesion.commit()

def __eliminar_allelementos_sesion():
    cur_sesion.execute("DELETE FROM sesion")
    con_sesion.commit()

#Metodos de pago
def crear_tabla_metodo_debito():
    cur_met_pago.execute("""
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
    con_met_pago.commit()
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
    cur_met_pago.executemany(insrt_debito, debitos)
    con_met_pago.commit()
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
    cur_met_pago.executemany(insrt_creditos, creditos)
    con_met_pago.commit()
    
def __eliminar_allelementos_metodo_de_pago():
    cur_met_pago.execute("DELETE FROM metodo_de_pago")
    con_met_pago.commit()

#ejemplo de insertacion de datos a la base de datos
sesiones = [
    ('personal', '11111111-1', '6767'),
    ('gerente', '11111111-1', '6767'),
    ('personal', '30686957-4', 'xdxd')
]
#insertar_sesion_tabla(sesiones)

