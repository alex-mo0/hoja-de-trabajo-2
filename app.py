import tkinter as tk
import re

# =========================
# NODO
# =========================
class Nodo:
    def __init__(self, valor):
        self.valor = valor
        self.izq = None
        self.der = None

# =========================
# PRIORIDAD
# =========================
def prioridad(op):
    if op in ('+', '-'): return 1
    if op in ('*', '/'): return 2
    return 0

# =========================
# MULTIPLICACIÓN IMPLÍCITA
# =========================
def fix_expr(expr):
    expr = re.sub(r'(\d)(\()', r'\1*\2', expr)
    expr = re.sub(r'(\))(\d)', r'\1*\2', expr)
    return expr

# =========================
# CONSTRUIR ÁRBOL
# =========================
def construir(expr):
    expr = fix_expr(expr)
    valores, ops = [], []
    i = 0

    while i < len(expr):
        if expr[i].isdigit():
            num = ''
            while i < len(expr) and expr[i].isdigit():
                num += expr[i]
                i += 1
            valores.append(Nodo(num))
            continue

        elif expr[i] == '(':
            ops.append(expr[i])

        elif expr[i] == ')':
            while ops[-1] != '(':
                op = ops.pop()
                b = valores.pop()
                a = valores.pop()
                n = Nodo(op)
                n.izq, n.der = a, b
                valores.append(n)
            ops.pop()

        elif expr[i] in "+-*/":
            while ops and prioridad(ops[-1]) >= prioridad(expr[i]):
                op = ops.pop()
                b = valores.pop()
                a = valores.pop()
                n = Nodo(op)
                n.izq, n.der = a, b
                valores.append(n)
            ops.append(expr[i])

        i += 1

    while ops:
        op = ops.pop()
        b = valores.pop()
        a = valores.pop()
        n = Nodo(op)
        n.izq, n.der = a, b
        valores.append(n)

    return valores[0]

# =========================
# ALTURA (para mejor distribución)
# =========================
def altura(n):
    if not n: return 0
    return 1 + max(altura(n.izq), altura(n.der))

# =========================
# DIBUJO PRO
# =========================
def dibujar(canvas, nodo, x, y, espacio):
    if not nodo: return

    # 🎨 COLOR
    if nodo.valor in "+-*/":
        color = "#ff7675"  # rojo operador
    else:
        color = "#74b9ff"  # azul número

    # nodo
    canvas.create_oval(x-20, y-20, x+20, y+20, fill=color, outline="black")
    canvas.create_text(x, y, text=nodo.valor, font=("Arial", 12, "bold"))

    # hijos
    if nodo.izq:
        canvas.create_line(x, y, x-espacio, y+80)
        dibujar(canvas, nodo.izq, x-espacio, y+80, espacio/1.7)

    if nodo.der:
        canvas.create_line(x, y, x+espacio, y+80)
        dibujar(canvas, nodo.der, x+espacio, y+80, espacio/1.7)

# =========================
# INTERACCIÓN (ZOOM + DRAG)
# =========================
def zoom(event):
    factor = 1.1 if event.delta > 0 else 0.9
    canvas.scale("all", event.x, event.y, factor, factor)

def start_move(event):
    canvas.scan_mark(event.x, event.y)

def move(event):
    canvas.scan_dragto(event.x, event.y, gain=1)

# =========================
# EJECUTAR
# =========================
def ejecutar():
    expr = entrada.get()

    try:
        expr = fix_expr(expr)
        arbol = construir(expr)

        canvas.delete("all")

        h = altura(arbol)
        espacio = 300

        dibujar(canvas, arbol, 600, 50, espacio)

        resultado = eval(expr)
        lbl.config(text=f"Resultado: {resultado}")

    except Exception as e:
        lbl.config(text=f"Error: {e}")

# =========================
# UI
# =========================
root = tk.Tk()
root.title("Árbol de Expresión")
root.geometry("1200x700")

entrada = tk.Entry(root, font=("Arial", 16))
entrada.pack(pady=10)

btn = tk.Button(root, text="Generar Árbol", command=ejecutar)
btn.pack()

lbl = tk.Label(root, text="", font=("Arial", 12))
lbl.pack()

canvas = tk.Canvas(root, bg="white")
canvas.pack(fill="both", expand=True)

# eventos pro
canvas.bind("<MouseWheel>", zoom)
canvas.bind("<ButtonPress-1>", start_move)
canvas.bind("<B1-Motion>", move)

root.mainloop()