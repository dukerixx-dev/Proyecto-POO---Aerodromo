from Metodo_Pago import Metodo_Pago
class Personal:
    def __init__(self, rut, nombre):
        self.rut = rut
        self.nombre = nombre

    #jorge - metodo de pago
    def registrar_venta(self):
        """
        Realiza la venta del vuelo y la registra.

        args:

        return:
            67
        """
        #----Ingreso de datos----
        ingreso_invalido = True
        while  ingreso_invalido:
            seleccion_met_pago = input("Escriba su metodo de pago ('Efectivo', 'Debito', 'Credito'): ")
            if seleccion_met_pago.upper() == "DEBITO":
                print("Ha elegito debito")
                rut = input("ingrese su rut sin puntos y con guion: ")
                clave = int(input("ingrese su clave de 4 digitos: "))
                debito = Metodo_Pago("DEBITO", None, rut, None, None, None, clave)
                if debito.validacion_metodo_pago() == True:
                    ingreso_invalido = False

            elif seleccion_met_pago.upper() == "CREDITO":
                print("Ha elegito credito")
                nombre_full = input("Ingrese su nombre completo: ")
                num_tarjeta = int(input("Ingrese su numero de tarjeta de credito: "))
                fecha_vencimiento = input("Ingrese su fecha de vencimiento (mm-AA): ")
                cvv = int(input("ingrese su cvv: "))
                clave = int(input("ingrese su clave de 4 digitos: "))
                credito = Metodo_Pago("CREDITO", nombre_full, None, num_tarjeta, fecha_vencimiento, cvv, clave)
                if credito.validacion_metodo_pago() == True:
                    ingreso_invalido = False

            elif seleccion_met_pago.upper() == "EFECTIVO": print("Ha elegito efectivo")
            else:
                print("Ingreso invalido!")
        #----Realizar venta----

        #----Registrar venta----
            