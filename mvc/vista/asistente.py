from pathlib import Path
import re
import sqlite3

from PySide6 import QtCore, QtUiTools, QtWidgets
from mvc.modelo.AerodromoModelo import AerodromoModelo, Cliente, Encomienda, Reserva


class VentanaAsistente:
    def __init__(self, registro):
        ruta = Path(__file__).resolve().parent / "ui" / "asistente.ui"
        self.ventana = QtUiTools.QUiLoader().load(str(ruta))
        self.registro = registro
        self.formato = QtCore.QLocale("es_CL")

        # La tabla y la lista siguen el mismo orden para elegir el vuelo de cada fila.
        self.vuelos_pasajes = []
        self.vuelos_encomiendas = []
        self.filas_registros = []
        self.vuelo_pasaje = None
        self.vuelo_encomienda = None
        self.registro_elegido = None

        self.preparar_pantalla()

    def preparar_pantalla(self):
        ventana = self.ventana
        destinos = sorted({vuelo.destino.nombre for vuelo in self.registro.vuelos})
        horas = sorted({vuelo.hora.strftime("%H:%M") for vuelo in self.registro.vuelos})
        ventana.comboDestinoPasajes.addItems(destinos)
        ventana.comboDestinoEncomiendas.addItems(destinos)
        ventana.comboDestinoRegistro.addItems(destinos)
        ventana.comboHoraPasajes.addItems(horas)
        ventana.comboHoraEncomiendas.addItems(horas)
        ventana.fechaPasajes.setDate(QtCore.QDate.currentDate())
        ventana.fechaEncomiendas.setDate(QtCore.QDate.currentDate())

        for tabla in (ventana.tablaVuelos, ventana.tablaVuelosEncomienda,
        ventana.tablaRegistros):
            tabla.setSortingEnabled(False)
            tabla.setEditTriggers(QtWidgets.QAbstractItemView.EditTrigger.NoEditTriggers)
            tabla.horizontalHeader().setSectionResizeMode(
                QtWidgets.QHeaderView.ResizeMode.Stretch
            )

        ventana.botonBuscarPasajes.clicked.connect(self.buscar_pasajes)
        ventana.botonSeleccionar.clicked.connect(self.seleccionar_pasaje)
        ventana.tablaVuelos.itemSelectionChanged.connect(self.cambiar_fila_pasaje)
        ventana.botonRegistrarPasaje.clicked.connect(self.registrar_pasaje)

        ventana.botonBuscarEncomiendas.clicked.connect(self.buscar_encomiendas)
        ventana.botonSeleccionarEncomienda.clicked.connect(self.seleccionar_encomienda)
        ventana.tablaVuelosEncomienda.itemSelectionChanged.connect(self.cambiar_fila_encomienda)
        ventana.pesoEncomienda.textChanged.connect(self.actualizar_cotizacion)
        ventana.botonRegistrarEncomienda.clicked.connect(self.registrar_encomienda)

        ventana.botonFiltrarRegistros.clicked.connect(self.mostrar_registros)
        ventana.tablaRegistros.itemSelectionChanged.connect(self.cambiar_fila_registro)
        ventana.botonConsultarRegistro.clicked.connect(self.consultar_registro)
        ventana.botonCancelarRegistro.clicked.connect(self.cancelar_registro)
        ventana.pestanasAsistente.currentChanged.connect(self.actualizar_pestana)

        for control in (ventana.fila_labelDescuentoFrecuente, ventana.labelReglaFrecuente,
                        ventana.checkExencionPasaje, ventana.labelAyudaExencion):
            control.hide()
        ventana.botonEditarRegistro.setEnabled(False)

        self.buscar_pasajes()
        self.buscar_encomiendas()
        self.mostrar_registros()

    def precio(self, monto):
        return "$" + self.formato.toString(monto)

    def fecha_y_hora(self, vuelo):
        return f"{vuelo.fecha:%d/%m/%Y} · {vuelo.hora:%H:%M}"

    def buscar_vuelos(self, destino, fecha, hora):
        encontrados = []
        for vuelo in self.registro.buscar_por_destino(destino):
            if vuelo.fecha != fecha or vuelo.estado != "programado":
                continue
            if hora == "Cualquiera" or vuelo.hora.strftime("%H:%M") == hora:
                encontrados.append(vuelo)
        return encontrados

    def llenar_tabla(self, tabla, filas):
        tabla.clearSelection()
        tabla.setRowCount(len(filas))
        for numero, valores in enumerate(filas):
            for columna, valor in enumerate(valores):
                tabla.setItem(numero, columna, QtWidgets.QTableWidgetItem(str(valor)))

    def fila_seleccionada(self, tabla):
        filas = tabla.selectionModel().selectedRows()
        return filas[0].row() if filas else -1

    def buscar_pasajes(self):
        ventana = self.ventana
        self.vuelos_pasajes = self.buscar_vuelos(
            ventana.comboDestinoPasajes.currentText(),
            ventana.fechaPasajes.date().toPython(),
            ventana.comboHoraPasajes.currentText(),
        )

        filas = []
        for vuelo in self.vuelos_pasajes:
            filas.append((vuelo.codigo, vuelo.hora.strftime("%H:%M"), vuelo.avion.modelo,
                len(vuelo.asientos_libres()), self.precio(vuelo.destino.precio_pasaje)))

        self.llenar_tabla(ventana.tablaVuelos, filas)
        self.cambiar_fila_pasaje()
        ventana.labelAyudaPasajes.setText("" if filas else "No hay vuelos para esta búsqueda.")

    def cambiar_fila_pasaje(self):
        ventana = self.ventana
        self.vuelo_pasaje = None
        ventana.botonSeleccionar.setEnabled(self.fila_seleccionada(ventana.tablaVuelos) >= 0)
        ventana.labelVueloPasaje.setText("Selecciona un vuelo para ver el detalle.")
        ventana.labelCotizacionPasaje.setText("—")
        ventana.labelTotalPasaje.setText("—")
        ventana.listaAsientos.clear()
        ventana.botonRegistrarPasaje.setEnabled(False)
        ventana.labelAyudaPasajes.clear()

    def seleccionar_pasaje(self):
        ventana = self.ventana
        fila = self.fila_seleccionada(ventana.tablaVuelos)
        if fila < 0:
            return
        vuelo = self.vuelos_pasajes[fila]
        self.vuelo_pasaje = vuelo
        ventana.labelVueloPasaje.setText(
            f"{vuelo.destino.nombre} · {self.fecha_y_hora(vuelo)} · {vuelo.avion.modelo}"
        )
        precio = self.precio(vuelo.destino.precio_pasaje)
        ventana.labelCotizacionPasaje.setText(precio)
        ventana.labelTotalPasaje.setText(precio)

        libres = vuelo.asientos_libres()
        ventana.listaAsientos.clear()
        for numero in range(1, vuelo.avion.capacidad_pasajeros + 1):
            item = QtWidgets.QListWidgetItem(str(numero))
            if str(numero) not in libres:
                item.setFlags(QtCore.Qt.ItemFlag.NoItemFlags)
                item.setToolTip("Asiento ocupado")
            ventana.listaAsientos.addItem(item)

        ventana.botonRegistrarPasaje.setEnabled(bool(libres))
        ventana.labelAyudaPasajes.setText("" if libres else "Este vuelo no tiene asientos libres.")

    def registrar_pasaje(self):
        ventana = self.ventana
        vuelo = self.vuelo_pasaje
        if vuelo is None:
            return

        rut = ventana.campoRutPasajero.text().strip()
        nombre = ventana.campoPasajero.text().strip()
        asientos = ventana.listaAsientos.selectedItems()
        if not rut or not nombre or not asientos:
            ventana.labelAyudaPasajes.setText("Ingresa el RUT, el nombre y elige un asiento.")
            return
        if not AerodromoModelo.validacion_rut(rut):
            ventana.labelAyudaPasajes.setText("RUT inválido. Usa el formato sin puntos y con guion.")
            return
        if ventana.comboPagoPasaje.currentIndex() <= 0:
            ventana.labelAyudaPasajes.setText("Elige un medio de pago.")
            return
        medio_pago = ventana.comboPagoPasaje.currentText()
        asiento = asientos[0].text()
        # Revisamos el asiento al confirmar por si se ocupó después de mostrarlo.
        if asiento not in vuelo.asientos_libres():
            self.seleccionar_pasaje()
            ventana.labelAyudaPasajes.setText("Ese asiento está ocupado. Elige otro.")
            return

        cliente = Cliente(rut, nombre, False)
        try:
            numero = self.registro.agregar_reserva(vuelo, cliente, asiento, "confirmada", medio_pago)
        except sqlite3.Error:
            ventana.labelAyudaPasajes.setText("No se pudo guardar el pasaje. Intenta de nuevo.")
            return
        if numero is None:
            ventana.labelAyudaPasajes.setText("Ese asiento ya está ocupado. Vuelve a buscar el vuelo.")
            return

        # Actualizamos el vuelo cuando ya se guardaron el pasaje y su venta
        vuelo.reservas.append(Reserva(numero, vuelo.codigo, cliente, asiento, "confirmada"))
        ventana.campoRutPasajero.clear()
        ventana.campoPasajero.clear()
        ventana.comboPagoPasaje.setCurrentIndex(0)
        self.buscar_pasajes()
        self.mostrar_registros()
        ventana.labelAyudaPasajes.setText(f"Pasaje registrado. Folio {numero}.")

    def buscar_encomiendas(self):
        ventana = self.ventana
        self.vuelos_encomiendas = self.buscar_vuelos(
            ventana.comboDestinoEncomiendas.currentText(),
            ventana.fechaEncomiendas.date().toPython(),
            ventana.comboHoraEncomiendas.currentText(),
        )

        filas = []
        for vuelo in self.vuelos_encomiendas:
            filas.append((vuelo.codigo, vuelo.hora.strftime("%H:%M"), vuelo.avion.modelo,
                f"{self.formato.toString(vuelo.carga_libre())} kg", self.precio(vuelo.destino.precio_por_kg)))

        self.llenar_tabla(ventana.tablaVuelosEncomienda, filas)
        self.cambiar_fila_encomienda()
        ventana.labelAyudaEncomiendas.setText("" if filas else "No hay vuelos para esta búsqueda.")

    def cambiar_fila_encomienda(self):
        ventana = self.ventana
        self.vuelo_encomienda = None
        fila = self.fila_seleccionada(ventana.tablaVuelosEncomienda)
        ventana.botonSeleccionarEncomienda.setEnabled(fila >= 0)
        ventana.labelVueloEncomienda.setText("Selecciona un vuelo para ver el detalle.")
        for etiqueta in (ventana.labelPesoRecibido, ventana.labelCargaLibreEnvio,
                        ventana.labelTarifaKg, ventana.labelFechaEntrega,
                        ventana.labelTotalEncomienda):
            etiqueta.setText("—")
        ventana.botonRegistrarEncomienda.setEnabled(False)
        ventana.labelAyudaEncomiendas.clear()

    def seleccionar_encomienda(self):
        ventana = self.ventana
        fila = self.fila_seleccionada(ventana.tablaVuelosEncomienda)
        if fila < 0:
            return
        vuelo = self.vuelos_encomiendas[fila]
        self.vuelo_encomienda = vuelo
        ventana.labelVueloEncomienda.setText(
            f"{vuelo.destino.nombre} · {self.fecha_y_hora(vuelo)} · {vuelo.avion.modelo}"
        )
        ventana.labelFechaEntrega.setText(vuelo.fecha.strftime("%d/%m/%Y"))
        ventana.labelFechaEntrega.setToolTip("Fecha de salida del vuelo seleccionado.")
        self.actualizar_cotizacion()

    def leer_peso_encomienda(self):
        texto = self.ventana.pesoEncomienda.text().strip()
        if not re.fullmatch(r"[0-9]+(?:[,.][0-9]{1,2})?", texto):
            return None
        peso = float(texto.replace(",", "."))
        if 0 < peso <= 1800:
            return peso
        return None

    def actualizar_cotizacion(self):
        vuelo = self.vuelo_encomienda
        if vuelo is None:
            return
        ventana = self.ventana
        peso = self.leer_peso_encomienda()
        carga_libre = vuelo.carga_libre()
        tarifa = vuelo.destino.precio_por_kg
        ventana.labelCargaLibreEnvio.setText(f"{self.formato.toString(carga_libre)} kg")
        ventana.labelTarifaKg.setText(self.precio(tarifa))
        ventana.botonRegistrarEncomienda.setEnabled(peso is not None and peso <= carga_libre)
        if peso is None:
            ventana.labelPesoRecibido.setText("—")
            ventana.labelTotalEncomienda.setText("—")
            ventana.labelAyudaEncomiendas.setText("Ingresa de 0,01 a 1.800 kg con hasta dos decimales.")
            return

        ventana.labelPesoRecibido.setText(f"{self.formato.toString(peso)} kg")
        ventana.labelTotalEncomienda.setText(self.precio(vuelo.precio_encomienda(peso)))
        if peso > carga_libre:
            ventana.labelAyudaEncomiendas.setText("El peso supera la carga libre de este vuelo.")
        else:
            ventana.labelAyudaEncomiendas.clear()

    def registrar_encomienda(self):
        ventana = self.ventana
        vuelo = self.vuelo_encomienda
        if vuelo is None:
            return

        peso = self.leer_peso_encomienda()
        # La carga puede haber cambiado desde que mostramos la cotización
        if peso is None or peso > vuelo.carga_libre():
            self.actualizar_cotizacion()
            return

        rut = ventana.campoRutRemitente.text().strip()
        nombre = ventana.campoRemitente.text().strip()
        if not rut or not nombre:
            ventana.labelAyudaEncomiendas.setText("Ingresa el RUT y el nombre del remitente.")
            return
        if not AerodromoModelo.validacion_rut(rut):
            ventana.labelAyudaEncomiendas.setText("RUT inválido. Usa el formato sin puntos y con guion.")
            return
        if ventana.comboPagoEncomienda.currentIndex() <= 0:
            ventana.labelAyudaEncomiendas.setText("Elige un medio de pago.")
            return
        medio_pago = ventana.comboPagoEncomienda.currentText()
        cliente = Cliente(rut, nombre, False)
        try:
            numero = self.registro.agregar_encomienda(vuelo, cliente, peso, "registrada", medio_pago)
        except sqlite3.Error:
            ventana.labelAyudaEncomiendas.setText("No se pudo guardar la encomienda. Intenta de nuevo.")
            return
        if numero is None:
            ventana.labelAyudaEncomiendas.setText("La carga libre cambió. Vuelve a buscar el vuelo.")
            return

        vuelo.encomiendas.append(Encomienda(numero, vuelo.codigo, cliente, peso, "registrada"))
        ventana.campoRutRemitente.clear()
        ventana.campoRemitente.clear()
        ventana.comboPagoEncomienda.setCurrentIndex(0)
        self.buscar_encomiendas()
        ventana.pesoEncomienda.clear()
        self.mostrar_registros()
        ventana.labelAyudaEncomiendas.setText(f"Encomienda registrada. Folio {numero}.")

    def actualizar_pestana(self):
        if self.ventana.pestanasAsistente.currentWidget() == self.ventana.paginaRegistros:
            self.mostrar_registros()

    def mostrar_registros(self):
        ventana = self.ventana
        folio = ventana.campoFolioRegistro.text().strip()
        tipo = ventana.comboTipoRegistro.currentText()
        destino = ventana.comboDestinoRegistro.currentText()
        self.filas_registros = []
        filas = []

        for operacion_tipo, vuelo, operacion in self.registro.operaciones():
            if folio and folio != str(operacion.numero):
                continue
            if tipo != "Todos" and tipo != operacion_tipo:
                continue
            nombre_destino = vuelo.destino.nombre if vuelo else "Vuelo sin identificar"
            if destino != "Todos" and destino != nombre_destino:
                continue
            self.filas_registros.append((operacion_tipo, vuelo, operacion))
            filas.append((operacion.numero, operacion_tipo, nombre_destino,
                        (operacion.estado or "sin estado").capitalize()))

        self.llenar_tabla(ventana.tablaRegistros, filas)
        self.cambiar_fila_registro()
        if not filas:
            ventana.labelDetalleRegistro.setText("No hay operaciones para esta búsqueda.")

    def cambiar_fila_registro(self):
        ventana = self.ventana
        self.registro_elegido = None
        ventana.botonCancelarRegistro.setEnabled(False)
        ventana.botonConsultarRegistro.setEnabled(self.fila_seleccionada(ventana.tablaRegistros) >= 0)
        ventana.labelDetalleRegistro.setText("Selecciona una fila para ver el detalle.")

    def consultar_registro(self):
        ventana = self.ventana
        fila = self.fila_seleccionada(ventana.tablaRegistros)
        if fila < 0:
            return
        tipo, vuelo, operacion = self.filas_registros[fila]
        self.registro_elegido = (tipo, operacion)
        if vuelo is None:
            salida = f"Vuelo sin identificar · Código anterior: {operacion.codigo_vuelo or '—'}"
        else:
            salida = f"{vuelo.destino.nombre} · {self.fecha_y_hora(vuelo)} · {vuelo.codigo}"
        detalle = (
            f"{tipo} · Folio {operacion.numero} · {(operacion.estado or 'sin estado').capitalize()}\n"
            f"{salida}\n"
            f"{operacion.cliente.nombre} · {operacion.cliente.rut}\n"
        )
        if tipo == "Pasaje":
            detalle += f"Asiento {operacion.asiento}"
        else:
            peso = operacion.peso_kg
            detalle += "Peso sin registrar" if peso is None else f"Peso: {self.formato.toString(peso)} kg"
        ventana.labelDetalleRegistro.setText(detalle)
        ventana.botonCancelarRegistro.setEnabled(operacion.estado != "cancelada")

    def cancelar_registro(self):
        if self.registro_elegido is None:
            return
        tipo, operacion = self.registro_elegido
        if operacion.estado == "cancelada":
            return
        respuesta = QtWidgets.QMessageBox.question(
            self.ventana, "Cancelar operación", f"¿Cancelar el folio {operacion.numero}?",
            QtWidgets.QMessageBox.StandardButton.Yes | QtWidgets.QMessageBox.StandardButton.No,
            QtWidgets.QMessageBox.StandardButton.No,
        )
        if respuesta != QtWidgets.QMessageBox.StandardButton.Yes:
            return

        try:
            guardada = self.registro.cancelar_operacion(tipo, operacion.numero)
        except sqlite3.Error:
            ventana = self.ventana
            ventana.labelDetalleRegistro.setText("No se pudo guardar la cancelación. Intenta de nuevo.")
            return
        if not guardada:
            self.ventana.labelDetalleRegistro.setText("No se encontró el folio para cancelar.")
            return

        # Cambiamos el estado para que el folio siga visible en el historial.
        operacion.estado = "cancelada"
        self.buscar_pasajes()
        self.buscar_encomiendas()
        self.mostrar_registros()
        self.ventana.labelDetalleRegistro.setText(f"Se canceló el folio {operacion.numero}.")
