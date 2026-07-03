
## 🗺️ Plano de Execução: Motor de Prospecção Inteligente

### Fase 1: Padronização e Modelagem dos Dados (Imediato)

O objetivo desta etapa é estruturar o ambiente onde os dados serão consumidos pelo Gemini.

1. **Configuração da Planilha/Banco Mestre:**
    
    - Unificar as colunas de captação seguindo rigidamente os 3 blocos lógicos: **Dados Básicos**, **Histórico de Abordagem** e **Bloco Técnico (Perfil/Maturidade)**.
        
2. **Implementação do Protocolo de Emojis (`AVALIACAO`):**
    
    - Adotar a taxonomia de tags visuais para mapeamento rápido de problemas técnicos (`🔒🚨`, `💬❌`, `📊🙈`, `🎯🫥`, `🚀💎`).
        
3. **Manual de Preenchimento do `GATILHO_DE_VENDA`:**
    
    - Estabelecer o padrão de escrita descritivo e factual (ex: _"Site institucional lento no carregamento mobile e sem pixel do Facebook"_), garantindo que a IA tenha insumos personalizados para a geração do texto.
        

### Fase 2: O Pipeline de Código e Prompt Engineering (Curto Prazo)

Aqui, conectamos a planilha ao cérebro do Gemini via script Python.

1. **Desenvolvimento do Script de Leitura (Pandas/Dataframes):**
    
    - Criar o script local para iterar sobre as linhas da planilha filtrando apenas leads com `STATUS = 'Pendente'`.
        
2. **Refinamento do Prompt do Gemini:**
    
    - Injetar a árvore de decisão baseada na coluna `TENTATIVAS` e nos emojis de `AVALIACAO` no prompt de sistema da API.
        
3. **Fusão de Variáveis Inteligentes:**
    
    - Instruir o Gemini a ler o `GATILHO_DE_VENDA` para reescrever dinamicamente o segundo parágrafo dos 5 Combos oficiais, eliminando qualquer aspecto de mensagem genérica ou robotizada.
        

### Fase 3: Integração com a Infraestrutura Vector Search (Médio Prazo)

Utilizar a estrutura robusta do Vertex AI validada no laboratório como a memória de longo prazo da agência.

1. **RAG de Objeções Comerciais:**
    
    - Vetorizar um histórico de perguntas, respostas e quebras de objeções reais da Personal Help Desk.
        
    - Quando um cliente responder negativamente no WhatsApp ou e-mail, o script fará uma busca vetorial de similaridade para sugerir a melhor resposta de contorno ao time comercial.
        
2. **Automação do Deploy Controlado:**
    
    - Criar uma rotina automatizada que inicializa o Index Endpoint no Vertex AI no início do dia de disparos e executa o encerramento (`undeploy_all`) logo após o término, otimizando os custos de nuvem.
        

### Fase 4: Orquestração Multimodal e Agentes Autônomos (Longo Prazo)

Evolução para o cenário de autonomia total (Cérebro Operacional).

1. **Ativação do Agente Investigador (Gemini Vision):**
    
    - Automação via ferramenta de web scraping para acessar o site do lead, capturar um print de tela e submetê-lo à análise visual do Gemini para preenchimento automático das colunas de maturidade digital e gatilho de venda.
        
2. **Integração com APIs de Disparo (WhatsApp/E-mail):**
    
    - Acoplar o ecossistema a webhooks de ferramentas de disparo (como instâncias de API de WhatsApp ou SendGrid) para que o fluxo de geração, revisão e envio ocorra sem gargalos manuais.
        

## 🛠️ Próximos Passos Práticos

Para darmos início à **Fase 1** e colocarmos esse plano em movimento, qual tarefa você prefere priorizar agora?

- **Opção A:** Montar a estrutura de código em Python para ler uma planilha simulada com as novas colunas e testar o prompt de geração dos combos.
    
- **Opção B:** Desenhar detalhadamente o fluxo de como o banco de dados se conectará ao Vertex AI Vector Search na nuvem.