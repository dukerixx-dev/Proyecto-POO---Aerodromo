import sqlite3
class Metodo_Pago:
    def __init__(self, tipo, nombre_full, rut, num_tarjeta, fecha_vencimiento, cvv, clave):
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
            #----Validar Rut----
            suma = 0
            multi = 2
            posicion_rut_preguion = len(self.rut)-3
            posicion_rut_inicio = -1

            # multiplicion y suma de digitos
            for digito in range(posicion_rut_preguion, posicion_rut_inicio, -1):
                suma += int(self.rut[digito])*multi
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
            if not(self.rut[-1] == str(digito_verificador)):
                print("Ingreso de rut invalido!")
                return False
            else:
                print("Ingreso de rut valido!")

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



