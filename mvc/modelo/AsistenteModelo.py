from pathlib import Path
import sqlite3


BASE_DATOS = Path(__file__).resolve().parents[1] / "data" / "base_datos.db"


class AsistenteModelo:
    def __init__(self):
        self.con = sqlite3.connect(BASE_DATOS)
        self.cur = self.con.cursor()
        with self.con:
            self.cur.execute("BEGIN IMMEDIATE")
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
        self.crear_tabla_ventas(self.cur)

    @staticmethod
    def crear_tabla_ventas(cursor):
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS ventas (
                id INTEGER PRIMARY KEY,
                fecha_venta TEXT,
                monto_base REAL,
                monto_descuento REAL,
                total REAL,
                metodo_pago TEXT,
                tipo_operacion TEXT,
                folio_operacion INTEGER
            )
        """)
        columnas = {fila[1] for fila in cursor.execute("PRAGMA table_info(ventas)")}
        if "tipo_operacion" not in columnas:
            cursor.execute("ALTER TABLE ventas ADD COLUMN tipo_operacion TEXT")
        if "folio_operacion" not in columnas:
            cursor.execute("ALTER TABLE ventas ADD COLUMN folio_operacion INTEGER")
        cursor.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS ventas_por_operacion
            ON ventas (tipo_operacion, folio_operacion)
        """)

    def agregar_sesion(self, cargo, rut, password):
        self.cur.execute(
            "INSERT INTO sesion VALUES (?,?,?)",
            (cargo, rut, password)
        )
        self.con.commit()

    def agregar_venta(self, fecha_venta, monto_base, monto_descuento, total, metodo_pago):
        with self.con:
            self.insertar_venta(self.cur, fecha_venta, monto_base, monto_descuento, total, metodo_pago)

    @staticmethod
    def insertar_venta(
        cursor, fecha_venta, monto_base, monto_descuento, total, metodo_pago,
        tipo_operacion=None, folio_operacion=None
    ):
        # El método que abrió la transacción decide cuándo confirmar
        cursor.execute(
            "INSERT INTO ventas (fecha_venta, monto_base, monto_descuento, total, metodo_pago, "
            "tipo_operacion, folio_operacion) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (fecha_venta, monto_base, monto_descuento, total, metodo_pago, tipo_operacion, folio_operacion)
        )
        if cursor.rowcount != 1:
            raise sqlite3.IntegrityError("No se insertó la venta")



class Personal(AsistenteModelo):
    def __init__(self, rut: str, nombre: str, cargo: str):
        super().__init__()
        self.rut = rut
        self.nombre = nombre
        self.cargo = cargo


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



