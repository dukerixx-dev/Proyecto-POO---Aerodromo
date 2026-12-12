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
