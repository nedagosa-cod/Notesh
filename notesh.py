import tkinter as tk
from tkinter import font
import threading
import ctypes
import keyboard
import json
import os
from pystray import Icon, Menu, MenuItem
from PIL import Image, ImageDraw

# Constantes de la API de Windows
WDA_EXCLUDEFROMCAPTURE = 0x00000011

class NoteshApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Notesh")
        
        # Eliminar bordes y ocultar de la barra de tareas
        self.root.overrideredirect(True)
        # Siempre por encima
        self.root.attributes("-topmost", True)
        
        # Tamaño basado en la imagen (más alargada)
        self.root.geometry("350x450+100+100")
        
        # Colores del tema
        self.is_dark_mode = True
        self.themes = {
            "dark": {
                "bg_color": "#111111",
                "fg_color": "#e0e0e0",
                "toolbar_bg": "#111111",
                "border_color": "#cccccc",
                "active_bg": "#333333",
                "fade_color": "#666666"
            },
            "light": {
                "bg_color": "#ffffff",
                "fg_color": "#111111",
                "toolbar_bg": "#f5f5f5",
                "border_color": "#888888",
                "active_bg": "#dddddd",
                "fade_color": "#aaaaaa"
            }
        }
        self.bg_color = self.themes["dark"]["bg_color"]
        self.fg_color = self.themes["dark"]["fg_color"]
        self.toolbar_bg = self.themes["dark"]["toolbar_bg"]
        self.border_color = self.themes["dark"]["border_color"]
        self.active_bg = self.themes["dark"]["active_bg"]
        self.fade_color = self.themes["dark"]["fade_color"]
        
        self.root.configure(bg=self.bg_color)
        
        # --- Borde dibujado principal ---
        # Para simular la imagen (línea blanca que encierra todo), ponemos un frame exterior
        self.border_frame = tk.Frame(self.root, bg=self.border_color, bd=0, padx=2, pady=2)
        self.border_frame.pack(fill="both", expand=True)
        
        # Contenedor interior oscuro
        self.inner_frame = tk.Frame(self.border_frame, bg=self.bg_color, bd=0)
        self.inner_frame.pack(fill="both", expand=True)
        
        # --- Barra de título ---
        self.title_bar = tk.Frame(self.inner_frame, bg=self.bg_color, relief="flat", bd=0, height=30)
        self.title_bar.pack(expand=False, fill="x", pady=(5, 0))
        self.title_bar.pack_propagate(False)
        
        self.title_label = tk.Label(self.title_bar, text="Notesh", bg=self.bg_color, fg=self.fg_color, font=("Segoe UI", 11, "bold"))
        self.title_label.pack(side="left", padx=10)
        
        # Separador doble bajo el título (estilo imagen)
        self.sep1 = tk.Frame(self.inner_frame, bg=self.border_color, height=1)
        self.sep1.pack(fill="x", padx=10, pady=(2, 1))
        self.sep2 = tk.Frame(self.inner_frame, bg=self.border_color, height=1)
        self.sep2.pack(fill="x", padx=10, pady=(0, 5))
        
        # Eventos para arrastrar (asignados a la barra de título y etiqueta)
        for widget in [self.title_bar, self.title_label]:
            widget.bind("<ButtonPress-1>", self.start_move)
            widget.bind("<ButtonRelease-1>", self.stop_move)
            widget.bind("<B1-Motion>", self.do_move)
            
        # --- Toolbar inferior ---
        # Separador doble sobre el toolbar
        self.sep3 = tk.Frame(self.inner_frame, bg=self.border_color, height=1)
        self.sep3.pack(side="bottom", fill="x", padx=10, pady=(1, 5))
        self.sep4 = tk.Frame(self.inner_frame, bg=self.border_color, height=1)
        self.sep4.pack(side="bottom", fill="x", padx=10, pady=(5, 0))
        
        self.toolbar = tk.Frame(self.inner_frame, bg=self.toolbar_bg, height=45)
        self.toolbar.pack(side="bottom", fill="x", pady=2)
        self.toolbar.pack_propagate(False)
        
        # --- Bordes para redimensionar toda la ventana ---
        border_thickness = 4
        self.resizer_top = tk.Frame(self.root, bg=self.border_color, cursor="size_ns")
        self.resizer_bottom = tk.Frame(self.root, bg=self.border_color, cursor="size_ns")
        self.resizer_left = tk.Frame(self.root, bg=self.border_color, cursor="size_we")
        self.resizer_right = tk.Frame(self.root, bg=self.border_color, cursor="size_we")
        self.resizer_nw = tk.Frame(self.root, bg=self.border_color, cursor="size_nw_se")
        self.resizer_ne = tk.Frame(self.root, bg=self.border_color, cursor="size_ne_sw")
        self.resizer_sw = tk.Frame(self.root, bg=self.border_color, cursor="size_ne_sw")
        self.resizer_se = tk.Frame(self.root, bg=self.border_color, cursor="size_nw_se")
        
        self.resizer_top.place(x=border_thickness, y=0, relwidth=1.0, width=-2*border_thickness, height=border_thickness)
        self.resizer_bottom.place(x=border_thickness, rely=1.0, y=-border_thickness, relwidth=1.0, width=-2*border_thickness, height=border_thickness)
        self.resizer_left.place(x=0, y=border_thickness, relheight=1.0, height=-2*border_thickness, width=border_thickness)
        self.resizer_right.place(relx=1.0, x=-border_thickness, y=border_thickness, relheight=1.0, height=-2*border_thickness, width=border_thickness)
        
        self.resizer_nw.place(x=0, y=0, width=border_thickness, height=border_thickness)
        self.resizer_ne.place(relx=1.0, x=-border_thickness, y=0, width=border_thickness, height=border_thickness)
        self.resizer_sw.place(x=0, rely=1.0, y=-border_thickness, width=border_thickness, height=border_thickness)
        self.resizer_se.place(relx=1.0, x=-border_thickness, rely=1.0, y=-border_thickness, width=border_thickness, height=border_thickness)
        
        self.resizers = {
            self.resizer_top: "size_ns", self.resizer_bottom: "size_ns",
            self.resizer_left: "size_we", self.resizer_right: "size_we",
            self.resizer_nw: "size_nw_se", self.resizer_se: "size_nw_se",
            self.resizer_ne: "size_ne_sw", self.resizer_sw: "size_ne_sw"
        }
        
        for edge, side in [(self.resizer_top, "n"), (self.resizer_bottom, "s"), 
                           (self.resizer_left, "w"), (self.resizer_right, "e"),
                           (self.resizer_nw, "nw"), (self.resizer_ne, "ne"),
                           (self.resizer_sw, "sw"), (self.resizer_se, "se")]:
            edge.bind("<ButtonPress-1>", lambda e, s=side: self.start_edge_resize(e, s))
            edge.bind("<B1-Motion>", lambda e, s=side: self.do_edge_resize(e, s))
        
        # Icono Checkbox para insertar listas
        self.btn_check = tk.Button(
            self.toolbar, text="☐", bg=self.toolbar_bg, fg=self.fg_color, font=("Segoe UI", 16),
            bd=0, activebackground=self.active_bg, activeforeground=self.fg_color, cursor="hand2", command=self.insert_checkbox
        )
        self.btn_check.pack(side="left", padx=(10, 5))
        
        # Botón de Negrita
        self.typing_bold = False
        self.btn_bold = tk.Button(
            self.toolbar, text="B", bg=self.toolbar_bg, fg=self.fg_color, font=("Arial", 14, "bold"),
            bd=0, activebackground=self.active_bg, activeforeground=self.fg_color, cursor="hand2", command=self.toggle_bold
        )
        self.btn_bold.pack(side="left", padx=5)
        
        # Selector de Tamaño de letra
        self.size_var = tk.IntVar(value=12)
        self.size_menu_btn = tk.Menubutton(
            self.toolbar, text="12px", bg=self.toolbar_bg, fg=self.fg_color, font=("Segoe UI", 10),
            activebackground=self.active_bg, activeforeground=self.fg_color, bd=1, relief="solid",
            padx=5, pady=2, cursor="hand2"
        )
        self.size_menu_btn.pack(side="left", padx=10)
        
        self.size_menu = tk.Menu(self.size_menu_btn, tearoff=0, bg=self.toolbar_bg, fg=self.fg_color, bd=0, activebackground=self.active_bg)
        self.size_menu_btn.config(menu=self.size_menu)
        
        for s in [8, 10, 12, 14]:
            self.size_menu.add_command(label=f"{s}px", command=lambda size=s: self.change_size(size))
            
        # Botón para ocultar cursor de texto (xterm -> arrow)
        self.hidden_cursor = False
        self.btn_cursor = tk.Button(
            self.toolbar, text="↖", bg=self.toolbar_bg, fg=self.fg_color, font=("Segoe UI", 14),
            bd=0, activebackground=self.active_bg, activeforeground=self.fg_color, cursor="hand2", command=self.toggle_cursor
        )
        self.btn_cursor.pack(side="left", padx=5)
        
        # Botón de Tema (Light/Dark)
        self.btn_theme = tk.Button(
            self.toolbar, text="☼", bg=self.toolbar_bg, fg=self.fg_color, font=("Segoe UI", 14),
            bd=0, activebackground=self.active_bg, activeforeground=self.fg_color, cursor="hand2", command=self.toggle_theme
        )
        self.btn_theme.pack(side="left", padx=5)
        
        self.toolbar_buttons = [self.btn_check, self.btn_bold, self.size_menu_btn, self.btn_cursor, self.btn_theme]
            
        # --- Área de texto principal ---
        # Configuramos las fuentes globales (así actualizar el tamaño actualiza todo de golpe)
        base_family = "Comic Sans MS"
        self.text_font = font.Font(family=base_family, size=self.size_var.get(), weight="normal")
        self.bold_font = font.Font(family=base_family, size=self.size_var.get(), weight="bold")
        self.strike_font = font.Font(family=base_family, size=self.size_var.get(), overstrike=1)
        self.strike_small_font = font.Font(family=base_family, size=self.size_var.get() - 2, overstrike=1)
        
        self.text_area = tk.Text(
            self.inner_frame, bg=self.bg_color, fg=self.fg_color, insertbackground="white", 
            bd=0, highlightthickness=0, padx=15, pady=10, font=self.text_font, wrap="word"
        )
        self.text_area.pack(expand=True, fill="both")
        
        # Configurar tags
        self.text_area.tag_configure("bold", font=self.bold_font)
        self.text_area.tag_configure("strike", font=self.strike_font)
        self.text_area.tag_configure("strike_small", font=self.strike_small_font)
        self.text_area.tag_configure("fade", foreground=self.fade_color)
        
        self.text_area.bind("<KeyRelease>", self.on_key_release)
        
        # Configurar la invisibilidad para capturas de pantalla
        self.make_invisible_to_capture()
        self.is_visible = True
        self.setup_tray()
        
        # Cargar notas guardadas
        self.load_notes()
        
        # Iniciar autoguardado (cada 10 segundos)
        self.auto_save()
        
        # Registrar el atajo de teclado global (Ctrl + Espacio)
        keyboard.add_hotkey('ctrl+space', self.on_hotkey)
        
    def on_hotkey(self):
        """Manejador seguro para el atajo de teclado global."""
        # Se ejecuta en un hilo separado por la librería 'keyboard', 
        # así que usamos root.after para llamar métodos de tkinter
        self.root.after(0, self.toggle_visibility_from_hotkey)
        
    def toggle_visibility_from_hotkey(self):
        """Muestra u oculta la ventana (llamado desde el atajo de teclado)."""
        self.is_visible = not self.is_visible
        if self.is_visible:
            self.root.deiconify()
            # La ventana puede no tomar foco inmediatamente, así que forzamos
            self.root.lift()
            self.root.focus_force()
            self.root.after(50, self.make_invisible_to_capture)
        else:
            self.root.withdraw()

    def toggle_theme(self):
        """Alterna entre el tema oscuro y claro."""
        self.is_dark_mode = not self.is_dark_mode
        theme_key = "dark" if self.is_dark_mode else "light"
        theme = self.themes[theme_key]
        
        self.bg_color = theme["bg_color"]
        self.fg_color = theme["fg_color"]
        self.toolbar_bg = theme["toolbar_bg"]
        self.border_color = theme["border_color"]
        self.active_bg = theme["active_bg"]
        self.fade_color = theme["fade_color"]
        
        # Actualizar icono del botón de tema
        self.btn_theme.config(text="☼" if self.is_dark_mode else "☾")
        
        # Actualizar contenedores
        self.root.configure(bg=self.bg_color)
        self.border_frame.configure(bg=self.border_color)
        self.inner_frame.configure(bg=self.bg_color)
        self.title_bar.configure(bg=self.bg_color)
        self.title_label.configure(bg=self.bg_color, fg=self.fg_color)
        self.toolbar.configure(bg=self.toolbar_bg)
        
        # Actualizar separadores y resizers
        for sep in [self.sep1, self.sep2, self.sep3, self.sep4]:
            sep.configure(bg=self.border_color)
        for resizer in self.resizers.keys():
            resizer.configure(bg=self.border_color)
            
        # Actualizar botones
        for btn in self.toolbar_buttons:
            btn.configure(bg=self.toolbar_bg, fg=self.fg_color, activebackground=self.active_bg, activeforeground=self.fg_color)
        self.size_menu.configure(bg=self.toolbar_bg, fg=self.fg_color, activebackground=self.active_bg)
        
        # Restaurar estado visual de botones activos
        if self.hidden_cursor:
            self.btn_cursor.config(bg=self.active_bg)
        if getattr(self, "typing_bold", False):
            self.btn_bold.config(bg=self.active_bg)
            
        # Actualizar área de texto
        self.text_area.configure(bg=self.bg_color, fg=self.fg_color, insertbackground=self.fg_color)
        self.text_area.tag_configure("fade", foreground=self.fade_color)
        
        # Actualizar checkboxes existentes (labels) en el texto
        for key, value, index in self.text_area.dump("1.0", "end", window=True):
            try:
                widget = self.text_area.nametowidget(value)
                if isinstance(widget, tk.Label):
                    if widget.cget("text") == "☑":
                        widget.configure(bg=self.bg_color, fg=self.fade_color)
                    else:
                        widget.configure(bg=self.bg_color, fg=self.fg_color)
            except Exception:
                pass

    def change_size(self, new_size):
        """Actualiza el tamaño de la letra de manera global."""
        self.size_var.set(new_size)
        self.size_menu_btn.config(text=f"{new_size}px")
        # Tkinter actualiza automáticamente todas las letras que usen estas fuentes
        self.text_font.configure(size=new_size)
        self.bold_font.configure(size=new_size)
        self.strike_font.configure(size=new_size)
        self.strike_small_font.configure(size=max(6, new_size - 2))

    def toggle_cursor(self):
        """Alterna el cursor del área de texto y botones entre el de escritura/mano y la flecha normal."""
        self.hidden_cursor = not self.hidden_cursor
        
        target_text_cursor = "arrow" if self.hidden_cursor else "xterm"
        target_btn_cursor = "arrow" if self.hidden_cursor else "hand2"
        
        self.text_area.config(cursor=target_text_cursor)
        
        # Cursors para los bordes
        for frame, default_cursor in self.resizers.items():
            frame.config(cursor="arrow" if self.hidden_cursor else default_cursor)
        
        for btn in self.toolbar_buttons:
            btn.config(cursor=target_btn_cursor)
            
        for key, value, index in self.text_area.dump("1.0", "end", window=True):
            try:
                widget = self.text_area.nametowidget(value)
                if isinstance(widget, tk.Label):
                    widget.config(cursor=target_btn_cursor)
            except Exception:
                pass

        if self.hidden_cursor:
            self.btn_cursor.config(fg=self.fg_color, bg=self.active_bg)
        else:
            self.btn_cursor.config(fg=self.fg_color, bg=self.toolbar_bg)

    def toggle_bold(self):
        """Aplica/quita negrita al texto seleccionado o alterna el modo de tipeo."""
        try:
            start = self.text_area.index("sel.first")
            end = self.text_area.index("sel.last")
            current_tags = self.text_area.tag_names(start)
            if "bold" in current_tags:
                self.text_area.tag_remove("bold", start, end)
            else:
                self.text_area.tag_add("bold", start, end)
        except tk.TclError:
            # No hay selección: alternar estado para lo que se escriba a continuación
            self.typing_bold = not self.typing_bold
            if self.typing_bold:
                self.btn_bold.config(fg=self.fg_color, bg=self.active_bg)
            else:
                self.btn_bold.config(fg=self.fg_color, bg=self.toolbar_bg)

    def on_key_release(self, event):
        """Aplica negrita automáticamente si el estado typing_bold está activado."""
        if self.typing_bold and event.char and event.keysym not in ('BackSpace', 'Delete', 'Return', 'Tab', 'Shift_L', 'Shift_R'):
            self.text_area.tag_add("bold", "insert -1c", "insert")

    def _create_checkbox_widget(self, is_checked=False):
        """Crea y configura un widget de checkbox (tk.Label)."""
        current_cursor = "arrow" if getattr(self, "hidden_cursor", False) else "hand2"
        cb_label = tk.Label(
            self.text_area, text="☑" if is_checked else "☐", 
            bg=self.bg_color, fg=self.fade_color if is_checked else self.fg_color, 
            font=("Segoe UI", 12), cursor=current_cursor, bd=0, padx=0, pady=0
        )
        
        cb_label.is_checked = is_checked
        
        def on_check(event):
            cb_label.is_checked = not cb_label.is_checked
            if cb_label.is_checked:
                cb_label.config(text="☑", fg=self.fade_color)
            else:
                cb_label.config(text="☐", fg=self.fg_color)
                
            for key, value, index in self.text_area.dump("1.0", "end", window=True):
                if value == str(cb_label):
                    line_start = f"{index} linestart"
                    line_end = f"{index} lineend"
                    if cb_label.is_checked:
                        self.text_area.tag_add("strike_small", line_start, line_end)
                        self.text_area.tag_add("fade", line_start, line_end)
                    else:
                        self.text_area.tag_remove("strike_small", line_start, line_end)
                        self.text_area.tag_remove("fade", line_start, line_end)
                    break
                    
        cb_label.bind("<Button-1>", on_check)
        return cb_label

    def insert_checkbox(self):
        """Inserta un checkbox en el inicio de la línea actual de texto."""
        idx = self.text_area.index("insert linestart")
        cb_label = self._create_checkbox_widget(is_checked=False)
        self.text_area.window_create(idx, window=cb_label)
        self.text_area.insert(idx, " ")
        self.text_area.mark_set("insert", f"{idx} + 2c")
        self.text_area.focus_set()

    # --- Funciones de Guardado y Carga ---
    def get_save_path(self):
        """Obtiene la ruta segura para guardar los datos (en AppData)."""
        appdata = os.environ.get('APPDATA', os.path.expanduser('~'))
        notesh_dir = os.path.join(appdata, 'Notesh')
        if not os.path.exists(notesh_dir):
            os.makedirs(notesh_dir)
        return os.path.join(notesh_dir, 'notesh_save.json')

    def save_notes(self):
        """Guarda el contenido de texto, los tags y los checkboxes en un archivo JSON."""
        try:
            dump_data = self.text_area.dump("1.0", "end - 1c")
            serialized = []
            
            for key, value, index in dump_data:
                if key == "text":
                    serialized.append({"type": "text", "val": value, "idx": index})
                elif key == "tagon":
                    if value in ("bold", "strike", "strike_small", "fade"):
                        serialized.append({"type": "tagon", "val": value, "idx": index})
                elif key == "tagoff":
                    if value in ("bold", "strike", "strike_small", "fade"):
                        serialized.append({"type": "tagoff", "val": value, "idx": index})
                elif key == "window":
                    try:
                        widget = self.text_area.nametowidget(value)
                        if isinstance(widget, tk.Label):
                            is_checked = getattr(widget, "is_checked", False)
                            serialized.append({"type": "checkbox", "val": is_checked, "idx": index})
                    except Exception:
                        pass
            
            state = {
                "content": serialized,
                "size": self.size_var.get(),
                "theme": "dark" if self.is_dark_mode else "light",
                "geometry": self.root.geometry()
            }
            
            with open(self.get_save_path(), "w", encoding="utf-8") as f:
                json.dump(state, f)
        except Exception as e:
            print(f"Error al guardar: {e}")

    def load_notes(self):
        """Carga las notas, el tamaño y el tema desde el archivo JSON si existe."""
        path = self.get_save_path()
        if not os.path.exists(path):
            return
            
        try:
            with open(path, "r", encoding="utf-8") as f:
                state = json.load(f)
                
            self.text_area.delete("1.0", "end")
            
            if "size" in state:
                self.change_size(state["size"])
            if "theme" in state:
                if (state["theme"] == "light" and self.is_dark_mode) or (state["theme"] == "dark" and not self.is_dark_mode):
                    self.toggle_theme()
            if "geometry" in state:
                self.root.geometry(state["geometry"])
                
            content = state.get("content", [])
            
            # Primera pasada: Insertar texto y checkboxes secuencialmente
            for item in content:
                itype = item["type"]
                ival = item["val"]
                idx = item["idx"]
                
                if itype == "text":
                    self.text_area.insert(idx, ival)
                elif itype == "checkbox":
                    cb_label = self._create_checkbox_widget(is_checked=ival)
                    self.text_area.window_create(idx, window=cb_label)
                    
            # Segunda pasada: Aplicar tags de estilo
            tags_start = {}
            for item in content:
                itype = item["type"]
                ival = item["val"]
                idx = item["idx"]
                
                if itype == "tagon":
                    if ival not in tags_start:
                        tags_start[ival] = []
                    tags_start[ival].append(idx)
                elif itype == "tagoff":
                    if ival in tags_start and tags_start[ival]:
                        start_idx = tags_start[ival].pop(0)
                        self.text_area.tag_add(ival, start_idx, idx)
                        
        except Exception as e:
            print(f"Error al cargar: {e}")

    def auto_save(self):
        """Función que se llama a sí misma periódicamente para guardar el estado."""
        self.save_notes()
        self.root.after(10000, self.auto_save) # Autoguardar cada 10 segundos

    # --- API de Windows e Invisibilidad ---
    def make_invisible_to_capture(self):
        self.root.update_idletasks()
        try:
            hwnd = int(self.root.wm_frame(), 16)
            ctypes.windll.user32.SetWindowDisplayAffinity(hwnd, WDA_EXCLUDEFROMCAPTURE)
        except Exception as e:
            print(f"Error al configurar invisibilidad: {e}")

    # --- Funciones para arrastrar la ventana ---
    def start_move(self, event):
        self._x = event.x
        self._y = event.y

    def stop_move(self, event):
        self._x = None
        self._y = None

    def do_move(self, event):
        deltax = event.x - self._x
        deltay = event.y - self._y
        x = self.root.winfo_x() + deltax
        y = self.root.winfo_y() + deltay
        self.root.geometry(f"+{x}+{y}")
        
    # --- Funciones para redimensionar la ventana por los bordes ---
    def start_edge_resize(self, event, side):
        self._resize_side = side
        self._start_x = event.x_root
        self._start_y = event.y_root
        self._start_w = self.root.winfo_width()
        self._start_h = self.root.winfo_height()
        self._start_wx = self.root.winfo_x()
        self._start_wy = self.root.winfo_y()

    def do_edge_resize(self, event, side):
        dx = event.x_root - self._start_x
        dy = event.y_root - self._start_y
        
        new_w = self._start_w
        new_h = self._start_h
        new_x = self._start_wx
        new_y = self._start_wy
        
        min_w = 200
        min_h = 200
        
        if "e" in side:
            new_w = max(min_w, self._start_w + dx)
        if "w" in side:
            new_w = max(min_w, self._start_w - dx)
            if new_w > min_w:
                new_x = self._start_wx + dx
            else:
                new_x = self._start_wx + self._start_w - min_w
                
        if "s" in side:
            new_h = max(min_h, self._start_h + dy)
        if "n" in side:
            new_h = max(min_h, self._start_h - dy)
            if new_h > min_h:
                new_y = self._start_wy + dy
            else:
                new_y = self._start_wy + self._start_h - min_h
                
        self.root.geometry(f"{new_w}x{new_h}+{new_x}+{new_y}")
        
    # --- Configuración del System Tray ---
    def setup_tray(self):
        image = Image.new('RGB', (64, 64), color=(45, 45, 45))
        d = ImageDraw.Draw(image)
        d.text((25, 25), "N", fill=(255, 255, 255))
        
        menu = Menu(
            MenuItem("Mostrar/Ocultar Notas", self.toggle_visibility),
            MenuItem("Ajustar Opacidad", Menu(
                MenuItem("20%", lambda: self.set_opacity(0.2)),
                MenuItem("50%", lambda: self.set_opacity(0.5)),
                MenuItem("80%", lambda: self.set_opacity(0.8)),
                MenuItem("100%", lambda: self.set_opacity(1.0))
            )),
            MenuItem("Salir completamente", self.exit_app)
        )
        
        self.icon = Icon("Notesh", image, "Notesh", menu)
        threading.Thread(target=self.icon.run, daemon=True).start()
        
    def toggle_visibility(self, icon, item):
        self.is_visible = not self.is_visible
        if self.is_visible:
            self.root.after(0, self.root.deiconify)
            self.root.after(50, self.make_invisible_to_capture)
        else:
            self.root.after(0, self.root.withdraw)
            
    def set_opacity(self, alpha):
        self.root.after(0, lambda: self.root.attributes("-alpha", alpha))
        
    def exit_app(self, icon, item):
        self.save_notes()
        self.icon.stop()
        self.root.after(0, self.root.destroy)
        
    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = NoteshApp()
    app.run()
