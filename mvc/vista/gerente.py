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

        for tabla in (ventana.tablaDisponibilidadResumen, ventana.tablaVuelosEnServicio):
            tabla.setSortingEnabled(False)
            tabla.setEditTriggers(QtWidgets.QAbstractItemView.EditTrigger.NoEditTriggers)
            tabla.horizontalHeader().setSectionResizeMode(
                QtWidgets.QHeaderView.ResizeMode.Stretch
            )

        ventana.botonConsultarResumen.clicked.connect(self.mostrar_resumen_diario)

        #ventana.botonConsultarDisponibilidad.clicked.connect(self.consultar_disponibilidad)
        ventana.checkEstadoEmergencia.toggled

    def mostrar_resumen_diario(self):
        fecha_ingresada = str(self.ventana.fechaResumen.date().toPython())

        total_vendido = self.registro.buscar_ventas_totales_diarias(fecha_ingresada)
        self.ventana.labelVentasDiarias.setText(total_vendido)
        
        pasajes_vendidos = self.registro.buscar_pasajes_diarios_vendidos(fecha_ingresada)
        self.ventana.labelPasajesVendidos.setText(pasajes_vendidos)

        encomiendas_recibidas = self.registro.buscar_encomiendas_diarias_recibidas(fecha_ingresada)
        self.ventana.labelEncomiendasRecibidas.setText(encomiendas_recibidas)

        #vuelos en servicio, osea, los vuelos que estan programados o confirmados
        vuelos_confirmados = self.registro.buscar_vuelos_confirmados(fecha_ingresada)
        self.ventana.labelVuelosEnServicio.setText(vuelos_confirmados)

        #tabla disponibilidad por vuelo

    def consultar_resumen():
        pass
