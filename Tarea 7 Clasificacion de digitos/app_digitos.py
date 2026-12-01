import os
import tkinter as tk
import numpy as np
import tensorflow as tf
from PIL import Image, ImageDraw

CARPETA = os.path.dirname(os.path.abspath(__file__))
model = tf.keras.models.load_model(os.path.join(CARPETA, "modelo_mnist.keras"))

ventana = tk.Tk()
ventana.title("Reconocer digitos")

canvas = tk.Canvas(ventana, width=280, height=280, bg="black")
canvas.pack(padx=10, pady=10)

# copia del dibujo en memoria para poder procesarlo
imagen = Image.new("L", (280, 280), 0)
draw = ImageDraw.Draw(imagen)


def dibujar(event):
    r = 10
    x, y = event.x, event.y
    canvas.create_oval(x - r, y - r, x + r, y + r, fill="white", outline="white")
    draw.ellipse([x - r, y - r, x + r, y + r], fill=255)


def predecir():
    caja = imagen.getbbox()
    if caja is None:
        resultado.config(text="Dibuja algo primero")
        return

    # se recorta el numero, se hace de 20x20 y se centra en 28x28 como en MNIST
    img = imagen.crop(caja)
    img.thumbnail((20, 20))
    fondo = Image.new("L", (28, 28), 0)
    fondo.paste(img, ((28 - img.width) // 2, (28 - img.height) // 2))

    datos = np.array(fondo).astype("float32") / 255
    datos = datos.reshape(1, 28, 28, 1)

    pred = model.predict(datos, verbose=0)[0]
    numero = np.argmax(pred)
    resultado.config(text=f"Resultado: {numero} ({pred[numero] * 100:.0f}%)")


def limpiar():
    canvas.delete("all")
    draw.rectangle([0, 0, 280, 280], fill=0)
    resultado.config(text="Resultado: ?")


canvas.bind("<B1-Motion>", dibujar)
canvas.bind("<Button-1>", dibujar)

botones = tk.Frame(ventana)
botones.pack()
tk.Button(botones, text="Predecir", width=10, command=predecir).pack(side="left", padx=5)
tk.Button(botones, text="Limpiar", width=10, command=limpiar).pack(side="left", padx=5)

resultado = tk.Label(ventana, text="Resultado: ?", font=("Arial", 16))
resultado.pack(pady=10)

ventana.mainloop()
