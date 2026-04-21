import asyncio
import os
import time
from playwright.async_api import async_playwright
from bs4 import BeautifulSoup
from google import genai

# =====================================================================================
# PROJETO: SiriusHunter 🚀
# Descrição: Scraper inteligente com análise de match via Gemini 2.5-flash
# =====================================================================================

# Configuração da API
CHAVE_API = os.getenv("GEMINI_API_KEY")
NOME_MODELO = "gemini-2.5-flash"

try:
    client = genai.Client(api_key=CHAVE_API)
except Exception as e:
    print(f"❌ Erro ao configurar cliente: {e}")

PERFIL_USUARIO = """
Desenvolvedor Full-stack Júnior. Especialista em Flutter e Backend. 
Projeto SiriusSafe focado em performance e hardware de entrada. 
Domínio de Git/GitHub, automação terminal e desenvolvimento mobile.
"""

def analisar_vaga_ia(vaga_texto):
    """Analisa o match usando a API com sistema de retentativa do SiriusHunter."""
    prompt = f"Avalie match (0-100%) entre Perfil: {PERFIL_USUARIO} e Vaga: {vaga_texto}. Responda apenas: [XX]% | [Motivo curto]"
    
    for tentativa in range(3):
        try:
            response = client.models.generate_content(model=NOME_MODELO, contents=prompt)
            return response.text.strip()
        except Exception as e:
            erro_msg = str(e)
            if ("429" in erro_msg or "503" in erro_msg) and tentativa < 2:
                tempo_espera = 10 * (tentativa + 1)
                print(f"⏳ SiriusHunter aguardando API ({tempo_espera}s)...")
                time.sleep(tempo_espera)
                continue
            return f"Erro na análise: {erro_msg[:20]}"

async def rodar_sirius_hunter():
    async with async_playwright() as p:
        print("\n" + "="*60)
        print("🚀 SIRIUS HUNTER - INICIANDO SCAN INTELIGENTE")
        print("="*60)
        
        # Headless=True para performance; Mude para False se quiser ver o Chrome abrindo
        browser = await p.chromium.launch(headless=True) 
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
        )
        page = await context.new_page()
        
        # Alvo: Gupy (Flutter)
        url = "https://portal.gupy.io/job-search/term=flutter"
        print(f"🔍 Acessando {url}...")
        await page.goto(url, wait_until="networkidle")
        
        # Scroll dinâmico para carregar vagas (Lazy Loading)
        await page.mouse.wheel(0, 1500)
        await asyncio.sleep(4) 
        
        content = await page.content()
        soup = BeautifulSoup(content, 'html.parser')
        
        # Seletores atualizados da Gupy
        cards = soup.find_all(['div', 'a'], {'data-testid': 'job-ad-card'}) or \
                soup.find_all(['div', 'a'], {'data-testid': 'job-list-card'})
        
        print(f"✅ Scan concluído! {len(cards)} cards encontrados.")
        print("-" * 90)
        print(f"{'VAGA IDENTIFICADA':<50} | {'MATCH SIRIUSHUNTER'}")
        print("-" * 90)
        
        vagas_listadas = set()
        
        for card in cards:
            texto_bruto = card.get_text(" ", strip=True)
            
            # Filtro de relevância: Flutter + Ignorar vagas encerradas
            if "flutter" in texto_bruto.lower() and "encerrada" not in texto_bruto.lower():
                # Resumo para a IA não processar lixo
                resumo_vaga = texto_bruto[:400]
                
                if resumo_vaga not in vagas_listadas:
                    vagas_listadas.add(resumo_vaga)
                    
                    # Chamada da IA
                    resultado = analisar_vaga_ia(resumo_vaga)
                    
                    # Limpeza do título para exibição no terminal
                    titulo_limpo = texto_bruto.split("!")[0].split("\n")[0][:48].strip()
                    
                    # Lógica de destaque visual
                    is_high = any(score in resultado for score in ["80", "85", "90", "95", "100"])
                    prefixo = "✅ " if is_high else "   "
                    
                    print(f"{prefixo}{titulo_limpo:<48} | {resultado}")
                    
                    # Delay de segurança para evitar erro 429
                    await asyncio.sleep(4) 
        
        print("-" * 90)
        print(f"Busca SiriusHunter finalizada. Total: {len(vagas_listadas)} vagas únicas.")
        
        await browser.close()

if __name__ == "__main__":
    asyncio.run(rodar_sirius_hunter())