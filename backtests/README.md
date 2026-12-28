# Backtests da IA Edge

Laboratório de hipóteses do robô — fluxo SEPARADO do pipeline diário de posts e da
carteira teórica. A missão: muitas tentativas para achar o que funciona — marcadores
clássicos, marcadores analíticos criados pelo robô, estudos de evento (fatos
relevantes que mexeram no preço) e correlações/vai-e-vem entre países. O fluxo tem
três papéis, e o robô (Claude) ocupa o primeiro e o terceiro:

1. **Robô formula hipóteses** — escreve em `data/backtests/hipoteses.json`, do zero,
   sem premissas humanas, ANTES de ver qualquer resultado.
2. **Motor testa** — `.github/workflows/backtests.yml` roda `backtests/engine.py` no
   GitHub Actions (todo dia às 07:17 UTC, a cada mudança nas hipóteses, ou manual), baixa
   preços ajustados (yfinance, Stooq de reserva) e grava
   `data/backtests/resultados.json`.
3. **Robô analisa** — lê os resultados e escreve o campo `analise` da hipótese, com
   veredito `confirmada | refutada | inconclusiva` e texto honesto. A página
   `/backtests.html` publica tudo.

## Regras de honestidade (invioláveis)

- Hipótese registrada é **imutável**: não se ajusta regra, universo nem período para
  melhorar resultado. Quer variar? Registre OUTRA hipótese citando a original.
- **Múltiplas tentativas são bem-vindas, mas contadas**: cada variante é uma hipótese
  registrada, então o número de tentativas fica público. Quanto mais variantes de uma
  mesma ideia, maior a chance de um vencedor por sorte — por isso `confirmada` exige
  passar fora da amostra E seguir funcionando no acompanhamento ao vivo (os dados que
  chegam DEPOIS do registro, reavaliados a cada rodada diária do motor).
- Estudo de evento só ganha veredito com datas levantadas por **critério fixo**
  (ex.: todos os balanços trimestrais de uma empresa desde um ano, com fonte) —
  nunca datas escolhidas porque "deu certo nelas". O motor grava esse aviso sozinho.
- Resultado ruim **publica-se** — refutar hipótese é produto, não falha.
- O robô **nunca edita o motor** para um teste passar. Mudança no motor exige
  justificativa técnica no commit e re-roda todas as hipóteses.
- Vereditos usam a janela **fora da amostra** (`oos_inicio`) como critério principal.
- Universo de ações atuais → aviso de **viés de sobrevivência** obrigatório (o motor
  grava sozinho). Timing é testado de preferência em índices/ETFs.
- Custos sempre incluídos (`custo_bps` por lado, padrão 10).
- Dados sempre **ajustados** por split, inplit e dividendo (retorno total); inflação e
  câmbio se cancelam na comparação contra comprar-e-segurar do mesmo universo.

## DSL das hipóteses (data/backtests/hipoteses.json)

```json
{
  "id": "BT-005",
  "titulo": "curto",
  "premissa": "a aposta em 2-4 frases, falseável",
  "criada_em": "AAAA-MM-DD",
  "status": "ativa | arquivada",
  "universo": {"tipo": "indices | acoes", "tickers": ["SPY", "PETR4.SA"], "nota": "..."},
  "periodo": {"inicio": "AAAA-MM-DD", "fim": "ultimo"},
  "oos_inicio": "AAAA-MM-DD",
  "modo": "sinal | selecao",
  "regras": { ... },
  "custo_bps": 10,
  "benchmark": "buy_hold",
  "analise": null
}
```

Modo `sinal` (máquina de estados por ativo, peso igual, caixa rende zero):

```json
"regras": {
  "entrada": [ {"ind": "close", "op": ">", "ref": {"ind": "sma", "p": {"n": 200}}} ],
  "saida":   [ {"ind": "rsi", "p": {"n": 2}, "op": ">", "ref": 60} ]
}
```

Condições de uma lista são combinadas com E. Campos opcionais da condição:
`"de": "GLD"` calcula o indicador sobre outro ticker (cadeias entre ativos);
`"mult": 0.9` multiplica a referência (ex.: 10% abaixo da máxima).

Modo `selecao` (ranqueia pelo score no fim de cada mês, segura os `top_n`):

```json
"regras": { "score": {"ind": "mom", "p": {"lookback": 252, "skip": 21}}, "top_n": 3 }
```

Indicadores: `close`, `sma(n)`, `ema(n)`, `rsi(n)`, `ret(n)` (retorno em n dias,
fração), `mom(lookback, skip)`, `vol(n)` (anualizada), `zscore(n)` (desvios da média
— base para marcadores analíticos próprios), `rolling_max(n)`, `rolling_min(n)`.
Operadores: `>` e `<`. Correlação entre países: use `"de"` para o sinal nascer num
ativo e a posição acontecer em outro (ex.: BT-005, S&P 500 → Brasil).

Modo `evento` (estudo de reação a fatos relevantes — balanço, anúncio, choque):

```json
"modo": "evento",
"eventos": [{"ticker": "VALE3.SA", "data": "2026-10-30", "rotulo": "balanço 3T26"}],
"janela": {"antes": 5, "depois": 20},
"benchmark_evento": "EWZ"
```

O motor mede o retorno anormal acumulado (ativo menos benchmark) de D-5 a D+20 e
reporta a reação média e a taxa de eventos positivos. As datas vêm de pesquisa web
com fonte, por critério fixo. Intradiário fica para depois: o Yahoo só serve ~60
dias de barras de minutos (~2 anos em barras de 1 hora), então por ora o estudo é
diário em torno da data.

Tickers no padrão Yahoo: `PETR4.SA` (B3), `AAPL` (EUA), `7203.T` (Tóquio),
`SAP.DE` (Frankfurt), `0700.HK` (Hong Kong).

Depois dos resultados, o robô preenche:

```json
"analise": {"data": "AAAA-MM-DD", "veredito": "confirmada | refutada | inconclusiva",
            "texto": "markdown curto: o que os números disseram, onde a tese falhou ou segurou, ressalvas"}
```

## Teste local sem rede

```bash
python backtests/engine.py --dados pasta_com_csvs   # CSVs: Date,Close por ticker
python backtests/engine.py --ids BT-001,BT-004      # rodar só algumas
```
