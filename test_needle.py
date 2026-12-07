import needle

# 1. Define tu herramienta (tal cual el ejemplo del README)
@needle.tool
def get_weather(city: str):
    "Get the current weather for a city."
    return {"city": city, "temp_c": 27, "sky": "clear"}

# 2. Crea el agente de IA con esa herramienta
agent = needle.Needle(tools=[get_weather])

# 3. Hazle una consulta
resultado = agent.run("what's it like in Lagos right now?")

# 4. Mira el resultado
print("✅ Respuesta del modelo:")
print(resultado)
print("\n📦 Resultados de la herramienta ejecutada:")
print(resultado["results"])