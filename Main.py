#time guarda una hora y un minuto especifico, time(8, 0) son las 8:00 am
#timedelta representa un dia, lo sumamos para poder pasar a siguiente fecha
from datetime import date, time, timedelta

#Path nos ayuda a encontrar destinos.ui y Qtcore sirve para poner la fecha de hoy en el calendario 
#interfaz usando PySide6 designer
from PySide6 import QtCore, QtUiTools, QtWidgets
from pathlib import Path
# Importamos las clases a usar en main
from Destino import Destino
from Avion import Avion 
from Vuelo import Vuelo
from Registro import Registro
from Metodo_Pago import Metodo_Pago
from Personal import Personal

# De vista.py traemos las funciones para pedir un destino
# mostrar los vuelos encontrados y mostrar los medios de pago disponibles
from Vista import pedir_destino, mostrar_vuelos, mostrar_medios_pago

def cargar_vuelos(registro):
    # Cree los aviones con sus respectivos atributos

    cessna_310 = Avion("AV01", "Cessna 310", 5, 910)
    caravan = Avion("AV02", "Cessna 208 Caravan", 9, 1315)
    let_410 = Avion("AV03", "LET 410 UVP-E20", 19, 1800)

    # Guarde cada destino con sus respectivos nombre, precio del pasaje y precio por kilo

    cochamo = Destino("Cochamo", 20000, 5000)
    puelo_bajo = Destino("Puelo Bajo", 20000, 5000)
    contao = Destino("Contao", 20000, 5000)
    rio_negro = Destino("Rio Negro", 25000, 6000)
    pupelde = Destino("Pupelde", 25000, 6000)
    chepu = Destino("Chepu", 30000, 8000)
    ayacara = Destino("Ayacara", 30000, 8000)
    pillan = Destino("Pillan", 40000, 12000)
    renihue = Destino("Renihue", 40000, 12000)
    isla_quenac = Destino("Isla Quenac", 40000, 12000)
    palqui = Destino("Palqui", 40000, 12000)
    chaiten = Destino("Chaiten", 50000, 15000)
    santa_barbara = Destino("Santa Barbara", 50000, 15000)    

#Guardamos los destinos y aviones en diccionarios para facilitar su acceso 
    registro.aviones = {a.modelo: a for a in [cessna_310, caravan, let_410]}
    registro.destinos = {d.nombre: d for d in [
        cochamo, puelo_bajo, contao, rio_negro, pupelde, chepu, ayacara,
        pillan, renihue, isla_quenac, palqui, chaiten, santa_barbara]}


# Usamos una lista de tuplas para almacenar las salidas que se repiten cada dia
# En cada fila se agruparon 3 datos en orden, el destino, avion y la hora de salida
    salidas = [
        (cochamo, cessna_310, time(8, 0)),
        (puelo_bajo, caravan, time(8, 0)),
        (contao, let_410, time(8, 0)),
        (rio_negro, cessna_310, time(10, 30)),
        (pupelde, caravan, time(10, 30)),
        (chepu, let_410, time(10, 30)),
        (ayacara, cessna_310, time(13, 0)),
        (pillan, caravan, time(13, 0)),
        (renihue, let_410, time(13, 0)),
        (isla_quenac, cessna_310, time(15, 30)),
        (palqui, caravan, time(15, 30)),
        (chaiten, let_410, time(15, 30)),
        (santa_barbara, cessna_310, time(18, 0)),
    ]

    numero = 1
    fecha = date.today()

    # Mediante un ciclo for damos 1 vuelta por cada dia como ejemplo
    # Con esto leemos las 13 filas para esta fecha
    # En la primera vuelta destino, avion y hora toman los valores de la primera tupla
    for dia in range(7):
        for destino, avion, hora in salidas: 
            # Con str convertimos el numero en texto para poder formar V1, V2, V3 y asi es meramente estetico 
            # y en parte igual facil de entender visualmente 
            codigo = "V" + str(numero)  
            vuelo = Vuelo(codigo, destino, avion, fecha, hora, "programado")
            registro.agregar_vuelo(vuelo) # Guardamos el vuelo que acabamos de crear en el registro
            numero = numero + 1 # Asi mismo aumentamos el numero para ir aumentando el codigo del vuelo tipo V2, V3, etc

        fecha = fecha + timedelta(days=1) # Sumamos un dia a la fecha para la siguiente vuelta del ciclo for

# El objetivo de esta clase es que pueda entregar el registro a la ventana de destinos
# para que esta pueda mostrar los vuelos disponibles a un destino en si con su fecha 
class VentanaDestinos:
    def __init__(self, registro):
        # Guardamos el registro que Main ya llenó con los vuelos

        self.registro = registro

        # __file__ indica dónde está Main.py
        # .parent nos deja en la carpeta que contiene Main.py
        carpeta_proyecto = Path(__file__).resolve().parent

        # Aquí unimos las carpetas y el nombre del archivo para facilitar encontrar destinos.ui 
        ruta = carpeta_proyecto / "ui" / "destinos.ui"

        # El cargador lee el diseño que tenemos en Qt Designer y de paso crea los controles que ya definimos en .ui
        cargador = QtUiTools.QUiLoader()
        self.ventana = cargador.load(str(ruta))

        # ventana y self.ventana se refieren a la misma ventana
        ventana = self.ventana

        # Ponemos la fecha de hoy y quitamos las opciones de ejemplo
        ventana.fechaVuelo.setDate(QtCore.QDate.currentDate())
        ventana.comboBox.clear()
        ventana.comboBox_2.clear()
        ventana.comboBox_2.addItem("Cualquiera")

        # Llenamos las opciones con los datos de los vuelos que tenemos en el registro
        for vuelo in self.registro.vuelos:
            destino = vuelo.destino.nombre

            # strftime convierte la hora a un texto como "08:00".
            hora = vuelo.hora.strftime("%H:%M")

            # findText nos devuelve -1 si el nombre aún no está en las opciones para evitar repetir destinos y horas
            if ventana.comboBox.findText(destino) == -1:
                ventana.comboBox.addItem(destino)

            if ventana.comboBox_2.findText(hora) == -1:
                ventana.comboBox_2.addItem(hora)

        # Cada grupo reúne los controles de una fila del mockup, el orden en que esta es hora, avion, asientos, carga y botón Seleccionar
        self.filas = [(ventana.label_11, ventana.label_12, ventana.label_13, ventana.label_14, ventana.pushButton_2),(ventana.label_15, ventana.label_18, ventana.label_17, ventana.label_16, ventana.pushButton_3),(ventana.label_19, ventana.label_21, ventana.label_22, ventana.label_20, ventana.pushButton_4),]

        self.ocultar_resultados()

        # Cada clic en Buscar llama al método buscar_vuelos
        ventana.pushButton.clicked.connect(self.buscar_vuelos)

    def ocultar_resultados(self):
        # Recorremos las filas y ocultamos los controles de cada una
        # los ocultamos por que de esa manera si se hace una nueva busqueda no se mezclan los resultados anteriores
        for fila in self.filas:
            for control in fila:
                control.hide()

        # También ocultamos las tarifas hasta que haya resultados, por lo mismo que ocultamos los resultados anteriores
        self.ventana.label_23.hide()
        self.ventana.label_24.hide()

    def buscar_vuelos(self):
        ventana = self.ventana

        # Leemos lo que la persona eligió en la pantalla
        destino = ventana.comboBox.currentText()
        fecha = ventana.fechaVuelo.date().toPython()
        hora = ventana.comboBox_2.currentText()

        # Registro ya sabe buscar por destino, entonces con el ciclo for recorremos los vuelos que coinciden con el destino elegido
        # De esos vuelos, conservamos los que coinciden en fecha y hora
        encontrados = []

        for vuelo in self.registro.buscar_por_destino(destino):
            hora_vuelo = vuelo.hora.strftime("%H:%M")

            misma_fecha = vuelo.fecha == fecha

            hora_permitida = hora == "Cualquiera" or hora == hora_vuelo

            if misma_fecha and hora_permitida:
                encontrados.append(vuelo)

        # Quitamos las filas anteriores antes de mostrar las nuevas
        self.ocultar_resultados()

        # Si la lista quedo vacia mostramos el mensaje y con el return logramos no ejecutar todo lo demas
        # En caso de que si haya vuelos disponibles mostramos el mensaje acorde y continuamos 
        if len(encontrados) == 0:
            ventana.label_6.setText(f"No hay vuelos disponibles a {destino}")
            return

        ventana.label_6.setText(f"Vuelos disponibles a {destino}")

        # zip junta el primer vuelo con la primera fila, el segundo con la segunda, y así hasta donde alcancen las filas
        # es decir si hay mas vuelos que filas los vuelos que sobran no se van a mostrar, y si hay menos vuelos que filas las filas que sobran se quedan ocultas 
        for fila, vuelo in zip(self.filas, encontrados):
            texto_hora, texto_avion, texto_asientos, texto_carga, boton = fila

            texto_hora.setText(vuelo.hora.strftime("%H:%M"))
            texto_avion.setText(vuelo.avion.modelo)

            # Calculamos la cantidad de los asientos libres para poder mostrarlo en la ventana
            capacidad_asientos = vuelo.avion.capacidad_pasajeros
            asientos_libres = capacidad_asientos - len(vuelo.reservas)
            texto_asientos.setText(f"{asientos_libres}/{capacidad_asientos}")

            # Si el vuelo no tiene encomiendas, mostramos la capacidad completa 
            capacidad_carga = vuelo.avion.capacidad_carga_kg
            if len(vuelo.encomiendas) == 0:
                texto_carga.setText(f"{capacidad_carga} kg")
            else:
                # Cuando se agreguen los pesos, recien podremos calcular la capacidad por kg disponible
                texto_carga.setText("Esperando el peso para calcular")

            boton.setEnabled(False)
            for control in fila:
                control.show()

        # Todos los vuelos encontrados son del mismo destino, podemos tomar el primero y de ahi sacar las tarifas para ese destino
        tarifas = encontrados[0].destino
        ventana.label_23.setText(f"Tarifa de pasaje: ${tarifas.precio_pasaje}")
        ventana.label_24.setText(
            f"Tarifa de encomienda: ${tarifas.precio_por_kg} por kg"
        )
        ventana.label_23.show()
        ventana.label_24.show()


if __name__ == "__main__":

    app = QtWidgets.QApplication([])
    registro = Registro()
    cargar_vuelos(registro)

    # Le pasamos los vuelos a la ventana antes de mostrarla
    destinos = VentanaDestinos(registro)
    destinos.ventana.show()
    app.exec()