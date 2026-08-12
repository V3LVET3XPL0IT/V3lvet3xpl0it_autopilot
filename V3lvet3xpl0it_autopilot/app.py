import os
import needle
import sqlite3
import json
import requests
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any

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
# Lee la URL desde las variables de entorno. Si no existe, usa un placeholder.
WEBHOOK_URL = os.getenv("WEBHOOK_URL", "https://webhook.site/tu-url-unica-aqui")

# --- CONFIGURACIÓN SMTP (CORREO CON GMAIL) ---
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SMTP_USER = os.getenv("SMTP_USER", "tu_correo@gmail.com")
SMTP_PASS = os.getenv("SMTP_PASS", "tu_contraseña_de_aplicacion")

# --- CONFIGURACIÓN DEL NOMBRE DE LA EMPRESA (Para los mensajes de la IA) ---
APP_NAME = os.getenv("APP_NAME", "Mi Asistente IA")

# --- DEFINICIÓN DE HERRAMIENTAS (TOOLS) ---

@needle.tool
def create_lead(name: str, email: str, source: str = "Web"):
    """Guarda un nuevo lead en la base de datos SQLite."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # 1. Verificamos si ya existe un lead con ese email
    cursor.execute("SELECT COUNT(*) FROM leads WHERE email = ?", (email,))
    count = cursor.fetchone()[0]
    
    if count > 0:
        conn.close()
        return {
            "status": "duplicate", 
            "message": f"El lead con email {email} ya existe en la base de datos.",
            "email": email
        }
        
    # 2. Si no existe, lo insertamos en la base de datos
    cursor.execute(
        "INSERT INTO leads (name, email, source) VALUES (?, ?, ?)",
        (name, email, source)
    )
    conn.commit()
    conn.close()
    return {"status": "created", "name": name, "email": email, "source": source}

@needle.tool
def send_webhook(data: dict):
    """Envía información a un sistema externo vía webhook."""
    try:
        response = requests.post(WEBHOOK_URL, json=data)
        if response.status_code == 200:
            return {"status": "sent", "message": "Webhook enviado correctamente"}
        else:
            return {"status": "failed", "status_code": response.status_code, "message": "Error en el servidor del webhook"}
    except Exception as e:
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

        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SMTP_USER, SMTP_PASS)
        server.send_message(msg)
        server.quit()

        return {"status": "email_sent", "to": to, "subject": subject}
    except Exception as e:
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

@app.post("/call", response_model=CallResponse)
async def handle_call(request: CallRequest):
    try:
        response = agent.run(request.query)
        
        # Si la IA no encontró herramientas (results vacío), devolvemos un mensaje amigable
        if not response.get("results"):
            return {
                "status": "unknown",
                "reasoning": "No se encontró una herramienta adecuada para responder a tu pregunta.",
                "results": [{
                    "message": f"{APP_NAME} está trabajando en mejorar mis capacidades. Por ahora, solo puedo ayudarte a crear leads, enviar webhooks y correos electrónicos."
                }]
            }

        # Si encontró herramientas, devolvemos la respuesta normal
        return {
            "status": "success",
            "reasoning": response.get("reasoning", ""),
            "results": response.get("results", [])
        }
        
    except json.JSONDecodeError as e:
        raise HTTPException(
            status_code=400,
            detail=f"La IA generó un JSON inválido. Simplifica el mensaje (divide la tarea en 2 pasos). Detalle: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error ejecutando el agente: {str(e)}")

@app.get("/")
def read_root():
    return {"message": f"{APP_NAME} backend is running!"}