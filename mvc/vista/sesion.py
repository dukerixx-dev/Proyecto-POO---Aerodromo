from contextlib import closing
from pathlib import Path
import sqlite3

from PySide6 import QtCore, QtUiTools

from mvc.modelo.AsistenteModelo import BASE_DATOS
from mvc.vista.asistente import VentanaAsistente
from mvc.vista.gerente import VentanaGerente


CARPETA_VISTA = Path(__file__).resolve().parent


class VentanaSesion:
    def __init__(self, registro):
        self.registro = registro
        self.asistente = None
        self.gerente = None
        self.ventana_activa = None
        recurso = CARPETA_VISTA / "recursos" / "aerochinquihue.rcc"
        if not QtCore.QResource.registerResource(str(recurso)):
            raise RuntimeError(f"No se pudo registrar el recurso de acceso: {recurso}")

        self.ventana = self.cargar_formulario("inicio_sesion.ui")
        self.ventana.botonIngresar.clicked.connect(self.ingresar)
        self.ventana.campoRut.returnPressed.connect(self.ventana.campoContrasena.setFocus)
        self.ventana.campoContrasena.returnPressed.connect(self.ingresar)
        self.ventana.campoRut.textEdited.connect(self.ventana.labelErrorLogin.clear)
        self.ventana.campoContrasena.textEdited.connect(self.ventana.labelErrorLogin.clear)

    def cargar_formulario(self, nombre):
        ruta = CARPETA_VISTA / "ui" / nombre
        return QtUiTools.QUiLoader().load(str(ruta))

    def ingresar(self):
        rut = self.ventana.campoRut.text().strip()
        contrasena = self.ventana.campoContrasena.text()
        aviso = self.ventana.labelErrorLogin
        if not rut or not contrasena:
            aviso.setText("Ingresa tu RUT y contraseña.")
            return

        try:
            with closing(sqlite3.connect(BASE_DATOS.as_uri() + "?mode=ro", uri=True)) as base:
                cargos = base.execute(
                    "SELECT DISTINCT cargo FROM sesion WHERE rut = ? AND password = ? LIMIT 2",
                    (rut, contrasena),
                ).fetchall()
        except sqlite3.Error:
            aviso.setText("No se pudo consultar la base de datos de sesión.")
            return

        if not cargos:
            aviso.setText("RUT o contraseña incorrectos.")
            return
        if len(cargos) > 1:
            aviso.setText("La cuenta tiene más de un cargo. Contacta a administración.")
            return

        cargo = cargos[0][0]
        if cargo == "personal":
            self.asistente = VentanaAsistente(self.registro)
            nueva_ventana = self.asistente.ventana
        elif cargo == "gerente":
            self.gerente = VentanaGerente(self.registro)
            nueva_ventana = self.gerente.ventana
        else:
            aviso.setText("La cuenta no tiene un cargo habilitado.")
            return

        self.ventana_activa = nueva_ventana
        nueva_ventana.botonCerrarSesion.setEnabled(True)
        nueva_ventana.botonCerrarSesion.clicked.connect(self.cerrar_sesion)
        nueva_ventana.show()
        self.ventana.campoContrasena.clear()
        self.ventana.hide()

    def cerrar_sesion(self):
        # Usamos el mismo registro para conservar las operaciones al volver a entrar.
        ventana_anterior = self.ventana_activa
        self.ventana.campoRut.clear()
        self.ventana.labelErrorLogin.clear()
        self.ventana.show()
        self.ventana.campoRut.setFocus()
        ventana_anterior.close()
        ventana_anterior.deleteLater()
        self.ventana_activa = None
        self.asistente = None
        self.gerente = None
