from pathlib import Path
import sqlite3

from PySide6 import QtCore, QtUiTools, QtWidgets

class VentanaGerente:
    def __init__(self, registro):
        ruta = Path(__file__).resolve().parent / "ui" / "gerente.ui"
        self.ventana = QtUiTools.QUiLoader().load(str(ruta))
        self.registro = registro
        self.formato = QtCore.QLocale("es_CL")

        self.preparar_pantalla()

    def preparar_pantalla(self):
        ventana = self.ventana

        ventana.fechaResumen.setDate(QtCore.QDate.currentDate())

        ventana.botonConsultarResumen.clicked.connect(self.mostrar_resumen_diario)
        ventana.botonConsultarDisponibilidad.clicked.connect(self.consultar_resumen)
        ventana.checkEstadoEmergencia.toggled

    def mostrar_resumen_diario(self):
        cur_db = self.registro.self.cur
        #total vendido
        #if fecha_vuelo_db == fecha_ingresada
        ventas_fecha_db= cur_db.execute("SELECT fecha_ventas FROM ventas")

        #pasajes vendidos
        #if fecha_pasaje == fecha_ingresada
            #contar SELECT 
            #fetchall
        ventas_fecha_db= self.registro.self.cur.execute("SELECT fecha_ventas FROM ventas")

        #encomiendas recibidas
        #if fecha_encomienda == fecha_ingresada

        #vuelos en servicio
        #a que se refiere?, que estan en vuelo o no?

        #tabla disponibilidad por vuelo

    def consultar_resumen():
        pass
