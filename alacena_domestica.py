import tkinter as tk
from tkinter import messagebox, ttk
from datetime import datetime, timedelta

class Producto:
    def __init__(self, nombre, categoria, cantidad, fecha_caducidad, umbral_minimo=1):
        self.nombre = nombre.strip().capitalize()
        self.categoria = categoria.strip().capitalize()
        self.cantidad = int(cantidad)
        self.fecha_caducidad = fecha_caducidad
        self.umbral_minimo = int(umbral_minimo)

    def esta_caducado(self, fecha_actual):
        return self.fecha_caducidad < fecha_actual

    def dias_para_caducar(self, fecha_actual):
        return (self.fecha_caducidad - fecha_actual).days

class Alacena:
    def __init__(self):
        self.productos = {}

    def registrar_o_modificar_producto(self, nombre, categoria, cantidad, fecha_caducidad, fecha_actual, umbral_minimo=1):
        if not nombre or not categoria:
            raise ValueError("El nombre y la categoría no pueden estar vacíos.")
        
        try:
            cantidad = int(cantidad)
            if cantidad <= 0:
                raise ValueError()
        except ValueError:
            raise ValueError("La cantidad debe ser un número entero mayor a cero.")

        try:
            umbral_minimo = int(umbral_minimo)
            if umbral_minimo < 0:
                raise ValueError()
        except ValueError:
            raise ValueError("El umbral mínimo debe ser un número entero mayor o igual a cero.")

        if fecha_caducidad < fecha_actual:
            raise ValueError("La fecha de caducidad no puede ser anterior a la fecha actual del sistema.")

        clave = (nombre.lower().strip(), categoria.lower().strip())

        if clave in self.productos:
            producto_existente = self.productos[clave]
            producto_existente.cantidad += cantidad
            producto_existente.umbral_minimo = umbral_minimo
            if fecha_caducidad < producto_existente.fecha_caducidad:
                producto_existente.fecha_caducidad = fecha_caducidad
            return f"¡'{producto_existente.nombre}' ya existía! Se fusionó el lote incrementando cantidad, actualizando mínimo y conservando la fecha más próxima."
        else:
            nuevo_prod = Producto(nombre, categoria, cantidad, fecha_caducidad, umbral_minimo)
            self.productos[clave] = nuevo_prod
            return f"Producto '{nuevo_prod.nombre}' registrado exitosamente en la alacena."

    def generar_lista_compras(self):
        lista_faltantes = []
        for prod in self.productos.values():
            if prod.cantidad <= prod.umbral_minimo:
                lista_faltantes.append(prod)
        return lista_faltantes

    def verificar_alertas_caducidad(self, fecha_actual, margen_dias=7):
        caducados = []
        proximos = []
        for prod in self.productos.values():
            dias = prod.dias_para_caducar(fecha_actual)
            if dias < 0:
                caducados.append(prod)
            elif dias <= margen_dias:
                proximos.append((prod, dias))
        proximos.sort(key=lambda x: x[1])
        return caducados, proximos

class AppAlacenaDomestica:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Gestión de Alacena Doméstica")
        self.root.geometry("950x670")
        self.root.minsize(850, 600)
        self.alacena = Alacena()
        self.fecha_sistema = datetime(2026, 6, 4).date()
        self._cargar_datos_prueba()
        self.crear_componentes()
        self.actualizar_todas_las_vistas()

    def _cargar_datos_prueba(self):
        self.alacena.registrar_o_modificar_producto("Leche Entera", "Lácteos", 3, datetime(2026, 6, 8).date(), self.fecha_sistema, 1)
        self.alacena.registrar_o_modificar_producto("Atún en agua", "Enlatados", 1, datetime(2026, 6, 20).date(), self.fecha_sistema, 2)
        self.alacena.registrar_o_modificar_producto("Yogher", "Lácteos", 2, datetime(2026, 6, 5).date(), self.fecha_sistema, 1)

    def crear_componentes(self):
        panel_reloj = tk.LabelFrame(self.root, text=" Reloj Simulador del Sistema ", font=("Arial", 11, "bold"), fg="#2c3e50", bg="#ecf0f1", padx=10, pady=10)
        panel_reloj.pack(fill="x", padx=15, pady=10)
        
        tk.Label(panel_reloj, text="Fecha Actual Simulada:", font=("Arial", 10), bg="#ecf0f1").pack(side="left", padx=5)
        self.lbl_fecha_display = tk.Label(panel_reloj, text=self.fecha_sistema.strftime('%d/%m/%Y'), font=("Arial", 12, "bold"), fg="#d35400", bg="#ecf0f1")
        self.lbl_fecha_display.pack(side="left", padx=10)
        
        btn_avanzar_dia = tk.Button(panel_reloj, text="+1 Día", command=lambda: self.modificar_tiempo(1), bg="#3498db", fg="white", font=("Arial", 9, "bold"))
        btn_avanzar_dia.pack(side="left", padx=5)
        
        btn_avanzar_semana = tk.Button(panel_reloj, text="+7 Días (1 Semana)", command=lambda: self.modificar_tiempo(7), bg="#2980b9", fg="white", font=("Arial", 9, "bold"))
        btn_avanzar_semana.pack(side="left", padx=5)
        
        btn_reiniciar_fecha = tk.Button(panel_reloj, text="Reset a Fecha Original", command=self.resetear_tiempo, bg="#95a5a6", fg="white", font=("Arial", 9))
        btn_reiniciar_fecha.pack(side="right", padx=5)

        contenedor_principal = tk.Frame(self.root)
        contenedor_principal.pack(fill="both", expand=True, padx=15, pady=5)
        
        panel_registro = tk.LabelFrame(contenedor_principal, text=" Registrar / Modificar Producto (UC1) ", font=("Arial", 11, "bold"), fg="#2c3e50", width=320, padx=10, pady=10)
        panel_registro.pack(side="left", fill="both", expand=False, padx=(0, 10))
        panel_registro.pack_propagate(False)
        
        tk.Label(panel_registro, text="Nombre del Producto:").pack(anchor="w", pady=(3,0))
        self.ent_nombre = tk.Entry(panel_registro, font=("Arial", 10))
        self.ent_nombre.pack(fill="x", pady=2)
        
        tk.Label(panel_registro, text="Categoría (ej: Lácteos, Carnes):").pack(anchor="w", pady=(3,0))
        self.ent_categoria = tk.Entry(panel_registro, font=("Arial", 10))
        self.ent_categoria.pack(fill="x", pady=2)
        
        tk.Label(panel_registro, text="Cantidad Inicial a ingresar:").pack(anchor="w", pady=(3,0))
        self.ent_cantidad = tk.Entry(panel_registro, font=("Arial", 10))
        self.ent_cantidad.pack(fill="x", pady=2)
        self.ent_cantidad.insert(0, "1")

        tk.Label(panel_registro, text="Mínimo permitido (Umbral Stock):").pack(anchor="w", pady=(3,0))
        self.ent_minimo = tk.Entry(panel_registro, font=("Arial", 10))
        self.ent_minimo.pack(fill="x", pady=2)
        self.ent_minimo.insert(0, "1")
        
        tk.Label(panel_registro, text="Fecha Caducidad (DD/MM/AAAA):").pack(anchor="w", pady=(3,0))
        self.ent_fecha = tk.Entry(panel_registro, font=("Arial", 10))
        self.ent_fecha.pack(fill="x", pady=2)
        self.ent_fecha.insert(0, "15/06/2026")
        
        btn_guardar = tk.Button(panel_registro, text="Guardar / Fusionar en Alacena", command=self.ejecutar_guardado, bg="#27ae60", fg="white", font=("Arial", 10, "bold"), pady=5)
        btn_guardar.pack(fill="x", pady=12)
        
        lbl_nota = tk.Label(panel_registro, text="Nota: Si el nombre y la categoría coinciden,\nel sistema fusionará las existencias de forma\natómica automáticamente.", font=("Arial", 8, "italic"), fg="#7f8c8d", justify="left")
        lbl_nota.pack(anchor="w", pady=(5, 0))

        self.notebook = ttk.Notebook(contenedor_principal)
        self.notebook.pack(side="right", fill="both", expand=True)
        
        self.tab_inventario = tk.Frame(self.notebook)
        self.notebook.add(self.tab_inventario, text=" Inventario General ")
        self.configurar_tabla_inventario()
        
        self.tab_alertas = tk.Frame(self.notebook)
        self.notebook.add(self.tab_alertas, text=" Alertas de Caducidad (UC3) ")
        self.configurar_tabla_alertas()
        
        self.tab_compras = tk.Frame(self.notebook)
        self.notebook.add(self.tab_compras, text=" Lista de Compras (UC2) ")
        self.configurar_tabla_compras()

    def configurar_tabla_inventario(self):
        columnas = ("nombre", "categoria", "cantidad", "caducidad")
        self.tabla_inv = ttk.Treeview(self.tab_inventario, columns=columnas, show="headings")
        self.tabla_inv.heading("nombre", text="Producto")
        self.tabla_inv.heading("categoria", text="Categoría")
        self.tabla_inv.heading("cantidad", text="Cantidad disp.")
        self.tabla_inv.heading("caducidad", text="F. Caducidad")
        self.tabla_inv.column("cantidad", width=100, anchor="center")
        self.tabla_inv.column("caducidad", width=120, anchor="center")
        self.tabla_inv.pack(fill="both", expand=True)
        self.tabla_inv.tag_configure("CADUCADO_GENERAL", background="#ffcdd2", foreground="#b71c1c")

    def configurar_tabla_alertas(self):
        columnas = ("nombre", "categoria", "estado", "dias")
        self.tabla_alr = ttk.Treeview(self.tab_alertas, columns=columnas, show="headings")
        self.tabla_alr.heading("nombre", text="Producto")
        self.tabla_alr.heading("categoria", text="Categoría")
        self.tabla_alr.heading("estado", text="Estado Crítico")
        self.tabla_alr.heading("dias", text="Días Restantes")
        self.tabla_alr.column("estado", width=130, anchor="center")
        self.tabla_alr.column("dias", width=110, anchor="center")
        self.tabla_alr.pack(fill="both", expand=True)
        self.tabla_alr.tag_configure("CADUCADO", background="#ffcdd2", foreground="#b71c1c")
        self.tabla_alr.tag_configure("PROXIMO", background="#ffe0b2", foreground="#e65100")

    def configurar_tabla_compras(self):
        columnas = ("nombre", "categoria", "cantidad", "motivo")
        self.tabla_cmp = ttk.Treeview(self.tab_compras, columns=columnas, show="headings")
        self.tabla_cmp.heading("nombre", text="Artículo Faltante")
        self.tabla_cmp.heading("categoria", text="Categoría")
        self.tabla_cmp.heading("cantidad", text="Stock Actual")
        self.tabla_cmp.heading("motivo", text="Acción Sugerida")
        self.tabla_cmp.column("cantidad", width=100, anchor="center")
        self.tabla_cmp.pack(fill="both", expand=True)

    def modificar_tiempo(self, dias):
        self.fecha_sistema += timedelta(days=dias)
        self.lbl_fecha_display.config(text=self.fecha_sistema.strftime('%d/%m/%Y'))
        self.actualizar_todas_las_vistas()

    def resetear_tiempo(self):
        self.fecha_sistema = datetime(2026, 6, 4).date()
        self.lbl_fecha_display.config(text=self.fecha_sistema.strftime('%d/%m/%Y'))
        self.actualizar_todas_las_vistas()

    def ejecutar_guardado(self):
        nombre = self.ent_nombre.get()
        categoria = self.ent_categoria.get()
        cantidad_raw = self.ent_cantidad.get()
        minimo_raw = self.ent_minimo.get()
        fecha_raw = self.ent_fecha.get()
        
        try:
            try:
                fecha_cad = datetime.strptime(fecha_raw.strip(), "%d/%m/%Y").date()
            except ValueError:
                raise ValueError("El formato de fecha de caducidad debe ser estrictamente DD/MM/AAAA.")

            mensaje_exito = self.alacena.registrar_o_modificar_producto(
                nombre, categoria, cantidad_raw, fecha_cad, self.fecha_sistema, minimo_raw
            )
            
            messagebox.showinfo("Operación Exitosa", mensaje_exito)
            self.ent_nombre.delete(0, tk.END)
            self.ent_categoria.delete(0, tk.END)
            self.actualizar_todas_las_vistas()
            
        except ValueError as e:
            messagebox.showerror("Error de Validación Lógica", str(e))

    def actualizar_todas_las_vistas(self):
        for item in self.tabla_inv.get_children(): self.tabla_inv.delete(item)
        for item in self.tabla_alr.get_children(): self.tabla_alr.delete(item)
        for item in self.tabla_cmp.get_children(): self.tabla_cmp.delete(item)
        
        for prod in self.alacena.productos.values():
            tags_inv = ()
            if prod.esta_caducado(self.fecha_sistema):
                tags_inv = ("CADUCADO_GENERAL",)
            
            self.tabla_inv.insert("", "end", values=(
                prod.nombre, 
                prod.categoria, 
                f"{prod.cantidad} unidades", 
                prod.fecha_caducidad.strftime('%d/%m/%Y')
            ), tags=tags_inv)
            
        caducados, proximos = self.alacena.verificar_alertas_caducidad(self.fecha_sistema)
        
        for prod in caducados:
            self.tabla_alr.insert("", "end", values=(
                prod.nombre, prod.categoria, "CADUCADO", f"{prod.dias_para_caducar(self.fecha_sistema)} días (Vencido)"
            ), tags=("CADUCADO",))
            
        for prod, dias in proximos:
            self.tabla_alr.insert("", "end", values=(
                prod.nombre, prod.categoria, "Próximo a vencer", f"{dias} días restantes"
            ), tags=("PROXIMO",))

        lista_compras = self.alacena.generar_lista_compras()
        for prod in lista_compras:
            motivo = "Reabastecer (Bajo Stock)"
            if prod.esta_caducado(self.fecha_sistema):
                motivo = "¡Vencido! Desechar y comprar lote nuevo"
            elif prod.cantidad == 0:
                motivo = "AGOTADO - Comprar Urgente"
                
            self.tabla_cmp.insert("", "end", values=(
                prod.nombre, prod.categoria, f"{prod.cantidad} disp. (Mín: {prod.umbral_minimo})", motivo
            ))

if __name__ == "__main__":
    root = tk.Tk()
    app = AppAlacenaDomestica(root)
    root.mainloop()