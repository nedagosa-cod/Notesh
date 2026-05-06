import tkinter as tk
from tkinter import font
from tkinter import font, simpledialog
import threading
import ctypes
import keyboard
import json
import os
import time
from datetime import datetime
from groq import Groq
from pygments.lexers import TsxLexer
from pygments.token import Token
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
        # Forzar que Windows no muestre icono en la barra de tareas
        self.root.attributes("-toolwindow", True)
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
                "fade_color": "#666666",
                "code_bg": "#1e1e1e",
                "code_kw": "#569cd6",
                "code_str": "#ce9178",
                "code_tag": "#4ec9b0",
                "code_attr": "#9cdcfe",
                "code_comm": "#6a9955",
                "code_num": "#b5cea8",
                "code_op": "#d4d4d4",
                "code_func": "#dcdcaa",
                "code_type": "#4ec9b0",
                "code_var": "#9cdcfe"
            },
            "light": {
                "bg_color": "#ffffff",
                "fg_color": "#111111",
                "toolbar_bg": "#f5f5f5",
                "border_color": "#888888",
                "active_bg": "#dddddd",
                "fade_color": "#aaaaaa",
                "code_bg": "#f3f3f3",
                "code_kw": "#0000ff",
                "code_str": "#a31515",
                "code_tag": "#800000",
                "code_attr": "#ff0000",
                "code_comm": "#008000",
                "code_num": "#098658",
                "code_op": "#000000",
                "code_func": "#795e26",
                "code_type": "#267f99",
                "code_var": "#001080"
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
        
        # Botón de Atajos (Ctrl / MB)
        self.ctrl_shortcuts_enabled = True
        self.btn_shortcuts = tk.Button(
            self.toolbar, text="🧲", bg=self.active_bg, fg=self.fg_color, font=("Segoe UI", 12),
            bd=0, activebackground=self.active_bg, activeforeground=self.fg_color, cursor="hand2", command=self.toggle_shortcuts
        )
        self.btn_shortcuts.pack(side="left", padx=5)

        # Botón de Código (JSX)
        self.btn_code = tk.Button(
            self.toolbar, text="</>", bg=self.toolbar_bg, fg=self.fg_color, font=("Segoe UI", 12, "bold"),
            bd=0, activebackground=self.active_bg, activeforeground=self.fg_color, cursor="hand2", command=self.insert_code_block
        )
        self.btn_code.pack(side="left", padx=5)

        # Botón de Color de Texto
        self.btn_color = tk.Button(
            self.toolbar, text="🎨", bg=self.toolbar_bg, fg=self.fg_color, font=("Segoe UI", 12),
            bd=0, activebackground=self.active_bg, activeforeground=self.fg_color, cursor="hand2", command=self.change_text_color
        )
        self.btn_color.pack(side="left", padx=5)

        # Botón de IA
        self.btn_ai = tk.Button(
            self.toolbar, text="🤖", bg=self.toolbar_bg, fg=self.fg_color, font=("Segoe UI", 12),
            bd=0, activebackground=self.active_bg, activeforeground=self.fg_color, cursor="hand2", command=self.open_ai_chat
        )
        self.btn_ai.pack(side="left", padx=5)
        
        self.toolbar_buttons = [self.btn_check, self.btn_bold, self.size_menu_btn, self.btn_cursor, self.btn_theme, self.btn_shortcuts, self.btn_code, self.btn_color, self.btn_ai]
            
        # --- Área de texto principal y Pestañas ---
        # Pestañas de Colores
        self.tabs_frame = tk.Frame(self.inner_frame, bg=self.bg_color)
        self.tabs_frame.pack(fill="x", padx=10, pady=(0, 0))
        
        # Botón para añadir pestaña (+)
        self.btn_add_tab = tk.Label(
            self.tabs_frame, text="+", bg=self.bg_color, fg=self.fg_color, 
            font=("Segoe UI", 14, "bold"), cursor="hand2", padx=5
        )
        self.btn_add_tab.pack(side="right", padx=5)
        self.btn_add_tab.bind("<Button-1>", lambda e: self.add_new_tab_dialog())

        self.tab_ids = [] # Lista ordenada de IDs de pestañas
        self.tabs_info = {} # Datos de cada pestaña: {id: {color, type}}
        self.tab_buttons = {} # Widgets de botón: {id: Frame}
        self.text_areas = {} # Widgets de texto: {id: Text}
        self.current_tab_id = None
        self.groq_api_key = None
        self.ai_client = None
        
        # --- Buscador Global ---
        self.search_frame = tk.Frame(self.inner_frame, bg=self.bg_color)
        self.search_frame.pack(fill="x", padx=15, pady=(5, 5))
        
        self.search_var = tk.StringVar()
        
        self.search_entry = tk.Entry(
            self.search_frame, textvariable=self.search_var, bg=self.themes["dark" if self.is_dark_mode else "light"]["code_bg"],
            fg=self.fg_color, insertbackground=self.fg_color, bd=0, font=("Segoe UI", 10),
            highlightthickness=1, highlightbackground=self.border_color, highlightcolor=self.themes["dark"]["code_kw"]
        )
        self.search_entry.pack(fill="x", ipady=3)
        self.search_entry.insert(0, "Buscar en todas las notas...")
        self.search_entry.bind("<FocusIn>", lambda e: self.search_entry.delete(0, "end") if self.search_var.get() == "Buscar en todas las notas..." else None)
        
        # Panel de Resultados
        self.results_scroll_frame = tk.Frame(self.inner_frame, bg=self.bg_color)
        # Se empaquetará solo cuando haya resultados
        
        self.results_canvas = tk.Canvas(self.results_scroll_frame, bg=self.bg_color, bd=0, highlightthickness=0, height=150)
        self.results_scrollbar = tk.Scrollbar(self.results_scroll_frame, orient="vertical", command=self.results_canvas.yview)
        self.results_container = tk.Frame(self.results_canvas, bg=self.bg_color)
        
        self.results_canvas.create_window((0, 0), window=self.results_container, anchor="nw")
        self.results_canvas.configure(yscrollcommand=self.results_scrollbar.set)
        
        self.results_canvas.pack(side="left", fill="both", expand=True)
        self.results_scrollbar.pack(side="right", fill="y")
        
        def on_frame_configure(e):
            self.results_canvas.configure(scrollregion=self.results_canvas.bbox("all"))
        self.results_container.bind("<Configure>", on_frame_configure)
        
        # Activar búsqueda tras definir todo el UI
        self.search_var.trace_add("write", lambda *args: self.perform_search())

        # Colores por defecto para nuevas notas si no hay guardadas
        self.default_colors = ["#ff5555", "#55ff55", "#5555ff", "#ffff55", "#ff55ff", "#55ffff"]

        # Configuramos las fuentes globales (así actualizar el tamaño actualiza todo de golpe)
        base_family = "Comic Sans MS"
        code_family = "Consolas" if "Consolas" in font.families() else "Courier New"
        self.text_font = font.Font(family=base_family, size=self.size_var.get(), weight="normal")
        self.bold_font = font.Font(family=base_family, size=self.size_var.get(), weight="bold")
        self.code_font = font.Font(family=code_family, size=self.size_var.get() - 1, weight="normal")
        self.strike_font = font.Font(family=base_family, size=self.size_var.get(), overstrike=1)
        self.strike_small_font = font.Font(family=base_family, size=self.size_var.get() - 2, overstrike=1)
        
        # Cargar notas guardadas (ahora maneja pestañas dinámicas)
        self.load_notes()
        
        # Si tras cargar no hay pestañas, crear las de por defecto
        if not self.tab_ids:
            for color in self.default_colors:
                self.add_tab(color)
            self.switch_tab(self.tab_ids[0])
            
        # Configurar la invisibilidad para capturas de pantalla
        self.make_invisible_to_capture()
        self.is_visible = True
        self.setup_tray()
        
        # Iniciar autoguardado (cada 10 segundos)
        self.auto_save()
        
        # Variables para el scroll suave
        self._scroll_steps = 0
        self._is_scrolling = False
        
        # Iniciar monitor de atajos de ratón y control
        self._prev_mb_state = False
        self._prev_ctrl_state = False
        self._ctrl_press_time = 0
        self._ctrl_double_tapped = False
        self._was_ctrl_pressed = False
        self._pre_ctrl_geometry = ""
        self.root.bind_all("<MouseWheel>", self.on_mousewheel)
        self._input_monitor_loop()
        
        # Registrar el atajo de teclado global (Ctrl + Espacio)
        keyboard.add_hotkey('ctrl+space', self.on_hotkey)
        
    def switch_tab(self, tab_id):
        """Cambia a la pestaña con el ID seleccionado."""
        if tab_id == self.current_tab_id or tab_id not in self.tab_ids:
            return
            
        # Actualizar indicador visual
        if self.current_tab_id and self.current_tab_id in self.tab_buttons:
            self.tab_buttons[self.current_tab_id].config(highlightthickness=0)
        
        self.tab_buttons[tab_id].config(highlightbackground=self.fg_color, highlightthickness=1)
        
        # Cambiar el área de texto visible
        if self.current_tab_id:
            self.text_areas[self.current_tab_id].pack_forget()
            
        self.current_tab_id = tab_id
        self.text_area = self.text_areas[self.current_tab_id]
        self.text_area.pack(expand=True, fill="both")
        
        # Asegurarse de que el cursor se muestre u oculte según la configuración global
        target_cursor = "arrow" if getattr(self, "hidden_cursor", False) else "xterm"
        self.text_area.config(cursor=target_cursor)
        
        # Actualizar resaltado de código para la nueva pestaña
        self.refresh_highlighting()

    def add_tab(self, color, tab_type="text"):
        """Crea internamente una nueva pestaña con un color y tipo dado."""
        import uuid
        tab_id = str(uuid.uuid4())
        self.tab_ids.append(tab_id)
        self.tabs_info[tab_id] = {"color": color, "type": tab_type}
        
        # 1. Crear botón de pestaña
        btn = tk.Frame(self.tabs_frame, bg=color, width=30, height=8, cursor="hand2")
        btn.pack(side="left", padx=2, pady=4)
        btn.pack_propagate(False)
        btn.bind("<Button-1>", lambda e, tid=tab_id: self.switch_tab(tid))
        
        # Menú contextual para eliminar
        menu = tk.Menu(self.root, tearoff=0)
        menu.add_command(label="Eliminar nota", command=lambda tid=tab_id: self.delete_tab(tid))
        btn.bind("<Button-3>", lambda e: menu.post(e.x_root, e.y_root))
        
        self.tab_buttons[tab_id] = btn
        
        # 2. Crear área de texto
        ta = tk.Text(
            self.inner_frame, bg=self.bg_color, fg=self.fg_color, insertbackground=self.fg_color, 
            bd=0, highlightthickness=0, padx=15, pady=10, font=self.text_font, wrap="word"
        )
        
        # Configurar tags básicos
        ta.tag_configure("bold", font=self.bold_font)
        ta.tag_configure("strike", font=self.strike_font)
        ta.tag_configure("strike_small", font=self.strike_small_font)
        ta.tag_configure("fade", foreground=self.fade_color)
        
        # Tags específicos de Chat AI
        ta.tag_configure("ai_user", foreground="#9cdcfe", font=self.bold_font)
        ta.tag_configure("ai_bot", foreground="#ce9178", font=self.bold_font)
        ta.tag_configure("ai_system", foreground=self.fade_color, font=self.bold_font)
        
        # Configurar tags de código
        theme = self.themes["dark" if self.is_dark_mode else "light"]
        ta.tag_configure("code_block", font=self.code_font, background=theme["code_bg"])
        ta.tag_configure("code_kw", foreground=theme["code_kw"])
        ta.tag_configure("code_str", foreground=theme["code_str"])
        ta.tag_configure("code_tag", foreground=theme["code_tag"])
        ta.tag_configure("code_attr", foreground=theme["code_attr"])
        ta.tag_configure("code_comm", foreground=theme["code_comm"])
        ta.tag_configure("code_num", foreground=theme["code_num"])
        ta.tag_configure("code_op", foreground=theme["code_op"])
        ta.tag_configure("code_func", foreground=theme["code_func"])
        ta.tag_configure("code_type", foreground=theme["code_type"])
        ta.tag_configure("code_var", foreground=theme["code_var"])
        
        # Prioridades
        for tag in ["code_block", "code_op", "code_num", "code_kw", "code_var", "code_func", "code_type", "code_attr", "code_tag", "code_str", "code_comm", "ai_user", "ai_bot"]:
            ta.tag_raise(tag)
            
        ta.bind("<KeyRelease>", self.on_key_release)
        
        if tab_type == "chat":
            ta.insert("end", "⚡ Chat con IA Groq (Llama 3.3) Activo\n", "ai_system")
            ta.insert("end", "Escribe tu mensaje y presiona Enter para enviar.\n\n", "fade")
            ta.bind("<Return>", lambda e, tid=tab_id: self.send_ai_message(tid))
            
        self.text_areas[tab_id] = ta
        return tab_id

    def open_ai_chat(self):
        """Abre una nueva pestaña de chat con Groq, solicitando API key si es necesario."""
        if not self.groq_api_key:
            key = simpledialog.askstring("Groq API Key", "Introduce tu API Key de Groq (AI Studio):", parent=self.root)
            if key:
                self.groq_api_key = key
                self.ai_client = Groq(api_key=self.groq_api_key)
            else:
                return

        if not self.ai_client:
            self.ai_client = Groq(api_key=self.groq_api_key)

        new_id = self.add_tab("#f47c20", tab_type="chat") # Naranja Groq
        self.switch_tab(new_id)

    def send_ai_message(self, tab_id):
        """Envía el mensaje actual a Groq y muestra la respuesta."""
        ta = self.text_areas[tab_id]
        last_line_idx = ta.index("end-1c linestart")
        query = ta.get(last_line_idx, "end-1c").strip()
        
        if not query:
            return "break"

        ta.delete(last_line_idx, "end")
        ta.insert("end", f"\n👤 Tú: {query}\n", "ai_user")
        ta.insert("end", "⚡ Groq: Pensando...", "ai_bot")
        ta.update()

        def call_groq():
            try:
                chat_completion = self.ai_client.chat.completions.create(
                    messages=[{"role": "user", "content": query}],
                    model="llama-3.3-70b-versatile",
                )
                response_text = chat_completion.choices[0].message.content
                # Borrar "Pensando..." y poner la respuesta
                self.root.after(0, lambda: ta.delete("end-2c linestart", "end"))
                self.root.after(0, lambda: ta.insert("end", f"⚡ Groq: {response_text}\n\n", "ai_bot"))
            except Exception as e:
                err_msg = str(e)
                self.root.after(0, lambda msg=err_msg: ta.insert("end", f"\n❌ Error: {msg}\n\n", "ai_system"))
            finally:
                self.root.after(0, lambda: ta.see("end"))
                self.root.after(0, self.save_notes)

        threading.Thread(target=call_groq, daemon=True).start()
        return "break"

    def add_new_tab_dialog(self):
        """Muestra un selector de color y añade una nueva pestaña."""
        from tkinter import colorchooser
        color = colorchooser.askcolor(title="Elige color de la nota", initialcolor="#ffffff")[1]
        if color:
            new_id = self.add_tab(color)
            self.switch_tab(new_id)

    def delete_tab(self, tab_id):
        """Elimina una pestaña y sus datos."""
        if len(self.tab_ids) <= 1:
            return # No permitir borrar la última nota
            
        if tab_id == self.current_tab_id:
            # Si borramos la actual, cambiar a otra primero
            idx = self.tab_ids.index(tab_id)
            next_idx = (idx + 1) if idx < len(self.tab_ids) - 1 else (idx - 1)
            self.switch_tab(self.tab_ids[next_idx])
            
        # Eliminar widgets y datos
        self.tab_buttons[tab_id].destroy()
        self.text_areas[tab_id].destroy()
        
        del self.tab_buttons[tab_id]
        del self.text_areas[tab_id]
        del self.tabs_info[tab_id]
        self.tab_ids.remove(tab_id)

    def perform_search(self):
        """Busca el texto en todas las pestañas y muestra los resultados."""
        query = self.search_var.get().lower()
        
        # Limpiar resultados anteriores
        for child in self.results_container.winfo_children():
            child.destroy()
            
        if not query or query == "buscar en todas las notas...":
            self.results_scroll_frame.pack_forget()
            return

        results_found = False
        
        for tid in self.tab_ids:
            ta = self.text_areas[tid]
            color = self.tabs_info[tid]
            content = ta.get("1.0", "end - 1c")
            lines = content.splitlines()
            
            # Mapear ventanas (checkboxes)
            checkboxes = {}
            for key, value, index in ta.dump("1.0", "end", window=True):
                line_idx = int(index.split('.')[0]) - 1
                try:
                    widget = ta.nametowidget(value)
                    if hasattr(widget, "is_checked"):
                        checkboxes[line_idx] = widget.is_checked
                except:
                    pass

            for i, line in enumerate(lines):
                if query in line.lower():
                    results_found = True
                    
                    # Formatear el texto del resultado
                    prefix = ""
                    if i in checkboxes:
                        prefix = "[x] " if checkboxes[i] else "[ ] "
                    
                    res_text = f"{prefix}{line.strip()}"
                    
                    # Crear fila de resultado
                    res_row = tk.Frame(self.results_container, bg=self.bg_color, cursor="hand2")
                    res_row.pack(fill="x", padx=5, pady=1)
                    
                    # Indicador de color de la nota
                    color_ind = tk.Frame(res_row, bg=color, width=4, height=20)
                    color_ind.pack(side="left", padx=(0, 5))
                    
                    # Texto del resultado
                    lbl = tk.Label(
                        res_row, text=res_text, bg=self.bg_color, fg=self.fg_color,
                        font=("Segoe UI", 9), anchor="w", justify="left"
                    )
                    lbl.pack(side="left", fill="x", expand=True)
                    
                    # Eventos para navegar
                    def make_goto(target_tid, target_line):
                        return lambda e: self.go_to_search_result(target_tid, target_line)
                    
                    res_row.bind("<Button-1>", make_goto(tid, i + 1))
                    lbl.bind("<Button-1>", make_goto(tid, i + 1))
                    
                    # Efecto hover
                    res_row.bind("<Enter>", lambda e, r=res_row: r.config(bg=self.active_bg))
                    res_row.bind("<Leave>", lambda e, r=res_row: r.config(bg=self.bg_color))

        if results_found:
            self.results_scroll_frame.pack(fill="x", padx=15, pady=(0, 10), after=self.search_frame)
            # Ajustar ancho del contenedor al canvas
            self.results_container.update_idletasks()
            self.results_canvas.itemconfig(self.results_canvas.find_withtag("all")[0], width=self.results_canvas.winfo_width())
        else:
            self.results_scroll_frame.pack_forget()

    def go_to_search_result(self, tid, line):
        """Navega a la pestaña y línea específica."""
        self.switch_tab(tid)
        self.text_area.see(f"{line}.0")
        self.text_area.mark_set("insert", f"{line}.0 lineend")
        self.text_area.focus_set()
        
        # Resaltar temporalmente la línea
        self.text_area.tag_add("search_highlight", f"{line}.0", f"{line}.0 lineend")
        self.text_area.tag_configure("search_highlight", background=self.active_bg)
        self.root.after(1000, lambda: self.text_area.tag_remove("search_highlight", "1.0", "end"))

    def change_text_color(self):
        """Aplica un color personalizado al texto seleccionado."""
        from tkinter import colorchooser
        try:
            sel_start = self.text_area.index("sel.first")
            sel_end = self.text_area.index("sel.last")
        except tk.TclError:
            return # No hay selección
            
        color = colorchooser.askcolor(title="Elige color del texto")[1]
        if color:
            tag_name = f"fg_{color}"
            # Configurar el tag en todas las áreas de texto por si acaso
            for ta in self.text_areas.values():
                ta.tag_configure(tag_name, foreground=color)
            
            # Quitar otros tags de color previos en ese rango (opcional, pero limpio)
            for t in self.text_area.tag_names():
                if t.startswith("fg_"):
                    self.text_area.tag_remove(t, sel_start, sel_end)
                    
            self.text_area.tag_add(tag_name, sel_start, sel_end)
        
    def toggle_shortcuts(self):
        """Activa o desactiva la funcionalidad de atajos con Ctrl y botones del ratón."""
        self.ctrl_shortcuts_enabled = not self.ctrl_shortcuts_enabled
        if self.ctrl_shortcuts_enabled:
            self.btn_shortcuts.config(bg=self.active_bg)
        else:
            self.btn_shortcuts.config(bg=self.toolbar_bg)
            # Si se desactivó mientras se usaba Ctrl, resetear
            if self._was_ctrl_pressed:
                self.root.geometry(self._pre_ctrl_geometry)
                self.set_opacity(1.0)
                self._was_ctrl_pressed = False

    def _input_monitor_loop(self):
        """Monitor de atajos de ratón y teclado (Ctrl para mover, MB4/MB5 para checks)."""
        VK_CONTROL = 0x11
        VK_XBUTTON1 = 0x05
        VK_XBUTTON2 = 0x06
        
        try:
            if not self.ctrl_shortcuts_enabled:
                self.root.after(15, self._input_monitor_loop)
                return
                
            ctrl_state = ctypes.windll.user32.GetAsyncKeyState(VK_CONTROL) & 0x8000
            mb4_state = ctypes.windll.user32.GetAsyncKeyState(VK_XBUTTON1) & 0x8000
            mb5_state = ctypes.windll.user32.GetAsyncKeyState(VK_XBUTTON2) & 0x8000
            
            current_time = time.time()
            
            # --- Lógica de Control (arrastrar con doble toque) ---
            # Detectar cuando se acaba de presionar Ctrl
            if ctrl_state and not self._prev_ctrl_state:
                if current_time - self._ctrl_press_time < 0.4:
                    # Es un doble toque (menos de 400ms desde el último presionado)
                    self._ctrl_double_tapped = True
                else:
                    self._ctrl_double_tapped = False
                self._ctrl_press_time = current_time

            if ctrl_state and getattr(self, "_ctrl_double_tapped", False):
                # Estamos manteniendo presionado después de un doble toque
                if not self._was_ctrl_pressed:
                    # Guardamos la posición original
                    self._pre_ctrl_geometry = self.root.geometry()
                    self._was_ctrl_pressed = True
                    
                    self._adjust_height_to_next_check()
                    
                width = self.root.winfo_width()
                height = self.root.winfo_height()
                x = self.root.winfo_pointerx() - (width // 2)
                y = self.root.winfo_pointery() - 15
                self.root.geometry(f"{width}x{height}+{x}+{y}")
            else:
                # Si no está presionado, o es solo un toque normal, revertir si estábamos arrastrando
                if self._was_ctrl_pressed:
                    # Si soltamos el Control, regresamos a la posición inicial
                    self.root.geometry(self._pre_ctrl_geometry)
                    self._was_ctrl_pressed = False
                    self._ctrl_double_tapped = False
                    
            self._prev_ctrl_state = ctrl_state
            
            # --- Lógica de botones laterales (MB4 / MB5) ---
            is_mb_pressed = mb4_state or mb5_state
            
            if is_mb_pressed and not self._prev_mb_state:
                # Comprobar si el ratón está encima de notesh
                x, y = self.root.winfo_pointerx(), self.root.winfo_pointery()
                widget_under_mouse = self.root.winfo_containing(x, y)
                if widget_under_mouse:
                    self.check_next_unchecked()
                    
            self._prev_mb_state = is_mb_pressed
            
        except Exception:
            pass
            
        # Re-encolar
        self.root.after(15, self._input_monitor_loop)

    def on_mousewheel(self, event):
        """Si está presionado Control y los atajos activos, hace scroll de la nota."""
        if getattr(self, "ctrl_shortcuts_enabled", True) and getattr(self, "_was_ctrl_pressed", False):
            # El evento de rueda del ratón envía un delta, normalmente 120 o -120
            # En Windows, delta positivo es scroll hacia arriba, y negativo hacia abajo.
            # yview_scroll espera un número de unidades (positivo para abajo, negativo para arriba)
            scroll_units = -1 * (event.delta // 120)
            self.text_area.yview_scroll(scroll_units, "units")
            return "break" # Evitar otros manejadores si estamos en este modo

    def check_next_unchecked(self):
        """Busca el primer checkbox desmarcado y lo marca (simula un clic)."""
        for key, value, index in self.text_area.dump("1.0", "end", window=True):
            try:
                widget = self.text_area.nametowidget(value)
                if isinstance(widget, tk.Label) and getattr(widget, "is_checked", None) is False:
                    # Encontrado el primer checkbox libre, disparamos su evento
                    widget.event_generate("<Button-1>")
                    break
            except Exception:
                pass

    def _adjust_height_to_next_check(self):
        """Ajusta la altura a un tamaño compacto y hace scroll hacia la siguiente tarea libre."""
        try:
            # 1. Fijar una altura "widget" normal para no ocupar mucha pantalla
            current_w = self.root.winfo_width()
            current_h = self.root.winfo_height()
            
            # Si la nota es muy alta (ej. > 250px), la reducimos a un tamaño compacto (250px)
            new_h = 250 if current_h > 250 else current_h
            
            # 2. Buscar el siguiente checkbox libre
            first_free_idx = None
            for key, value, index in self.text_area.dump("1.0", "end", window=True):
                try:
                    widget = self.text_area.nametowidget(value)
                    if isinstance(widget, tk.Label) and getattr(widget, "is_checked", None) is False:
                        first_free_idx = index
                        break
                except Exception:
                    pass
            
            # 3. Hacer scroll para que quede visible
            if first_free_idx:
                self.text_area.see(first_free_idx)
                
            # Aplicamos solo el nuevo tamaño
            self.root.geometry(f"{current_w}x{new_h}")
        except Exception:
            pass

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
            # Asegurarnos de que no aparezca en la barra de tareas tras mostrarse
            self.root.overrideredirect(True)
            self.root.attributes("-toolwindow", True)
            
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
        self.tabs_frame.configure(bg=self.bg_color)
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
        if getattr(self, "hidden_cursor", False):
            self.btn_cursor.config(bg=self.active_bg)
        if getattr(self, "typing_bold", False):
            self.btn_bold.config(bg=self.active_bg)
        if getattr(self, "ctrl_shortcuts_enabled", True):
            self.btn_shortcuts.config(bg=self.active_bg)
            
        # Actualizar áreas de texto
        for ta in self.text_areas.values():
            ta.configure(bg=self.bg_color, fg=self.fg_color, insertbackground=self.fg_color)
            ta.tag_configure("fade", foreground=self.fade_color)
            
            # Actualizar tags de código
            ta.tag_configure("code_block", background=theme.get("code_bg", self.bg_color))
            ta.tag_configure("code_kw", foreground=theme.get("code_kw", self.fg_color))
            ta.tag_configure("code_str", foreground=theme.get("code_str", self.fg_color))
            ta.tag_configure("code_tag", foreground=theme.get("code_tag", self.fg_color))
            ta.tag_configure("code_attr", foreground=theme.get("code_attr", self.fg_color))
            ta.tag_configure("code_comm", foreground=theme.get("code_comm", self.fg_color))
            ta.tag_configure("code_num", foreground=theme.get("code_num", self.fg_color))
            ta.tag_configure("code_op", foreground=theme.get("code_op", self.fg_color))
            ta.tag_configure("code_func", foreground=theme.get("code_func", self.fg_color))
            ta.tag_configure("code_type", foreground=theme.get("code_type", self.fg_color))
            ta.tag_configure("code_var", foreground=theme.get("code_var", self.fg_color))
            ta.tag_configure("ai_user", foreground="#9cdcfe", font=self.bold_font)
            ta.tag_configure("ai_bot", foreground="#ce9178", font=self.bold_font)
            ta.tag_configure("ai_system", foreground=self.fade_color, font=self.bold_font)
        
            # Actualizar checkboxes existentes (labels) en el texto
            for key, value, index in ta.dump("1.0", "end", window=True):
                try:
                    widget = ta.nametowidget(value)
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
        self.code_font.configure(size=max(6, new_size - 1))
        self.strike_font.configure(size=new_size)
        self.strike_small_font.configure(size=max(6, new_size - 2))

    def toggle_cursor(self):
        """Alterna el cursor del área de texto y botones entre el de escritura/mano y la flecha normal."""
        self.hidden_cursor = not self.hidden_cursor
        
        target_text_cursor = "arrow" if self.hidden_cursor else "xterm"
        target_btn_cursor = "arrow" if self.hidden_cursor else "hand2"
        
        for ta in self.text_areas.values():
            ta.config(cursor=target_text_cursor)
            for key, value, index in ta.dump("1.0", "end", window=True):
                try:
                    widget = ta.nametowidget(value)
                    if isinstance(widget, tk.Label):
                        widget.config(cursor=target_btn_cursor)
                except Exception:
                    pass
        
        # Cursors para los bordes
        for frame, default_cursor in self.resizers.items():
            frame.config(cursor="arrow" if self.hidden_cursor else default_cursor)
        
        for btn in self.toolbar_buttons:
            btn.config(cursor=target_btn_cursor)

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
        """Aplica negrita automáticamente o actualiza resaltado de código."""
        if self.typing_bold and event.char and event.keysym not in ('BackSpace', 'Delete', 'Return', 'Tab', 'Shift_L', 'Shift_R'):
            self.text_area.tag_add("bold", "insert -1c", "insert")
        
        # Si se presiona una tecla que podría cambiar el código, refrescar resaltado
        if event.char or event.keysym in ('BackSpace', 'Delete'):
            self.refresh_highlighting()

    def refresh_highlighting(self):
        """Busca bloques de código y aplica resaltado avanzado usando Pygments."""
        import re
        for tid, ta in self.text_areas.items():
            content = ta.get("1.0", "end")
            
            # Limpiar tags previos
            for tag in ["code_kw", "code_str", "code_tag", "code_attr", "code_comm", "code_num", "code_op", "code_func", "code_type", "code_var"]:
                ta.tag_remove(tag, "1.0", "end")
                
            # Encontrar bloques entre ``` y ```
            for match in re.finditer(r"```(.*?)```", content, re.DOTALL):
                block_start_idx = ta.index(f"1.0 + {match.start()} c")
                block_end_idx = ta.index(f"1.0 + {match.end()} c")
                ta.tag_add("code_block", block_start_idx, block_end_idx)
                
                block_content = match.group(1)
                if not block_content.strip():
                    continue
                    
                # Offset para Pygments (después de ```)
                offset = match.start() + 3
                
                lexer = TsxLexer()
                tokens = list(lexer.get_tokens(block_content))
                
                current_offset = offset
                for token_type, value in tokens:
                    token_len = len(value)
                    t_start = ta.index(f"1.0 + {current_offset} c")
                    t_end = ta.index(f"1.0 + {current_offset + token_len} c")
                    
                    tag = self.get_tag_for_token(token_type)
                    if tag:
                        ta.tag_add(tag, t_start, t_end)
                    
                    current_offset += token_len

            # Prioridades
            for tag in ["code_op", "code_num", "code_kw", "code_var", "code_func", "code_type", "code_attr", "code_tag", "code_str", "code_comm"]:
                ta.tag_raise(tag)

    def get_tag_for_token(self, token_type):
        """Mapea tipos de tokens de Pygments a nuestros tags de Tkinter."""
        if token_type in Token.Keyword or token_type in Token.Keyword.Declaration:
            return "code_kw"
        if token_type in Token.Literal.String:
            return "code_str"
        if token_type in Token.Name.Tag:
            return "code_tag"
        if token_type in Token.Name.Attribute:
            return "code_attr"
        if token_type in Token.Comment:
            return "code_comm"
        if token_type in Token.Number:
            return "code_num"
        if token_type in Token.Operator:
            return "code_op"
        if token_type in Token.Name.Function or token_type in Token.Name.Builtin:
            return "code_func"
        if token_type in Token.Name.Type or token_type in Token.Name.Class or token_type in Token.Keyword.Type:
            return "code_type"
        if token_type in Token.Name.Variable or token_type in Token.Name.Other:
            return "code_var"
        return None
    def insert_code_block(self):
        """Inserta un bloque de código JSX vacío."""
        self.text_area.insert("insert", "\n```\n\n```\n")
        self.text_area.mark_set("insert", "insert -5c")
        self.text_area.focus_set()
        self.refresh_highlighting()

    def _create_checkbox_widget(self, is_checked=False, target_text_area=None):
        """Crea y configura un widget de checkbox (tk.Label)."""
        if target_text_area is None:
            target_text_area = self.text_area
            
        current_cursor = "arrow" if getattr(self, "hidden_cursor", False) else "hand2"
        cb_label = tk.Label(
            target_text_area, text="☑" if is_checked else "☐", 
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
                
            for key, value, index in target_text_area.dump("1.0", "end", window=True):
                if value == str(cb_label):
                    line_start = f"{index} linestart"
                    line_end = f"{index} lineend"
                    if cb_label.is_checked:
                        target_text_area.tag_add("strike_small", line_start, line_end)
                        target_text_area.tag_add("fade", line_start, line_end)
                        
                        # Hacer scroll suave para que la siguiente línea quede en la cabecera
                        self.trigger_smooth_scroll()
                    else:
                        target_text_area.tag_remove("strike_small", line_start, line_end)
                        target_text_area.tag_remove("fade", line_start, line_end)
                    break
                    
        cb_label.bind("<Button-1>", on_check)
        return cb_label

    def trigger_smooth_scroll(self):
        """Inicia el proceso de scroll suave de una línea."""
        linespace = int(self.text_font.metrics('linespace'))
        self._scroll_steps += linespace
        
        if not self._is_scrolling:
            self._is_scrolling = True
            self._process_smooth_scroll()
            
    def _process_smooth_scroll(self):
        """Procesa el scroll píxel a píxel para dar un efecto de animación fluida."""
        if self._scroll_steps > 0:
            # Scroll mínimo de 1 pixel o hasta el 20% del total que falta (suaviza acelerando si hay mucha cola)
            step = min(self._scroll_steps, max(1, self._scroll_steps // 5))
            self.text_area.yview_scroll(step, "pixels")
            self._scroll_steps -= step
            self.root.after(15, self._process_smooth_scroll)
        else:
            self._is_scrolling = False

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
            tabs_data = []
            for tid in self.tab_ids:
                ta = self.text_areas[tid]
                color = self.tabs_info[tid]["color"]
                tab_type = self.tabs_info[tid].get("type", "text")
                dump_data = ta.dump("1.0", "end - 1c")
                serialized = []
                
                for key, value, index in dump_data:
                    if key == "text":
                        serialized.append({"type": "text", "val": value, "idx": index})
                    elif key == "tagon":
                        if value in ("bold", "strike", "strike_small", "fade", "code_block", "code_kw", "code_str", "code_tag", "code_attr", "code_comm", "code_num", "code_op", "code_func", "ai_user", "ai_bot", "ai_system") or value.startswith("fg_"):
                            serialized.append({"type": "tagon", "val": value, "idx": index})
                    elif key == "tagoff":
                        if value in ("bold", "strike", "strike_small", "fade", "code_block", "code_kw", "code_str", "code_tag", "code_attr", "code_comm", "code_num", "code_op", "code_func", "ai_user", "ai_bot", "ai_system") or value.startswith("fg_"):
                            serialized.append({"type": "tagoff", "val": value, "idx": index})
                    elif key == "window":
                        try:
                            widget = ta.nametowidget(value)
                            if isinstance(widget, tk.Label):
                                is_checked = getattr(widget, "is_checked", False)
                                serialized.append({"type": "checkbox", "val": is_checked, "idx": index})
                        except Exception:
                            pass
                tabs_data.append({"color": color, "type": tab_type, "content": serialized, "id": tid})
            
            state = {
                "tabs_data": tabs_data,
                "current_tab_id": self.current_tab_id,
                "groq_api_key": self.groq_api_key,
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
                
            for ta in self.text_areas.values():
                ta.delete("1.0", "end")
            
            if "size" in state:
                self.change_size(state["size"])
            if "theme" in state:
                if (state["theme"] == "light" and self.is_dark_mode) or (state["theme"] == "dark" and not self.is_dark_mode):
                    self.toggle_theme()
            if "geometry" in state:
                self.root.geometry(state["geometry"])
            if "groq_api_key" in state and state["groq_api_key"]:
                self.groq_api_key = state["groq_api_key"]
                self.ai_client = Groq(api_key=self.groq_api_key)
                
            tabs_data = state.get("tabs_data", [])
            if not tabs_data and "tabs_content" in state:
                # Migración de formato antiguo (diccionario por colores)
                for color, content in state["tabs_content"].items():
                    tabs_data.append({"color": color, "type": "text", "content": content})
                
            for item in tabs_data:
                color = item.get("color", "#ffffff")
                tab_type = item.get("type", "text")
                content = item.get("content", [])
                tid = self.add_tab(color, tab_type=tab_type)
                ta = self.text_areas[tid]
                
                # Primera pasada: Insertar texto y checkboxes secuencialmente
                for c_item in content:
                    itype = c_item["type"]
                    ival = c_item["val"]
                    idx = c_item["idx"]
                    
                    if itype == "text":
                        ta.insert(idx, ival)
                    elif itype == "checkbox":
                        cb_label = self._create_checkbox_widget(is_checked=ival, target_text_area=ta)
                        ta.window_create(idx, window=cb_label)
                        
                # Segunda pasada: Aplicar tags de estilo
                tags_start = {}
                for c_item in content:
                    itype = c_item["type"]
                    ival = c_item["val"]
                    idx = c_item["idx"]
                    
                    if itype == "tagon":
                        if ival not in tags_start:
                            tags_start[ival] = []
                        tags_start[ival].append(idx)
                    elif itype == "tagoff":
                        if ival in tags_start and tags_start[ival]:
                            start_idx = tags_start[ival].pop(0)
                            # Si es un tag de color dinámico, configurarlo antes de aplicar
                            if ival.startswith("fg_"):
                                color_val = ival.split("_")[1]
                                ta.tag_configure(ival, foreground=color_val)
                            ta.tag_add(ival, start_idx, idx)
                            
            if "current_tab_id" in state and state["current_tab_id"] in self.tab_ids:
                self.switch_tab(state["current_tab_id"])
            elif self.tab_ids:
                self.switch_tab(self.tab_ids[0])
            
            # Refrescar resaltado tras cargar
            self.refresh_highlighting()
                        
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
            self.root.after(10, lambda: self.root.overrideredirect(True))
            self.root.after(20, lambda: self.root.attributes("-toolwindow", True))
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
    try:
        app = NoteshApp()
        app.run()
    except KeyboardInterrupt:
        pass
