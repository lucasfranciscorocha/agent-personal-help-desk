import os
import re
import gspread
import datetime
import requests
import time
from google.oauth2.service_account import Credentials
from dotenv import load_dotenv

# ==========================================
# 1. CONFIGURAÇÃO DE AMBIENTE
# ==========================================
load_dotenv()

print("==============================================")
print("🎯 PIPELINE B2B DIRETO - 100% GOOGLE NATIVO")
print("==============================================")
TARGET_SEGMENT = input("💼 Digite o Ramo de Atuação (ex: Language Schools): ").strip()
TARGET_CITY = input("🏙️ Digite a Cidade (ex: Santo Andre): ").strip()
TARGET_DISTRICT = input("📍 Digite o Bairro (Opcional - Pressione Enter para pular): ").strip()

SEARCH_QUERY = f"{TARGET_SEGMENT} in {TARGET_DISTRICT}, {TARGET_CITY}" if TARGET_DISTRICT else f"{TARGET_SEGMENT} in {TARGET_CITY}"

GEMINI_API_KEY = str(os.environ.get("GEMINI_API_KEY", "")).strip()
MAPS_API_KEY = str(os.environ.get("GOOGLE_MAPS_API_KEY", "")).strip()

CREDENTIALS_JSON = "crewai-prospeccao-autonoma-782683d9007c.json"

if not MAPS_API_KEY:
    raise ValueError("❌ Chave GOOGLE_MAPS_API_KEY ausente no .env")

# ==========================================
# 2. EXTRAÇÃO RECURSIVA POR ABAS DEDICADAS
# ==========================================
def run_discovery_pipeline():
    scopes = ["https://www.googleapis.com/auth/spreadsheets", "https://www.googleapis.com/auth/drive"]
    creds = Credentials.from_service_account_file(CREDENTIALS_JSON, scopes=scopes)
    client = gspread.authorize(creds)
    spreadsheet = client.open("crewai-prospeccao-autonoma")
    
    # Define o nome da aba destino com base na cidade digitada
    sheet_title = TARGET_CITY.strip().title() if TARGET_CITY else "Nao Classificados"
    
    # Tenta abrir a aba correspondente ou cria uma do zero com cabeçalhos normalizados
    try:
        main_sheet = spreadsheet.worksheet(sheet_title)
        print(f"📊 Aba '{sheet_title}' encontrada. Cruzando dados existentes...")
    except gspread.exceptions.WorksheetNotFound:
        print(f"✨ Criando nova aba para a cidade: '{sheet_title}'...")
        main_sheet = spreadsheet.add_worksheet(title=sheet_title, rows=1000, cols=20)
        
        # Cabeçalhos 100% integrados com o avaliacao_leads.py
        headers_padrao = [
            "data", "status", "empresa", "stage", 
            "email", "attempt", "telefone", "whatsapp", 
            "segmento", "bairro", "cidade", "site", "avaliacao", "gatilhodevenda"
        ]
        main_sheet.append_row(headers_padrao)
        time.sleep(1)

    # Mapeia os leads locais para evitar duplicações na mesma aba
    existing_leads_map = {}
    try:
        all_rows = main_sheet.get_all_records()
        for idx, row in enumerate(all_rows, start=2):
            # Procura chaves em formatos comuns
            comp_name = str(row.get("empresa", row.get("Company", ""))).strip().upper()
            if comp_name:
                existing_leads_map[comp_name] = {"row_index": idx, "data": row}
    except Exception as e:
        print(f"⚠️ Conexão Sheets ao ler dados existentes: {e}")

    print(f"🔍 Buscando leads para: '{SEARCH_QUERY}'...")
    maps_url = "https://places.googleapis.com/v1/places:searchText"
    
    search_data = {"textQuery": SEARCH_QUERY, "languageCode": "pt-BR", "pageSize": 20}
    maps_headers = {
        "Content-Type": "application/json", 
        "X-Goog-Api-Key": MAPS_API_KEY,  
        "X-Goog-FieldMask": "places.displayName,places.internationalPhoneNumber,places.websiteUri,places.addressComponents,nextPageToken"
    }
    
    filtered_leads = []
    has_next_page = True
    page_count = 0

    while has_next_page and page_count < 3:
        response = requests.post(maps_url, json=search_data, headers=maps_headers)
        if response.status_code != 200: 
            print(f"⚠️ Erro Google Maps API: {response.text}")
            break
            
        data = response.json()
        results = data.get("places", [])
        
        for place in results:
            name = place.get("displayName", {}).get("text", "N/A")
            raw_phone = place.get("internationalPhoneNumber", "")
            site = place.get("websiteUri", "N/A")

            components = place.get("addressComponents", [])
            neighborhood = "N/A"
            for c in components:
                if "sublocality_level_1" in c.get("types", []): 
                    neighborhood = c.get("longText", "N/A")

            company_key = name.strip().upper()
            matched_row_info = existing_leads_map.get(company_key)

            filtered_leads.append({
                "company": name, 
                "raw_phone": raw_phone, 
                "site": site, 
                "neighborhood": neighborhood,
                "is_update": matched_row_info is not None,
                "sheet_row_index": matched_row_info["row_index"] if matched_row_info else None,
                "sheet_row_data": matched_row_info["data"] if matched_row_info else None
            })

        next_token = data.get("nextPageToken")
        if next_token:
            search_data["pageToken"] = next_token
            page_count += 1
            time.sleep(2)
        else:
            has_next_page = False
    
    return filtered_leads, main_sheet

# Executa a busca
leads_to_process, sheets_tab = run_discovery_pipeline()

if not leads_to_process:
    print("✨ Nenhum lead processável encontrado.")
    exit()

print(f"🎯 Sucesso! Processando {len(leads_to_process)} leads para inserção/atualização.")

# ==========================================
# 3. PROCESSAMENTO, ATUALIZAÇÃO E GRAVAÇÃO
# ==========================================
headers_list = sheets_tab.row_values(1)
def normalizar(texto): return str(texto).strip().lower().replace("-", "").replace(" ", "").replace("í", "i")
headers_normalizados = [normalizar(c) for c in headers_list]

def get_col_index(name):
    try: return headers_normalizados.index(normalizar(name)) + 1
    except ValueError: return None

for lead in leads_to_process:
    col_tel, col_whats = "", ""
    clean_num = re.sub(r"\D", "", lead['raw_phone']) if lead['raw_phone'] else ""
    if clean_num and not clean_num.startswith("55"): clean_num = "55" + clean_num
    if len(clean_num) == 13 and clean_num[4] == '9': col_whats = clean_num
    else: col_tel = clean_num

    if lead["is_update"]:
        row_idx = lead["sheet_row_index"]
        row_data = lead["sheet_row_data"]
        print(f"\n🔄 Atualizando telefones pendentes para: {lead['company']} (Linha {row_idx})")
        
        if not str(row_data.get("telefone", row_data.get("Phone Number", ""))).strip() and col_tel:
            col_idx = get_col_index("telefone")
            if col_idx: sheets_tab.update_cell(row_idx, col_idx, col_tel)
        if not str(row_data.get("whatsapp", row_data.get("WhatsApp Number", ""))).strip() and col_whats:
            col_idx = get_col_index("whatsapp")
            if col_idx: sheets_tab.update_cell(row_idx, col_idx, col_whats)

    else:
        print(f"\n📥 Criando NOVO lead na aba: {lead['company']}")
        current_date = datetime.datetime.now().strftime("%d/%m/%Y")
        
        # Deixa email, avaliacao e gatilhodevenda prontos/vazios para o script de auditoria rodar limpo
        formatted_row = [
            current_date, "⏳ Seguir", lead['company'], "☀️ Contatar", 
            "", "📢 Primeiro", col_tel, col_whats, 
            TARGET_SEGMENT, lead['neighborhood'], TARGET_CITY.strip().title(), lead['site'], "", "Análise Pendente"
        ]

        try:
            sheets_tab.append_row(formatted_row)
            print(f"   📥 Salvo com sucesso!")
        except Exception as e:
            print(f"   ❌ Erro Google Sheets ao inserir: {e}")
    
    time.sleep(1)

print("\n🎯 Pipeline de Varredura Concluído! Pronto para o script de avaliação.")