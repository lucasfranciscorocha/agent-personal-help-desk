Se você optar pelo caminho profissional e seguro (a **API Oficial Cloud da Meta**), a regra de ouro é: **a primeira mensagem de abordagem nunca pode ser um texto livre digitado na hora**. Você é obrigado a enviar o que a Meta chama de **Template Message (Modelo de Mensagem)**.

A Meta impõe essa regra para ler e aprovar o conteúdo antes de ele chegar ao usuário, garantindo que você não está enviando links maliciosos, golpes ou spam agressivo. Depois que o lead responde à sua mensagem, uma "janela de 24 horas" se abre e, dentro desse período, você pode conversar por texto livre normalmente.

Aqui está como funcionam esses modelos e a estrutura exata que você precisa seguir:

## 🏗️ A Estrutura de um Modelo de Mensagem

Um template oficial é dividido em blocos bem definidos. O segredo para ele não ser tão rígido é usar **variáveis dinâmicas** (representadas por `{{1}}`, `{{2}}`), que o seu script Python pode preencher com os dados da planilha na hora do disparo.

### 1. Header (Cabeçalho - Opcional)

Pode ser um texto curto em negrito, uma imagem ou até um documento PDF (ótimo para enviar a auditoria do site do cliente direto na primeira mensagem).

- _Exemplo com variável:_ `Auditoria Técnica: {{1}}` (O script substitui pelo nome da empresa).
    

### 2. Body (Corpo - Obrigatório)

É o texto principal da sua abordagem. Ele aceita formatação básica (como `*negrito*` e `_itálico_`) e variáveis para personalização rápida.

- _Limitação:_ Máximo de 1.024 caracteres.
    

### 3. Footer (Rodapé - Opcional)

Um texto curto e discreto que aparece em cinza claro no final da mensagem. Geralmente usado para o nome da sua agência ou um aviso legal.

- _Exemplo:_ `Desenvolvido por SuaAgência.`
    

### 4. Buttons (Botões - Opcional, mas altamente recomendado)

A joia da coroa da API oficial. Em vez de torcer para o cliente digitar uma resposta, você coloca botões clicáveis. Existem dois tipos:

- **Call to Action (CTA):** Botões que abrem o seu site ou iniciam uma ligação telefônica.
    
- **Quick Reply (Resposta Rápida):** Botões com respostas prontas. Quando o lead clica, a resposta é enviada de volta para você instantaneamente.
    

## 🎯 Exemplo Prático de Mensagem de Prospecção (Aprovável pela Meta)

Abaixo está um modelo perfeito para o seu fluxo de leads, estruturado com variáveis para que a Meta aprove sem restrições de spam:

> **Header (Texto):** 📊 Olá, Equipe da _{{1}}_!
> 
> **Body:** Tudo bem? Notamos que o site de vocês ( _{{2}}_ ) foi atualizado recentemente, mas identificamos que ele está sem algumas tags fundamentais de rastreamento de anúncios, como o _{{3}}_.
> 
> Preparamos um relatório técnico rápido mostrando como corrigir isso para evitar que vocês percam clientes na região de _{{4}}_.
> 
> **Buttons (Quick Reply):** [ 📲 Quero ver o relatório ] [ ❌ Agora não ]

### Como o seu script Python preencheria isso antes de disparar:

- `{{1}}` = Nome da Empresa (Coluna `empresa`)
    
- `{{2}}` = Link do site (Coluna `site`)
    
- `{{3}}` = O erro detectado no semáforo (ex: "Pixel do Facebook" ou "Google Ads")
    
- `{{4}}` = Cidade do lead (Coluna `cidade`)
    

## 🚫 O que faz a Meta REJEITAR o seu modelo?

O processo de aprovação é feito por uma IA da Meta e costuma levar de **2 a 10 minutos**. Ela vai rejeitar o seu modelo se você cometer estes erros:

- **Falta de contexto nas variáveis:** Criar um modelo que seja apenas `{{1}} {{2}} {{3}}` para tentar burlar o sistema e mandar texto livre. A Meta exige texto fixo ao redor das variáveis para entender o sentido.
    
- **Erros de ortografia ou links quebrados:** Revisar o português é fundamental; erros grotescos de digitação geram rejeição.
    
- **Linguagem excessivamente agressiva/comercial:** Frases como _"COMPRE AGORA COM 90% DE DESCONTO"_ ou _"GANHE DINHEIRO FÁCIL"_ são bloqueadas na hora. O tom precisa ser consultivo ou de suporte.
    

Ficou clara a lógica de como estruturar o esqueleto da mensagem para o robô preencher?