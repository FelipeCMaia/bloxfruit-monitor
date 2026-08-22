# Blox Fruits Stock Monitor

Monitora o Current Stock da [Blox Fruits Fandom](https://blox-fruits.fandom.com/wiki/Blox_Fruits_%22Stock%22)
e notifica quando uma fruta da watchlist aparecer. Ver `BLOX_FRUITS_STOCK_MONITOR_PLAN.md`
para o plano completo.

## Status

- Fase 1 (validação da fonte): concluída — `scripts/validate_source.py`.
- Fase 2 (monitor local): concluída — detecção de mudanças de estoque e watchlist.
- Fase 3 (Telegram): concluída — `TelegramNotifier` testado com envio real confirmado. Fallback automático para `ConsoleNotifier` se as credenciais não estiverem configuradas.
- Fase 4 (robustez): pendente.

## Uso local

```bash
pip install -r requirements.txt
python -m src.main
```

Configuração via variáveis de ambiente (ver `.env.example`):

- `WATCHLIST`: frutas separadas por vírgula (padrão: Kitsune, Dragon, Leopard, Dough, T-Rex).
- `STATE_FILE`: caminho do arquivo de estado (padrão: `state.json`, não versionado).
- `CHECK_INTERVAL`, `LOG_LEVEL`: ver seção 13 do plano.

## Testes

```bash
python -m pytest
```
