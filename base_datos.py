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

def insertar_tabla_sesion():
    cur_sesion.execute("""
        INSERT INTO sesion 
        VALUES ('personal', '11111111-1', 'Admin'), 
                ('gerente', '11111111-1', 'Admin')
    """)
    con_sesion.commit()
def buscar_sesion():
    pass 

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
def insertar_tabla_metodo_debito():
    con_met_pago = sqlite3.connect("databases/metodo_de_pago.db")
    cur_met_pago = con_met_pago.cursor()
    cur_met_pago.execute("""
        INSERT INTO metodo_de_pago (tipo, rut, clave)
        VALUES ('debito', '11111111-1', 6767),
            ('debito', '30686957-4', 6767)
    """)
    con_met_pago.commit()
# credito
def insertar_tabla_metodo_credito():
    cur_met_pago.execute("""
        INSERT INTO metodo_de_pago (tipo, nombre_completo, numero_tarjeta, fecha_vencimiento, cvv, clave)
        Values ('credito', 'BARTOLOMEO J. SIMPSON', 1111222233334444, '06-67', 111, 6767),
            ('credito', 'LARRY CAVERNAS BERUDO', 5555666677778888, '07-67', 111, 6767)
    """)
    con_met_pago.commit()

def buscar_metodo_debito():
    con_met_pago = sqlite3.connect("databases/metodo_de_pago.db")
    cur_met_pago = con_met_pago.cursor()
    cur_met_pago.execute("""
        SELECT * FROM metodo_de_pago
        WHERE tipo = 'debito'
    """)
    for fila in cur_met_pago.fetchall():
        print(fila)

    con_met_pago.close()

def eliminar_metodo_de_pago():
    con_met_pago = sqlite3.connect("databases/metodo_de_pago.db")
    cur_met_pago = con_met_pago.cursor()
    cur_met_pago.execute("DELETE FROM metodo_de_pago")
    con_met_pago.commit()

buscar_metodo_debito()