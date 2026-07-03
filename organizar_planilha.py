import gspread
from google.oauth2.service_account import Credentials
from gspread_formatting import (
    format_cell_range, 
    CellFormat, 
    Color, 
    TextFormat
)
import time

# Configurações de Autenticação
CREDENTIALS_JSON = "crewai-prospeccao-autonoma-782683d9007c.json"
SPREADSHEET_NAME = "crewai-prospeccao-autonoma"

def estilizar_e_ajustar_aba(spreadsheet, sheet):
    """Aplica o design profissional e ajusta a largura dinamicamente pelo maior conteúdo."""
    print(f"📐 Estilizando e aplicando AutoFit na aba '{sheet.title}'...")
    
    # 1. Congelar a primeira linha (Cabeçalho)
    sheet.freeze(rows=1)
    
    # 2. AJUSTE DINÂMICO CORRIGIDO: Chamado via spreadsheet usando o sheet.id
    try:
        # Redimensiona da Coluna 1 (A) até a 14 (N) com base no maior conteúdo
        spreadsheet.auto_resize_columns(sheet.id, 1, 14)
    except Exception as e:
        print(f"   ⚠️ Não foi possível auto-ajustar dinamicamente: {e}")

    # 3. Formatação do Cabeçalho (Linha 1) - Grafite Escuro com texto Branco
    cor_fundo_cabecalho = Color(0.18, 0.20, 0.22) 
    cor_texto_cabecalho = Color(1.0, 1.0, 1.0)
    
    formato_cabecalho = CellFormat(
        backgroundColor=cor_fundo_cabecalho,
        textFormat=TextFormat(bold=True, foregroundColor=cor_texto_cabecalho, fontSize=11),
        horizontalAlignment="CENTER"
    )
    
    # Aplica o estilo na linha 1 (Colunas A até N)
    format_cell_range(sheet, "A1:N1", formato_cabecalho)

    # 4. Alinhamento das colunas de dados
    # Centraliza: data (A), status (B), stage (D), avaliacao (M)
    formato_centralizado = CellFormat(horizontalAlignment="CENTER")
    format_cell_range(sheet, "A2:B1000", formato_centralizado)
    format_cell_range(sheet, "D2:D1000", formato_centralizado)
    format_cell_range(sheet, "M2:M1000", formato_centralizado)

    time.sleep(0.6) # Evita estourar o limite de requisições por segundo da API

def arrumar_casa():
    scopes = ["https://www.googleapis.com/auth/spreadsheets", "https://www.googleapis.com/auth/drive"]
    creds = Credentials.from_service_account_file(CREDENTIALS_JSON, scopes=scopes)
    client = gspread.authorize(creds)
    spreadsheet = client.open(SPREADSHEET_NAME)
    
    for sheet in spreadsheet.worksheets():
        print(f"\n📊 Processando aba visual: '{sheet.title}'")
        # Passa o spreadsheet e a folha atual para aplicar os ajustes corretos
        estilizar_e_ajustar_aba(spreadsheet, sheet)

    print("\n🚀 Todas as abas foram estilizadas e ajustadas ao tamanho máximo do conteúdo!")

if __name__ == "__main__":
    arrumar_casa()