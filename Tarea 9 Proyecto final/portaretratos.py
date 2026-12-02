import os
import urllib.request
import cv2
import numpy as np
import gradio as gr
from PIL import Image, ImageOps
from transformers import BlipProcessor, BlipForConditionalGeneration, MarianMTModel, MarianTokenizer

# modelo que describe lo que pasa en la foto (en ingles)
print("Cargando modelos, la primera vez se descargan...")
procesador = BlipProcessor.from_pretrained("Salesforce/blip-image-captioning-base")
descriptor = BlipForConditionalGeneration.from_pretrained("Salesforce/blip-image-captioning-base")

# modelo que traduce la descripcion al español
tok_es = MarianTokenizer.from_pretrained("Helsinki-NLP/opus-mt-en-es")
traductor = MarianMTModel.from_pretrained("Helsinki-NLP/opus-mt-en-es")

# modelo que pinta a color las fotos en blanco y negro (Zhang et al., "Colorful Image Colorization")
CARPETA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "modelo_color")
ARCHIVOS = {
    "colorization_deploy_v2.prototxt": "https://raw.githubusercontent.com/richzhang/colorization/caffe/colorization/models/colorization_deploy_v2.prototxt",
    "pts_in_hull.npy": "https://raw.githubusercontent.com/richzhang/colorization/caffe/colorization/resources/pts_in_hull.npy",
    "colorization_release_v2.caffemodel": "https://www.dropbox.com/s/dx0qvhhp5hbcx7z/colorization_release_v2.caffemodel?dl=1",
}
os.makedirs(CARPETA, exist_ok=True)
for nombre, url in ARCHIVOS.items():
    ruta = os.path.join(CARPETA, nombre)
    if not os.path.exists(ruta):
        print("Descargando", nombre)
        urllib.request.urlretrieve(url, ruta + ".tmp")
        os.replace(ruta + ".tmp", ruta)  # asi una descarga cortada no queda como archivo bueno

coloreador = cv2.dnn.readNetFromCaffe(os.path.join(CARPETA, "colorization_deploy_v2.prototxt"),
                                      os.path.join(CARPETA, "colorization_release_v2.caffemodel"))
puntos = np.load(os.path.join(CARPETA, "pts_in_hull.npy")).transpose().reshape(2, 313, 1, 1)
coloreador.getLayer(coloreador.getLayerId("class8_ab")).blobs = [puntos.astype(np.float32)]
coloreador.getLayer(coloreador.getLayerId("conv8_313_rh")).blobs = [np.full((1, 313), 2.606, np.float32)]


def es_blanco_y_negro(img):
    rgb = np.asarray(img).astype(np.int16)
    # si los canales rojo, verde y azul casi no se diferencian, la foto es gris
    return np.abs(rgb[..., 0] - rgb[..., 1]).mean() < 3 and np.abs(rgb[..., 1] - rgb[..., 2]).mean() < 3


def colorear(img):
    # la red recibe la luminosidad (L) y adivina los colores (a, b) en espacio de color Lab
    bgr = cv2.cvtColor(np.asarray(img), cv2.COLOR_RGB2BGR).astype(np.float32) / 255
    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB)
    l_chico = cv2.split(cv2.cvtColor(cv2.resize(bgr, (224, 224)), cv2.COLOR_BGR2LAB))[0] - 50
    coloreador.setInput(cv2.dnn.blobFromImage(l_chico))
    ab = coloreador.forward()[0].transpose(1, 2, 0)
    ab = cv2.resize(ab, (bgr.shape[1], bgr.shape[0]))
    color = cv2.cvtColor(np.concatenate([lab[:, :, :1], ab], axis=2), cv2.COLOR_LAB2RGB)
    return Image.fromarray((np.clip(color, 0, 1) * 255).astype(np.uint8))


def describir(img):
    entradas = procesador(img, return_tensors="pt")
    # num_beams y no_repeat_ngram_size evitan que se trabe repitiendo la misma palabra
    salida = descriptor.generate(**entradas, max_new_tokens=30, num_beams=3, no_repeat_ngram_size=2)
    ingles = procesador.decode(salida[0], skip_special_tokens=True)
    traduccion = traductor.generate(**tok_es(ingles, return_tensors="pt"))
    return tok_es.decode(traduccion[0], skip_special_tokens=True)


def procesar(archivos):
    if not archivos:
        raise gr.Error("Sube al menos una foto")
    resultados = []
    for ruta in archivos:
        img = ImageOps.exif_transpose(Image.open(ruta)).convert("RGB")
        if es_blanco_y_negro(img):
            img = colorear(img)
        resultados.append((img, describir(img)))
        yield resultados, img, resultados[-1][1], len(resultados) - 1


def siguiente(resultados, indice):
    if not resultados:
        return gr.skip(), gr.skip(), indice
    indice = (indice + 1) % len(resultados)
    return resultados[indice][0], resultados[indice][1], indice


with gr.Blocks(title="Porta retratos") as app:
    gr.Markdown("# Porta retratos\nSube tus fotos y se van pasando solas con lo que esta pasando en cada una. "
                "Las fotos en blanco y negro se pasan a color.")
    resultados = gr.State([])
    indice = gr.State(0)

    fotos = gr.File(label="Fotos", file_count="multiple", file_types=["image"], type="filepath")
    boton = gr.Button("Describir")
    marco = gr.Image(label="Foto", height=520, interactive=False)
    texto = gr.Textbox(label="Que esta pasando", interactive=False)
    timer = gr.Timer(5)

    boton.click(procesar, fotos, [resultados, marco, texto, indice])
    timer.tick(siguiente, [resultados, indice], [marco, texto, indice])

app.launch(inbrowser=True)
