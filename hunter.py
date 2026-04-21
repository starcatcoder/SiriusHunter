import asyncio
import time
from playwright.async_api import async_playwright
from bs4 import BeautifulSoup
from google import genai

# 1. CONFIGURAÇÕES DE ACESSO
CHAVE_API = "AIzaSyCzd2aCRyVg5n269EQHHxvZLwBcNQ1UEQE"
NOME_MODELO = "gemini-2.0-flash"

# Configuração do cliente
try:
    client = genai.Client(api_key=CHAVE_API)
    print("✅ Conexão com Gemini configurada!")
except Exception as e:
    print(f"❌ Erro ao configurar cliente: {e}")

PERFIL_USUARIO = """
Desenvolvedor Full-stack Júnior. Especialista em Flutter e Backend. 
Projeto SiriusSafe focado em performance e hardware de entrada. 
Domínio de Git/GitHub, automação e desenvolvimento mobile.
"""

PLATAFORMAS = {
    "Gupy": "https://portal.gupy.io/job-search/term=flutter",
    "Programathor": "https://programathor.com.br/jobs-flutter"
}

async def capturar_vagas(page, nome, url):
    print(f"🔍 SiriusHunter varrendo {nome}...")
    try:
        await page.goto(url, wait_until="networkidle", timeout=60000)
        await page.mouse.wheel(0, 3000)
        await asyncio.sleep(5)
        content = await page.content()
        soup = BeautifulSoup(content, 'html.parser')
        cards = soup.find_all(['div', 'a', 'li'], {'data-testid': ['job-ad-card', 'job-list-card']})
        if not cards:
            cards = soup.select(".cell-list") or soup.find_all('a', href=lambda x: x and '/job/' in x)
        dados = []
        for c in cards:
            txt = c.get_text(" ", strip=True)
            if "flutter" in txt.lower() and "encerrada" not in txt.lower():
                dados.append(txt[:400]) 
        return list(set(dados)) 
    except Exception as e:
        print(f"⚠️ Erro ao acessar {nome}: {e}")
        return []

async def iniciar_radar():
    async with async_playwright() as p:
        print("\n" + "="*60)
        print("🚀 SIRIUS HUNTER - MODO PACIÊNCIA (FREE TIER)")
        print("="*60)
        
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        
        todas_as_vagas = []
        for nome, url in PLATAFORMAS.items():
            vagas = await capturar_vagas(page, nome, url)
            todas_as_vagas.extend(vagas)
            print(f"✅ {len(vagas)} vagas encontradas em {nome}.")

        if not todas_as_vagas:
            print("❌ Nenhuma vaga encontrada.")
            await browser.close()
            return

        print(f"\n🧠 Analisando {len(todas_as_vagas)} vagas em blocos de 3...")
        
        tamanho_bloco = 3
        relatorio_final = ""
        
        for i in range(0, len(todas_as_vagas), tamanho_bloco):
            bloco = todas_as_vagas[i:i + tamanho_bloco]
            num_bloco = i // tamanho_bloco + 1
            total_blocos = (len(todas_as_vagas) // tamanho_bloco) + 1
            
            print(f"--- Processando bloco {num_bloco} de {total_blocos}... ---")
            
            vagas_formatadas = "\n".join([f"- {v}" for v in bloco])
            prompt = f"""
            Avalie o match (0-100%) entre este Perfil e as Vagas. 
            Responda com ✅ para >