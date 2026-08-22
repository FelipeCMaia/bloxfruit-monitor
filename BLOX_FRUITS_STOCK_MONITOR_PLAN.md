# Plano do Projeto — Blox Fruits Stock Monitor

## 1. Visão geral

Criar um sistema leve que monitore o **estoque atual de frutas do Blox Fruits** usando como fonte a página:

`https://blox-fruits.fandom.com/wiki/Blox_Fruits_%22Stock%22`

Quando uma fruta definida pelo usuário aparecer no estoque, o sistema deverá enviar uma **notificação push para o celular**, inicialmente através de um **bot do Telegram**.

A solução deverá funcionar 24/7 sem depender do computador pessoal do usuário.

---

## 2. Objetivos

### Objetivo principal

Monitorar automaticamente o estoque atual de frutas e notificar o usuário quando uma fruta desejada aparecer.

### Objetivos secundários

- Evitar notificações duplicadas.
- Manter baixo consumo de recursos.
- Utilizar hospedagem gratuita sempre que possível.
- Permitir alterar facilmente a lista de frutas monitoradas.
- Criar uma base que possa ser expandida futuramente.
- Registrar erros e eventos importantes para facilitar manutenção.

---

## 3. Escopo inicial — MVP

A primeira versão deverá:

1. Consultar a página da Blox Fruits Wiki.
2. Identificar o bloco de **Current Stock**.
3. Extrair os nomes das frutas disponíveis.
4. Comparar o estoque atual com uma lista de frutas monitoradas.
5. Detectar alterações no estoque.
6. Evitar alertas repetidos para a mesma rotação.
7. Enviar uma mensagem pelo Telegram quando uma fruta desejada aparecer.
8. Executar automaticamente em intervalos regulares.
9. Ser hospedada gratuitamente.

---

## 4. Fora do escopo do MVP

Não será prioridade na primeira versão:

- Interface gráfica.
- Aplicativo próprio para celular.
- Painel web.
- Banco de dados completo.
- Histórico detalhado de preços.
- Login de usuários.
- Suporte a vários usuários.
- Integração com WhatsApp.
- Compra automática de frutas.
- Automação dentro do jogo.

Essas funcionalidades poderão ser avaliadas posteriormente.

---

## 5. Arquitetura proposta

```text
                  Internet
                     │
                     ▼
             ┌───────────────┐
             │ Agendador     │
             │ Cron Trigger  │
             └───────┬───────┘
                     │
                     ▼
          ┌─────────────────────┐
          │ Stock Monitor       │
          │ Python / Worker     │
          └─────────┬───────────┘
                    │
                    ▼
          ┌─────────────────────┐
          │ Blox Fruits Fandom  │
          │ Current Stock       │
          └─────────┬───────────┘
                    │
                    ▼
          ┌─────────────────────┐
          │ Normalização        │
          │ e comparação        │
          └─────────┬───────────┘
                    │
               estoque mudou?
                  /     \
                não     sim
                │        │
                ▼        ▼
               fim   fruta desejada?
                         /     \
                       não     sim
                       │        │
                       ▼        ▼
                      fim   ┌──────────┐
                            │ Telegram │
                            └────┬─────┘
                                 │
                                 ▼
                                📱
```

---

## 6. Tecnologias

### Linguagem

**Python**

Motivos:

- Fácil desenvolvimento.
- Bom suporte a HTTP e parsing HTML.
- Código simples de manter.
- Adequado para um projeto pequeno.

### Fonte de dados

Preferência:

1. API MediaWiki/Fandom, caso forneça os dados necessários de forma estável.
2. HTML renderizado da página como fallback.

Evitar Selenium/Playwright inicialmente, pois seria desnecessariamente pesado.

### Parsing

Possíveis opções:

- `BeautifulSoup`
- Parsing da resposta da API MediaWiki
- Expressões/seletores específicos somente quando necessário

### Notificação

**Telegram Bot API**

Motivos:

- Gratuito.
- Push imediato no celular.
- Fácil integração.
- API simples.
- Permite evolução futura com comandos.

### Persistência

Para desenvolvimento local:

`state.json`

Para produção:

**Cloudflare KV**, caso a versão final seja hospedada em Cloudflare Workers.

---

## 7. Watchlist

A lista inicial poderá ser configurada diretamente no código.

Exemplo:

```python
WATCHLIST = {
    "Kitsune",
    "Dragon",
    "Leopard",
    "Dough",
    "T-Rex",
}
```

Posteriormente ela poderá ser configurada através do Telegram.

---

## 8. Estado da aplicação

O sistema deverá armazenar informações suficientes para evitar mensagens duplicadas.

Exemplo:

```json
{
  "last_stock": [
    "Rocket",
    "Smoke",
    "Kitsune"
  ],
  "notified": [
    "Kitsune"
  ],
  "last_check": "2026-08-22T16:00:00Z"
}
```

Possíveis campos:

- `last_stock`
- `last_revision_id`
- `notified`
- `last_check`
- `last_successful_check`

---

## 9. Estratégia de monitoramento

### Frequência inicial

Executar aproximadamente a cada:

**5 minutos**

Motivos:

- Baixo custo.
- Simples.
- Boa velocidade de detecção.
- Não gera carga exagerada na wiki.

### Otimização futura

Se necessário, consultar com maior frequência apenas próximo aos horários conhecidos de mudança do estoque.

Exemplo:

```text
Próximo da rotação:
consulta a cada 1 minuto

Fora da rotação:
consulta a cada 5–15 minutos
```

Não será prioridade no MVP.

---

## 10. Detecção de mudanças

Fluxo recomendado:

```text
consultar página
      │
      ▼
extrair stock
      │
      ▼
normalizar nomes
      │
      ▼
comparar com last_stock
      │
      ├── igual → encerrar
      │
      └── diferente
              │
              ▼
       identificar entradas
              │
              ▼
       verificar watchlist
```

Exemplo:

```text
Anterior:
Rocket
Smoke
Dark

Atual:
Rocket
Smoke
Kitsune
```

Resultado:

```text
Entrou:
Kitsune

Saiu:
Dark
```

---

## 11. Prevenção de notificações duplicadas

O sistema não deverá notificar a mesma fruta repetidamente enquanto ela continuar disponível.

Exemplo incorreto:

```text
16:00 Kitsune encontrada
16:05 Kitsune encontrada
16:10 Kitsune encontrada
16:15 Kitsune encontrada
...
```

Comportamento esperado:

```text
16:00 🚨 Kitsune encontrada
16:05 nenhuma mensagem
16:10 nenhuma mensagem
16:15 nenhuma mensagem
```

Uma nova notificação poderá ser enviada se:

1. Kitsune sair do estoque.
2. Em uma rotação futura, Kitsune aparecer novamente.

---

## 12. Telegram

### Configuração necessária

Criar um bot através do **BotFather** e obter:

```text
TELEGRAM_BOT_TOKEN
```

Também será necessário identificar:

```text
TELEGRAM_CHAT_ID
```

Esses valores nunca deverão ficar escritos diretamente em um repositório público.

Usar variáveis de ambiente ou secrets.

### Exemplo de mensagem

```text
🚨 BLOX FRUITS STOCK

🦊 Kitsune apareceu no estoque!

Estoque atual:
• Rocket
• Smoke
• Kitsune

Detectado automaticamente pelo Blox Fruits Stock Monitor.
```

---

## 13. Variáveis de ambiente

Exemplo:

```env
TELEGRAM_BOT_TOKEN=
TELEGRAM_CHAT_ID=
CHECK_INTERVAL=300
```

Possíveis configurações futuras:

```env
LOG_LEVEL=INFO
SOURCE_URL=
WATCHLIST=
```

---

## 14. Estrutura inicial do projeto

```text
blox-fruits-stock-monitor/
│
├── src/
│   ├── main.py
│   ├── stock_provider.py
│   ├── parser.py
│   ├── notifier.py
│   ├── state.py
│   └── config.py
│
├── tests/
│   ├── test_parser.py
│   └── test_stock_detection.py
│
├── .env.example
├── .gitignore
├── requirements.txt
├── README.md
└── state.json
```

Na versão Cloudflare, a estrutura poderá ser adaptada conforme o runtime utilizado.

---

## 15. Responsabilidades dos módulos

### `main.py`

Orquestra o fluxo principal:

```text
buscar estoque
→ comparar
→ detectar frutas
→ notificar
→ salvar estado
```

### `stock_provider.py`

Responsável por obter os dados da Fandom.

Deverá:

- Fazer requisição HTTP.
- Definir timeout.
- Tratar erros HTTP.
- Retornar o conteúdo para parsing.

### `parser.py`

Responsável por:

- Localizar Current Stock.
- Extrair nomes das frutas.
- Normalizar texto.
- Remover duplicatas.

### `notifier.py`

Responsável por:

- Comunicação com Telegram.
- Formatação da mensagem.
- Tratamento de falhas da API.

### `state.py`

Responsável por:

- Ler estado anterior.
- Salvar estoque atual.
- Controlar frutas já notificadas.

### `config.py`

Responsável por:

- Watchlist.
- Configurações.
- Variáveis de ambiente.

---

## 16. Tratamento de erros

O monitor não deverá parar definitivamente por causa de uma falha temporária.

Tratar:

- Timeout da Fandom.
- HTTP 429.
- HTTP 500.
- Mudanças temporárias de HTML.
- Fandom indisponível.
- Telegram indisponível.
- JSON inválido.
- Estado inexistente.
- Estado corrompido.

Exemplo:

```text
consulta falhou
      │
      ▼
registrar erro
      │
      ▼
encerrar execução atual
      │
      ▼
tentar novamente no próximo cron
```

---

## 17. Logs

Registrar pelo menos:

```text
INFO  monitor iniciado
INFO  estoque encontrado: [...]
INFO  estoque não mudou
INFO  novo estoque detectado
INFO  fruta desejada encontrada: Kitsune
INFO  alerta enviado
ERROR falha ao consultar Fandom
ERROR falha ao enviar Telegram
```

Nunca registrar:

- Token do Telegram.
- Credenciais.
- Secrets.

---

## 18. Hospedagem

### Opção escolhida para produção

**Cloudflare Workers + Cron Trigger + KV**

Fluxo:

```text
Cron Trigger
     │
     ▼
Worker
     │
     ├── consulta Fandom
     ├── lê KV
     ├── compara estoque
     ├── envia Telegram
     └── atualiza KV
```

### Benefícios

- Pode funcionar 24/7.
- Não depende do PC pessoal.
- Baixíssimo consumo.
- Persistência via KV.
- Boa margem dentro do free tier para este projeto.

### Alternativa

**GitHub Actions**

Útil principalmente durante testes ou como implementação inicial.

---

## 19. Segurança

Secrets obrigatórios:

```text
TELEGRAM_BOT_TOKEN
TELEGRAM_CHAT_ID
```

Boas práticas:

- Não colocar secrets no Git.
- Usar `.env` apenas localmente.
- Adicionar `.env` ao `.gitignore`.
- Usar Cloudflare Secrets em produção.
- Não exibir tokens nos logs.
- Se um token for exposto, revogá-lo imediatamente.

---

## 20. Testes

### Testes do parser

Garantir que o parser consiga:

- Encontrar Current Stock.
- Extrair todas as frutas.
- Ignorar outros blocos da página.
- Funcionar quando houver uma única fruta.
- Funcionar quando houver várias frutas.

### Testes de comparação

Exemplo:

```text
Anterior:
Rocket, Smoke

Atual:
Rocket, Smoke, Kitsune
```

Resultado esperado:

```text
added = Kitsune
removed = nenhum
```

### Testes da watchlist

```text
stock:
Rocket, Smoke, Kitsune

watchlist:
Dragon, Kitsune

resultado:
Kitsune
```

### Teste de duplicidade

Executar duas vezes com o mesmo estoque.

Resultado esperado:

```text
primeira execução:
1 mensagem

segunda execução:
0 mensagens
```

---

# 21. Roadmap

## Fase 1 — Validação da fonte

- [ ] Investigar a API MediaWiki/Fandom.
- [ ] Obter a página programaticamente.
- [ ] Identificar exatamente onde Current Stock está no conteúdo.
- [ ] Criar um parser experimental.
- [ ] Confirmar que as frutas extraídas correspondem à página.

### Critério de aceite

O script imprime corretamente no terminal o estoque atual.

---

## Fase 2 — Monitor local

- [ ] Criar estrutura inicial do projeto.
- [ ] Implementar `stock_provider.py`.
- [ ] Implementar `parser.py`.
- [ ] Implementar comparação de estoque.
- [ ] Criar `state.json`.
- [ ] Detectar entrada e saída de frutas.
- [ ] Criar watchlist.

### Critério de aceite

Ao alterar artificialmente o estoque de teste, o sistema identifica corretamente quais frutas entraram e saíram.

---

## Fase 3 — Telegram

- [ ] Criar Telegram Bot.
- [ ] Obter Bot Token.
- [ ] Identificar Chat ID.
- [ ] Criar `notifier.py`.
- [ ] Enviar mensagem de teste.
- [ ] Integrar alerta à watchlist.
- [ ] Testar prevenção de duplicidade.

### Critério de aceite

Quando uma fruta monitorada aparece, uma única notificação chega ao celular.

---

## Fase 4 — Robustez

- [ ] Adicionar timeouts.
- [ ] Adicionar tratamento de erros HTTP.
- [ ] Adicionar logs.
- [ ] Adicionar retries quando adequado.
- [ ] Validar respostas inesperadas.
- [ ] Criar testes automatizados do parser.

### Critério de aceite

Uma falha temporária da Fandom ou Telegram não quebra permanentemente o monitor.

---

## Fase 5 — Deploy

- [ ] Criar projeto no Cloudflare Workers.
- [ ] Adaptar o código para o runtime.
- [ ] Criar KV namespace.
- [ ] Configurar secrets.
- [ ] Criar Cron Trigger.
- [ ] Testar execução manual.
- [ ] Testar execução automática.
- [ ] Confirmar persistência do estado.

### Critério de aceite

O monitor funciona sozinho sem nenhum computador local ligado.

---

## Fase 6 — Monitoramento em produção

- [ ] Observar logs das primeiras rotações.
- [ ] Validar que a Fandom está sendo atualizada corretamente.
- [ ] Conferir falsos positivos.
- [ ] Conferir notificações duplicadas.
- [ ] Ajustar frequência de consulta se necessário.

### Critério de aceite

O sistema passa por várias rotações do estoque sem intervenção manual.

---

# 22. Possíveis evoluções

## Comandos no Telegram

Adicionar comandos como:

```text
/stock
```

Retorna estoque atual.

```text
/watch Kitsune
```

Adiciona fruta à watchlist.

```text
/unwatch Kitsune
```

Remove fruta.

```text
/watchlist
```

Mostra frutas monitoradas.

```text
/status
```

Mostra status do monitor.

---

## Histórico

Registrar:

```text
fruta
data/hora
rotação
```

Isso permitiria estatísticas como:

```text
Kitsune apareceu 4 vezes nos últimos 30 dias.
Dragon apareceu 2 vezes.
```

---

## Alertas por categoria

Exemplo:

```text
Alertar qualquer fruta Mythical.
```

ou:

```text
Alertar frutas acima de determinado valor.
```

---

## Painel web

Uma futura interface poderia mostrar:

```text
Current Stock

🟢 Rocket
🟢 Smoke
🟣 Kitsune

Última atualização:
16:02

Próxima verificação:
16:07
```

---

## Vários usuários

No futuro o sistema poderá armazenar:

```text
usuário A
watchlist: Kitsune, Dragon

usuário B
watchlist: Dough, Leopard
```

Cada pessoa receberia apenas seus próprios alertas.

---

# 23. Riscos conhecidos

## Wiki atrasada

A Fandom é atualizada pela comunidade e pode existir atraso entre a mudança no jogo e a atualização da página.

### Mitigação

No futuro, avaliar outras fontes ou combinar múltiplas fontes.

---

## Mudança no HTML

A estrutura da página pode mudar.

### Mitigação

- Preferir API MediaWiki quando possível.
- Manter parser isolado.
- Criar testes.
- Detectar quando o parser retorna estoque vazio inesperadamente.

---

## Bloqueio/rate limiting

Muitas requisições podem gerar limitação.

### Mitigação

- Consultar em intervalos razoáveis.
- Usar cache/revision ID.
- Evitar browser automation.
- Definir User-Agent apropriado.

---

## Notificação duplicada

Pode acontecer caso o estado seja perdido.

### Mitigação

Usar armazenamento persistente e associar alertas à rotação ou estoque detectado.

---

# 24. Definição de pronto do MVP

O MVP será considerado concluído quando:

- [ ] A aplicação consulta automaticamente a Fandom.
- [ ] O Current Stock é extraído corretamente.
- [ ] A watchlist pode ser configurada.
- [ ] O sistema detecta quando uma fruta desejada aparece.
- [ ] Uma notificação chega no Telegram.
- [ ] A mesma fruta não gera notificações repetidas na mesma rotação.
- [ ] O estado sobrevive entre execuções.
- [ ] Erros temporários não derrubam permanentemente o sistema.
- [ ] O monitor está hospedado gratuitamente.
- [ ] O sistema funciona sem o computador pessoal ligado.

---

# 25. Ordem recomendada de implementação

```text
1. Testar acesso à Fandom
        ↓
2. Extrair Current Stock
        ↓
3. Criar comparação de estoque
        ↓
4. Criar state.json
        ↓
5. Criar watchlist
        ↓
6. Criar Telegram Bot
        ↓
7. Enviar alerta
        ↓
8. Evitar duplicidade
        ↓
9. Adicionar tratamento de erros
        ↓
10. Criar testes
        ↓
11. Migrar para Cloudflare
        ↓
12. Configurar Cron + KV
        ↓
13. Monitorar produção
```

---

# 26. Próximo passo

Começar pela **Fase 1 — Validação da fonte**.

A primeira implementação deverá responder apenas a uma pergunta:

> **Conseguimos obter programaticamente e de forma confiável a lista exata de frutas exibida em Current Stock na Blox Fruits Fandom?**

Depois disso, o restante do projeto será construído sobre essa interface.
