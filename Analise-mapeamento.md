
### 🤖 Como instruir o Gemini para gerar a mensagem fluida

Quando você conectar essa planilha modificada ao seu ecossistema Python / Vertex AI, utilize o seguinte comando (_prompt_) de sistema para orientar o modelo na leitura das linhas:
##### Você é o especialista comercial 
Sua tarefa é ler a linha de dados de um lead e gerar a abordagem ideal.

**Regras de Decisão de Negócio:**
1. Se a coluna 'TENTATIVAS' for igual a 0:
   - Leia os emojis na coluna 'AVALIACAO'.
   - Se for '🔒🚨', use a estrutura do Combo 4.
   - Se for '💬❌', use a estrutura do Combo 1.
   - Se for '📊🙈', use a estrutura do Combo 2.
   - Se for '🎯🫥', use a estrutura do Combo 3.
   - Se for '🚀💎', use a estrutura do Combo 5.

2. Se a coluna 'TENTATIVAS' for maior ou igual a 1 (Acompanhamento / Follow-up):
   - Mantenha o combo selecionado, mas mude o tom do texto. Insira uma linha sutil mencionando: "Estou passando para validar se conseguiram avaliar o ponto técnico que enviei anteriormente..."

1. Adaptação Natural: Use o texto presente em 'GATILHO_DE_VENDA' para customizar suavemente o parágrafo central da mensagem, tornando a análise humana e contextualizada. Substitua corretamente as variáveis de chaves pelo conteúdo das colunas.
### 🎨 O Sistema de Múltiplas Avaliações (Emojis Metadados)

Para simplificar o seu preenchimento manual ou automação de planilhas e gerar as condicionais da IA, utilizaremos a coluna **`AVALIACAO`** com associações de emojis combinados. O Gemini lerá esses blocos de caracteres para definir a abordagem.

Crie a coluna **`AVALIACAO`** e utilize as combinações abaixo conforme o diagnóstico que você realizou no site do lead:

- **`💬❌` (Falta de Conversão Local):** Site bom ou mediano, mas sem botão de WhatsApp.
    
    - _Comando para o Gemini:_ Disparar **Combo 1**.
        
- **`📊🙈` (Operando às Cegas):** O site está no ar, mas ferramentas de inspeção apontam falta de GA4/GTM.
    
    - _Comando para o Gemini:_ Disparar **Combo 2**.
        
- **`🎯🫥` (Invisível no Google):** O site e as tags estão de pé, mas em buscas locais na região do cliente, ele não aparece nos patrocinados.
    
    - _Comando para o Gemini:_ Disparar **Combo 3**.
        
- **`🔒🚨` (Risco Crítico / Inseguro):** Domínio sem HTTPS (cadeado quebrado ou aviso de erro).
    
    - _Comando para o Gemini:_ Disparar **Combo 4**.
        
- **`🚀💎` (Maturidade Pronta para Escala):** O site passou raspando em todos os testes positivos (rápido, seguro e tagueado).
    
    - _Comando para o Gemini:_ Disparar **Combo 5**.

### 📋 Estrutura de Colunas Otimizada para o Gemini

[Entendendo o contexto comercial e a maturidade do lead.]

Substitua e expanda a sua lista de colunas atual por esta estrutura dividida em blocos lógicos. Isso dará ao modelo preditivo um mapa exato de comportamento:

#### 1. Bloco de Dados Básicos (Firmeza e Localização)

- **`DATA_CAPTACAO`**: Data de entrada do lead na esteira.
    
- **`EMPRESA`**: Nome comercial (utilizado nas tags `{{1}}` e `{{empresa}}`).
    
- **`SITE`**: URL limpa (utilizado nas tags `{{2}}` e `{{site}}`).
    
- **`WHATSAPP`** / **`EMAIL`**: Dados de contato direto validados.
    
- **`BAIRRO`** / **`CIDADE`**: Localização exata (utilizado nas tags `{{3}}` e `{{cidade}}`).
    
- **`SEGMENTO`**: O nicho exato do cliente (ex: _Estética, Escola, Clínica, e-Commerce_).
    

#### 2. Bloco de Histórico de Abordagem (A Roda Comercial)

- **`STATUS`**: Estado atual do lead (_Pendente, Em Abordagem, Agendado, Recusado_).
    
- **`TENTATIVAS`**: Número exato de interações feitas ($0$, $1$, $2$ ou mais).
    
- **`ULTIMO_CANAL`**: Onde ocorreu o último toque (_Nenhum, WhatsApp, E-mail_).
    

#### 3. Bloco Técnico e Perfil (O Ouro para a IA)

Aqui entram as colunas que alimentam a sua árvore de decisão para os Combos:

- **`TEMPERATURA`**: Avaliação de intenção térmica do lead (_Frio, Morno, Quente_).
    
- **`MATURIDADE_DIGITAL`**: Classificação baseada na sua análise visual do site:
    
    - `Baixa`: Sem SSL, site quebrado, antigo.
        
    - `Média`: Design aceitável, mas sem conversão ou sem métricas.
        
    - `Alta`: Site rápido, com tags e design profissional.

```
┌────────────────────────┐ 
│ AGENTE INVESTIGADOR    │ (Varre a web/LinkedIn do lead e 
└───────────┬────────────┘ preenche a planilha e os Emojis) 
            │ 
            ▼ 
┌────────────────────────┐ 
│ AGENTE MEMÓRIA         │ (Consulta o seu Vertex AI Vector Search 
└───────────┬────────────┘ para achar o melhor Combo técnico) 
            │ 
            ▼ 
┌────────────────────────┐ 
│ AGENTE REDATOR         │ (Chama o Gemini para escrever a copy 
└───────────┬────────────┘       perfeita e ultra-personalizada) 
            │ 
            ▼ 
┌────────────────────────┐ 
│ AGENTE EXECUTOR (API)  │ (Dispara o e-mail via SendGrid ou 
└────────────────────────┘ envia a mensagem no WhatsApp do cliente)
```

### 3. Qual o nível máximo de complexidade que isso pode alcançar?

Se você decidir expandir essa estrutura, o seu sistema pode deixar de ser um simples "escolhedor de mensagens" e se transformar em um **Cérebro Operacional Autônomo**:

- **Análise Multimodal de Sites (IA Visual):** O Agente Investigador pode tirar um print automático da tela do site do seu lead. O Gemini Vision analisa o design e o layout, detecta se o botão de WhatsApp está desalinhado ou se as cores estão ruins, e joga essa análise estruturada na coluna `GATILHO_DE_VENDA`.
    
- **Roteamento de Objeções em Tempo Real:** Se o cliente responder ao seu WhatsApp dizendo _"Gostei, mas achei caro"_, um webhook joga essa resposta de volta para o Vector Search. O índice localiza o seu histórico de negociações passadas de sucesso e entrega para o agente a melhor estratégia de contorno de objeção baseada no comportamento daquele nicho específico.
    
- **Auto-Otimização de Conversão (Reinforcement Learning):** O sistema pode monitorar quais mensagens tiveram resposta positiva. Se o "Combo 1" modificado fechar uma venda, o sistema atualiza o peso daquele vetor no Vertex AI, fazendo com que o robô priorize aquela variação de texto para os próximos leads semelhantes.

