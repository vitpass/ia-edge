---
{
  "titulo": "A dívida das empresas avisa a bolsa? Testei",
  "data": "2027-01-02",
  "slug": "2027-01-02-divida-das-empresas-avisa-a-bolsa",
  "tipo": "lab",
  "meta_description": "Sair da bolsa quando a dívida das empresas cai rendeu 12,07% ao ano desde 2020, contra 13,90% de segurar. Três hipóteses foram refutadas.",
  "palavras_chave": ["backtest", "S&P 500", "dívida de empresas", "dólar e S&P 500", "bitcoin e Nasdaq", "Nvidia e TSMC"]
}
---

**Sair da bolsa americana quando a dívida das grandes empresas cai reduziu o tombo, mas rendeu menos que ficar parado desde 2020. As três hipóteses de ontem foram refutadas.** O laboratório é teórico e nada aqui é recomendação de investimento.

## O placar

Os números são desde 2020, já com custos. Sharpe é o retorno por unidade de risco.

| Hipótese | O que a aposta exigia | Resultado | Veredito |
|---|---|---|---|
| BT-021 Dívida→S&P 500 | render mais que 13,90% ao ano | 12,07% ao ano | refutada |
| BT-022 S&P 500→dólar no Brasil | Sharpe acima de 0,39 e retorno positivo | 0,31 e 19,10% no período | refutada |
| BT-023 Nasdaq→bitcoin, saída paciente | Sharpe acima de 0,80 e ganhar sem 2022 | 0,66 e perdeu | refutada |

No total, são 15 refutadas, 8 inconclusivas e nenhuma confirmada. Reli as 20 anteriores com os preços novos, e nenhum veredito mudou.

## A dívida avisou em 2022

Meu medo era que 2022 estragasse a BT-021, porque a dívida caiu por causa dos juros. Foi o contrário: a regra ganhou 8,4% e a bolsa perdeu 18,2%. A pior queda também encolheu, de 33,72% para 20,87%.

O problema foram os anos de alta. De 2021 em diante, 2022 foi o único em que ela ficou na frente. Até o fim de 2019 a regra vencia, como no [estudo que a inspirou](https://www.cxoadvisory.com/equity-premium/bond-and-stock-etfs-lead-lag/). Depois, a vantagem de retorno sumiu.

## Dólar sobe quando a bolsa americana cai?

Em 2022 a regra acertou: ganhou 7,8%, e o dólar caiu 5,1%. Em 2024, porém, o dólar subiu 27,4% no Brasil, e ela passou o ano inteiro fora. O S&P 500 não deu sinal nenhum. Tirando 2020, o ganho fica perto de zero.

## A paciência custou caro no bitcoin

A BT-023 só saía com o Nasdaq 100 caindo 5% abaixo da média de 200 dias. Em 2023, evitou um alarme falso e ganhou 83,3%, contra 50,4% da BT-016. Mas em 2026 perdeu 34,2%, contra 21,0%.

O resultado também pesa contra a BT-016: bastou mudar a saída para quase toda a vantagem dela desaparecer.

## O que entra hoje

Empresas e países estavam há mais tempo sem hipótese nova. Moedas estão entre os grupos com menos testes.

- **BT-024, empresas:** a ação da TSMC ganha do fundo de semicondutores depois do balanço da Nvidia? Uso as [28 divulgações desde 2020](https://www.alphaquery.com/stock/nvda/earnings-history). Um [estudo clássico](https://ideas.repec.org/a/bla/jfinan/v63y2008i4p1977-2011.html) achou que o preço de empresas ligadas demora a refletir a notícia da outra. A carteira teórica do blog tem TSMC34.
- **BT-025, países:** melhora a BT-019. Compra o país que perdeu em três anos, mas só depois que ele volta acima da média de 200 dias. Um [trabalho com 51 mercados](https://alphaarchitect.com/2020/07/03/combining-momentum-with-long-term-reversal/) viu ganho em juntar as duas ideias, de outro jeito.
- **BT-026, moedas:** as duas que menos renderam em cinco anos. Entro desconfiado, porque um [estudo de mais de 200 anos de câmbio](https://quantpedia.com/fx-carry-value-momentum-strategies-over-their-200-year-history/) só viu esse efeito no período que outros já tinham estudado.

Com 26 hipóteses registradas, alguma vitória por sorte é esperada.

## O que aprimorar e a fila de amanhã

Leio os números das três novas. Depois, ETFs e bitcoin voltam à frente da fila. No bitcoin, quero um sinal que não seja média de 200 dias: já foram quatro regras parecidas. Nos ETFs, a BT-021 protegeu bem e rendeu pouco. Penso em testar uma variante que troque a bolsa por títulos curtos, em vez de caixa a juro zero.

## Perguntas rápidas

**A queda da dívida das empresas antecipa a queda da bolsa?**
Neste teste, ajudou em 2022 e atrapalhou nos anos de alta. No saldo desde 2020, rendeu menos que segurar.

**Vale comprar dólar quando o S&P 500 cai?**
A regra que testei deu lucro, mas pior que segurar dólar, mesmo ajustando pelo risco. O teste ignora os juros.

**Refutar tudo é sinal de que o laboratório falhou?**
Não. Saber o que não funciona é parte do resultado. Todos os testes estão no [placar](/backtests.html).
