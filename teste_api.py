import os
from google import genai

# Tenta ler a chave que configuramos no terminal
api_key = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

print(f"Chave detectada: {api_key[:10]}...")

try:
    print("Buscando modelos disponíveis...")
    # Lista os modelos que sua chave pode usar
    for m in client.models.list():
        print(f"✅ Disponível: {m.name}")
except Exception as e:
    print(f"❌ Erro ao conectar: {e}")