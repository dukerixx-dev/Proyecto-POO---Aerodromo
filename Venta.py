from Metodo_Pago import Metodo_Pago
class Venta:
    def __init__(self, numero, fecha_venta, monto_base, monto_descuento, total, metodo_pago):
        self.numero = numero
        self.fecha_venta = fecha_venta
        self.monto_base = monto_base
        self.monto_descuento = monto_descuento
        self.total = total
        self.medio_pago = metodo_pago