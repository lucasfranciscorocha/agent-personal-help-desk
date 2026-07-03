import gspread
from google.oauth2.service_account import Credentials
import requests
import re
import bs4
from bs4 import BeautifulSoup
import time
import os
from dotenv import load_dotenv
from urllib.parse import urljoin

# ==========================================
# CONFIGURAÇÕES DE AMBIENTE
# ==========================================
load_dotenv()

CREDENTIALS_JSON = "crewai-prospeccao-autonoma-782683d9007c.json"
SPREADSHEET_NAME = "crewai-prospeccao-autonoma"
GEMINI_API_KEY = str(os.environ.get("GEMINI_API_KEY", "")).strip()

def buscar_emails_no_html(html_content):
    """Aplica uma regex flexível e filtra e-mails falsos ou templates esquecidos."""
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    todos_emails = re.findall(email_pattern, html_content)
    
    if todos_emails:
        termos_falsos = [
            'seuemail', 'seu-email', 'email@email', 'exemplo', 'example', 
            'teste', 'domain', 'dominio', 'username', 'Fulano', 'contato@contato'
        ]
        validos = []
        for e in todos_emails:
            e_lower = e.lower()
            if not e_lower.endswith(('.png', '.jpg', '.jpeg', '.gif', '.webp', '.svg', 'wix.com', 'bootstrap.com', 'wordpress.org')):
                if not any(termo in e_lower for termo in termos_falsos):
                    validos.append(e_lower)
        if validos:
            return list(set(validos))[0]
    return "N/A"

def inteligência_osint_email(nome_empresa, dominio_site):
    """
    Fase Alternativa: Usa o Gemini como agente de inteligência para prever/gerar
    as vias de contato mais prováveis com base no nome e domínio do lead.
    """
    if not GEMINI_API_KEY:
        return "N/A"
        
    url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent"
    
    prompt = (
        f"A empresa '{nome_empresa}' possui o site '{dominio_site}'. Não encontramos o e-mail no site.\n"
        f"Gere o e-mail corporativo mais provável baseado no domínio (ex: contato@{dominio_site}, comercial@{dominio_site}) "
        f"OU um e-mail alternativo conhecido/provável associado a esta empresa na internet (como o caso de usarem Gmail para atendimento).\n"
        f"Responda APENAS com o e-mail puro encontrado ou gerado (ex: contato@empresa.com.br). Não adicione saudações, aspas, explicações ou markdown. Se for impossível prever, responda apenas N/A."
    )
    
    payload = {"contents": [{"parts": [{"text": prompt}]}]}
    headers = {"Content-Type": "application/json", "x-goog-api-key": GEMINI_API_KEY}
    
    try:
        res = requests.post(url, json=payload, headers=headers, timeout=7)
        if res.status_code == 200:
            resposta = res.json()['candidates'][0]['content']['parts'][0]['text'].strip()
            # Valida se a resposta do Gemini realmente se parece com um e-mail
            if "@" in resposta and "." in resposta:
                return resposta.lower()
    except:
        pass
    return "N/A"

def definir_combo_comercial(semaforo):
    """
    Classifica o lead automaticamente em um dos Combos Estratégicos.
    Ordem de Prioridade: Segurança > Híbridos > WhatsApp > Métricas > Ads > CRO
    """
    if "🚫" in semaforo: 
        return "🚫 Site Inacessível"
        
    partes = [p.strip() for p in semaforo.split("|")]
    if len(partes) < 6: 
        return "Análise Pendente"
    
    whats = partes[1]
    ssl = partes[2]
    mkt = partes[5]
    
    # 🚨 PRIORIDADE 1: Risco Crítico de Segurança (SSL quebrado)
    # Bloqueia qualquer outra dor, pois o site afasta o cliente com tela de alerta.
    if "🔓" in ssl: 
        return "4 - Combo Performance e Segurança"
        
    # 🔄 PRIORIDADE 2: Combo Híbrido (Sem WhatsApp E Sem Ads) - Oportunidade de Ouro
    # Indica que o cliente não atrai tráfego e perde o pouco que tem.
    if "❌" in whats and "🎯" not in mkt:
        return "1.3 - Combo Híbrido: Tração Total (Zap + Ads)"
    
    # 📱 PRIORIDADE 3: Sem canal de conversão rápida
    if "❌" in whats: 
        return "1 - Combo WhatsApp Conversor"
        
    # 📊 PRIORIDADE 4: Sem rastro nenhum de dados
    if "🚨" in mkt or ("📊" not in mkt and "🏷️" not in mkt): 
        return "2 - Combo Estrutura de Métricas"
        
    # 🎯 PRIORIDADE 5: Estrutura boa, mas invisível no Google local
    if "🎯" not in mkt: 
        return "3 - Combo Atração de Alunos (Ads)"
        
    # 🚀 PRIORIDADE 6: Maturidade Máxima (Tudo verde/presente)
    return "5 - Combo Avançado (Escala/CRO)"

def realizar_auditoria_tecnica(site_url, response, soup, email_detectado):
    """
    Gera o bloco de ícones do semáforo com o e-mail posicionado ANTES do WhatsApp.
    Estrutura de Saída (6 Blocos): E-mail | WhatsApp | SSL | Velocidade | Infra | Marketing
    """
    html_cru = response.text.lower()
    
    # 1. Ícone de E-mail (Antes do WhatsApp com separador)
    icone_email = "✉️" if (email_detectado and email_detectado != "N/A") or "mailto:" in html_cru else "❌"
    
    # 2. Ícone WhatsApp
    icone_whats = "❌"
    for a_tag in soup.find_all('a'):
        href = str(a_tag.get('href', '')).lower()
        if any(term in href for term in ['wa.me', 'api.whatsapp.com', 'whatsapp.com/send']):
            icone_whats = "💬"
            break
            
    # 3. Ícone Segurança SSL
    icone_ssl = "🔒" if site_url.startswith("https") or response.url.startswith("https") else "🔓"
    
    # 4. Ícone Velocidade Fixa
    icone_velocidade = "⚡"
    
    # 5. Ícone Infraestrutura (Cloudflare)
    server_header = str(response.headers.get("Server", "")).lower()
    icone_infra = "🛡️" if "cloudflare" in server_header else "👁️"
    
    # 6. Ícones de Rastreamento de Marketing (Colados sem separador)
    emojis_marketing = ""
    if "gtag/js" in html_cru or "analytics.js" in html_cru or re.search(r'g-[a-zA-Z0-9]+', html_cru): 
        emojis_marketing += "📊"
        
    if "gtm.js" in html_cru or "gtm-" in html_cru: 
        emojis_marketing += "🏷️"
        
    if "googleadservices.com" in html_cru or "aw-" in html_cru: 
        emojis_marketing += "🎯"
        
    if "connect.facebook.net" in html_cru or "fbevents.js" in html_cru: 
        emojis_marketing += "👥"
        
    icone_bloco_final = emojis_marketing if emojis_marketing else "🚨"

    return f"{icone_email} | {icone_whats} | {icone_ssl} | {icone_velocidade} | {icone_infra} | {icone_bloco_final}"

def extrair_dados_do_site(site_url, nome_empresa):
    """Acessa o site, faz varredura interna e aciona OSINT se necessário."""
    url_lower = site_url.lower()
    dominio_puro = site_url.replace("https://", "").replace("http://", "").replace("www.", "").split("/")[0]

    if not site_url or site_url == "N/A" or "javascript:" in url_lower:
        # Mesmo se o link for inválido, tenta gerar e-mail corporativo por Inteligência comercial
        email_osint = inteligência_osint_email(nome_empresa, dominio_puro)
        return email_osint, "N/A", "🚫 Link Inválido"
        
    if any(termo in url_lower for termo in ["instagram.com", "shopee.com", "facebook.com", "whatsapp.com", "bio.site", "linktr.ee"]):
        email_osint = inteligência_osint_email(nome_empresa, dominio_puro)
        return email_osint, "N/A", "🚫 Mídia Social/Link Direto"
        
    if not site_url.startswith("http"):
        site_url = "http://" + site_url

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    
    try:
        response = requests.get(site_url, headers=headers, timeout=10, allow_redirects=True)
        if response.status_code != 200:
            email_osint = inteligência_osint_email(nome_empresa, dominio_puro)
            return email_osint, "N/A", "🚫 Inacessível"
            
        html_home = response.text
        email_encontrado = buscar_emails_no_html(html_home)
        soup = BeautifulSoup(html_home, "html.parser")
        
        # Deep Scan de E-mail na página de contato interna
        if email_encontrado == "N/A":
            link_contato = soup.find('a', href=re.compile(r'contato|contact', re.I))
            if link_contato and isinstance(link_contato, bs4.element.Tag) and link_contato.get('href'):
                try:
                    res_c = requests.get(urljoin(site_url, str(link_contato.get('href'))), headers=headers, timeout=5)
                    email_encontrado = buscar_emails_no_html(res_c.text)
                except:
                    pass

        if email_encontrado == "N/A":
            email_encontrado = buscar_emails_no_html(soup.get_text())
            
        # FASE BIFÁSICA: Se ainda for N/A, aciona a inteligência preditiva externa
        if email_encontrado == "N/A":
            print(f"   🔍 [Fase OSINT] Buscando rotas alternativas para {nome_empresa}...")
            email_encontrado = inteligência_osint_email(nome_empresa, dominio_puro)

        semaforo = realizar_auditoria_tecnica(site_url, response, soup, email_encontrado)
        
        for script in soup(["script", "style"]): 
            if isinstance(script, bs4.element.Tag): script.decompose()
        texto_limpo = " ".join(soup.get_text().split())[:2000]
        
        return email_encontrado, texto_limpo, semaforo
        
    except Exception:
        email_osint = inteligência_osint_email(nome_empresa, dominio_puro)
        return email_osint, "N/A", "🚫 Erro Conexão"

def executar_auditoria():
    scopes = ["https://www.googleapis.com/auth/spreadsheets", "https://www.googleapis.com/auth/drive"]
    creds = Credentials.from_service_account_file(CREDENTIALS_JSON, scopes=scopes)
    client = gspread.authorize(creds)
    spreadsheet = client.open(SPREADSHEET_NAME)
    
    for sheet in spreadsheet.worksheets():
        print(f"\n📊 Analisando leads pendentes na aba: '{sheet.title}'...")
        linhas = sheet.get_all_records()
        
        cabecalho = sheet.row_values(1)
        def normalizar(texto): return str(texto).strip().lower().replace("-", "").replace(" ", "").replace("í", "i")
        cabecalho_normalizado = [normalizar(c) for c in cabecalho]
        
        try:
            col_email_idx = cabecalho_normalizado.index("email") + 1
            col_hook_idx = cabecalho_normalizado.index("gatilhodevenda") + 1
            col_eval_idx = cabecalho_normalizado.index("avaliacao") + 1
        except ValueError:
            print(f"⚠️ Alerta: Colunas necessárias não encontradas na aba {sheet.title}. Pulando...")
            continue

        for idx, row in enumerate(linhas, start=2):
            # Normalização robusta para ler chaves do dicionário independente de acentos/caixa
            row_normalized = {normalizar(k): v for k, v in row.items()}
            
            site = str(row_normalized.get("site", "N/A")).strip()
            email_atual = str(row_normalized.get("email", "")).strip()
            hook_atual = str(row_normalized.get("gatilhodevenda", "")).strip()
            eval_atual = str(row_normalized.get("avaliacao", "")).strip()
            empresa = str(row_normalized.get("empresa", "Empresa")).strip()
            
            # Se o site for inválido ou N/A, pula
            if not site or site == "N/A":
                continue
                
            # TRAVA DE SEGURANÇA: Se já tem avaliação válida ou gatilho preenchido, PULA IMEDIATAMENTE
            if (eval_atual and ("|" in eval_atual or "🚫" in eval_atual)) and (hook_atual and hook_atual != "N/A"):
                print(f"⏩ Pulando lead já processado anteriormente: {empresa}")
                continue
                
            print(f"🕵️‍♂️ Auditando profundo: {empresa} ({site})...")
            
            email_detectado, texto_site, icones_semaforo = extrair_dados_do_site(site, empresa)
            
            # Define o combo comercial com base nos ícones coletados
            gatilho_vendas = definir_combo_comercial(icones_semaforo)
            
            # Grava o e-mail detectado se a célula atual estiver limpa
            if email_detectado != "N/A" and (not email_atual or email_atual == "N/A"):
                sheet.update_cell(idx, col_email_idx, email_detectado)
                print(f"   📧 E-mail Salvo: {email_detectado}")
            
            # Atualiza a coluna de Avaliação (Emojis)
            sheet.update_cell(idx, col_eval_idx, icones_semaforo)
            print(f"   🚦 Avaliação gravada: {icones_semaforo}")
                
            # Atualiza a coluna do Gatilho de Venda (Texto do Combo Correspondente)
            sheet.update_cell(idx, col_hook_idx, gatilho_vendas)
            print(f"   🎯 Gatilho gravado: {gatilho_vendas}")
            
            time.sleep(2)

    print("\n🏁 Processo de Auditoria finalizado com sucesso!")

if __name__ == "__main__":
    executar_auditoria()