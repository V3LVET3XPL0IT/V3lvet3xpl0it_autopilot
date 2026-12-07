# 🤖 V3lvet3xpl0it Autopilot

> *Un agente de IA que a veces funciona... y otras veces se confunde, pero siempre se levanta.*
> *An AI agent that sometimes works... and sometimes gets confused, but always gets back up.*

---

## 🔭 Sobre este proyecto / About this project

This is my first real attempt at building an AI agent that actually does something useful. No formal AI engineering background — just curiosity, a local machine, and a lot of trial and error. I built this to automate lead management using a tiny 45M-parameter model called **Needle 2**.

Es mi primer intento real de construir un agente de IA que haga algo útil. Sin experiencia formal en ingeniería de IA — solo curiosidad, una máquina local y mucho ensayo y error. Construí esto para automatizar la gestión de leads usando un pequeño modelo de 45M de parámetros llamado **Needle 2**.

---

## ⚙️ Funcionalidades / Features

| English | Español |
|---------|---------|
| AI Lead Creation with SQLite Storage | Creación de Leads con almacenamiento en SQLite |
| SMTP Email Automation (Gmail) | Automatización de correos SMTP (Gmail) |
| Real-time Webhook Notifications | Notificaciones Webhook en tiempo real |
| Live Data Dashboard (Streamlit) | Dashboard de datos en vivo (Streamlit) |
| Improved Dashboard with metrics, charts, filters and CSV export | Dashboard mejorado con métricas, gráficas, filtros y exportación a CSV |

---

## 🛠️ Stack Under Construction / Stack en Construcción

| Language/Tool | Role | Status |
|---------------|------|--------|
| Python 3 | Core Logic | 🟢 Done |
| FastAPI + Uvicorn | Backend API | 🟢 Done |
| `cactus-needle` | Small AI Model | 🟢 Done |
| SQLite | Database | 🟢 Done |
| Streamlit | Web Dashboard | 🟢 Done |
| SMTP (Gmail) | Email Sender | 🟢 Done |
| Altair | Charts in Dashboard | 🟢 Done |

---

## 🐞 The Debug Log / El Registro de Errores

I'm a huge believer in documenting the struggle. Here are the **real errors** I hit while building this, and exactly how I fixed them. Because this project didn't work on the first try, or the second, or the third. 

Creo firmemente en documentar el proceso. Aquí están los **errores reales** que me encontré construyendo esto, y exactamente cómo los solucioné. Porque este proyecto no funcionó al primer intento, ni al segundo, ni al tercero.

| Error / Error | Why it happened / Por qué pasó | How I fixed it / Cómo lo arreglé |
|---------------|--------------------------------|----------------------------------|
| `ModuleNotFoundError: No module named 'requests'` | Ran the server without installing the required dependencies. <br> *Ejecuté el servidor sin instalar las dependencias necesarias.* | `pip install requests` (Learned to always check `requirements.txt`). <br> *(Aprendí a revisar siempre el `requirements.txt`).* |
| `ValueError: Expecting value: line 1 column 1` | Webhook.site returned an empty response body. The code tried to parse it as JSON and crashed. <br> *Webhook.site devolvió un cuerpo de respuesta vacío. El código intentó leerlo como JSON y falló.* | Changed the `send_webhook` tool to handle empty JSON responses gracefully so the system doesn't break. <br> *Cambié la herramienta `send_webhook` para manejar respuestas JSON vacías y que el sistema no se rompa.* |
| `SMTPAuthenticationError` (Gmail) | Google blocked my normal password for security. <br> *Google bloqueó mi contraseña normal por seguridad.* | Generated a 16-character **App Password** in Google Account settings. <br> *Generé una **Contraseña de Aplicación** de 16 caracteres en la configuración de mi cuenta Google.* |
| Duplicate leads in SQLite | The agent kept saving "Ing Jon" over and over during testing. <br> *El agente guardó a "Ing Jon" una y otra vez durante las pruebas.* | Updated the `create_lead` tool to check if the email already exists in the DB before inserting. <br> *Actualicé la herramienta `create_lead` para verificar si el email ya existe en la BD antes de insertarlo.* |
| `Error 500`: AI generated invalid JSON | The tiny AI (45M params) got overwhelmed with long 3-step tasks (Create + Webhook + Email). <br> *La IA pequeña (45M de parámetros) se saturó con tareas largas de 3 pasos.* | Added a `try/except` block in the API and discovered that for this AI, **less is more**. I now split tasks into 2 steps. <br> *Agregué un bloque `try/except` en la API y descubrí que para esta IA, **menos es más**. Ahora divido las tareas en 2 pasos.* |
| Streamlit `missing ScriptRunContext` and `use_container_width` deprecation | Ran the dashboard using `python dashboard.py` instead of `streamlit run dashboard.py`. <br> *Ejecuté el dashboard usando `python dashboard.py` en lugar de `streamlit run dashboard.py`.* | Fixed by using `streamlit run` and updated the dataframe width to `width="stretch"`. <br> *Lo arreglé usando `streamlit run` y actualicé el ancho del dataframe a `width="stretch"`.* |

---

## 🚀 Installation & Usage / Instalación y Uso

1. Clone the repo / Clona el repo: `git clone https://github.com/V3LVET3XPL0IT/V3lvet3xpl0it_autopilot.git`
2. Create a venv / Crea el entorno: `python -m venv venv`
3. Activate venv / Activa el entorno.
4. Install deps / Instala dependencias: `pip install -r requirements.txt`
5. Run Backend / Ejecuta el Backend: `uvicorn app:app --reload`
6. Open Swagger: `http://127.0.0.1:8000/docs`
7. Run Dashboard / Ejecuta el Dashboard (in a new terminal): `streamlit run dashboard.py`

---

## 🎯 The Reality Check / Realidad de la IA

**This small AI (45M params) is not GPT-4.** It doesn't handle massive 3-step instructions in one go. I learned that the hard way.

**Esta IA pequeña (45M de parámetros) no es GPT-4.** No maneja instrucciones masivas de 3 pasos en un solo intento. Lo aprendí de la manera más difícil.

**My advice / Mi consejo:**
> **Step 1:** *"Create a lead named X, email Y, source Z."*
> **Step 2:** *"Using lead X, send webhook and email."*

---

## 📈 Dashboard Improvements / Mejoras del Dashboard

El dashboard ahora incluye:
- Métricas (total, hoy, fuentes)
- Gráfica de leads por día y fuente
- Filtros de búsqueda, fuente y fechas
- Exportación a CSV
- Botón de refresco y mejor diseño

---

## 🤝 Credits & Attribution / Créditos y Reconocimientos

This project's core intelligence would not exist without the amazing work of the **Cactus Compute** team. They built and open-sourced `cactus-needle` and the `Needle 2` model under a permissive license, allowing the community to build on top of it.

La inteligencia central de este proyecto no existiría sin el increíble trabajo del equipo de **Cactus Compute**. Ellos construyeron y publicaron `cactus-needle` y el modelo `Needle 2` bajo una licencia permisiva, permitiendo a la comunidad construir sobre ello.

**Respectful Academic Citation / Cita Académica (BibTeX):**

```bibtex
@misc{needle2_2026,
  title        = {Needle 2: A 45M-Parameter Foundation Tool-Calling Model for Tiny Devices},
  author       = {Ndubuaku, Henry and Mosoyan, Karen and Mroz, Jakub and Cylich, Noah and
                  Kumar, Satyajit and Sandhu, Parkirat and Shemet, Roman and Lee, Justin H.},
  year         = {2026},
  organization = {Cactus Compute, Inc.},
  howpublished = {\url{https://github.com/cactus-compute/needle}}
}
```

Original Resources / Recursos Originales:

🔗 GitHub Repository: github.com/cactus-compute/needle

🤗 Hugging Face Weights: huggingface.co/Cactus-Compute/needle2

I believe in standing on the shoulders of giants, but always saying "thank you" to the giants first. / Creo en subirme a hombros de gigantes, pero siempre diciendo "gracias" a los gigantes primero.

---

## ⚡ Philosophy / Filosofía

> "We are not heroes. We are not villains. We are just users."  
> "No somos héroes. No somos villanos. Solo somos usuarios."

---

## 📬 Contact / Contacto

🔗 GitHub: [@V3LVET3XPL0IT](https://github.com/V3LVET3XPL0IT)

🐦 X: [@V3lvet3xpl0it](https://x.com/V3lvet3xpl0it)

---

<div align="center">
Built with patience, errors, curiosity, and collaboration ✨<br>
Construido con paciencia, errores, curiosidad y colaboración ✨
</div>
