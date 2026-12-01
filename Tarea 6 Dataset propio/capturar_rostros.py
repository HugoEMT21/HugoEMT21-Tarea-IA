import os
import cv2

CARPETA = os.path.dirname(os.path.abspath(__file__))
TOTAL_FOTOS = 200

nombre = input("Nombre de la persona: ").strip().replace(" ", "_")
carpeta = os.path.join(CARPETA, "dataset", nombre)
os.makedirs(carpeta, exist_ok=True)

# para no sobrescribir si ya habia fotos
inicio = len(os.listdir(carpeta))

detector = cv2.CascadeClassifier(os.path.join(CARPETA, "haarcascade_frontalface_default.xml"))
camara = cv2.VideoCapture(0)

contador = 0
frames = 0
print("Mueve la cabeza a los lados, arriba y abajo. Presiona q para salir.")

while contador < TOTAL_FOTOS:
    ok, frame = camara.read()
    if not ok:
        break
    frames += 1

    gris = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    caras = detector.detectMultiScale(gris, scaleFactor=1.1, minNeighbors=5, minSize=(80, 80))

    for (x, y, w, h) in caras:
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

    # guarda una foto cada 3 frames y solo si hay una cara
    if len(caras) == 1 and frames % 3 == 0:
        x, y, w, h = caras[0]
        rostro = cv2.resize(gris[y:y + h, x:x + w], (100, 100))
        cv2.imwrite(os.path.join(carpeta, f"{nombre}_{inicio + contador}.jpg"), rostro)
        contador += 1

    cv2.putText(frame, f"Fotos: {contador}/{TOTAL_FOTOS}", (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    cv2.imshow("Captura", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camara.release()
cv2.destroyAllWindows()
print(f"Se guardaron {contador} fotos en {carpeta}")
