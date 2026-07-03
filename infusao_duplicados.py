import gspread
from google.oauth2.service_account import Credentials

CREDENTIALS_JSON = "crewai-prospeccao-autonoma-782683d9007c.json"
SPREADSHEET_NAME = "crewai-prospeccao-autonoma"

def fusionar_e_limpar_duplicados():
    scopes = ["https://www.googleapis.com/auth/spreadsheets", "https://www.googleapis.com/auth/drive"]
    creds = Credentials.from_service_account_file(CREDENTIALS_JSON, scopes=scopes)
    client = gspread.authorize(creds)
    spreadsheet = client.open(SPREADSHEET_NAME)
    
    for sheet in spreadsheet.worksheets():
        print(f"\n🧼 Iniciando Fusão de Dados e Limpeza na aba: '{sheet.title}'...")
        
        # 1. Obter todas as linhas da planilha de uma vez
        todas_as_linhas = sheet.get_all_values()
        if not todas_as_linhas:
            continue
            
        cabecalho = todas_as_linhas[0]
        linhas_dados = todas_as_linhas[1:]
        
        # Encontra o índice da coluna SITE para usar como critério único de conexão
        cabecalho_normalizado = [str(c).strip().lower() for c in cabecalho]
        try:
            col_site_idx = cabecalho_normalizado.index("site")
        except ValueError:
            print(f"⚠️ Coluna 'SITE' não encontrada na aba {sheet.title}. Pulando...")
            continue
            
        linhas_sem_site = []
        dados_fusionados = {}
        duplicados_encontrados = 0
        
        # 2. Varredura com Inteligência de Fusão Célula a Célula
        for linha in linhas_dados:
            if not any(linha):
                continue
                
            site_url = str(linha[col_site_idx]).strip().lower()
            
            # Se não tem site válido, guardamos em uma lista separada para não perder o registro
            if not site_url or site_url == "n/a" or site_url == "":
                linhas_sem_site.append(linha)
                continue
            
            # O PULO DO GATO: Se o site já foi visto, mescla as informações
            if site_url in dados_fusionados:
                linha_existente = dados_fusionados[site_url]
                linha_combinada = []
                
                # Compara cada coluna entre o registro antigo e o novo
                for celula_antiga, celula_nova in zip(linha_existente, linha):
                    c_antiga_str = str(celula_antiga).strip()
                    c_nova_str = str(celula_nova).strip()
                    
                    # Se o dado antigo for vazio, "N/A" ou "pendente", substitui pelo novo dado rico
                    if c_antiga_str in ["", "N/A", "n/a", "Análise Pendente", "pendente"] and c_nova_str not in ["", "N/A", "n/a", "Análise Pendente", "pendente"]:
                        linha_combinada.append(celula_nova)
                    else:
                        # Caso contrário, preserva o dado que já estava lá
                        linha_combinada.append(celula_antiga)
                
                dados_fusionados[site_url] = linha_combinada
                duplicados_encontrados += 1
            else:
                # Primeira vez que encontra o site, armazena a linha como referência estável
                dados_fusionados[site_url] = linha
        
        # 3. Se encontrou duplicados, reconstrói a planilha de forma otimizada
        if duplicados_encontrados > 0:
            print(f"🧬 Sucesso! {duplicados_encontrados} duplicidades fusionadas em registros complementares.")
            
            # Limpa o conteúdo antigo para evitar resíduos nas linhas finais
            sheet.clear()
            
            # Une o cabeçalho, as linhas combinadas e as linhas que não tinham site
            novo_conteudo = [cabecalho] + list(dados_fusionados.values()) + linhas_sem_site
            
            # Despeja a nova matriz limpa e rica de uma só vez
            sheet.update(range_name='A1', values=novo_conteudo)
            print(f"✅ Aba '{sheet.title}' reconstruída e atualizada.")
        else:
            print(f"✨ Nenhum site duplicado para fusionar na aba '{sheet.title}'.")

if __name__ == "__main__":
    fusionar_e_limpar_duplicados()