import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
from PIL import Image, ImageTk
import cv2
import os

from modules.capture import FaceCapture
from modules.training import FaceTrainer
from modules.recognition import FaceRecognizer
from modules.detection import FaceDetector
from modules.database import create_tables, get_last_attendance, export_to_csv, insert_user, update_image_count, get_all_users
from modules.utils import count_user_images

class MainApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Reconocimiento Facial Pro")
        self.root.geometry("1000x700")
        self.root.configure(bg="#2c3e50")
        
        # Inicializar modulos
        self.capture_module = FaceCapture()
        self.train_module = FaceTrainer()
        self.recognition_module = FaceRecognizer()
        self.detection_module = FaceDetector()
        
        # Inicializar DB
        create_tables()

        # Estilos Custom Globales
        self.colors = {
            "primary": "#2c3e50",    # Midnight Blue
            "secondary": "#34495e",  # Wet Asphalt
            "accent": "#1abc9c",     # Turquoise
            "success": "#27ae60",    # Emerald
            "warning": "#f39c12",    # Orange
            "danger": "#c0392b",     # Alizarin
            "text": "#ecf0f1",       # Clouds
            "dark_text": "#2c3e50",
            "bg": "#ecf0f1"
        }
        
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Configure Treeview colors
        self.style.configure("Treeview", 
                             background="white",
                             foreground=self.colors["dark_text"],
                             rowheight=30,
                             fieldbackground="white",
                             font=('Segoe UI', 10))
        self.style.map('Treeview', background=[('selected', self.colors["accent"])])
        
        # Configure Headings
        self.style.configure("Treeview.Heading", 
                             font=('Segoe UI', 11, 'bold'),
                             background=self.colors["secondary"],
                             foreground="white",
                             padding=5)
                             
        # Standard Buttons
        self.style.configure("TButton", padding=10, font=('Segoe UI', 11))
        
        self._setup_ui()

    def _setup_ui(self):
        # Center Main Window (initial)
        self._center_window(self.root, 990, 670)

        # Main Container - Split View
        main_container = tk.Frame(self.root, bg=self.colors["bg"])
        main_container.pack(fill=tk.BOTH, expand=True)

        # 1. Sidebar (Left)
        sidebar = tk.Frame(main_container, bg=self.colors["secondary"], width=280)
        sidebar.pack(side=tk.LEFT, fill=tk.Y)
        sidebar.pack_propagate(False)

        # App Logo / Title
        lbl_title = tk.Label(sidebar, text="Face\nSecure Pro", 
                             font=('Segoe UI', 24, 'bold'), 
                             bg=self.colors["secondary"], fg="white", justify=tk.LEFT)
        lbl_title.pack(pady=(40, 40), padx=20, anchor="w")

        # Navigation Buttons
        self._create_sidebar_btn(sidebar, "1. Registrar Usuario", self.open_capture_window, "➕")
        self._create_sidebar_btn(sidebar, "2. Entrenar Modelo", self.open_train_window, "⚙")
        self._create_sidebar_btn(sidebar, "3. Reconocimiento", self.open_recognition_window, "👁")
        self._create_sidebar_btn(sidebar, "4. Solo Detección", self.open_detection_window, "🔍")
        self._create_sidebar_btn(sidebar, "Reportes", self.open_reports_window, "📄")

        # Footer Exit
        btn_exit = tk.Button(sidebar, text="Salir del Sistema", command=self.root.quit,
                             bg=self.colors["danger"], fg="white", 
                             font=('Segoe UI', 10, 'bold'), relief="flat", padx=20, pady=10, cursor="hand2")
        btn_exit.pack(side=tk.BOTTOM, fill=tk.X, padx=20, pady=20)

        # 2. Content Area (Right)
        self.content_area = tk.Frame(main_container, bg=self.colors["bg"])
        self.content_area.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=40, pady=40)
        
        # Dashboard Content
        self._build_dashboard()

    def _create_sidebar_btn(self, parent, text, command, icon):
        frame = tk.Frame(parent, bg=self.colors["secondary"])
        frame.pack(fill=tk.X, pady=2)
        
        def on_enter(e):
            btn['bg'] = self.colors["primary"]
            
        def on_leave(e):
            btn['bg'] = self.colors["secondary"]

        btn = tk.Button(frame, text=f"{icon}  {text}", command=command,
                        bg=self.colors["secondary"], fg="white", activebackground=self.colors["primary"], activeforeground="white",
                        font=('Segoe UI', 11), relief="flat", anchor="w", padx=20, pady=12, bd=0, cursor="hand2")
        btn.pack(fill=tk.X)
        
        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)

    def _build_dashboard(self):
        # Welcome
        tk.Label(self.content_area, text="Panel de Control", font=('Segoe UI', 28, 'bold'), 
                 bg=self.colors["bg"], fg=self.colors["secondary"]).pack(anchor="w")
        
        tk.Label(self.content_area, text="Bienvenido al sistema de seguridad biométrica.", 
                 font=('Segoe UI', 12), bg=self.colors["bg"], fg="#7f8c8d").pack(anchor="w", pady=(0, 30))
                 
        # Stats Cards Container
        stats_frame = tk.Frame(self.content_area, bg=self.colors["bg"])
        stats_frame.pack(fill=tk.X, pady=10)
        
        # Get Stats
        try:
            users = get_all_users()
            user_count = len(users)
            total_imgs = sum([u[2] for u in users]) if users else 0
        except:
            user_count = 0
            total_imgs = 0
            
        attendance = get_last_attendance(1)
        last_seen = attendance[0][1] + " " + attendance[0][2] if attendance else "N/A"

        # Cards
        self._create_card(stats_frame, "Usuarios Registrados", str(user_count), "#2980b9")
        self._create_card(stats_frame, "Imágenes Dataset", str(total_imgs), "#8e44ad")
        self._create_card(stats_frame, "Último Acceso", last_seen, "#27ae60")

        # Instruction
        info_frame = tk.Frame(self.content_area, bg="white", padx=20, pady=20, relief="flat")
        info_frame.pack(fill=tk.BOTH, expand=True, pady=30)
        
        tk.Label(info_frame, text="Estado del Sistema", font=('Segoe UI', 14, 'bold'), bg="white", fg=self.colors["secondary"]).pack(anchor="w")
        tk.Label(info_frame, text="• Base de datos conectada\n• Cámara lista\n• Algoritmo LBPH cargado", 
                 font=('Segoe UI', 11), bg="white", fg="#7f8c8d", justify=tk.LEFT).pack(anchor="w", pady=10)

    def _create_card(self, parent, title, value, color):
        card = tk.Frame(parent, bg="white", width=200, height=120)
        card.pack(side=tk.LEFT, padx=(0, 20), fill=tk.BOTH, expand=True)
        card.pack_propagate(False)
        
        # Color Strip
        tk.Frame(card, bg=color, height=5).pack(fill=tk.X)
        
        tk.Label(card, text=value, font=('Segoe UI', 22, 'bold'), bg="white", fg=self.colors["secondary"]).pack(pady=(20, 5))
        tk.Label(card, text=title, font=('Segoe UI', 10), bg="white", fg="#95a5a6").pack()

    # --- Utilities ---
    
    def _center_window(self, win, width, height):
        win.update_idletasks()
        x = (win.winfo_screenwidth() // 2) - (width // 2)
        y = (win.winfo_screenheight() // 2) - (height // 2)
        win.geometry(f'{width}x{height}+{x}+{y}')
        
        # Ensure window is on top
        win.lift()
        win.focus_force()
        
        # Make transient if it's a child window (not root)
        if win != self.root:
            try:
                win.transient(self.root)
                # Opcional: grab_set hace la ventana modal (bloquea la de atras)
                # win.grab_set() 
            except:
                pass

    # --- Windows ---

    def open_capture_window(self):
        win = tk.Toplevel(self.root)
        win.title("Registro de Usuario - Captura Facial")
        win.configure(bg="#2c3e50")
        self._center_window(win, 1100, 650)
        
        # --- Layout ---
        # Left Panel: Camera Feed
        # Right Panel: Form & List
        
        left_panel = tk.Frame(win, bg="#34495e", padx=10, pady=10)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        right_panel = tk.Frame(win, bg="#ecf0f1", width=350, padx=20, pady=20)
        right_panel.pack(side=tk.RIGHT, fill=tk.Y)
        right_panel.pack_propagate(False)

        # --- Camera View (Left) ---
        lbl_cam_title = tk.Label(left_panel, text="Vista de Cámara", font=('Helvetica', 14, 'bold'), bg="#34495e", fg="white")
        lbl_cam_title.pack(pady=(0, 10))
        
        canvas_wrapper = tk.Frame(left_panel, bg="black", bd=2, relief="sunken")
        canvas_wrapper.pack(expand=True, fill=tk.BOTH)
        
        # Canvas centrado
        canvas = tk.Canvas(canvas_wrapper, bg="black", highlightthickness=0)
        canvas.pack(anchor=tk.CENTER, expand=True) 
        # Nota: Ajustaremos tamano dinamicamente o fijo 640x480
        canvas.config(width=640, height=480)

        # Placeholder text
        text_id = canvas.create_text(320, 240, text="La cámara se activará al iniciar captura...", fill="#7f8c8d", font=("Helvetica", 14))

        # --- Form (Right) ---
        tk.Label(right_panel, text="Nuevo Registro", font=('Helvetica', 16, 'bold'), bg="#ecf0f1", fg="#2c3e50").pack(pady=(0, 20))
        
        tk.Label(right_panel, text="ID de Usuario (Numérico)", font=('Helvetica', 10, 'bold'), bg="#ecf0f1", fg="#7f8c8d", anchor="w").pack(fill=tk.X)
        entry_id = ttk.Entry(right_panel, font=('Helvetica', 11))
        entry_id.pack(fill=tk.X, pady=(5, 15))
        
        tk.Label(right_panel, text="Nombre Completo", font=('Helvetica', 10, 'bold'), bg="#ecf0f1", fg="#7f8c8d", anchor="w").pack(fill=tk.X)
        entry_name = ttk.Entry(right_panel, font=('Helvetica', 11))
        entry_name.pack(fill=tk.X, pady=(5, 15))
        
        lbl_status = tk.Label(right_panel, text="Listo para comenzar", font=('Helvetica', 10), bg="#ecf0f1", fg="#2980b9")
        lbl_status.pack(pady=5)
        
        progress = ttk.Progressbar(right_panel, orient="horizontal", mode="determinate")
        progress.pack(fill=tk.X, pady=(5, 20))

        # Callbacks y Logica de Camara
        image_container = {"id": None}
        
        def update_frame(rgb_image):
            # Esta funcion corre en thread, usar after si es necesario o try/except
            # Tkinter a veces permite updates directos de canvas desde threads (pero no safe)
            # Idealmente usar win.after(0, ...)
            try:
                img = Image.fromarray(rgb_image)
                # Resize para ajustar al canvas si es necesario, o dejar nativo
                imgtk = ImageTk.PhotoImage(image=img)
                
                # Actualizar en main thread
                def _update():
                    if not win.winfo_exists(): return
                    canvas.imgtk = imgtk # Referencia
                    if image_container["id"] is None:
                        canvas.delete(text_id)
                        image_container["id"] = canvas.create_image(320, 240, image=imgtk, anchor=tk.CENTER)
                    else:
                        canvas.itemconfig(image_container["id"], image=imgtk)
                
                win.after(0, _update)
            except Exception:
                pass

        def progress_cb(current, total):
            def _update():
                progress['value'] = (current / total) * 100
                lbl_status.config(text=f"Capturando: {current}/{total}")
            win.after(0, _update)

        def finish_cb(total):
            def _update():
                if not win.winfo_exists(): return
                lbl_status.config(text="Captura Completa")
                messagebox.showinfo("Proceso Finalizado", f"Se han capturado y guardado {total} imágenes.")
                
                # Reset UI state
                btn_start.config(state='normal')
                btn_cancel.config(state='disabled')
                
                # Mostrar placeholder de nuevo
                canvas.delete(image_container["id"])
                image_container["id"] = None
                canvas.create_text(320, 240, text="Captura finalizada.", fill="white", font=("Helvetica", 14))
                
                load_users()
            if win.winfo_exists():
                win.after(0, _update)

        def stop_capture():
            self.capture_module.stop()
            lbl_status.config(text="Proceso detenido.")
            btn_start.config(state='normal')
            btn_cancel.config(state='disabled')

        def start():
            uid = entry_id.get()
            uname = entry_name.get()
            
            if not uid.isdigit():
                messagebox.showerror("Error", "El ID debe ser solo números.")
                return
            if not uname:
                messagebox.showerror("Error", "El nombre es obligatorio.")
                return
            
            # Verificar
            count = count_user_images(uid)
            if count > 0:
                if not messagebox.askyesno("Usuario Existente", f"El ID {uid} ya tiene {count} fotos. ¿Agregar más?"):
                    return
            
            # UI Updates
            btn_start.config(state='disabled')
            btn_cancel.config(state='normal')
            lbl_status.config(text="Iniciando cámara...")
            
            self.capture_module.start_capture(
                int(uid), uname, limit=50, 
                callback_progress=progress_cb, 
                callback_finish=finish_cb,
                display_callback=update_frame
            )

        # Buttons
        btn_frame = tk.Frame(right_panel, bg="#ecf0f1")
        btn_frame.pack(fill=tk.X, pady=10)
        
        btn_start = tk.Button(btn_frame, text="INICIAR CAPTURA", command=start, 
                              bg="#27ae60", fg="white", font=('Helvetica', 10, 'bold'), pady=10, relief="flat")
        btn_start.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        btn_cancel = tk.Button(btn_frame, text="DETENER", command=stop_capture, state='disabled',
                               bg="#c0392b", fg="white", font=('Helvetica', 10, 'bold'), pady=10, relief="flat")
        btn_cancel.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=(5, 0))

        # --- User List ---
        tk.Label(right_panel, text="Usuarios Registrados", font=('Helvetica', 12, 'bold'), bg="#ecf0f1", fg="#2c3e50").pack(pady=(30, 10))
        
        list_frame = tk.Frame(right_panel)
        list_frame.pack(fill=tk.BOTH, expand=True)

        cols = ('ID', 'Nombre', 'Imgs')
        user_list = ttk.Treeview(list_frame, columns=cols, show='headings', selectmode="browse")
        
        user_list.heading('ID', text='ID')
        user_list.heading('Nombre', text='Nombre')
        user_list.heading('Imgs', text='# Fotos')
        
        user_list.column('ID', width=50, anchor="center")
        user_list.column('Nombre', width=150, anchor="w")
        user_list.column('Imgs', width=60, anchor="center")
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=user_list.yview)
        user_list.configure(yscroll=scrollbar.set)
        
        user_list.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        def load_users():
            for item in user_list.get_children():
                user_list.delete(item)
            users = get_all_users()
            for u in users:
                user_list.insert("", tk.END, values=u)

        def on_select(event):
            selection = user_list.selection()
            if selection:
                item = user_list.item(selection[0])
                vals = item['values']
                if vals:
                    entry_id.delete(0, tk.END)
                    entry_id.insert(0, str(vals[0]))
                    entry_name.delete(0, tk.END)
                    entry_name.insert(0, str(vals[1]))
        
        user_list.bind('<<TreeviewSelect>>', on_select)
        load_users()

        # Handle Close
        def on_close():
            if self.capture_module.is_running:
                self.capture_module.stop()
            win.destroy()
        
        win.protocol("WM_DELETE_WINDOW", on_close)

    def open_train_window(self):
        win = tk.Toplevel(self.root)
        win.title("Entrenamiento del Modelo")
        win.configure(bg="#2c3e50") # Dark Theme
        self._center_window(win, 700, 600)

        main_frame = tk.Frame(win, bg="#34495e", padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        lbl_info = tk.Label(main_frame, text="Control de Entrenamiento", font=('Helvetica', 18, 'bold'), bg="#34495e", fg="white")
        lbl_info.pack(pady=(0, 20))
        
        txt_log = tk.Text(main_frame, height=15, width=70, state='disabled', bg="#ecf0f1", font=('Consolas', 10))
        txt_log.pack(pady=10, fill=tk.BOTH, expand=True)

        def log(msg):
            try:
                txt_log.config(state='normal')
                txt_log.insert(tk.END, msg + "\n")
                txt_log.see(tk.END)
                txt_log.config(state='disabled')
                win.update_idletasks()
            except tk.TclError:
                pass
            
        progress = ttk.Progressbar(main_frame, orient="horizontal", length=400, mode="determinate")
        progress.pack(pady=15, fill=tk.X)
        
        def progress_cb(current, total):
            progress['value'] = (current / total) * 100
            win.update_idletasks()

        def start_training():
            log("Iniciando proceso...")
            self.train_module.train_model(callback_progress=progress_cb, callback_status=log)

        def stop_training():
            self.train_module.stop()
            log("Solicitud de parada enviada...")

        def delete_model():
            if messagebox.askyesno("Confirmar", "¿Seguro que desea eliminar el modelo entrenado? Esto requerirá re-entrenar todo."):
                if self.train_module.delete_model():
                    log("Modelo eliminado.")
                    messagebox.showinfo("Info", "Modelo eliminado.")
                else:
                    log("No se encontró archivo de modelo.")

        frame_btns = tk.Frame(main_frame, bg="#34495e")
        frame_btns.pack(pady=20)
        
        btn_start = tk.Button(frame_btns, text="Entrenar / Actualizar", command=start_training, bg="#2980b9", fg="white", width=20)
        btn_start.pack(side=tk.LEFT, padx=5)
        
        btn_stop = tk.Button(frame_btns, text="Detener", command=stop_training, bg="#e67e22", fg="white", width=15)
        btn_stop.pack(side=tk.LEFT, padx=5)
        
        btn_del = tk.Button(frame_btns, text="Borrar Modelo", command=delete_model, bg="#c0392b", fg="white", width=15)
        btn_del.pack(side=tk.LEFT, padx=5)

    def open_recognition_window(self):
        self._open_cam_window("Reconocimiento Facial", self.recognition_module.start_recognition, self.recognition_module.stop)

    def open_detection_window(self):
        self._open_cam_window("Detección de Rostros", self.detection_module.start_detection, self.detection_module.stop)

    def _open_cam_window(self, title, start_method, stop_method):
        win = tk.Toplevel(self.root)
        win.resizable(False, False)
        win.configure(bg="#2c3e50")
        
        # Centrar contenido
        frame_cam = tk.Frame(win, bg="black", bd=5, relief="ridge")
        frame_cam.pack(expand=True, fill=tk.BOTH, padx=10, pady=10)
        
        # Canvas para video sin parpadeo
        canvas = tk.Canvas(frame_cam, width=640, height=480, bg="black", highlightthickness=0)
        canvas.pack(expand=True)
        
        # Portada / Texto de carga
        text_id = canvas.create_text(320, 240, text="Iniciando cámara...\nEspere un momento.", fill="white", font=("Helvetica", 16), justify="center")
        
        # Usar nuevo metodo centrado (640+20+margen, 480+20+margen) ~ 800x600 window
        self._center_window(win, 800, 600)
        
        image_container = {"id": None}

        def update_frame(rgb_image):
            # Process image in thread (CPU heavy)
            img = Image.fromarray(rgb_image)
            
            # Schedule UI update on main thread
            def _update_ui():
                if not win.winfo_exists(): return
                try:
                    # Create PhotoImage in main thread
                    imgtk = ImageTk.PhotoImage(image=img)
                    canvas.imgtk = imgtk # Keep ref
                    
                    if image_container["id"] is None:
                        canvas.delete(text_id)
                        image_container["id"] = canvas.create_image(320, 240, image=imgtk, anchor=tk.CENTER)
                    else:
                        canvas.itemconfig(image_container["id"], image=imgtk)
                except Exception:
                    pass
            
            # Use 'after_idle' or 'after(0)' to run on main loop
            if win.winfo_exists():
                win.after(0, _update_ui)

        def on_close():
            stop_method()
            win.destroy()

        win.protocol("WM_DELETE_WINDOW", on_close)
        
        # Start
        msg = start_method(display_callback=update_frame)
        if msg and "Error" in msg:
            messagebox.showerror("Error", msg)
            win.destroy()

    def open_reports_window(self):
        win = tk.Toplevel(self.root)
        win.title("Reportes de Asistencia")
        win.configure(bg="#2c3e50")
        self._center_window(win, 900, 600)

        main_frame = tk.Frame(win, bg="#ecf0f1", padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        lbl_head = tk.Label(main_frame, text="Registro de Actividad Reciente", font=('Helvetica', 16, 'bold'), bg="#ecf0f1", fg="#2c3e50")
        lbl_head.pack(pady=(0, 15))

        # Treeview Style
        style = ttk.Style()
        style.configure("Treeview", font=('Helvetica', 10), rowheight=25)
        style.configure("Treeview.Heading", font=('Helvetica', 11, 'bold'))

        # Treeview
        cols = ('Nombre', 'Fecha', 'Hora', 'Confianza')
        tree = ttk.Treeview(main_frame, columns=cols, show='headings', height=15)
        
        tree.column('Nombre', width=200)
        tree.column('Fecha', width=100, anchor="center")
        tree.column('Hora', width=100, anchor="center")
        tree.column('Confianza', width=100, anchor="center")
        
        for col in cols:
            tree.heading(col, text=col)
            
        scrollbar = ttk.Scrollbar(main_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscroll=scrollbar.set)
            
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Cargar datos
        rows = get_last_attendance(25)
        for row in rows:
            tree.insert("", tk.END, values=row)

        def export():
            path = export_to_csv()
            if path:
                messagebox.showinfo("Exportar", f"Reporte guardado en:\n{path}")
            else:
                messagebox.showerror("Error", "No se pudo exportar el reporte.")

        btn_frame = tk.Frame(win, bg="#2c3e50", pady=15)
        btn_frame.pack(fill=tk.X, side=tk.BOTTOM)

        btn_export = tk.Button(btn_frame, text="Exportar a CSV", command=export, 
                               bg="#27ae60", fg="white", font=('Helvetica', 12, 'bold'), padx=20)
        btn_export.pack()

def run():
    root = tk.Tk()
    app = MainApp(root)
    root.mainloop()

if __name__ == "__main__":
    run()
