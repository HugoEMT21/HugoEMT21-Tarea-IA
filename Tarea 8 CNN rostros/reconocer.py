import os
import json
import cv2
import numpy as np
import tensorflow as tf

CARPETA = os.path.dirname(os.path.abspath(__file__))
UMBRAL = 0.7  # si la confianza es menor se muestra "Desconocido"

model = tf.keras.models.load_model(os.path.join(CARPETA, "modelo_rostros.keras"))
with open(os.path.join(CARPETA, "nombres.json")) as f:
    nombres = json.load(f)

detector = cv2.CascadeClassifier(
    os.path.join(CARPETA, "..", "06_DatasetPropio", "haarcascade_frontalface_default.xml"))
camara = cv2.VideoCapture(0)

while True:
    ok, frame = camara.read()
    if not ok:
        break

    gris = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    caras = detector.detectMultiScale(gris, scaleFactor=1.1, minNeighbors=5, minSize=(80, 80))

    for (x, y, w, h) in caras:
        rostro = cv2.resize(gris[y:y + h, x:x + w], (100, 100))
        rostro = rostro.astype("float32").reshape(1, 100, 100, 1) / 255

        pred = model.predict(rostro, verbose=0)[0]
        i = np.argmax(pred)

        if pred[i] >= UMBRAL:
            texto = f"{nombres[i]} {pred[i] * 100:.0f}%"
            color = (0, 255, 0)
        else:
            texto = "Desconocido"
            color = (0, 0, 255)

        cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
        cv2.putText(frame, texto, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)

    cv2.imshow("Reconocimiento de rostros", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camara.release()
cv2.destroyAllWindows()
