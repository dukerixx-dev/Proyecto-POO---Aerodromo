from Cliente import Cliente
class Reserva:
    def __init__(self, numero, codigo_vuelo, cliente, asiento, estado):
        self.numero = numero
        self.codigo_vuelo = codigo_vuelo
        self.cliente = cliente
        self.asiento = asiento
        self.estado = estado
