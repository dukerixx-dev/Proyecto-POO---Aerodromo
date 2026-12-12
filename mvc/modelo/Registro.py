class Registro:
    def __init__(self):
        self.vuelos = []
        self.ventas = []
        #guarda el destino y el avion en un diccionario para poder acceder a ellos por su nombre 
        self.destino = {}
        self.aviones = {}
    # Deje cada registro con su propia lista vacia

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
