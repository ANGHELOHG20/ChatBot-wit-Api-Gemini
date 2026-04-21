from urllib import response

from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from google import genai
import requests
import base64
import os
from dotenv import load_dotenv

# MongoDB
from pymongo import MongoClient

client_mongo = MongoClient("mongodb://localhost:27017/")
db = client_mongo["chatbot"]
collection = db["chats"]

# .ENV
load_dotenv()

# Claves de API
API_KEY = os.getenv("GEMINI_API_KEY")
# Api generación de imágenes (HuggingFace)
HF_TOKEN = os.getenv("HUGGINGFACE_TOKEN")

# Validación de claves
if not API_KEY:
    raise Exception("Falta GEMINI_API_KEY en el .env")

if not HF_TOKEN:
    raise Exception("Falta HUGGINGFACE_TOKEN en el .env")

# CLIENTE GEMINI (NUEVO SDK)
client = genai.Client(api_key=API_KEY)

""" Modelos de Gemini disponibles
for m in client.models.list():
    print(m.name)
"""

# FASTAPI
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# MODELO REQUEST
class Mensaje(BaseModel):
    mensaje: str


# Función para guardar mensajes en MongoDB
def guardar_mensaje(user_id, rol, texto):
    mensaje = {"rol": rol, "texto": texto}

    chat = collection.find_one({"user_id": user_id})

    if not chat:
        collection.insert_one({"user_id": user_id, "mensajes": [mensaje]})
    else:
        collection.update_one({"user_id": user_id}, {"$push": {"mensajes": mensaje}})


# Función para leer el historial
def obtener_historial(user_id):
    chat = collection.find_one({"user_id": user_id})
    if chat:
        return chat["mensajes"]
    return []


# Endpoint de chat
@app.post("/chat")
def chat_api(data: Mensaje):

    user_id = "usuario1"

    try:
        mensaje_usuario = data.mensaje.lower()
        palabras_imagen = ["imagen", "foto", "dibuja", "genera"]
        quiere_imagen = any(p in mensaje_usuario for p in palabras_imagen)

        # guardar mensaje usuario
        guardar_mensaje(user_id, "user", data.mensaje)

        # obtener historial
        mensajes = obtener_historial(user_id)

        # Imagen (usando HuggingFace)

        if quiere_imagen:
            prompt = f"{data.mensaje}, comida peruana, alta calidad, estilo gourmet, iluminación profesional"

            response = requests.post(
                "https://api-inference.huggingface.co/models/stabilityai/stable-diffusion-2",
                headers={"Authorization": f"Bearer {HF_TOKEN}"},
                json={"inputs": prompt, "options": {"wait_for_model": True}},
                timeout=120,
            )

            print(response.status_code)
            print(response.text)

            if response.status_code == 200:
                content_type =response.headers.get("content-type", "")

                if "image" in content_type:
                    imagen_base64 = base64.b64encode(response.content).decode("utf-8")

                    return {"tipo": "imagen", "imagen": imagen_base64}

                print(response.text)

            return {"tipo": "texto", "respuesta": "No pudimos generar la imagen."}

        # Texto normal (respuesta del chatbot)
        contexto = """
Eres un chatbot de restaurante peruano. Responde corto, claro y amable.

Este es el menú del restaurante:

ENTRADAS:
- Papa a la Huancaína (S/ 12)
- Anticuchos (S/ 15)
- Causa Rellena de Pollo (S/ 18)
- Tamalito Verde (S/ 10)

PLATOS CRIOLLOS:
- Lomo Saltado (S/ 25)
- Ají de Gallina (S/ 19)
- Seco de Res (S/ 22)
- Tacu Tacu con Lomo (S/ 25)
- Carapulcra con Sopa Seca (S/ 22)
- Bistec a lo Pobre (S/ 28)
- Tallarines Verdes con Lomo (S/ 28)
- Arroz con Pollo (S/ 23)

PLATOS MARINOS:
- Ceviche de Pescado (S/ 30)
- Leche de Tigre (S/ 25)
- Choritos a la Chalaca (S/ 15)
- Arroz con Mariscos (S/ 30)
- Filete a lo Macho (S/ 40)
- Parihuela (S/ 35)
- Sudado de Pescado (S/ 25)
- Chicharrón de Calamar (S/ 28)

COMBINADOS:
- Dúo Marino (S/ 35)
- Trío Marino (S/ 40)
- Jalea Mixta (S/ 35)

Responde SOLO usando este menú. Si preguntan algo fuera del menú, di que no está disponible.
"""

        # Agregar últimos mensajes al contexto
        for m in mensajes[-10:]:
            contexto += f"{m['rol']}: {m['texto']}\n"

        response = client.models.generate_content(
            model="models/gemini-2.5-flash", contents=contexto
            #  model="models/gemini-2.0-flash", contents=contexto
        )

        respuesta = response.text

        guardar_mensaje(user_id, "bot", respuesta)

        return {"tipo": "texto", "respuesta": respuesta}

    except Exception as e:
        return {"error": str(e)}
