import numpy as np

# compuerta AND
X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])
y = np.array([0, 0, 0, 1])

pesos = np.zeros(2)
sesgo = 0.0
tasa = 0.1


def predecir(x):
    suma = np.dot(x, pesos) + sesgo
    return 1 if suma >= 0 else 0


for epoca in range(20):
    errores = 0
    for i in range(len(X)):
        salida = predecir(X[i])
        error = y[i] - salida
        pesos += tasa * error * X[i]
        sesgo += tasa * error
        if error != 0:
            errores += 1
    print(f"Epoca {epoca + 1}: errores = {errores}")
    if errores == 0:
        break

print("\nPesos:", pesos)
print("Sesgo:", sesgo)

for i in range(len(X)):
    print(X[i], "->", predecir(X[i]))
