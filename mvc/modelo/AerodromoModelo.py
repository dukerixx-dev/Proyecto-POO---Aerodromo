from datetime import date, time
import re
import sqlite3

from mvc.modelo.AsistenteModelo import AsistenteModelo, BASE_DATOS


class AerodromoModelo:
    def __init__(self):
        self.con = sqlite3.connect(BASE_DATOS)
        self.cur = self.con.cursor()
        with self.con:
            self.cur.execute("BEGIN IMMEDIATE")
            self.crear_tabla()

    def crear_tabla(self):
        self.cur.execute("""
            CREATE TABLE IF NOT EXISTS vuelos (
                id INTEGER PRIMARY KEY,
                codigo TEXT,
                destino TEXT,
                avion TEXT,
                fecha TEXT,
                hora TEXT,
                estado TEXT
            )
        """)
        self.cur.execute("""
            CREATE TABLE IF NOT EXISTS reservas (
                numero INTEGER PRIMARY KEY,
                codigo_vuelo TEXT,
                cliente_nombre TEXT,
                cliente_rut TEXT,
                asiento TEXT,
                estado TEXT,
                vuelo_id INTEGER REFERENCES vuelos(id)
            )
        """)
        self.cur.execute("""
            CREATE TABLE IF NOT EXISTS encomiendas (
                numero INTEGER PRIMARY KEY,
                codigo_vuelo TEXT,
                cliente_nombre TEXT,
                cliente_rut TEXT,
                peso REAL,
                estado TEXT,
                vuelo_id INTEGER REFERENCES vuelos(id)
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
        # Si falta una columna, la agregamos sin borrar los registros que ya están
        for tabla in ("reservas", "encomiendas"):
            columnas = {fila[1] for fila in self.cur.execute(f"PRAGMA table_info({tabla})")}
            if "cliente_nombre" not in columnas:
                self.cur.execute(f"ALTER TABLE {tabla} ADD COLUMN cliente_nombre TEXT")
            if "vuelo_id" not in columnas:
                self.cur.execute(f"ALTER TABLE {tabla} ADD COLUMN vuelo_id INTEGER REFERENCES vuelos(id)")
        columnas_vuelos = {fila[1] for fila in self.cur.execute("PRAGMA table_info(vuelos)")}
        if "estado" not in columnas_vuelos:
            self.cur.execute("ALTER TABLE vuelos ADD COLUMN estado TEXT")
        AsistenteModelo.crear_tabla_ventas(self.cur)

    def id_del_vuelo(self, vuelo):
        # Buscamos la salida por destino, avión, fecha y hora
        datos = vuelo.clave()
        fila = self.cur.execute(
            "SELECT id FROM vuelos WHERE destino = ? AND avion = ? AND fecha = ? AND hora = ? "
            "ORDER BY id LIMIT 1", datos
        ).fetchone()
        if fila is not None:
            return fila[0]
        self.cur.execute(
            "INSERT INTO vuelos (codigo, destino, avion, fecha, hora, estado) VALUES (?, ?, ?, ?, ?, ?)",
            (vuelo.codigo, *datos, vuelo.estado)
        )
        return self.cur.lastrowid

    def agregar_reserva(self, vuelo, cliente, asiento, estado, medio_pago):
        with self.con:
            # Revisamos y guardamos el asiento juntos para que nadie lo tome entre medio
            self.cur.execute("BEGIN IMMEDIATE")
            vuelo_id = self.id_del_vuelo(vuelo)
            ocupado = self.cur.execute(
                "SELECT 1 FROM reservas WHERE vuelo_id = ? AND asiento = ? "
                "AND estado IS NOT 'cancelada'", (vuelo_id, asiento)
            ).fetchone()
            if ocupado is not None:
                return None
            numero = self.siguiente_folio()
            self.cur.execute(
                "INSERT INTO reservas (rowid, codigo_vuelo, cliente_nombre, cliente_rut, asiento, estado, vuelo_id) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                (numero, vuelo.codigo, cliente.nombre, cliente.rut, asiento, estado, vuelo_id)
            )
            self.agregar_cliente(cliente.nombre, cliente.rut, "No")
            monto = vuelo.destino.precio_pasaje
            AsistenteModelo.insertar_venta(
                self.cur, date.today().isoformat(), monto, 0, monto, medio_pago, "Pasaje", numero
            )
        return numero

    def agregar_encomienda(self, vuelo, cliente, peso, estado, medio_pago):
        with self.con:
            self.cur.execute("BEGIN IMMEDIATE")
            vuelo_id = self.id_del_vuelo(vuelo)
            ocupada = self.cur.execute(
                "SELECT COALESCE(SUM(peso), 0) FROM encomiendas "
                "WHERE vuelo_id = ? AND estado IS NOT 'cancelada'", (vuelo_id,)
            ).fetchone()[0]
            disponible = round(vuelo.avion.capacidad_carga_kg - ocupada, 2)
            if not 0 < peso <= disponible:
                return None
            numero = self.siguiente_folio()
            self.cur.execute(
                "INSERT INTO encomiendas (rowid, codigo_vuelo, cliente_nombre, cliente_rut, peso, estado, vuelo_id) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                (numero, vuelo.codigo, cliente.nombre, cliente.rut, peso, estado, vuelo_id)
            )
            self.agregar_cliente(cliente.nombre, cliente.rut, "No")
            monto = vuelo.precio_encomienda(peso)
            AsistenteModelo.insertar_venta(
                self.cur, date.today().isoformat(), monto, 0, monto, medio_pago, "Encomienda", numero
            )
        return numero

    def siguiente_folio(self):
        # Buscamos el folio más alto entre pasajes y encomiendas, contando los cancelados
        mayor = self.cur.execute("""
            SELECT MAX(folio) FROM (
                SELECT MAX(rowid) AS folio FROM reservas
                UNION ALL
                SELECT MAX(rowid) AS folio FROM encomiendas
            )
        """).fetchone()[0]
        return (mayor or 0) + 1

    def cancelar_operacion(self, tipo, numero):
        tabla = {"Pasaje": "reservas", "Encomienda": "encomiendas"}[tipo]
        with self.con:
            cursor = self.cur.execute(
                f"UPDATE {tabla} SET estado = 'cancelada' WHERE rowid = ?", (numero,)
            )
        return cursor.rowcount == 1

    def agregar_cliente(self, nombre, rut, es_personal_emergencias):
        # El cliente y la operación se guardan juntos
        existe = self.cur.execute("SELECT 1 FROM clientes WHERE rut = ?", (rut,)).fetchone()
        #revisa si ya existe el cliente
        if existe is not None:
            self.actualizar_cliente(rut)
            return
        #agrega el cliente
        self.cur.execute(
            "INSERT INTO clientes (nombre, rut, vuelos_hechos, es_personal_de_emergencias) VALUES (?,?,?,?)",
            (nombre, rut, 0, es_personal_emergencias)
        )

    def actualizar_cliente(self, rut: str):
        self.cur.execute("""
            UPDATE clientes
            SET vuelos_hechos = vuelos_hechos + 1
            WHERE rut = ?
        """, (rut,)
        )

    def buscar_ventas_totales_diarias(self, fecha_ingresada: str) -> str:
        total_vendido = 0
        #revisa en la base de datos, y filtra
        self.cur.execute("""
            SELECT total FROM ventas
            WHERE fecha_venta = ?
            """, (fecha_ingresada,)
            )
        for ventas_hechas in self.cur.fetchall(): #acumula lo encontrado en 'total_vendido'
            total_vendido += ventas_hechas[0]
        return str(total_vendido)

    def buscar_pasajes_diarios_vendidos(self, fecha_ingresada: str) -> str:
        #revisa en la base de datos, cuenta, y filtra
        self.cur.execute("""
            SELECT COUNT(tipo_operacion) FROM ventas
            WHERE tipo_operacion = 'Pasaje' AND fecha_venta = ?
            """, (fecha_ingresada,)
            )
        pasajes_vendidos = self.cur.fetchone()[0]
        return str(pasajes_vendidos)

    def buscar_encomiendas_diarias_recibidas(self, fecha_ingresada: str) -> str:
        #revisa en la base de datos, cuenta, y filtra
        self.cur.execute("""
            SELECT COUNT(tipo_operacion) FROM ventas
            WHERE tipo_operacion = 'Encomienda' AND fecha_venta = ?
            """, (fecha_ingresada,)
            )
        encomiendas_recibidas = self.cur.fetchone()[0]
        return str(encomiendas_recibidas)

    def buscar_vuelos_confirmados(self, fecha_ingresada: str) -> str:
        #revisa en la base de datos, cuenta, y filtra
        self.cur.execute("""
            SELECT COUNT(estado) FROM vuelos
            WHERE estado = 'programado' AND fecha = ?
            """, (fecha_ingresada,)
            )
        vuelos_confirmados = self.cur.fetchone()[0]
        return str(vuelos_confirmados)

    @staticmethod
    def validacion_rut(rut) -> bool:
        if not re.fullmatch(r"[0-9]{1,8}-[0-9kK]", rut):
            return False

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
        return rut[-1].lower() == str(digito_verificador)

class Registro(AerodromoModelo):
    def __init__(self):
        super().__init__()
        self.vuelos = []
        self.ventas = []
        self.operaciones_sin_vuelo = []
        #guarda el destino y el avion en un diccionario para poder acceder a ellos por su nombre
        self.destino = {}
        self.aviones = {}
    # Dejé cada registro con su propia lista vacia

    def agregar_vuelo(self, vuelo):
        self.vuelos.append(vuelo)

    def buscar_vuelos_programados(self, fecha):
        return [vuelo for vuelo in self.vuelos if vuelo.fecha == fecha and vuelo.estado == "programado"]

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
        operaciones = list(self.operaciones_sin_vuelo)
        for vuelo in self.vuelos:
            for reserva in vuelo.reservas:
                operaciones.append(("Pasaje", vuelo, reserva))
            for encomienda in vuelo.encomiendas:
                operaciones.append(("Encomienda", vuelo, encomienda))
        return operaciones

    def datos_para_reporte(self):
        with self.con:
            self.cur.execute("BEGIN")
            vuelos = self.recuperar_vuelos()
            self.cur.execute("""
                SELECT rowid, codigo_vuelo, asiento, estado, vuelo_id
                FROM reservas ORDER BY rowid
            """)
            reservas = self.cur.fetchall()
            self.cur.execute("""
                SELECT rowid, codigo_vuelo, peso, estado, vuelo_id
                FROM encomiendas ORDER BY rowid
            """)
            encomiendas = self.cur.fetchall()
            self.cur.execute("""
                SELECT fecha_venta, tipo_operacion, folio_operacion, monto_base,
                       monto_descuento, total, metodo_pago
                FROM ventas ORDER BY fecha_venta, rowid
            """)
            ventas = self.cur.fetchall()
        return vuelos, reservas, encomiendas, ventas

    def cargar_operaciones(self):
        with self.con:
            self.cur.execute("BEGIN")
            vuelos_por_id = self.recuperar_vuelos()
            self.operaciones_sin_vuelo.clear()
            for vuelo in self.vuelos:
                vuelo.reservas.clear()
                vuelo.encomiendas.clear()

            nombres = dict(self.cur.execute(
                "SELECT rut, MIN(nombre) FROM clientes GROUP BY rut HAVING COUNT(DISTINCT nombre) = 1"
            ))
            for tipo, tabla, detalle, clase in (
                ("Pasaje", "reservas", "asiento", Reserva),
                ("Encomienda", "encomiendas", "peso", Encomienda),
            ):
                filas = self.cur.execute(
                    f"SELECT rowid, codigo_vuelo, cliente_nombre, cliente_rut, {detalle}, estado, vuelo_id FROM {tabla}"
                ).fetchall()
                for numero, codigo, nombre, rut, valor, estado, vuelo_id in filas:
                    cliente = Cliente(rut, nombre or nombres.get(rut, "Cliente sin nombre"), False)
                    operacion = clase(numero, codigo, cliente, valor, estado)
                    vuelo = vuelos_por_id.get(vuelo_id)
                    if vuelo is None:
                        self.operaciones_sin_vuelo.append((tipo, None, operacion))
                    elif tipo == "Pasaje":
                        vuelo.reservas.append(operacion)
                    else:
                        vuelo.encomiendas.append(operacion)

    def recuperar_vuelos(self):
        actuales = {vuelo.clave(): vuelo for vuelo in self.vuelos}
        aviones = {avion.codigo: avion for avion in self.aviones.values()}
        vuelos_por_id = {}
        filas = self.cur.execute("SELECT id, codigo, destino, avion, fecha, hora, estado FROM vuelos").fetchall()
        for vuelo_id, codigo, destino, avion, fecha, hora, estado in filas:
            clave = (destino, avion, fecha, hora)
            vuelo = actuales.get(clave)
            if vuelo is None and destino in self.destinos and avion in aviones and fecha and hora:
                try:
                    dia, salida = date.fromisoformat(fecha), time.fromisoformat(hora)
                except ValueError:
                    continue
                # Cargamos también los vuelos antiguos para poder consultar sus registros
                vuelo = Vuelo(codigo, self.destinos[destino], aviones[avion], dia, salida, "historico")
                self.agregar_vuelo(vuelo)
                actuales[clave] = vuelo
            if vuelo is not None:
                if estado in ("cancelado", "historico"):
                    vuelo.estado = estado
                vuelos_por_id[vuelo_id] = vuelo
        return vuelos_por_id

class Avion:
    def __init__(self, codigo, modelo, capacidad_pasajeros, capacidad_carga_kg):
        self.codigo = codigo
        self.modelo = modelo
        self.capacidad_pasajeros = capacidad_pasajeros
        self.capacidad_carga_kg = capacidad_carga_kg

class Destino:
    def __init__(self, nombre, precio_pasaje, precio_por_kg):
        self.nombre = nombre
        self.precio_pasaje = precio_pasaje
        self.precio_por_kg = precio_por_kg

class Vuelo:
    def __init__(self, codigo, destino, avion, fecha, hora, estado):
        self.codigo = codigo
        self.destino = destino
        self.avion = avion
        self.fecha = fecha
        self.hora = hora
        self.estado = estado
        self.reservas = []
        self.encomiendas = []

    def clave(self):
        return self.destino.nombre, self.avion.codigo, self.fecha.isoformat(), self.hora.isoformat()

    def precio_encomienda(self, peso):
        return round(peso * self.destino.precio_por_kg)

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

class Cliente:
    def __init__(self, rut: str, nombre: str, es_personal_emergencia: bool):
        self.rut = rut
        self.nombre = nombre
        self.es_personal_emergencia = es_personal_emergencia

class Reserva:
    def __init__(self, numero, codigo_vuelo, cliente, asiento, estado):
        self.numero = numero
        self.codigo_vuelo = codigo_vuelo
        self.cliente = cliente
        self.asiento = asiento
        self.estado = estado

class Encomienda:
    def __init__(self, numero: int, codigo_vuelo: str, Cliente, peso_kg: float, estado: str):
        self.numero = numero
        self.codigo_vuelo = codigo_vuelo
        self.cliente = Cliente
        self.peso_kg = peso_kg
        self.estado = estado
