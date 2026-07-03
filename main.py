import subprocess
import sys
import time

def rodar_script(nome_arquivo):
    """Executa um script Python secundário garantindo interação total com o terminal."""
    print(f"\n{'='*50}")
    print(f"🚀 INICIANDO: {nome_arquivo}")
    print(f"{'='*50}\n")
    
    try:
        # Usar subprocess.run sem redirecionar stdout/stderr/stdin faz com que
        # o script filho use o MESMO terminal do script pai. Os inputs vão funcionar!
        resultado = subprocess.run(
            [sys.executable, nome_arquivo],
            check=True  # Interrompe o script pai se o filho quebrar (retornar código diferente de 0)
        )
        print(f"\n✅ CONCLUÍDO COM SUCESSO: {nome_arquivo}")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"\n❌ ERRO CRÍTICO no script '{nome_arquivo}' (Código de saída: {e.returncode}):")
        return False

def pipeline_principal():
    inicio_general = time.time()
    
    # Lista de execução na ordem exata do seu fluxo de trabalho
    scripts_pipeline = [
        "app_crew.py",           # 1. Captura dados do Google Maps
        "avaliacao_leads.py",     # 2. Faz o Deep Scan do site, OSINT de e-mail e define o Combo
        "organizar_planilha.py"   # 3. Aplica o design Premium e o AutoFit nas abas
    ]
    
    for script in scripts_pipeline:
        sucesso = rodar_script(script)
        if not sucesso:  # <--- Corrigido aqui de 'success' para 'sucesso'
            print("\n🚨 PIPELINE INTERROMPIDO: Corrija o erro acima antes de prosseguir.")
            sys.exit(1)
        time.sleep(1) # Pequena pausa de segurança entre processos
        
    tempo_total = (time.time() - inicio_general) / 60
    print(f"\n{'='*50}")
    print(f"🏆 PIPELINE B2B FINALIZADO COMPLETAMENTE EM {tempo_total:.2f} MINUTOS!")
    print(f"{'='*50}\n")

if __name__ == "__main__":
    pipeline_principal()