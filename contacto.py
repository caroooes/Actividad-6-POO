# -*- coding: utf-8 -*-


from dataclasses import dataclass
from datetime import date
from typing import List, Optional
import tkinter as tk
from tkinter import messagebox
from tkinter import ttk

# Intentar usar tkcalendar.DateEntry si está disponible; si no, usar Entry simple.
try:
    from tkcalendar import DateEntry  # type: ignore
    _HAS_TKCALENDAR = True
except Exception:
    DateEntry = None  # type: ignore
    _HAS_TKCALENDAR = False


@dataclass
class Contacto:
    nombres: str
    apellidos: str
    fecha_nacimiento: Optional[date]  # Puede ser None
    direccion: str
    telefono: str
    correo: str

    def to_display(self) -> str:
        """Formato similar al usado en la versión Java: campos unidos por '-'"""
        fecha_str = self.fecha_nacimiento.isoformat() if self.fecha_nacimiento else ""
        return f"{self.nombres}-{self.apellidos}-{fecha_str}-{self.direccion}-{self.telefono}-{self.correo}"


class ListaContactos:
    def __init__(self):
        self._lista: List[Contacto] = []

    def agregar_contacto(self, contacto: Contacto):
        self._lista.append(contacto)

    def obtener_todos(self) -> List[Contacto]:
        return list(self._lista)


class VentanaContactoApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Detalles del contacto")
        # Configuración estética (similar a estilo CSS simple en la versión Java)
        self.root.geometry("650x320")
        self.root.resizable(False, False)

        self.lista_contactos = ListaContactos()

        # Crear el layout usando grid
        # Labels y campos
        lbl_nombres = ttk.Label(root, text="Nombres:")
        lbl_apellidos = ttk.Label(root, text="Apellidos:")
        lbl_fecha = ttk.Label(root, text="Fecha nacimiento:")
        lbl_direccion = ttk.Label(root, text="Dirección:")
        lbl_telefono = ttk.Label(root, text="Teléfono:")
        lbl_correo = ttk.Label(root, text="Correo:")

        self.entry_nombres = ttk.Entry(root)
        self.entry_apellidos = ttk.Entry(root)

        # Fecha: DateEntry si está disponible, si no, Entry con placeholder formato YYYY-MM-DD
        if _HAS_TKCALENDAR and DateEntry is not None:
            self.entry_fecha = DateEntry(root, datepattern='yyyy-mm-dd')
        else:
            self.entry_fecha = ttk.Entry(root)
            self.entry_fecha.insert(0, "")  # dejar vacío, validación posterior

        self.entry_direccion = ttk.Entry(root)
        self.entry_telefono = ttk.Entry(root)
        self.entry_correo = ttk.Entry(root)

        # Listbox para mostrar contactos
        self.listbox = tk.Listbox(root, height=15, width=40)
        self.scrollbar = ttk.Scrollbar(root, orient=tk.VERTICAL, command=self.listbox.yview)
        self.listbox.configure(yscrollcommand=self.scrollbar.set)

        # Botón agregar
        self.btn_agregar = ttk.Button(root, text="Agregar", command=self.mostrar_datos)

        # Posicionamiento (grid)
        lbl_nombres.grid(row=0, column=0, padx=8, pady=6, sticky="w")
        self.entry_nombres.grid(row=0, column=1, padx=8, pady=6, sticky="ew")

        lbl_apellidos.grid(row=1, column=0, padx=8, pady=6, sticky="w")
        self.entry_apellidos.grid(row=1, column=1, padx=8, pady=6, sticky="ew")

        lbl_fecha.grid(row=2, column=0, padx=8, pady=6, sticky="w")
        self.entry_fecha.grid(row=2, column=1, padx=8, pady=6, sticky="ew")

        lbl_direccion.grid(row=3, column=0, padx=8, pady=6, sticky="w")
        self.entry_direccion.grid(row=3, column=1, padx=8, pady=6, sticky="ew")

        lbl_telefono.grid(row=4, column=0, padx=8, pady=6, sticky="w")
        self.entry_telefono.grid(row=4, column=1, padx=8, pady=6, sticky="ew")

        lbl_correo.grid(row=5, column=0, padx=8, pady=6, sticky="w")
        self.entry_correo.grid(row=5, column=1, padx=8, pady=6, sticky="ew")

        # Listbox a la derecha ocupando varias filas
        self.listbox.grid(row=0, column=2, rowspan=7, padx=(12, 0), pady=6, sticky="ns")
        self.scrollbar.grid(row=0, column=3, rowspan=7, padx=(0, 12), pady=6, sticky="ns")

        # Botón en la parte inferior izquierda (imitando VBox con ancho máximo)
        self.btn_agregar.grid(row=6, column=0, columnspan=2, sticky="ew", padx=8, pady=(10, 6))

        # Ajustes de columnas para que la columna 1 crezca
        root.grid_columnconfigure(1, weight=1)

    def mostrar_datos(self):
        """Valida campos, crea Contacto, lo añade y lo muestra en la lista."""
        a = self.entry_nombres.get().strip()
        b = self.entry_apellidos.get().strip()
        d = self.entry_direccion.get().strip()
        e = self.entry_telefono.get().strip()
        f = self.entry_correo.get().strip()

        # Fecha: si usamos DateEntry, get_date() devuelve datetime.date; si no, leer texto y parsear
        c: Optional[date] = None
        if _HAS_TKCALENDAR and DateEntry is not None:
            try:
                # DateEntry tiene método get_date()
                c = self.entry_fecha.get_date()
            except Exception:
                # fallback: intentar parsear texto
                text = self.entry_fecha.get().strip()
                if text:
                    try:
                        c = date.fromisoformat(text)
                    except Exception:
                        messagebox.showinfo("Mensaje", "Formato de fecha inválido. Use YYYY-MM-DD.")
                        return
        else:
            text = self.entry_fecha.get().strip()
            if text:
                try:
                    c = date.fromisoformat(text)
                except Exception:
                    messagebox.showinfo("Mensaje", "Formato de fecha inválido. Use YYYY-MM-DD.")
                    return
            else:
                c = None

        # Validar campos no vacíos (la versión Java exigía no vacíos para todos menos fecha)
        if a == "" or b == "" or d == "" or e == "" or f == "":
            messagebox.showinfo("Mensaje", "Error en ingreso de datos\nNo se permiten campos vacíos")
            return

        # Crear y guardar contacto
        contacto = Contacto(nombres=a, apellidos=b, fecha_nacimiento=c, direccion=d, telefono=e, correo=f)
        self.lista_contactos.agregar_contacto(contacto)

        # Añadir a la lista gráfica
        self.listbox.insert(tk.END, contacto.to_display())

        # Limpiar campos para nueva entrada
        self.entry_nombres.delete(0, tk.END)
        self.entry_apellidos.delete(0, tk.END)
        if _HAS_TKCALENDAR and DateEntry is not None:
            # reset DateEntry to today or empty; DateEntry no tiene clear directo, usar set_date
            try:
                self.entry_fecha.set_date(date.today())
                # para dejarlo vacío (si se prefiere), se puede usar: self.entry_fecha.set_date('')
            except Exception:
                self.entry_fecha.delete(0, tk.END)
        else:
            self.entry_fecha.delete(0, tk.END)

        self.entry_direccion.delete(0, tk.END)
        self.entry_telefono.delete(0, tk.END)
        self.entry_correo.delete(0, tk.END)


def main():
    root = tk.Tk()
    app = VentanaContactoApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()