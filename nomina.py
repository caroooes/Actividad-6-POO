# -*- coding: utf-8 -*-


# nomina.py
from dataclasses import dataclass
from enum import Enum
from typing import List
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog
import os

# -----------------------
# Datos / Modelo
# -----------------------

class TipoCargo(Enum):
    DIRECTIVO = "Directivo"
    ESTRATEGICO = "Estratégico"
    OPERATIVO = "Operativo"

class TipoGenero(Enum):
    MASCULINO = "Masculino"
    FEMENINO = "Femenino"

@dataclass
class Empleado:
    nombre: str
    apellidos: str
    cargo: TipoCargo
    genero: TipoGenero
    salario_dia: float
    dias_trabajados: int
    otros_ingresos: float
    pagos_salud: float
    aporte_pensiones: float

    def calcular_nomina(self) -> float:
        return (self.salario_dia * self.dias_trabajados) + self.otros_ingresos - self.pagos_salud - self.aporte_pensiones

class ListaEmpleados:
    def __init__(self):
        self.lista: List[Empleado] = []
        self.total_nomina: float = 0.0

    def agregar_empleado(self, e: Empleado):
        self.lista.append(e)

    def calcular_total_nomina(self) -> float:
        # recalcula desde cero (evita acumulación duplicada)
        self.total_nomina = sum(e.calcular_nomina() for e in self.lista)
        return self.total_nomina

    def obtener_matriz(self):
        # Devuelve lista de filas [nombre, apellidos, salario_formateado]
        filas = []
        self.total_nomina = 0.0
        for e in self.lista:
            sueldo = e.calcular_nomina()
            filas.append([e.nombre, e.apellidos, f"{sueldo:.2f}"])
            self.total_nomina += sueldo
        return filas

    def convertir_texto(self) -> str:
        partes = []
        for e in self.lista:
            partes.append(
                f"Nombre = {e.nombre}\n"
                f"Apellidos = {e.apellidos}\n"
                f"Cargo = {e.cargo.value}\n"
                f"Género = {e.genero.value}\n"
                f"Salario por día = ${e.salario_dia:.2f}\n"
                f"Días trabajados = {e.dias_trabajados}\n"
                f"Otros ingresos = ${e.otros_ingresos:.2f}\n"
                f"Pagos salud = ${e.pagos_salud:.2f}\n"
                f"Aportes pensiones = ${e.aporte_pensiones:.2f}\n\n"
            )
        total = self.calcular_total_nomina()
        partes.append(f"Total nómina = ${total:.2f}\n")
        return "".join(partes)

# -----------------------
# Interfaz gráfica (tkinter)
# -----------------------

class AddEmployeeWindow(tk.Toplevel):
    def __init__(self, parent, lista: ListaEmpleados):
        super().__init__(parent)
        self.title("Agregar Empleado")
        self.geometry("360x430")
        self.resizable(False, False)
        self.lista = lista
        self.create_widgets()

    def create_widgets(self):
        padx = 8
        pady = 6

        # Labels + entries
        row = 0
        tk.Label(self, text="Nombre:").grid(row=row, column=0, sticky="w", padx=padx, pady=pady)
        self.entry_nombre = tk.Entry(self, width=28)
        self.entry_nombre.grid(row=row, column=1, padx=padx, pady=pady)

        row += 1
        tk.Label(self, text="Apellidos:").grid(row=row, column=0, sticky="w", padx=padx, pady=pady)
        self.entry_apellidos = tk.Entry(self, width=28)
        self.entry_apellidos.grid(row=row, column=1, padx=padx, pady=pady)

        row += 1
        tk.Label(self, text="Cargo:").grid(row=row, column=0, sticky="w", padx=padx, pady=pady)
        self.combo_cargo = ttk.Combobox(self, values=[c.value for c in TipoCargo], state="readonly", width=25)
        self.combo_cargo.current(0)
        self.combo_cargo.grid(row=row, column=1, padx=padx, pady=pady)

        row += 1
        tk.Label(self, text="Género:").grid(row=row, column=0, sticky="w", padx=padx, pady=pady)
        self.genero_var = tk.StringVar(value=TipoGenero.MASCULINO.value)
        frame_gen = tk.Frame(self)
        frame_gen.grid(row=row, column=1, padx=padx, pady=pady, sticky="w")
        tk.Radiobutton(frame_gen, text="Masculino", variable=self.genero_var, value=TipoGenero.MASCULINO.value).pack(anchor="w")
        tk.Radiobutton(frame_gen, text="Femenino", variable=self.genero_var, value=TipoGenero.FEMENINO.value).pack(anchor="w")

        row += 1
        tk.Label(self, text="Salario por día:").grid(row=row, column=0, sticky="w", padx=padx, pady=pady)
        self.entry_salario = tk.Entry(self, width=28)
        self.entry_salario.grid(row=row, column=1, padx=padx, pady=pady)

        row += 1
        tk.Label(self, text="Días trabajados al mes:").grid(row=row, column=0, sticky="w", padx=padx, pady=pady)
        self.spin_dias = tk.Spinbox(self, from_=1, to=31, width=5)
        self.spin_dias.delete(0, "end")
        self.spin_dias.insert(0, "30")
        self.spin_dias.grid(row=row, column=1, padx=padx, pady=pady, sticky="w")

        row += 1
        tk.Label(self, text="Otros ingresos:").grid(row=row, column=0, sticky="w", padx=padx, pady=pady)
        self.entry_otros = tk.Entry(self, width=28)
        self.entry_otros.grid(row=row, column=1, padx=padx, pady=pady)

        row += 1
        tk.Label(self, text="Pagos por salud:").grid(row=row, column=0, sticky="w", padx=padx, pady=pady)
        self.entry_salud = tk.Entry(self, width=28)
        self.entry_salud.grid(row=row, column=1, padx=padx, pady=pady)

        row += 1
        tk.Label(self, text="Aportes pensiones:").grid(row=row, column=0, sticky="w", padx=padx, pady=pady)
        self.entry_pensiones = tk.Entry(self, width=28)
        self.entry_pensiones.grid(row=row, column=1, padx=padx, pady=pady)

        # Buttons
        row += 1
        btn_frame = tk.Frame(self)
        btn_frame.grid(row=row, column=0, columnspan=2, pady=12)
        tk.Button(btn_frame, text="Agregar", command=self.anadir_empleado, width=12).pack(side="left", padx=8)
        tk.Button(btn_frame, text="Borrar campos", command=self.limpiar_campos, width=12).pack(side="left", padx=8)

    def limpiar_campos(self):
        self.entry_nombre.delete(0, "end")
        self.entry_apellidos.delete(0, "end")
        self.combo_cargo.current(0)
        self.genero_var.set(TipoGenero.MASCULINO.value)
        self.entry_salario.delete(0, "end")
        self.spin_dias.delete(0, "end")
        self.spin_dias.insert(0, "30")
        self.entry_otros.delete(0, "end")
        self.entry_salud.delete(0, "end")
        self.entry_pensiones.delete(0, "end")

    def anadir_empleado(self):
        try:
            nombre = self.entry_nombre.get().strip()
            apellidos = self.entry_apellidos.get().strip()
            cargo_txt = self.combo_cargo.get()
            genero_txt = self.genero_var.get()
            salario = float(self.entry_salario.get())
            dias = int(self.spin_dias.get())
            otros = float(self.entry_otros.get() or 0.0)
            salud = float(self.entry_salud.get() or 0.0)
            pensiones = float(self.entry_pensiones.get() or 0.0)

            if not nombre or not apellidos:
                raise ValueError("Nombre y apellidos son obligatorios")

            cargo = next(c for c in TipoCargo if c.value == cargo_txt)
            genero = next(g for g in TipoGenero if g.value == genero_txt)

            e = Empleado(nombre=nombre, apellidos=apellidos, cargo=cargo,
                         genero=genero, salario_dia=salario, dias_trabajados=dias,
                         otros_ingresos=otros, pagos_salud=salud, aporte_pensiones=pensiones)
            self.lista.agregar_empleado(e)
            messagebox.showinfo("Mensaje", "El empleado ha sido agregado")
            self.limpiar_campos()
        except Exception as ex:
            messagebox.showerror("Error", f"Campo nulo o error en formato de número.\n{ex}")

class PayrollWindow(tk.Toplevel):
    def __init__(self, parent, lista: ListaEmpleados):
        super().__init__(parent)
        self.title("Nómina de Empleados")
        self.geometry("480x320")
        self.resizable(False, False)
        self.lista = lista
        self.create_widgets()
        self.cargar_datos()

    def create_widgets(self):
        tk.Label(self, text="Lista de empleados:").pack(anchor="w", padx=10, pady=(10,0))

        # Treeview como tabla
        columns = ("nombre", "apellidos", "sueldo")
        self.tree = ttk.Treeview(self, columns=columns, show="headings", height=10)
        self.tree.heading("nombre", text="NOMBRE")
        self.tree.heading("apellidos", text="APELLIDOS")
        self.tree.heading("sueldo", text="SUELDO")
        self.tree.column("nombre", width=160)
        self.tree.column("apellidos", width=160)
        self.tree.column("sueldo", width=100, anchor="e")
        self.tree.pack(padx=10, pady=6)

        self.lbl_total = tk.Label(self, text="Total nómina mensual = $0.00", font=("Arial", 10, "bold"))
        self.lbl_total.pack(anchor="w", padx=10, pady=10)

    def cargar_datos(self):
        # limpiar
        for r in self.tree.get_children():
            self.tree.delete(r)
        filas = self.lista.obtener_matriz()
        for f in filas:
            self.tree.insert("", "end", values=f)
        total = self.lista.total_nomina
        self.lbl_total.config(text=f"Total nómina mensual = ${total:.2f}")

class MainWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Nómina")
        self.geometry("280x380")
        self.resizable(False, False)
        self.lista_empleados = ListaEmpleados()
        self.create_widgets()

    def create_widgets(self):
        # Menu
        menubar = tk.Menu(self)
        menu = tk.Menu(menubar, tearoff=0)
        menu.add_command(label="Agregar empleado", command=self.abrir_agregar)
        menu.add_command(label="Calcular nómina", command=self.abrir_nomina)
        menu.add_separator()
        menu.add_command(label="Guardar archivo", command=self.guardar_archivo)
        menubar.add_cascade(label="Menú", menu=menu)
        self.config(menu=menubar)

        # Simple content (empty frame). The Java UI had no other controls on main window.
        frame = tk.Frame(self)
        frame.pack(expand=True, fill="both")

    def abrir_agregar(self):
        AddEmployeeWindow(self, self.lista_empleados)

    def abrir_nomina(self):
        PayrollWindow(self, self.lista_empleados)

    def guardar_archivo(self):
        # Solo directorio (como hace el Java JFileChooser con DIRECTORIES_ONLY)
        carpeta = filedialog.askdirectory(title="Seleccione carpeta para guardar Nómina.txt")
        if not carpeta:
            return
        try:
            contenido = self.lista_empleados.convertir_texto()
            ruta = os.path.join(carpeta, "Nómina.txt")
            with open(ruta, "w", encoding="utf-8") as f:
                f.write(contenido)
            messagebox.showinfo("Mensaje", f"El archivo de la nómina Nómina.txt se ha creado en {carpeta}")
        except Exception as e:
            messagebox.showerror("Error", f"Ocurrió un error al guardar el archivo:\n{e}")

# -----------------------
# Punto de entrada
# -----------------------

def main():
    app = MainWindow()
    app.mainloop()

if __name__ == "__main__":
    main()
