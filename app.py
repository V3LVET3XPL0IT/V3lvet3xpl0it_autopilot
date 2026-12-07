import os
import logging
import needle
import sqlite3
import json
import hmac
import requests
import smtplib
from contextlib import closing
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from fastapi import FastAPI, HTTPException, Depends, Header
from pydantic import BaseModel
from typing import List, Dict, Any

# --- CONFIGURACIÓN DE LOGGING (Registro de eventos) ---
logging.basicConfig(
    filename='autopilot.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)


def _env_or_example(name: str, example: str) -> str:
    """Lee una variable de entorno y avisa si se usa el valor de ejemplo.

    El aviso nunca incluye el valor, solo el nombre de la variable.
    """
    value = os.getenv(name)
    if not value:
        logging.warning(
            "%s no está definida; se usa un valor de ejemplo del código. "
            "Configúrala en el entorno antes de usar el servicio en producción.",
            name,
        )
        return example
    return value


# --- CONFIGURACIÓN DE LA BASE DE DATOS ---
DB_NAME = "leads.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS leads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            source TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

init_db()

# --- CONFIGURACIÓN DEL WEBHOOK ---
WEBHOOK_URL = _env_or_example("WEBHOOK_URL", "https://webhook.site/tu-url-unica-aqui")

# --- CONFIGURACIÓN SMTP (CORREO CON GMAIL) ---
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SMTP_USER = _env_or_example("SMTP_USER", "tu_correo@gmail.com")
SMTP_PASS = _env_or_example("SMTP_PASS", "tu_contraseña_de_aplicacion")

# --- CONFIGURACIÓN DE SEGURIDAD (API KEY) ---
API_KEY = _env_or_example("API_KEY", "esta_es_mi_clave_secreta_2026")


def verify_api_key(api_key: str = Header(...)):
    if not hmac.compare_digest(api_key.encode("utf-8"), API_KEY.encode("utf-8")):
        # No registrar la clave recibida ni la esperada.
        logging.warning("Intento de acceso no autorizado: API Key inválida")
        raise HTTPException(status_code=401, detail="API Key inválida")
    return api_key

# --- CONFIGURACIÓN DEL NOMBRE DE LA EMPRESA ---
APP_NAME = os.getenv("APP_NAME", "Mi Asistente IA")

# --- DEFINICIÓN DE HERRAMIENTAS (TOOLS) ---

@needle.tool
def create_lead(name: str, email: str, source: str = "Web"):
    """Guarda un nuevo lead en la base de datos SQLite."""
    with closing(sqlite3.connect(DB_NAME)) as conn:
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM leads WHERE email = ?", (email,))
        count = cursor.fetchone()[0]

        if count > 0:
            logging.info(f"Intento de duplicado evitado para: {email}")
            return {
                "status": "duplicate",
                "message": f"El lead con email {email} ya existe en la base de datos.",
                "email": email
            }

        cursor.execute(
            "INSERT INTO leads (name, email, source) VALUES (?, ?, ?)",
            (name, email, source)
        )
        conn.commit()
    logging.info(f"Lead creado exitosamente: {name} - {email} (Fuente: {source})")
    return {"status": "created", "name": name, "email": email, "source": source}

@needle.tool
def send_webhook(data: dict):
    """Envía información a un sistema externo vía webhook."""
    try:
        # Timeout corto para no bloquear el agente si el webhook no responde.
        response = requests.post(WEBHOOK_URL, json=data, timeout=5)
        # No se parsea el cuerpo: una respuesta vacía (por ejemplo, webhook.site)
        # es válida y no debe romper el servidor.
        if 200 <= response.status_code < 300:
            logging.info("Webhook enviado correctamente")
            return {"status": "sent", "message": "Webhook enviado correctamente"}
        else:
            logging.error(f"Webhook falló con código {response.status_code}")
            return {"status": "failed", "status_code": response.status_code, "message": "Error en el servidor del webhook"}
    except Exception as e:
        logging.error(f"Error en webhook: {str(e)}")
        return {"status": "error", "message": str(e)}

@needle.tool
def send_email(to: str, subject: str, body: str):
    """Envía un correo electrónico a un destinatario usando SMTP con Gmail."""
    try:
        msg = MIMEMultipart()
        msg['From'] = SMTP_USER
        msg['To'] = to
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'plain'))

        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT, timeout=10) as server:
            server.starttls()
            server.login(SMTP_USER, SMTP_PASS)
            server.send_message(msg)

        logging.info(f"Email enviado exitosamente a {to}")
        return {"status": "email_sent", "to": to, "subject": subject}
    except Exception as e:
        logging.error(f"Error al enviar email a {to}: {str(e)}")
        return {"status": "email_failed", "error": str(e)}

# --- AGENTE Y FASTAPI ---

tools = [create_lead, send_webhook, send_email]
agent = needle.Needle(tools=tools)

app = FastAPI(title=f"{APP_NAME} - Agent API")

class CallRequest(BaseModel):
    query: str

class CallResponse(BaseModel):
    status: str
    reasoning: str
    results: List[Dict[str, Any]]

@app.post("/call", response_model=CallResponse, dependencies=[Depends(verify_api_key)])
async def handle_call(request: CallRequest):
    try:
        logging.info(f"Nueva consulta recibida: {request.query}")
        response = agent.run(request.query)
        
        if not response.get("results"):
            return {
                "status": "unknown",
                "reasoning": "No se encontró una herramienta adecuada para responder a tu pregunta.",
                "results": [{
                    "message": f"{APP_NAME} está trabajando en mejorar mis capacidades. Por ahora, solo puedo ayudarte a crear leads, enviar webhooks y correos electrónicos."
                }]
            }

        return {
            "status": "success",
            "reasoning": response.get("reasoning", ""),
            "results": response.get("results", [])
        }
        
    except json.JSONDecodeError as e:
        logging.error(f"Error JSON generado por la IA: {str(e)}")
        raise HTTPException(
            status_code=400,
            detail=f"La IA generó un JSON inválido. Simplifica el mensaje (divide la tarea en 2 pasos). Detalle: {str(e)}"
        )
    except Exception as e:
        logging.error(f"Error crítico en el agente: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error ejecutando el agente: {str(e)}")

@app.get("/")
def read_root():
    return {"message": f"{APP_NAME} backend is running!"}