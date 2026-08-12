from transformers import AutoTokenizer, AutoModelForCausalLM
import torch

model_name = "cactus-compute/needle"

print("🔄 Cargando tokenizer...")
tokenizer = AutoTokenizer.from_pretrained(model_name, trust_remote_code=True)

print("🔄 Cargando modelo (puede tardar 2-5 min la primera vez)...")
model = AutoModelForCausalLM.from_pretrained(
    model_name,
    trust_remote_code=True,
    torch_dtype=torch.float32,
    device_map="cpu"
)

print("✅ Modelo cargado correctamente en CPU")

# Test simple
prompt = """You are a helpful assistant with access to these tools:
- send_email(to, subject, body): Sends an email
- create_lead(name, email, source): Creates a lead in CRM

User input: A new lead named Juan Perez from juan@email.com came from our website form. Send him a welcome email.

What tool calls should I make? Respond with JSON only."""

inputs = tokenizer(prompt, return_tensors="pt")
outputs = model.generate(**inputs, max_new_tokens=200)
response = tokenizer.decode(outputs[0], skip_special_tokens=True)
print("📤 Respuesta del modelo:")
print(response)