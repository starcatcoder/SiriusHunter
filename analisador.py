import os
import time
from google import genai

# =====================================================================================
# MÓDULO: SiriusHunter - Analisador de Match 🧠
# =====================================================================================

# Configuração do Client (Padrão SDK 2026)
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

PERFIL_USUARIO = """
Desenvolvedor Full-stack Júnior. Especialista em Flutter e Backend. 
Projeto 'SiriusSafe' (focado em performance/hardware de entrada). 
Domínio de Git/GitHub e automação terminal.
"""

def calcular_match(titulo_vaga):
    prompt = (f"Recrutador, avalie compatibilidade (0-100%). Perfil: {PERFIL_USUARIO}. "
              f"Vaga: {titulo_vaga}. Responda apenas: [XX]% | [Motivo curto].")
    
    # --- RESILIÊNCIA SIRIUSHUNTER: Sistema de Retentativas ---
    tentativas_maximas = 3
    for tentativa in range(tentativas_maximas):
        try:
            # Usando o modelo 2.5-flash conforme validado no seu teste
            response = client.models.generate_content(
                model="gemini-2.5-flash", 
                contents=prompt
            )
            return response.text.strip()
            
        except Exception as e:
            erro_str = str(e)
            # Se for erro de servidor (503) ou excesso de requisições (429)
            if ("503" in erro_str or "429" in erro_str) and tentativa < tentativas_maximas - 1:
                # Backoff exponencial: 5s na primeira, 10s na segunda falha
                tempo_espera = (tentativa + 1) * 5  
                print(f"⏳ SiriusHunter aguardando API para '{titulo_vaga[:15]}...' ({tempo_espera}s)")
                time.sleep(tempo_espera)
                continue
            
            return f"❌ Erro na análise: {erro_str[:40]}"

vagas_teste = [
    "Target Sistemas Desenvolvedor/a Flutter Júnior (Remoto)",
    "Elo Analista de Engenharia de Software Sênior Mobile | Flutter",
    "ClickBus Pessoa Engenheira de Software Junior (Flutter)"
]

if __name__ == "__main__":
    print("🚀 SiriusHunter - Iniciando análise de Match (Modo Resiliente)...\n")
    
    for vaga in vagas_teste:
        resultado = calcular_match(vaga)
        
        # --- LÓGICA DE DESTAQUE SIRIUSHUNTER ---
        # Verifica se o match é alto (80, 85, 90, 95 ou 100)
        is_high = any(score in resultado for score in ["80", "85", "90", "95", "100"])
        status = "✅" if is_high else "📍"
        
        print(f"{status} Vaga: {vaga}")
        print(f"🧠 Análise: {resultado}\n")
        
        # Delay de segurança para evitar o erro 429 em varreduras longas
        time.sleep(2.0)