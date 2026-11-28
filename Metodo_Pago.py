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
        if self.tipo == "DEBITO":
            #----Rut----
            suma = 0
            multi = 2
            posicion_rut_preguion = len(self.rut)-3
            posicion_rut_inicio = -1

            #multiplicion y suma de digitos
            for digito in range(posicion_rut_preguion, posicion_rut_inicio, -1):
                print(f"\nSuma:{suma}")
                print(f"multi:{multi}")
                suma += int(self.rut[digito])*multi
                multi += 1
                if multi > 7:
                    multi = 2

            #obtener digito verificador
            digito_verificador = 11 - (suma%11)
            if digito_verificador == 11:
                digito_verificador = 0
            elif digito_verificador == 10:
                digito_verificador = "k"
            print("digito Verificador: "+ str(digito_verificador))

            #evaluacion del digito verificador
            if not(self.rut[-1] == str(digito_verificador)):
                print("Ingreso de rut invalido!")
                return False
            else:
                print("Ingreso de rut correcto!")

            #----Clave---- 
            #(se deberia de compararar con la base datos SQL, pero por mientras 67 )
            if not(self.clave == 6767):
                print("Clave incorrecta!")
                return False
            else:
                print("Ingreso de clave correcta!")
            
            return True
        
        elif self.tipo == "CREDITO":
            #(se deberia de comparara con la base datos SQL, pero por mientras 67 )
            #----Nombre completo----
            if not(self.nombre_full.upper() == "SIXSEVEN"):
                print("Ingreso de nombre incorrecto!")
                return False
            else:
                print("Ingreso de nombre completo correcto!")

            #----Numero de tarjeta----
            if not(self.num_tarjeta == 6767):
                print("Ingreso de num tarjeta incorrecto!")
                return False
            else:
                print("Ingreso de numero de tarjeta correcta!")

            #----Fecha de nacimiento----
            if not(self.fecha_vencimiento == "6767"):
                print("Ingreso de fecha de nacimiento incorrecto!")
                return False
            else:
                print("Ingreso de fecha de nacimiento correcta!")

            #----CVV----
            if not(self.cvv == 6767):
                print("Ingreso de cvv incorrecto!")
                return False
            else:
                print("Ingreso de cvv correcto!")
            
            #----Clave----
            if not(self.clave == 6767):
                print("Clave incorrecta!")
                return False
            else:
                print("Ingreso de clave correcta!")
            
            return True
        
        else:
            return False

