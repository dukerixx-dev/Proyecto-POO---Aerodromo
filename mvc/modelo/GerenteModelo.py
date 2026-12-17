import sqlite3
from datetime import date
from mvc.modelo.AerodromoModelo import Vuelo
from mvc.modelo.AsistenteModelo import Personal
class GerenteModelo:
    def __init__(self):
        self.con = sqlite3.connect("mvc/data/base_datos.db")
        self.cur = self.con.cursor()

class Gerente(Personal):
    def __init__(self, rut, nombre):
        super().__init__(rut, nombre, "gerente")
        self.descuentos = {}

    def agregar_vuelo_extraordinario(self, registro, nombre_destino, modelo_avion, fecha, hora):
        #Crea  un vuelo extraordinario y lo agrega al registro de vuelos
        destino = registro.destinos.get(nombre_destino)
        avion = registro.aviones.get(modelo_avion)
        if destino is None or avion is None:
            raise ValueError("Destino o avion no existe en el registro")
        if fecha < date.today():
            raise ValueError("La fecha del vuelo no puede ser pasada")

        for v in registro.vuelos:
            if v.fecha == fecha and v.hora == hora:
                if v.destino.nombre == destino.nombre or v.avion.codigo == avion.codigo:
                    raise ValueError("Ya existe un vuelo programado para esa fecha y hora ")
        #el numero mas alto existente para que el codigo no se repita
        numeros = [int(v.codigo[1:]) for v in registro.vuelos if v.codigo[1:].isdigit()]
        codigo = "V" + str(max(numeros, default=0) + 1)

        vuelo = Vuelo(codigo, destino, avion, fecha, hora, "programado")
        # solo los vuelos extraordinarios tienen este atributo , para diferenciarlos de los vuelos regulares
        vuelo.extraordinario = True
        registro.agregar_vuelo(vuelo)
        return vuelo

    def autorizar_descuento_excepcional(self,cliente,porcentaje,motivo):
        #autoriza un descuento excepcional para un cliente
        if not isinstance(porcentaje , (int ,float)) or not 0 <= porcentaje <= 100:
            return False
        if porcentaje == 0:
            self.descuentos.pop(cliente.rut, None)
            return True
        if not motivo.strip():
            return False
        self.descuentos[cliente.rut] = (porcentaje, motivo.strip(), date.today())
        return True

    def calcular_total(self, cliente, precio_base):
        descuento = self.descuentos.pop(cliente.rut, (0,))[0]
        monto_descuento = round(precio_base * descuento / 100)
        return monto_descuento, precio_base - monto_descuento

    def revisar_ventas_diarias(self, registro,fecha):
        #revisa las ventas de un dia especifico
        ventas = [v for v in registro.ventas  if v.fecha == fecha]
        return (len(ventas),sum(v.total for v in ventas) ,sum(v.monto for v in ventas))

    def consultar_vuelos_en_servicio(self, registro, fecha):
        resultado = []
        for vuelo in registro.vuelos:
            if vuelo.fecha == fecha and vuelo.estado != "cancelado":
                libres = vuelo.avion.capacidad_pasajeros - len(vuelo.reservas)
                carga = sum(e.peso_kg for e in vuelo.encomiendas)
                resultado.append((vuelo, libres, carga))
        return resultado
