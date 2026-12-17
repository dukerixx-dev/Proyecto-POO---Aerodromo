from pathlib import Path
from datetime import datetime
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
        ventana.botonExportarTexto.clicked.connect(self.exportar_texto)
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

    def exportar_texto(self):
        archivo, _ = QtWidgets.QFileDialog.getSaveFileName(
            self.ventana, "Guardar registro en texto",
            "AeroChinquihue_registros.txt", "Archivos de texto (*.txt)"
        )
        if not archivo:
            return
        if not archivo.lower().endswith(".txt"):
            archivo += ".txt"

        try:
            vuelos, reservas, encomiendas, ventas = self.registro.datos_para_reporte()
        except sqlite3.Error:
            QtWidgets.QMessageBox.warning(
                self.ventana, "Registro en texto", "No se pudieron consultar los datos."
            )
            return

        def salida(vuelo):
            return (
                f"{vuelo.codigo} | {vuelo.destino.nombre} | {vuelo.avion.modelo} | "
                f"{vuelo.fecha:%d/%m/%Y} {vuelo.hora:%H:%M}"
            )

        lineas = [
            "REGISTRO DE AEROCHINQUIHUE",
            f"Generado el {datetime.now():%d/%m/%Y %H:%M}",
            "",
            "VUELOS DEL CALENDARIO Y SALIDAS RECUPERADAS",
        ]
        for vuelo in sorted(self.registro.vuelos, key=lambda v: (v.fecha, v.hora, v.codigo)):
            lineas.append(
                f"{salida(vuelo)} | Estado: {vuelo.estado} | "
                f"Asientos libres: {len(vuelo.asientos_libres())} | "
                f"Carga libre: {self.formato.toString(vuelo.carga_libre())} kg"
            )
        if not self.registro.vuelos:
            lineas.append("Sin vuelos")

        for titulo, filas, unidad in (
            ("PASAJES", reservas, "Asiento"),
            ("ENCOMIENDAS", encomiendas, "Peso"),
        ):
            lineas.extend(("", titulo))
            if not filas:
                lineas.append("Sin registros")
            for folio, codigo, valor, estado, vuelo_id in filas:
                vuelo = vuelos.get(vuelo_id)
                if vuelo:
                    viaje = salida(vuelo)
                else:
                    viaje = f"Vuelo sin identificar | Código anterior: {codigo or '—'}"
                if unidad == "Peso" and valor is not None:
                    valor = self.formato.toString(valor) + " kg"
                dato = valor if valor is not None else "—"
                lineas.append(
                    f"Folio {folio} | {viaje} | {unidad}: {dato} | "
                    f"Estado: {estado or 'sin estado'}"
                )

        lineas.extend(("", "VENTAS"))
        if not ventas:
            lineas.append("Sin ventas")
        for fecha, tipo, folio, base, descuento, total, medio in ventas:
            numero = folio if folio is not None else "—"
            lineas.append(
                f"Fecha: {fecha or '—'} | Tipo: {tipo or 'sin identificar'} | "
                f"Folio: {numero} | Base: {base} | "
                f"Descuento: {descuento} | Total: {total} | Medio: {medio or '—'}"
            )

        # QSaveFile conserva el archivo anterior si no se completa la escritura
        destino = QtCore.QSaveFile(archivo)
        if not destino.open(QtCore.QIODevice.OpenModeFlag.WriteOnly):
            QtWidgets.QMessageBox.warning(
                self.ventana, "Registro en texto", "No se pudo abrir el archivo para guardar."
            )
            return
        contenido = ("\n".join(lineas) + "\n").encode("utf-8")
        if destino.write(contenido) != len(contenido):
            destino.cancelWriting()
            QtWidgets.QMessageBox.warning(
                self.ventana, "Registro en texto", "No se pudo escribir el archivo completo."
            )
            return
        if not destino.commit():
            QtWidgets.QMessageBox.warning(
                self.ventana, "Registro en texto", "No se pudo guardar el archivo."
            )
            return
        QtWidgets.QMessageBox.information(
            self.ventana, "Registro en texto", "El archivo se guardó correctamente."
        )

    def llenar_disponibilidad(self, tabla, vuelos):
        tabla.setRowCount(0)
        tabla.setRowCount(len(vuelos))
        for fila, vuelo in enumerate(vuelos):
            valores = (vuelo.codigo, vuelo.hora.strftime("%H:%M"), vuelo.destino.nombre,
                       str(len(vuelo.asientos_libres())), self.formato.toString(vuelo.carga_libre()) + " kg")
            for columna, valor in enumerate(valores):
                tabla.setItem(fila, columna, QtWidgets.QTableWidgetItem(valor))
