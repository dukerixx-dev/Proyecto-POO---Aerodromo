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
        ventana.fechaVuelosServicio.setDate(QtCore.QDate.currentDate())

        for tabla in (ventana.tablaDisponibilidadResumen, ventana.tablaVuelosEnServicio):
            tabla.setSortingEnabled(False)
            tabla.setEditTriggers(QtWidgets.QAbstractItemView.EditTrigger.NoEditTriggers)
            tabla.horizontalHeader().setSectionResizeMode(
                QtWidgets.QHeaderView.ResizeMode.Stretch
            )

        ventana.botonConsultarResumen.clicked.connect(self.mostrar_resumen_diario)
        ventana.botonConsultarDisponibilidad.clicked.connect(self.consultar_disponibilidad)
        ventana.botonConsultarDisponibilidad.setEnabled(True)
        ventana.fechaResumen.dateChanged.connect(self.mostrar_resumen_diario)
        ventana.fechaVuelosServicio.dateChanged.connect(self.consultar_disponibilidad)
        self.mostrar_resumen_diario()
        self.consultar_disponibilidad()

    def mostrar_resumen_diario(self):
        ventana = self.ventana
        fecha = ventana.fechaResumen.date().toPython()
        vuelos = self.registro.buscar_vuelos_programados(fecha)
        ventana.labelVuelosEnServicio.setText(str(len(vuelos)))
        self.llenar_disponibilidad(ventana.tablaDisponibilidadResumen, vuelos)

        fecha_ingresada = fecha.isoformat()
        try:
            total_vendido = self.registro.buscar_ventas_totales_diarias(fecha_ingresada)
            pasajes_vendidos = self.registro.buscar_pasajes_diarios_vendidos(fecha_ingresada)
            encomiendas_recibidas = self.registro.buscar_encomiendas_diarias_recibidas(fecha_ingresada)
        except sqlite3.Error:
            ventana.labelVentasDiarias.setText("No se pudo consultar")
            ventana.labelPasajesVendidos.setText("—")
            ventana.labelEncomiendasRecibidas.setText("—")
            return

        ventana.labelVentasDiarias.setText("$" + self.formato.toString(float(total_vendido)))
        ventana.labelPasajesVendidos.setText(str(pasajes_vendidos))
        ventana.labelEncomiendasRecibidas.setText(str(encomiendas_recibidas))

    def consultar_disponibilidad(self):
        ventana = self.ventana
        fecha = ventana.fechaVuelosServicio.date().toPython()
        vuelos = self.registro.buscar_vuelos_programados(fecha)
        self.llenar_disponibilidad(ventana.tablaVuelosEnServicio, vuelos)

    def llenar_disponibilidad(self, tabla, vuelos):
        tabla.setRowCount(0)
        tabla.setRowCount(len(vuelos))
        for fila, vuelo in enumerate(vuelos):
            valores = (vuelo.codigo, vuelo.hora.strftime("%H:%M"), vuelo.destino.nombre,
                       str(len(vuelo.asientos_libres())), self.formato.toString(vuelo.carga_libre()) + " kg")
            for columna, valor in enumerate(valores):
                tabla.setItem(fila, columna, QtWidgets.QTableWidgetItem(valor))
