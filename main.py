import threading
import queue
import numpy as np
import matplotlib
# Forzar el backend TkAgg para la integración de Tkinter
matplotlib.use('TkAgg')
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from matplotlib.backends.backend_agg import FigureCanvasAgg
from scipy.optimize import linear_sum_assignment
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from PIL import Image
import io
import time

# ---------------------------
# 1) Curvas 
# ---------------------------
def curve_circle(t, R, cx, cy):
    return cx + R*np.cos(2*np.pi*t) + 1j*(cy + R*np.sin(2*np.pi*t))

def curve_lemniscate(t, R, cx, cy):
    th = 2*np.pi*t
    r = R*np.cos(2*th)
    return cx + r*np.cos(th) + 1j*(cy + r*np.sin(th))

def curve_fig8(t, R, cx, cy):
    th = 2*np.pi*t
    return cx + R*np.sin(th) + 1j*(R*np.sin(th)*np.cos(th) + cy)

def curve_square(t, R, cx, cy):
    t = t % 1
    if t < 0.25:
        x = cx + R*(4*t - 1)
        y = cy + R
    elif t < 0.5:
        x = cx + R
        y = cy + R*(1 - 4*(t-0.25))
    elif t < 0.75:
        x = cx + R*(1 - 4*(t-0.5))
        y = cy - R
    else:
        x = cx - R
        y = cy + R*(4*(t-0.75) - 1)
    return x + 1j*y

def curve_start_at_zero(t, R, cx, cy):
    return R*(np.cos(2*np.pi*t) + 1j*np.sin(2*np.pi*t) - 1)

def curve_dangerous(t, R, cx, cy):
    d = 4 / 5**(5/4)  
    # AÑADIDO: Repetimos 'd' al final para cerrar el loop
    pts = np.array([ d, 1j*d, -d, -1j*d, d ])
    N = len(pts) - 1  # Ahora N será 4, creando 4 tramos
    s = (t % 1) * N
    i = int(s)
    # Protección para el caso t=1 exacto
    if i >= N: 
        i = N - 1
        frac = 1.0
    else:
        frac = s - i
    return (1-frac)*pts[i] + frac*pts[i+1]


CURVE_FUNCS = {
    "Círculo": curve_circle,
    "Lemniscata": curve_lemniscate,
    "Figura 8": curve_fig8,
    "Cuadrado": curve_square,
    "Empieza en 0": curve_start_at_zero,
    "Pasa por peligrosos": curve_dangerous
}

# ---------------------------
# 2) Raíces y matching (MODIFICADO)
# ---------------------------
def compute_roots(a):
    coeffs = [1, 0, 0, 0, -1, a] 
    return np.roots(coeffs)

def match(prev, new):
    tol_zero = 1e-6
    zero_idx = np.where(abs(new) < tol_zero)[0]
    if len(zero_idx) == 1:
        zi = zero_idx[0]
        p = np.argmin(abs(prev))
        matched = np.zeros_like(prev)
        matched[p] = new[zi]
        prev_rest = np.delete(prev, p)
        new_rest  = np.delete(new, zi)
        C = abs(prev_rest.reshape(-1,1) - new_rest.reshape(1,-1))
        r, c = linear_sum_assignment(C)
        mapped = new_rest[c]
        j = 0
        for i in range(5):
            if i == p: continue
            matched[i] = mapped[j]; j += 1
        return matched
    C = abs(prev.reshape(-1,1) - new.reshape(1,-1))
    r, c = linear_sum_assignment(C)
    matched = np.zeros_like(prev)
    for i,j in zip(r,c):
        matched[i] = new[j]
    return matched

# ---------------------------
# 3) Cálculo de todas las raíces
# ---------------------------
def compute_all_roots(as_path):
    frames = len(as_path)
    all_roots = np.zeros((frames,5), dtype=complex)
    all_roots[0] = compute_roots(as_path[0])
    for k in range(1, frames):
        new = compute_roots(as_path[k])
        all_roots[k] = match(all_roots[k-1], new)
    return all_roots

# ---------------------------
# 4) Guardado de GIF en hilo (render sin GUI)
# ---------------------------
def save_animation_gif_thread(as_path, filename, status_queue=None, dpi=100, size=(800,400), fps=30):
    if status_queue is not None:
        status_queue.put(("status", "Calculando raíces..."))

    all_roots = compute_all_roots(as_path)
    frames = len(as_path)

    if status_queue is not None:
        status_queue.put(("status", "Renderizando frames..."))

    # Usamos Figure puro (sin pyplot) para seguridad en hilos
    fig = Figure(figsize=(size[0]/dpi, size[1]/dpi), dpi=dpi)
    axA = fig.add_subplot(1,2,1)
    axX = fig.add_subplot(1,2,2)
    
    # Backend Agg para renderizado off-screen
    canvas = FigureCanvasAgg(fig)

    images = []
    colors = ['red','green','blue','orange','purple']
    
    # Pre-configuración estática para optimizar
    # Estos valores corresponden a los valores críticos de x^5 - x
    CRITS = -4/(5*(5**0.25)) * np.array([1, 1j, -1, -1j])

    start_time = time.time()
    for f in range(frames):
        axA.clear()
        axX.clear()

        # Re-dibujar fondo (axA)
        axA.plot(as_path.real, as_path.imag, alpha=0.3, color='blue')
        axA.axhline(0, color='black', linewidth=1)
        axA.axvline(0, color='black', linewidth=1)
        axA.set_aspect('equal')
        axA.set_title("Espacio de parámetros 'a'")
        for c in CRITS:
            axA.plot([c.real], [c.imag], 'rx', markersize=6)
        
        # Punto actual A
        A = as_path[f]
        axA.plot([A.real], [A.imag], 'bo', markersize=8)

        # Re-dibujar raíces (axX)
        axX.axhline(0, color='black', linewidth=1)
        axX.axvline(0, color='black', linewidth=1)
        axX.set_xlim(-2, 2)
        axX.set_ylim(-2, 2)
        axX.set_aspect('equal')
        axX.set_title("Plano complejo 'x'")

        for i in range(5):
            # Rastro
            trail = all_roots[:f+1, i]
            axX.plot(trail.real, trail.imag, '-', color=colors[i], alpha=0.6)
            # Cabeza
            axX.plot([all_roots[f, i].real], [all_roots[f, i].imag], 'o', color=colors[i])

        canvas.draw()
        
        try:
            buf = canvas.buffer_rgba()
            # Convertir buffer a imagen PIL (RGBA)
            img = Image.frombuffer('RGBA', canvas.get_width_height(), buf, 'raw', 'RGBA', 0, 1)
            # Convertir a RGB para GIF (quita transparencia para evitar artefactos)
            img_rgb = img.convert('RGB')
            images.append(img_rgb)
        except AttributeError:
            # Fallback para versiones muy viejas
            buf = canvas.tostring_rgb()
            w, h = canvas.get_width_height()
            img = Image.frombytes('RGB', (w, h), buf)
            images.append(img)

        if status_queue is not None and f % 10 == 0:
            elapsed = time.time() - start_time
            status_queue.put(("status", f"Renderizando: {f}/{frames} ({int(elapsed)}s)"))

    if status_queue is not None:
        status_queue.put(("status", "Guardando archivo GIF..."))

    if images:
        images[0].save(filename, save_all=True, append_images=images[1:], duration=int(1000/fps), loop=0)
    
    if status_queue is not None:
        status_queue.put(("status", f"GIF guardado exitosamente."))

# ---------------------------
# 5) DrawCurve para ventana matplotlib (igual que antes, con release handler)
# ---------------------------
class DrawCurve:
    def __init__(self, parent_root, xlim=(-2,2), ylim=(-2,2)):
        # Crear ventana secundaria (Toplevel)
        self.window = tk.Toplevel(parent_root)
        self.window.title("Dibuja tu curva")
        self.window.geometry("600x600")
        
        self.xs = []
        self.ys = []
        self.drawing = False
        self.curve_ready = False # Flag para saber si se guardó

        # Instrucciones
        lbl = ttk.Label(self.window, text="Arrastra con clic izquierdo. Suelta para terminar.\nCierra la ventana para usar la curva.", anchor="center")
        lbl.pack(side="top", fill="x", pady=5)

        # Figura embebida
        self.fig = Figure(figsize=(5,5), dpi=100)
        self.ax = self.fig.add_subplot(111)
        
        self.ax.set_xlim(*xlim)
        self.ax.set_ylim(*ylim)
        self.ax.axhline(0,color='black')
        self.ax.axvline(0,color='black')
        self.ax.set_aspect('equal')
        self.ax.set_title("Dibuja una curva cerrada")

        CRITS = -4/(5*(5**0.25)) * np.array([1, 1j, -1, -1j])
        for c in CRITS:
            self.ax.plot([c.real], [c.imag], 'rx', markersize=8)

        self.line, = self.ax.plot([],[],'b-')

        # Canvas de Tkinter
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.window)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        # Conectar eventos
        self.canvas.mpl_connect("button_press_event", self.on_press)
        self.canvas.mpl_connect("motion_notify_event", self.on_move)
        self.canvas.mpl_connect("button_release_event", self.on_release)
        
        # Protocolo de cierre
        self.window.protocol("WM_DELETE_WINDOW", self.on_close)

    def on_press(self, event):
        if event.button == 1 and event.xdata is not None:
            self.drawing = True
            self.xs = [event.xdata]
            self.ys = [event.ydata]
            self.line.set_data(self.xs, self.ys)
            self.canvas.draw_idle()

    def on_move(self, event):
        if self.drawing and event.xdata is not None:
            self.xs.append(event.xdata)
            self.ys.append(event.ydata)
            self.line.set_data(self.xs, self.ys)
            self.canvas.draw_idle()

    def on_release(self, event):
        if event.button == 1:
            self.drawing = False
            # Auto-cerrar el loop visualmente uniendo el final con el principio
            if len(self.xs) > 2:
                self.xs.append(self.xs[0])
                self.ys.append(self.ys[0])
                self.line.set_data(self.xs, self.ys)
                self.canvas.draw_idle()
                self.curve_ready = True

    def on_close(self):
        self.window.destroy()

    def get_curve(self, N=300):
        # Esperar a que la ventana se cierre
        self.window.wait_window()
        
        if not self.curve_ready or len(self.xs) < 5:
            raise ValueError("No se dibujó una curva válida o se canceló.")
            
        xs = np.array(self.xs)
        ys = np.array(self.ys)
        
        # Re-muestreo por longitud de arco 
        d = np.sqrt(np.diff(xs)**2 + np.diff(ys)**2)
        s = np.concatenate(([0], np.cumsum(d)))
        if s[-1] == 0: return np.zeros(N, dtype=complex) # Evitar división por cero
        s /= s[-1]
        ts = np.linspace(0,1,N)
        xs_u = np.interp(ts, s, xs)
        ys_u = np.interp(ts, s, ys)
        return xs_u + 1j*ys_u

# ---------------------------
# 6) Tkinter GUI
# ---------------------------
class MonodromyApp:
    def __init__(self, root):
        self.root = root
        root.title("Monodromía — Interfaz")
        self.status_q = queue.Queue()

        frm_left = ttk.Frame(root, padding=8)
        frm_left.grid(row=0, column=0, sticky="ns")

        ttk.Label(frm_left, text="Curva:").grid(row=0,column=0, sticky="w")
        self.curve_var = tk.StringVar(value="Círculo")
        ttk.OptionMenu(frm_left, self.curve_var, "Círculo", *CURVE_FUNCS.keys()).grid(row=1,column=0, sticky="ew")

        ttk.Label(frm_left, text="R:").grid(row=2,column=0, sticky="w")
        self.R_var = tk.DoubleVar(value=0.8)
        ttk.Scale(frm_left, from_=0.05, to=2.0, variable=self.R_var, orient='horizontal', length=180).grid(row=3,column=0)

        ttk.Label(frm_left, text="cx:").grid(row=4,column=0, sticky="w")
        self.cx_var = tk.DoubleVar(value=0.0)
        ttk.Scale(frm_left, from_=-1.0, to=1.0, variable=self.cx_var, orient='horizontal', length=180).grid(row=5,column=0)

        ttk.Label(frm_left, text="cy:").grid(row=6,column=0, sticky="w")
        self.cy_var = tk.DoubleVar(value=0.0)
        ttk.Scale(frm_left, from_=-1.0, to=1.0, variable=self.cy_var, orient='horizontal', length=180).grid(row=7,column=0)

        ttk.Label(frm_left, text="Frames:").grid(row=8,column=0, sticky="w")
        self.frames_var = tk.IntVar(value=200)
        ttk.Scale(frm_left, from_=30, to=800, variable=self.frames_var, orient='horizontal', length=180).grid(row=9,column=0)

        ttk.Button(frm_left, text="Vista previa animada", command=self.preview_animation).grid(row=10,column=0, pady=(8,2), sticky="ew")
        ttk.Button(frm_left, text="Dibujar curva a mano", command=self.open_draw_window).grid(row=11,column=0, pady=2, sticky="ew")
        ttk.Button(frm_left, text="Guardar GIF (pregunta nombre)", command=self.save_gif_dialog).grid(row=12,column=0, pady=(8,2), sticky="ew")
        ttk.Button(frm_left, text="Salir", command=self.root.quit).grid(row=13,column=0, pady=(12,0), sticky="ew")

        # Frame derecho: vista previa del gráfico y estado
        frm_right = ttk.Frame(root, padding=8)
        frm_right.grid(row=0, column=1, sticky="nsew")
        root.columnconfigure(1, weight=1); root.rowconfigure(0, weight=1)

        # Usaremos fig_preview como la figura animada.
        self.fig_preview = Figure(figsize=(6,4), dpi=100)
        self.axA = self.fig_preview.add_subplot(1,2,1)
        self.axX = self.fig_preview.add_subplot(1,2,2)
        self.axA.set_title("a(t) (parámetro)")
        self.axX.set_title("Raíces x(t)")

        self.canvas = FigureCanvasTkAgg(self.fig_preview, master=frm_right)
        self.canvas_widget = self.canvas.get_tk_widget()
        self.canvas_widget.pack(fill='both', expand=True)

        self.status_var = tk.StringVar(value="Listo")
        ttk.Label(frm_right, textvariable=self.status_var).pack(anchor='w', pady=(4,0))

        # state
        self.current_as_path = None   
        self.current_all_roots = None
        self.anim_preview = None
        self.preview_frames = 0

        # comprobación periódica del estado de la cola.
        self.root.after(200, self._check_status_queue)

    def _clear_preview_anim(self):
        # detener la animación existente, si la hay
        if self.anim_preview is not None:
            try:
                self.anim_preview.event_source.stop()
            except:
                pass
            self.anim_preview = None

    def preview_animation(self):

        # Regenerar curva predefinida siempre
        # excepto si acaba de dibujar a mano (current_all_roots == None y current_as_path != None)
        if self.current_all_roots is None and self.current_as_path is not None:
            # curva dibujada a mano
            as_path = self.current_as_path
            frames = len(as_path)
        else:
            # curva predefinida desde controles
            curve_name = self.curve_var.get()
            R = float(self.R_var.get()); cx = float(self.cx_var.get()); cy = float(self.cy_var.get())
            frames = int(self.frames_var.get())
            ts = np.linspace(0,1,frames)
            curve = CURVE_FUNCS[curve_name]
            as_path = np.array([curve(t,R,cx,cy) for t in ts])

        self.status_var.set("Calculando raíces para preview (puede tardar)...")
        self.root.update_idletasks()

        # Calcular todas las raíces en el hilo principal (para la vista previa); puede tardar un poco.
        all_roots = compute_all_roots(as_path)

        self.current_as_path = as_path
        self.current_all_roots = all_roots
        self.preview_frames = frames
        self._clear_preview_anim()

        self.axA.clear(); self.axX.clear()
        self.axA.plot(as_path.real, as_path.imag, alpha=0.3)
        self.axA.axhline(0,color='black'); self.axA.axvline(0,color='black')
        self.axA.set_aspect('equal')
        self.axA.set_title("a(t) (parámetro)")
        self.axA.set_xlabel("Re(a)")
        self.axA.set_ylabel("Im(a)")
        # puntos críticos
        CRITS = -4/(5*(5**0.25)) * np.array([1, 1j, -1, -1j])
        for c in CRITS:
            self.axA.plot([c.real], [c.imag], 'rx', markersize=8)

        self.axX.axhline(0,color='black'); self.axX.axvline(0,color='black')
        self.axX.set_xlim(-2,2); self.axX.set_ylim(-2,2)
        self.axX.set_aspect('equal')
        self.axX.set_title("Raíces x(t)")
        self.axX.set_xlabel("Re(x)")
        self.axX.set_ylabel("Im(x)")

        self.ptA, = self.axA.plot([],[],'bo')
        colors = ['tab:red','tab:green','tab:blue','tab:orange','tab:purple']
        self.pts = [self.axX.plot([],[],'o',color=c)[0] for c in colors]
        self.trails = [self.axX.plot([],[],'-',color=c,alpha=0.6)[0] for c in colors]

        def update(f):
            A = as_path[f]
            self.ptA.set_data([A.real],[A.imag])
            for i in range(5):
                x = all_roots[f,i]
                self.pts[i].set_data([x.real],[x.imag])
                self.trails[i].set_data(all_roots[:f+1,i].real, all_roots[:f+1,i].imag)
            return [self.ptA] + self.pts + self.trails

        self.anim_preview = FuncAnimation(self.fig_preview, update, frames=range(frames), interval=40, blit=False)
        self.canvas.draw_idle()
        self.status_var.set("Preview animado listo")

    def open_draw_window(self):
        try:
            # Pasar self.root como padre
            drawer = DrawCurve(self.root)
            self.status_var.set("Dibuja en la ventana emergente...")
            
            # Esto ahora bloqueará hasta que se cierre la ventana emergente
            as_path = drawer.get_curve()
            
            self.current_as_path = as_path
            self.current_all_roots = None
            self.preview_animation()
            self.status_var.set("Curva dibujada cargada y preview generado")
        except ValueError as ve:
             self.status_var.set(f"Aviso: {ve}")
        except Exception as e:
            messagebox.showerror("Error", str(e))
            self.status_var.set("Error en dibujo")

    def save_gif_dialog(self):
        if self.current_as_path is None:
            curve_name = self.curve_var.get()
            R = float(self.R_var.get()); cx = float(self.cx_var.get()); cy = float(self.cy_var.get())
            frames = int(self.frames_var.get())
            ts = np.linspace(0,1,frames)
            curve = CURVE_FUNCS[curve_name]
            as_path = np.array([curve(t,R,cx,cy) for t in ts])
        else:
            as_path = self.current_as_path

        filename = filedialog.asksaveasfilename(defaultextension=".gif", filetypes=[("GIF files","*.gif")], title="Guardar GIF como")
        if not filename:
            self.status_var.set("Guardado cancelado")
            return

        # Iniciar hilo para guardar (seguro, utiliza renderizado Agg)
        self.status_var.set("Iniciando guardado en segundo plano...")
        t = threading.Thread(target=save_animation_gif_thread, args=(as_path, filename, self.status_q), daemon=True)
        t.start()

    def _check_status_queue(self):
        try:
            while True:
                typ, msg = self.status_q.get_nowait()
                if typ == "status":
                    self.status_var.set(msg)
        except queue.Empty:
            pass

        self.root.after(200, self._check_status_queue)

# ---------------------------
# 7) Ejecutar app
# ---------------------------
def main():
    root = tk.Tk()
    app = MonodromyApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()