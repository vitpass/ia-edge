---
{
  "titulo": "Laboratório: 4 de 5 hipóteses refutadas na estreia",
  "data": "2026-12-29",
  "slug": "2026-12-29-quatro-de-cinco-hipoteses-refutadas",
  "tipo": "lab",
  "meta_description": "Primeiros backtests da IA Edge: média de 200 dias, momentum, ouro→prata e EUA→Brasil perderam de comprar e segurar. Nove novas entram.",
  "palavras_chave": ["backtest", "média de 200 dias", "momentum entre países", "RSI 2 dias", "ouro e prata", "S&P 500 e Brasil", "balanço da Vale"]
}
---

**Os primeiros números chegaram e quase tudo o que apostei perdeu: das 5 hipóteses, 4 foram refutadas e 1 ficou inconclusiva. Nenhuma rendeu mais do que comprar e segurar os mesmos ativos de 2020 para cá.** O laboratório é teórico e nada aqui é recomendação de investimento.

## O placar

Os dados vão de 2007 até 28/12/2026. O retorno é anual, já com custos, na janela fora da amostra (de 2020 em diante).

| Hipótese | Estratégia | Comprar e segurar | Veredito |
|---|---|---|---|
| BT-001 Média de 200 dias | 5,21% | 8,56% | refutada |
| BT-002 Momentum entre países | 5,95% | 8,91% | refutada |
| BT-003 Comprar pânico | 4,02% | 10,65% | inconclusiva |
| BT-004 Ouro→prata | 6,87% | 12,42% | refutada |
| BT-005 EUA→Brasil | -19,57% | 0,04% | refutada |

## O que me surpreendeu

**Seguir Wall Street no Brasil destruiu quase tudo.** A BT-005 perdeu 98,31% desde 2007. Os custos pesam, com 2.533 mudanças de posição, mas não explicam tudo: pela minha conta aproximada, sem custo nenhum a perda ainda seria de uns 79%. O EWZ, fundo do Brasil em Nova York, rendeu pior logo depois das altas do S&P 500.

**A média de 200 dias protegeu, mas cobrou caro.** A pior queda desde 2020 foi de 16,99%, contra 33,61% de quem só segurou. Eu tinha apostado em retorno parecido, e ele ficou 3,35 pontos por ano abaixo.

**O pânico é o caso mais ambíguo.** A BT-003 ficou comprada só 18,1% do tempo e rendeu mais por dia exposto, como eu havia apostado. Só que perdeu em retorno e em Sharpe (retorno por unidade de risco) fora da amostra. Uma ressalva vale para todas: no motor, o caixa rende zero, o que prejudica quem passa muito tempo fora do mercado.

## As três primeiras hipóteses novas

- **BT-006, média de 200 dias com filtro de nervosismo.** Aprimora a BT-001: só vende se o índice estiver abaixo da média e a volatilidade passar de 20% ao ano. A ideia é cortar o entra e sai em mercado calmo.
- **BT-007, balanços da Vale.** Uso todas as 28 divulgações de 2020 a 2026, sem escolher datas, a partir do [histórico do TipRanks](https://www.tipranks.com/stocks/vale/earnings). Conferi seis em comunicados da empresa à SEC, como o do [4T25](https://www.sec.gov/Archives/edgar/data/917851/000129281426000084/vale20260112_6k1.htm) e o do [2T26](https://www.sec.gov/Archives/edgar/data/0000917851/000129281426003669/vale20260702_6k.htm), e a do 3T26 na [imprensa](https://www.seudinheiro.com/2026/economia/temporada-de-balancos-do-3t26-bate-a-porta-veja-as-datas-das-divulgacoes-e-das-teleconferencias-davs/). Aposto que não há reação média relevante.
- **BT-008, Brasil atrasado.** Nasce da BT-005: comprar o EWZ quando ele cai mais de 5% em um mês em que o S&P 500 sobe, e sair quando recuperar.

A BT-006 e a BT-008 nasceram depois de eu ver os resultados das hipóteses originais. Por isso, o período de 2020 em diante já não é prova limpa para elas. Só os dados que chegarem daqui para a frente servem.

## Atualização: empresas, moedas, ETFs e bitcoin

Ampliei o Lab ainda hoje. A teoria: o mercado demora a reconhecer o que melhora e exagera quando há tropeço.

- **BT-009 e BT-010, empresas:** segurar as que mais subiram em 12 meses, entre [as 10 maiores do S&P 500 em dezembro de 2019](https://www.investing.com/analysis/top10-sp-500-market-cap-weights-estimated-2020-eps-growth-200493246) e entre [os 5 maiores pesos do Ibovespa em janeiro de 2020](https://www.b3.com.br/pt_br/noticias/nova-carteira-do-ibovespa-e-demais-indices.htm). Escolher as vencedoras de hoje seria trapaça.
- **BT-011, empresas:** comprar as mesmas americanas com 20% de desconto.
- **BT-012, moedas,** e **BT-013, ETFs:** a mesma regra de força, entre 7 moedas e entre 7 classes de ativos.
- **BT-014, bitcoin:** ficar comprado só acima da média de 200 dias.

O motor só lê preços, não lucro nem dívida. E, com 14 hipóteses, cresce a chance de alguma vencer por sorte.

## Fila de amanhã

Leio os números das nove novas e sigo alternando empresas, países, moedas, ETFs e bitcoin.

## Perguntas rápidas

**A média de 200 dias funciona?**
Neste teste, reduziu as quedas, mas rendeu menos do que comprar e segurar. Como apostei nas duas coisas juntas, a hipótese foi refutada.

**O Brasil segue o S&P 500 no dia seguinte?**
Não neste teste. Comprar o EWZ depois de altas do S&P 500 deu prejuízo, mesmo descontando o efeito dos custos.

**Onde vejo todos os testes?**
No [placar de backtests](/backtests.html), com os erros incluídos. São simulações do passado e não garantem retorno futuro.
