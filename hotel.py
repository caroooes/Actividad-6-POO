# -*- coding: utf-8 -*-


from dataclasses import dataclass, field
from datetime import datetime, date
from typing import Optional, List
import tkinter as tk
from tkinter import messagebox, simpledialog


# -----------------------------
# Modelo de datos
# -----------------------------

@dataclass
class Huesped:
    nombres: str
    apellidos: str
    documento_identidad: int
    fecha_ingreso: Optional[date] = None
    fecha_salida: Optional[date] = None

    def set_fecha_ingreso(self, fecha: date):
        self.fecha_ingreso = fecha

    def set_fecha_salida(self, fecha: date):
        self.fecha_salida = fecha

    def obtener_dias_alojamiento(self) -> int:
        """Calcula días entre fecha_ingreso y fecha_salida. Asume que ambas no son None."""
        if self.fecha_ingreso is None or self.fecha_salida is None:
            return 0
        delta = self.fecha_salida - self.fecha_ingreso
        return delta.days  # int


@dataclass
class Habitacion:
    numero: int
    disponible: bool
    precio_dia: float
    huesped: Optional[Huesped] = None


class Hotel:
    lista_habitaciones: List[Habitacion]

    def __init__(self):
        self.lista_habitaciones = []
        # crear 10 habitaciones como en el original (1-5 => 120000; 6-10 => 160000)
        for i in range(1, 11):
            precio = 120000 if i <= 5 else 160000
            self.lista_habitaciones.append(Habitacion(numero=i, disponible=True, precio_dia=precio))

    def buscar_fecha_ingreso_habitacion(self, numero: int) -> str:
        for hab in self.lista_habitaciones:
            if hab.numero == numero:
                if hab.huesped and hab.huesped.fecha_ingreso:
                    return hab.huesped.fecha_ingreso.strftime("%Y/%m/%d")
                else:
                    return ""
        return ""

    def buscar_habitacion_ocupada(self, numero: int) -> bool:
        for hab in self.lista_habitaciones:
            if hab.numero == numero and not hab.disponible:
                return True
        return False

    def obtener_habitacion_por_numero(self, numero: int) -> Optional[Habitacion]:
        for hab in self.lista_habitaciones:
            if hab.numero == numero:
                return hab
        return None


# -----------------------------
# Interfaz gráfica (tkinter)
# -----------------------------

class VentanaPrincipal(tk.Tk):
    def __init__(self, hotel: Hotel):
        super().__init__()
        self.title("Hotel")
        self.geometry("320x240")
        self.resizable(False, False)
        self.hotel = hotel
        self._crear_menu()

    def _crear_menu(self):
        menubar = tk.Menu(self)
        menu = tk.Menu(menubar, tearoff=0)
        menu.add_command(label="Consultar habitaciones", command=self.abrir_ventana_habitaciones)
        menu.add_command(label="Salida de huéspedes", command=self.solicitar_salida)
        menubar.add_cascade(label="Menú", menu=menu)
        self.config(menu=menubar)

    def abrir_ventana_habitaciones(self):
        VentanaHabitaciones(self, self.hotel)

    def solicitar_salida(self):
        try:
            numero_str = simpledialog.askstring("Salida de huéspedes", "Ingrese número de habitación (1-10):", parent=self)
            if numero_str is None:
                return
            numero = int(numero_str)
            if numero < 1 or numero > 10:
                messagebox.showinfo("Mensaje", "El número de habitación debe estar entre 1 y 10")
                return
            if self.hotel.buscar_habitacion_ocupada(numero):
                VentanaSalida(self, self.hotel, numero)
            else:
                messagebox.showinfo("Mensaje", "La habitación ingresada no ha sido ocupada")
        except ValueError:
            messagebox.showerror("Error", "Campo nulo o error en formato de número")


class VentanaHabitaciones(tk.Toplevel):
    def __init__(self, master: tk.Tk, hotel: Hotel):
        super().__init__(master)
        self.title("Habitaciones")
        self.geometry("760x260")
        self.resizable(False, False)
        self.hotel = hotel
        self._crear_componentes()

    def _crear_componentes(self):
        # Mostrar 10 habitaciones y su disponibilidad en una grilla
        frame = tk.Frame(self)
        frame.pack(padx=10, pady=10, fill="both", expand=True)

        # Primera fila: habitaciones 1..5
        for idx in range(5):
            hab = self.hotel.lista_habitaciones[idx]
            col = idx
            lbl_hab = tk.Label(frame, text=f"Habitación {hab.numero}")
            lbl_hab.grid(row=0, column=col, padx=20, pady=(0, 5))
            estado = "Disponible" if hab.disponible else "No disponible"
            lbl_disp = tk.Label(frame, text=estado)
            lbl_disp.grid(row=1, column=col, padx=20)

        # Segunda fila: habitaciones 6..10
        for idx in range(5, 10):
            hab = self.hotel.lista_habitaciones[idx]
            col = idx - 5
            lbl_hab = tk.Label(frame, text=f"Habitación {hab.numero}")
            lbl_hab.grid(row=2, column=col, padx=20, pady=(20, 5))
            estado = "Disponible" if hab.disponible else "No disponible"
            lbl_disp = tk.Label(frame, text=estado)
            lbl_disp.grid(row=3, column=col, padx=20)

        # Selector para reservar
        lbl_sel = tk.Label(frame, text="Habitación a reservar:")
        lbl_sel.grid(row=4, column=0, columnspan=2, pady=(20, 0), sticky="w")

        self.spin_var = tk.StringVar(value="1")
        spin = tk.Spinbox(frame, from_=1, to=10, textvariable=self.spin_var, width=5)
        spin.grid(row=4, column=2, sticky="w", padx=(0, 20))

        btn_aceptar = tk.Button(frame, text="Aceptar", command=self.aceptar)
        btn_aceptar.grid(row=4, column=4, sticky="e", padx=10)

    def aceptar(self):
        try:
            num = int(self.spin_var.get())
            if not self.hotel.buscar_habitacion_ocupada(num):
                VentanaIngreso(self, self.hotel, num)
                self.withdraw()  # ocultar lista mientras se ingresa huésped
            else:
                messagebox.showinfo("Mensaje", "La habitación está ocupada")
        except ValueError:
            messagebox.showerror("Error", "Número de habitación inválido")


class VentanaIngreso(tk.Toplevel):
    def __init__(self, master: tk.Tk, hotel: Hotel, numero_habitacion: int):
        super().__init__(master)
        self.title("Ingreso")
        self.geometry("360x260")
        self.resizable(False, False)
        self.hotel = hotel
        self.numero_habitacion = numero_habitacion
        self.habitacion_reservada: Optional[Habitacion] = None
        self._crear_componentes()

    def _crear_componentes(self):
        frm = tk.Frame(self)
        frm.pack(padx=10, pady=10, fill="x")

        tk.Label(frm, text=f"Habitación: {self.numero_habitacion}").grid(row=0, column=0, sticky="w", columnspan=2)

        tk.Label(frm, text="Fecha (aaaa-mm-dd):").grid(row=1, column=0, sticky="w", pady=(10, 0))
        self.campo_fecha_ingreso = tk.Entry(frm)
        self.campo_fecha_ingreso.grid(row=1, column=1, sticky="ew", pady=(10, 0))

        tk.Label(frm, text="Huésped").grid(row=2, column=0, sticky="w", pady=(10, 0))
        tk.Label(frm, text="Nombre:").grid(row=3, column=0, sticky="w")
        self.campo_nombre = tk.Entry(frm)
        self.campo_nombre.grid(row=3, column=1, sticky="ew")

        tk.Label(frm, text="Apellidos:").grid(row=4, column=0, sticky="w")
        self.campo_apellidos = tk.Entry(frm)
        self.campo_apellidos.grid(row=4, column=1, sticky="ew")

        tk.Label(frm, text="Doc. Identidad:").grid(row=5, column=0, sticky="w")
        self.campo_documento = tk.Entry(frm)
        self.campo_documento.grid(row=5, column=1, sticky="ew")

        btn_aceptar = tk.Button(frm, text="Aceptar", command=self.aceptar)
        btn_aceptar.grid(row=6, column=0, pady=(15, 0))
        btn_cancelar = tk.Button(frm, text="Cancelar", command=self.cancelar)
        btn_cancelar.grid(row=6, column=1, pady=(15, 0))

    def aceptar(self):
        posicion = -1
        for i, hab in enumerate(self.hotel.lista_habitaciones):
            if hab.numero == self.numero_habitacion:
                posicion = i
                try:
                    fecha_str = self.campo_fecha_ingreso.get().strip()
                    fecha = datetime.strptime(fecha_str, "%Y-%m-%d").date()
                    nombre = self.campo_nombre.get().strip()
                    apellidos = self.campo_apellidos.get().strip()
                    doc = int(self.campo_documento.get().strip())

                    # Crear huésped y asignar
                    huesped = Huesped(nombres=nombre, apellidos=apellidos, documento_identidad=doc)
                    huesped.set_fecha_ingreso(fecha)
                    hab.huesped = huesped
                    hab.disponible = False
                    self.hotel.lista_habitaciones[posicion] = hab

                    messagebox.showinfo("Mensaje", "El huésped ha sido registrado")
                    self.destroy()
                    # si el padre era una VentanaHabitaciones oculta, la hacemos visible de nuevo
                    if isinstance(self.master, VentanaHabitaciones):
                        try:
                            self.master.deiconify()
                        except Exception:
                            pass
                    break
                except ValueError:
                    messagebox.showerror("Error", "Campo nulo o error en formato de número")
                    return
                except Exception:
                    messagebox.showerror("Mensaje", "La fecha no está en el formato solicitado")
                    return

    def cancelar(self):
        # si el padre era una VentanaHabitaciones oculta, la hacemos visible de nuevo
        if isinstance(self.master, VentanaHabitaciones):
            try:
                self.master.deiconify()
            except Exception:
                pass
        self.destroy()


class VentanaSalida(tk.Toplevel):
    def __init__(self, master: tk.Tk, hotel: Hotel, numero_habitacion: int):
        super().__init__(master)
        self.title("Salida huéspedes")
        self.geometry("360x300")
        self.resizable(False, False)
        self.hotel = hotel
        self.numero_habitacion = numero_habitacion
        self.posicion_habitacion = None
        self.habitacion_ocupada: Optional[Habitacion] = None
        self._crear_componentes()
        self._cargar_datos_iniciales()

    def _crear_componentes(self):
        frm = tk.Frame(self)
        frm.pack(padx=10, pady=10, fill="x")

        self.lbl_habitacion = tk.Label(frm, text=f"Habitación: {self.numero_habitacion}")
        self.lbl_habitacion.grid(row=0, column=0, sticky="w")

        self.lbl_fecha_ingreso = tk.Label(frm, text="Fecha de ingreso: ")
        self.lbl_fecha_ingreso.grid(row=1, column=0, sticky="w", pady=(5, 0))

        tk.Label(frm, text="Fecha de salida (aaaa-mm-dd):").grid(row=2, column=0, sticky="w", pady=(10, 0))
        self.campo_fecha_salida = tk.Entry(frm)
        self.campo_fecha_salida.grid(row=3, column=0, sticky="ew")

        self.btn_calcular = tk.Button(frm, text="Calcular", command=self.calcular)
        self.btn_calcular.grid(row=4, column=0, sticky="w", pady=(10, 0))

        self.lbl_cantidad_dias = tk.Label(frm, text="Cantidad de días: ")
        self.lbl_cantidad_dias.grid(row=5, column=0, sticky="w", pady=(10, 0))

        self.lbl_total_pago = tk.Label(frm, text="Total: $")
        self.lbl_total_pago.grid(row=6, column=0, sticky="w", pady=(10, 0))

        self.btn_registrar_salida = tk.Button(frm, text="RegistrarSalida", command=self.registrar_salida)
        self.btn_registrar_salida.grid(row=7, column=0, sticky="w", pady=(15, 0))
        self.btn_registrar_salida.config(state="disabled")

    def _cargar_datos_iniciales(self):
        # buscar habitación y fecha de ingreso
        for i, hab in enumerate(self.hotel.lista_habitaciones):
            if hab.numero == self.numero_habitacion:
                self.posicion_habitacion = i
                self.habitacion_ocupada = hab
                fecha_ingreso_str = ""
                if hab.huesped and hab.huesped.fecha_ingreso:
                    fecha_ingreso_str = hab.huesped.fecha_ingreso.strftime("%Y/%m/%d")
                self.lbl_fecha_ingreso.config(text=f"Fecha de ingreso: {fecha_ingreso_str}")
                break

    def calcular(self):
        fecha_salida_str = self.campo_fecha_salida.get().strip()
        if not self.habitacion_ocupada or not self.habitacion_ocupada.huesped:
            messagebox.showerror("Error", "No se encuentra huésped en la habitación")
            return
        try:
            fecha_salida = datetime.strptime(fecha_salida_str, "%Y-%m-%d").date()
            fecha_ingreso = self.habitacion_ocupada.huesped.fecha_ingreso
            if fecha_ingreso is None:
                messagebox.showerror("Error", "Fecha de ingreso no registrada")
                return
            # validar que salida > ingreso
            if fecha_salida <= fecha_ingreso:
                messagebox.showinfo("Mensaje", "La fecha de salida es menor que la de ingreso")
                return
            # setear fecha salida temporalmente al huésped (para cálculo)
            self.habitacion_ocupada.huesped.set_fecha_salida(fecha_salida)
            cantidad = self.habitacion_ocupada.huesped.obtener_dias_alojamiento()
            self.lbl_cantidad_dias.config(text=f"Cantidad de días: {cantidad}")
            valor = cantidad * self.habitacion_ocupada.precio_dia
            self.lbl_total_pago.config(text=f"Total: ${valor}")
            self.btn_registrar_salida.config(state="normal")
        except ValueError:
            messagebox.showerror("Mensaje", "La fecha no está en el formato solicitado")

    def registrar_salida(self):
        if not self.habitacion_ocupada:
            return
        # liberar habitación
        self.habitacion_ocupada.huesped = None
        self.habitacion_ocupada.disponible = True
        # actualizar en lista del hotel
        if self.posicion_habitacion is not None:
            self.hotel.lista_habitaciones[self.posicion_habitacion] = self.habitacion_ocupada
        messagebox.showinfo("Mensaje", "Se ha registrado la salida del huésped")
        self.destroy()


# -----------------------------
# Punto de entrada
# -----------------------------
def main():
    hotel = Hotel()
    app = VentanaPrincipal(hotel)
    app.mainloop()


if __name__ == "__main__":
    main()
