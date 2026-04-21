💬 Chatbot con Gemini + FastAPI + MongoDB + Generación de Imágenes

Este es un proyecto de chatbot desarrollado con FastAPI que permite:

Conversar con inteligencia artificial usando Google Gemini
Generar imágenes usando HuggingFace (Stable Diffusion)
Guardar historial de chat con MongoDB
Interfaz sencilla en HTML + JavaScript
🚀 Tecnologías utilizadas
Python
FastAPI
Uvicorn
Google Generative AI (Gemini)
HuggingFace API
MongoDB
HTML, CSS, JavaScript
python-dotenv
📁 Estructura del proyecto

python/
│── main.py
│── index.html
│── .env
│── requirements.txt
│── .gitignore
│── venv/

⚙️ Instalación
1. Clonar el repositorio

git clone <tu-repositorio>
cd python

2. Crear entorno virtual

python -m venv venv

Activar entorno en Windows:
.\venv\Scripts\activate

3. Instalar dependencias

pip install -r requirements.txt

O manualmente:
pip install fastapi uvicorn python-dotenv google-generativeai pymongo requests

🔐 Configuración del .env

Crear un archivo .env en la raíz del proyecto:

GEMINI_API_KEY=tu_api_key_aqui
HUGGINGFACE_TOKEN=tu_token_aqui

Crear cuentas:
🧠 Gemini API
Google AI Studio
Generan su API Key
🖼 HuggingFace
https://huggingface.co/
Crean token en settings

▶️ Ejecutar el proyecto

python -m uvicorn main:app --reload

Abrir en el navegador:
http://127.0.0.1:8000
http://127.0.0.1:8000/docs

💬 Funcionalidades
🧠 Chat con IA (Gemini)

Responde preguntas usando un contexto de restaurante peruano con menú definido.

🖼 Generación de imágenes

Si el usuario escribe palabras como:

imagen
foto
dibuja
genera

Se usa HuggingFace Stable Diffusion para crear imágenes.

💾 Historial de chat

Los mensajes se guardan en MongoDB para mantener el contexto de la conversación.

🛡 Seguridad

El archivo .env está en .gitignore para evitar subir claves al repositorio.

.env
venv/
pycache/
.vscode/

📌 Notas
MongoDB debe estar corriendo en local:
mongodb://localhost:27017/
Proyecto educativo / demostración
