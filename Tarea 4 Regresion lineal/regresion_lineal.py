import numpy as np
import matplotlib.pyplot as plt
from sklearn.datasets import fetch_california_housing

datos = fetch_california_housing()
X = datos.data[:, 0]   # MedInc: ingreso medio de la zona
Y = datos.target       # valor medio de la casa (en cientos de miles de dolares)
n = len(X)

print("Registros:", n)

w = 0.0
b = 0.0
learning_rate = 0.05
epochs = 5000
costos = []

for epoch in range(epochs):
    Y_pred = w * X + b
    error = Y_pred - Y
    costo = np.sum(error ** 2) / (2 * n)
    costos.append(costo)

    dw = np.sum(error * X) / n
    db = np.sum(error) / n

    w = w - learning_rate * dw
    b = b - learning_rate * db

print(f"Ecuacion: precio = {w:.4f} * ingreso + {b:.4f}")
print(f"Costo final: {costos[-1]:.4f}")

Y_pred = w * X + b
r2 = 1 - np.sum((Y - Y_pred) ** 2) / np.sum((Y - Y.mean()) ** 2)
print(f"R2: {r2:.3f}")

ingreso = 5.0
print(f"Con ingreso medio de {ingreso} el precio estimado es ${(w * ingreso + b) * 100000:,.0f}")

plt.figure(figsize=(9, 5))
plt.scatter(X, Y, s=2, alpha=0.3, label="Datos")
x_linea = np.linspace(X.min(), X.max(), 100)
plt.plot(x_linea, w * x_linea + b, color="red", linewidth=2, label="Regresion")
plt.xlabel("Ingreso medio")
plt.ylabel("Valor de la casa (x $100,000)")
plt.title("Regresion lineal - California Housing")
plt.legend()
plt.show()

plt.plot(costos)
plt.xlabel("Epoca")
plt.ylabel("Costo")
plt.title("Costo durante el entrenamiento")
plt.show()
