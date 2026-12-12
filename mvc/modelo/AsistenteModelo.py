import sqlite3
class AsistenteModelo:
    def __init__(self):
        self.con = sqlite3.connect("mvc/data/base_datos.db")
        self.cur = self.con.cursor()
        self.crear_tablas()
        
    def crear_tablas(self):
        self.cur.execute("""
            CREATE TABLE IF NOT EXISTS sesion (
                cargo TEXT, 
                rut TEXT, 
                password TEXT
            )
        """)
        self.cur.execute("""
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
        self.cur.execute("""
            CREATE TABLE IF NOT EXISTS vuelos (
                id INTEGER PRIMARY KEY,
                codigo TEXT,
                destino TEXT,
                avion TEXT,
                fecha TEXT,
                hora TEXT
            )
        """)
        self.cur.execute("""
            CREATE TABLE IF NOT EXISTS ventas (
                id INTEGER PRIMARY KEY,
                fecha_venta TEXT,
                monto_base REAL,
                moto_descuento REAL,
                total REAL,
                metodo_pago TEXT
            )
        """)
        self.cur.execute("""
            CREATE TABLE IF NOT EXISTS reservas (
                id INTEGER PRIMARY KEY,
                codigo_vuelo TEXT,
                cliente TEXT,
                asiento TEXT,
                estado TEXT
            )
        """)
        self.cur.execute("""
            CREATE TABLE IF NOT EXISTS encomiendas (
                id INTEGER PRIMARY KEY,
                codigo_vuelo TEXT
                cliente TEXT,
                peso INTEGER,
                estado TEXT
            )
        """)

    #por miestras estara por aca esto
    """
    def validacion_rut(rut, ):
        suma = 0
        multi = 2
        posicion_rut_preguion = len(self.rut)-3
        posicion_rut_inicio = -1

        # multiplicion y suma de digitos
        for digito in range(posicion_rut_preguion, posicion_rut_inicio, -1):
            suma += int(self.rut[digito])*multi
            multi += 1
            if multi > 7:
                multi = 2

        # obtener digito verificador
        digito_verificador = 11 - (suma%11)
        if digito_verificador == 11:
            digito_verificador = 0
        elif digito_verificador == 10:
            digito_verificador = "k"

        # evaluacion del digito verificador
        if not(self.rut[-1] == str(digito_verificador)):
            print("Ingreso de rut invalido!")
            return False
        else:
            print("Ingreso de rut valido!")
"""
class Cliente(AsistenteModelo): 
    def __init__(self, rut: str, nombre: str, es_personal_emergencia: bool):
        super().__init__()
        self.rut = rut
        self.nombre = nombre
        self.es_personal_emergencia = es_personal_emergencia 

class Personal(AsistenteModelo):
    def __init__(self, rut: str, nombre: str, cargo: str):
        super().__init__()
        self.rut = rut
        self.nombre = nombre
        self.cargo = cargo
    def agregar_personal_a_sesion(self):
        self.cur.execute(
            "INSERT INTO TABLE sesion VALUES (?, ?, ?)",
            (self.rut ,self.nombre, self.cargo)
        )
        self.con.commit()

class Venta(AsistenteModelo):
    def __init__(self, id: int, fecha_venta: str, monto_base: float, monto_descuento: float, total: float, metodo_pago):
        super().__init__()
        self.id = id
        self.fecha_venta = fecha_venta
        self.monto_base = monto_base
        self.monto_descuento = monto_descuento
        self.total = total
        self.medio_pago = metodo_pago
    def agregar_venta(self):
        self.cur.execute(
            "INSERT INTO TABLE ventas VALUES (?, ?, ?, ?, ?, ?)",
            (self.id ,self.fecha_venta, self.monto_base, self.monto_descuento, self.total, self.medio_pago)
        ) 
        self.con.commit()

class Metodo_Pago(AsistenteModelo):
    def __init__(self, tipo, nombre_full, rut, num_tarjeta, fecha_vencimiento, cvv, clave):
        super().__init__()
        self.tipo = tipo
        self.nombre_full = nombre_full
        self.rut = rut
        self.num_tarjeta = num_tarjeta
        self.fecha_vencimiento = fecha_vencimiento
        self.cvv = cvv
        self.clave = clave
    def validacion_metodo_pago(self):
        """
        Valida los datos del metodo de pago ingresado.
        
        Args:
            Self: Los atributos del propio Objeto

        Return:
            Booelan: Si es valido o no.
        """
        con_met_pago = sqlite3.connect("databases/metodo_de_pago.db")
        cur_met_pago = con_met_pago.cursor()

        if self.tipo == "DEBITO":
            #----RUT y Clave---- 
            #(se compara con la base datos SQL "metodo_de_pago")
            cur_met_pago.execute("""
                SELECT * FROM metodo_de_pago
                WHERE tipo = 'debito' AND rut = ? AND clave = ? """,
                (self.rut, self.clave,)
            )
            #si encuentra una fila que cumpla con los datos ingresados, 
            #la funcion "fetchall()" retornara una lista con largo > 0
            if len(cur_met_pago.fetchall()) == 0:
                print("Ingreso invalido!")
                return False
            print("Ingreso de rut y clave correcta!")
            cur_met_pago.close()
            return True
        
        elif self.tipo == "CREDITO":
            cur_met_pago.execute("""
            SELECT * FROM metodo_de_pago WHERE 
            nombre_completo = ? AND numero_tarjeta = ? AND 
            fecha_vencimiento = ? AND cvv = ? AND clave = ?  """, 
            (self.nombre_full.upper(), self.num_tarjeta, self.fecha_vencimiento, self.cvv, self.clave)
            )
            if len(cur_met_pago.fetchall()) == 0:
                print("Ingreso invalido!")
                return False
            print("Ingreso de datos correcto!")
            cur_met_pago.close()
            return True
        else:
            cur_met_pago.close()
            return False
class Reserva(AsistenteModelo):
    def __init__(self, id, codigo_vuelo, cliente, asiento, estado):
        super().__init__()
        self.id = id
        self.codigo_vuelo = codigo_vuelo
        self.cliente = cliente
        self.asiento = asiento
        self.estado = estado
    def agregar_reserva(self):
        self.cur.execute(
            "INSERT INTO TABLE reservas VALUES (?, ?, ?, ?, ?)",
            (self.id ,self.codigo_vuelo, self.cliente, self.asiento, self.estado)
        ) 
        self.con.commit()

class Encomienda(AsistenteModelo):
    def __init__(self, id: int, codigo_vuelo: str, Cliente, peso_kg: float, estado: str):
        super().__init__()
        self.id = id
        self.codigo_vuelo = codigo_vuelo
        self.cliente = Cliente
        self.peso_kg = peso_kg
        self.estado = estado
    def agregar_encomienda(self):
        self.cur.execute(
            "INSERT INTO TABLE reservas VALUES (?, ?, ?, ?, ?)",
            (self.id ,self.codigo_vuelo, self.cliente, self.peso_kg, self.estado)
        ) 
        self.con.commit()
