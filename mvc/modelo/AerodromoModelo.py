import sqlite3
class AerodromoModelo:
    def __init__(self):
        self.con = sqlite3.connect("mvc/data/base_datos.db")
        self.cur = self.con.cursor()
        self.crear_tabla()
    def crear_tabla(self):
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
            CREATE TABLE IF NOT EXISTS reservas (
                numero INTEGER PRIMARY KEY,
                codigo_vuelo TEXT,
                cliente_nombre TEXT,
                cliente_rut TEXT,
                asiento TEXT,
                estado TEXT
            )
        """)
        self.cur.execute("""
            CREATE TABLE IF NOT EXISTS encomiendas (
                numero INTEGER PRIMARY KEY,
                codigo_vuelo TEXT
                cliente_nombre TEXT,
                cliente_rut TEXT,
                peso INTEGER,
                estado TEXT
            )
        """)
        self.cur.execute("""
            CREATE TABLE IF NOT EXISTS clientes (
                id INTEGER PRIMARY KEY,
                nombre TEXT,
                rut TEXT,
                vuelos_hechos INTEGER,
                es_personal_de_emergencias TEXT
            )
        """)

    def agregar_vuelo(self, codigo, destino, avion, fecha, hora):
        self.cur.execute(
            "INSERT INTO vuelos (codigo, destino, avion, fecha, hora) VALUES (?,?,?,?,?)",
            (codigo, destino, avion, fecha, hora)
        )
        self.con.commit()

    def agregar_reserva(self, codigo_vuelo, cliente_nombre, cliente_rut, asiento, estado):
        self.cur.execute(
            "INSERT INTO reservas (codigo_vuelo, cliente_nombre, cliente_rut, asiento, estado) VALUES (?,?,?,?,?)",
            (codigo_vuelo, cliente_nombre, cliente_rut, asiento, estado)
        )
        self.con.commit()

    def agregar_encomienda(self, codigo_vuelo, cliente_nombre, cliente_rut, peso, estado):
        self.cur.execute(
            "INSERT INTO encomiendas (codigo_vuelo, cliente_nombre, cliente_rut, peso, estado) VALUES (?,?,?,?)",
            (codigo_vuelo, cliente_nombre, cliente_rut, peso, estado)
        )
        self.con.commit()

    def agregar_cliente(self, nombre, rut, es_personal_emergencias):
        self.cur.execute("SELECT rut FROM clientes")
        #revisa si ya existe el cliente
        for rut_db in self.cur.fetchall():
            if rut_db[0] == rut:
                self.actualizar_cliente(rut)
                return 
        #agrega el cliente
        self.cur.execute(
            "INSERT INTO clientes (nombre, rut, vuelos_hechos, es_personal_de_emergencias) VALUES (?,?,?,?)",
            (nombre, rut, 0, es_personal_emergencias)
        )
        self.con.commit()
    def actualizar_cliente(self, rut: str):
        self.cur.execute("""
            UPDATE clientes
            SET vuelos_hechos = vuelos_hechos + 1
            WHERE rut = ?
        """, (rut,)
        )
        self.con.commit()

    @staticmethod
    def validacion_rut(rut) -> bool:
        suma = 0
        multi = 2
        posicion_rut_preguion = len(rut)-3
        posicion_rut_inicio = -1

        # multiplicion y suma de digitos
        for digito in range(posicion_rut_preguion, posicion_rut_inicio, -1):
            suma += int(rut[digito])*multi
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
        if not(rut[-1] == str(digito_verificador)):
            print("Ingreso de rut invalido!")
            return False
        else:
            print("Ingreso de rut valido!")

class Avion(AerodromoModelo):
    def __init__(self, codigo, modelo, capacidad_pasajeros, capacidad_carga_kg):
        super().__init__()
        self.codigo = codigo
        self.modelo = modelo
        self.capacidad_pasajeros = capacidad_pasajeros
        self.capacidad_carga_kg = capacidad_carga_kg

class Destino(AerodromoModelo):
    def __init__(self, nombre, precio_pasaje, precio_por_kg):
        super().__init__()
        self.nombre = nombre
        self.precio_pasaje = precio_pasaje
        self.precio_por_kg = precio_por_kg

class Vuelo(AerodromoModelo):
    def __init__(self, codigo, destino, avion, fecha, hora, estado):
        super().__init__()
        self.codigo = codigo
        self.destino = destino
        self.avion = avion
        self.fecha = fecha
        self.hora = hora
        self.estado = estado
        self.reservas = []
        self.encomiendas = []

    def asientos_libres(self):
        # Liberamos el asiento sin sacar la reserva del historial.
        ocupados = {
            str(reserva.asiento)
            for reserva in self.reservas
            if reserva.estado != "cancelada"
        }
        return [
            str(numero)
            for numero in range(1, self.avion.capacidad_pasajeros + 1)
            if str(numero) not in ocupados
        ]

    def carga_libre(self):
        ocupada = sum(
            encomienda.peso_kg
            for encomienda in self.encomiendas
            if encomienda.estado != "cancelada"
        )
        return max(0, round(self.avion.capacidad_carga_kg - ocupada, 2))

class Cliente(AerodromoModelo): 
    def __init__(self, rut: str, nombre: str, es_personal_emergencia: bool):
        super().__init__()
        self.rut = rut
        self.nombre = nombre
        self.es_personal_emergencia = es_personal_emergencia 

class Reserva(AerodromoModelo):
    def __init__(self, numero, codigo_vuelo, cliente, asiento, estado):
        super().__init__()
        self.numero = numero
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

class Encomienda(AerodromoModelo):
    def __init__(self, numero: int, codigo_vuelo: str, Cliente, peso_kg: float, estado: str):
        super().__init__()
        self.numero = numero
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

class Registro(AerodromoModelo):
    def __init__(self):
        super().__init__()
        self.vuelos = []
        self.ventas = []
        #guarda el destino y el avion en un diccionario para poder acceder a ellos por su nombre 
        self.destino = {}
        self.aviones = {}
    # Dejé cada registro con su propia lista vacia

    def agregar_vuelo(self, vuelo):
        self.vuelos.append(vuelo)

    def buscar_por_destino(self, nombre):
        # El .strip() fue una forma de eliminar espacios/tabulaciones 
        # El .lower() fue una forma de hacer que automaticamente transforme a minusculas todo
        # De tal manera que no importa como el usuario escriba el nombre del destino
        nombre_buscado = nombre.strip().lower()

        encontrados = []
        for vuelo in self.vuelos:
            if vuelo.destino.nombre.lower() == nombre_buscado:
                encontrados.append(vuelo)
        return encontrados
        # Con esto hacemos un recorrido por todos los vuelos para poder guardar las coincidencias en otra lista
        # Y luego retornamos esa lista con los vuelos encontrados aun asi quede vacia

    def operaciones(self):
        operaciones = []
        for vuelo in self.vuelos:
            for reserva in vuelo.reservas:
                operaciones.append(("Pasaje", vuelo, reserva))
            for encomienda in vuelo.encomiendas:
                operaciones.append(("Encomienda", vuelo, encomienda))
        return operaciones

    def siguiente_folio(self):
        # Un folio cancelado ya se usó y no se puede asignar de nuevo.
        folios = (operacion.numero for _, _, operacion in self.operaciones())
        return max(folios, default=0) + 1
