from Cliente import Cliente
class Encomienda:
    def __init__(self, numero, codigo_vuelo, Cliente, peso_kg, estado):
        self.numero = numero
        self.codigo_vuelo = codigo_vuelo
        self.cliente = Cliente
        self.peso_kg = peso_kg
        self.estado = estado