import os
import urllib.request
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import accuracy_score, confusion_matrix
from sklearn.model_selection import train_test_split

# Dataset de partidos internacionales de futbol desde 1872

archivo = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.csv")

if not os.path.exists(archivo):
    print("Descargando partidos...")
    urllib.request.urlretrieve(
        "https://raw.githubusercontent.com/martj42/international_results/master/results.csv",
        archivo
    )

partidos = pd.read_csv(archivo).dropna(subset=["home_score", "away_score"])

print("Partidos en el archivo:", len(partidos))


# Calculamos el elo (que tan fuerte es cada equipo) antes de cada partido
# Todos empiezan con 1500, si ganan suben y si pierden bajan

elo = {}
elo_local = []
elo_visitante = []
resultados = []

for local, visitante, goles_local, goles_visitante in zip(
        partidos["home_team"], partidos["away_team"], partidos["home_score"], partidos["away_score"]):

    elo_l = elo.get(local, 1500)
    elo_v = elo.get(visitante, 1500)

    elo_local.append(elo_l)
    elo_visitante.append(elo_v)

    if goles_local > goles_visitante:
        resultados.append("Local")
        real = 1
    elif goles_local < goles_visitante:
        resultados.append("Visitante")
        real = 0
    else:
        resultados.append("Empate")
        real = 0.5

    esperado = 1 / (1 + 10 ** ((elo_v - elo_l) / 400))
    elo[local] = elo_l + 30 * (real - esperado)
    elo[visitante] = elo_v - 30 * (real - esperado)

partidos["elo_local"] = elo_local
partidos["elo_visitante"] = elo_visitante
partidos["resultado"] = resultados


# Tomamos los ultimos 10000 partidos

datos = partidos.tail(10000)

print("Partidos utilizados:", len(datos))
print(datos["resultado"].value_counts())


# Separamos los datos que utilizaremos para entrenar y probar el modelo

X = datos[["elo_local", "elo_visitante"]].values
y = datos["resultado"].values

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

print("Datos de entrenamiento:", X_train.shape)
print("Datos de prueba:", X_test.shape)


# Creamos el modelo KNN con 5 vecinos y distancia euclidiana

modelo = KNeighborsClassifier(
    n_neighbors=5,
    metric="euclidean"
)


# Entrenamos el modelo con los partidos

modelo.fit(X_train, y_train)

print("Modelo entrenado correctamente")


# Realizamos las predicciones con los partidos de prueba

predicciones = modelo.predict(X_test)

print("Predicciones realizadas correctamente")


# Revisamos la precision del modelo

precision = modelo.score(X_test, y_test)

print("Precision:", round(precision * 100, 2), "%")


# Mostramos las clasificaciones correctas e incorrectas

opciones = ["Local", "Empate", "Visitante"]

matriz = confusion_matrix(y_test, predicciones, labels=opciones)

plt.figure(figsize=(7, 6))
plt.imshow(matriz, cmap="Blues")
plt.colorbar()

plt.xticks(range(3), opciones)
plt.yticks(range(3), opciones)

for i in range(3):
    for j in range(3):
        plt.text(j, i, matriz[i, j], ha="center", va="center")

plt.xlabel("Prediccion")
plt.ylabel("Valor real")
plt.title("Matriz de confusion KNN")
plt.tight_layout()
plt.show()


# Buscamos los 5 vecinos mas cercanos a un partido de prueba

partido = X_test[0].reshape(1, -1)

distancias, vecinos = modelo.kneighbors(partido)

print("\nElo del local:", round(X_test[0][0]), " Elo del visitante:", round(X_test[0][1]))
print("Resultado real:", y_test[0])
print("Resultado predicho:", predicciones[0])

for i in range(5):
    posicion = vecinos[0][i]

    print("\nVecino:", i + 1)
    print("Elo local:", round(X_train[posicion][0]), " Elo visitante:", round(X_train[posicion][1]))
    print("Resultado:", y_train[posicion])
    print("Distancia:", round(distancias[0][i], 2))


# Probamos diferentes cantidades de vecinos para comparar los resultados

X_entrenar, X_validar, y_entrenar, y_validar = train_test_split(
    X_train,
    y_train,
    test_size=1000,
    random_state=42,
    stratify=y_train
)

valores_k = [1, 5, 15, 25, 51, 75, 101]
precisiones = []

for k in valores_k:
    knn = KNeighborsClassifier(
        n_neighbors=k,
        metric="euclidean"
    )

    knn.fit(X_entrenar, y_entrenar)

    resultado = knn.score(X_validar, y_validar)
    precisiones.append(resultado)

    print("K:", k, "Precision:", round(resultado * 100, 2), "%")


# Graficamos los resultados para saber con cuantos vecinos funciona mejor

plt.figure(figsize=(8, 5))

plt.plot(valores_k, np.array(precisiones) * 100, marker="o")

plt.xlabel("Cantidad de vecinos")
plt.ylabel("Precision (%)")
plt.title("Comparacion de valores de K")
plt.grid()
plt.show()


# Revisamos cual fue la cantidad de vecinos con mejor resultado

mejor_posicion = np.argmax(precisiones)
mejor_k = valores_k[mejor_posicion]

print("\nMejor cantidad de vecinos:", mejor_k)
print("Precision de validacion:", round(precisiones[mejor_posicion] * 100, 2), "%")


# Entrenamos el modelo con el mejor valor de K y revisamos su precision final

mejor_modelo = KNeighborsClassifier(
    n_neighbors=mejor_k,
    metric="euclidean"
)

mejor_modelo.fit(X_train, y_train)

predicciones_finales = mejor_modelo.predict(X_test)

precision_final = accuracy_score(y_test, predicciones_finales)

print("Mejor valor de K:", mejor_k)
print("Precision final:", round(precision_final * 100, 2), "%")


# Probamos con partidos que nosotros queramos (nombres en ingles como en results.csv)
# Primero va el equipo local y despues el visitante

posibles = [
    ("Mexico", "Brazil"),
    ("Mexico", "United States"),
    ("Argentina", "Mexico"),
    ("Spain", "England")
]

for local, visitante in posibles:
    if local not in elo or visitante not in elo:
        print("\nNo encontre a", local, "o", visitante, "revisa como esta escrito en results.csv")
        continue

    prediccion = mejor_modelo.predict([[elo[local], elo[visitante]]])[0]

    print("\n" + local, "vs", visitante)
    print("Elo:", local, round(elo[local]), "-", visitante, round(elo[visitante]))
    print("Prediccion:", prediccion)
