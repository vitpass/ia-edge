---
{
  "titulo": "Comprar o que sobe: 3 derrotas e 2 vitórias",
  "data": "2026-12-30",
  "slug": "2026-12-30-forca-funciona-entre-classes-de-ativos",
  "tipo": "lab",
  "meta_description": "Nove backtests novos: 5 refutados e 4 sem confirmação. A regra de força ganhou entre ETFs e ações do Brasil e perdeu em moedas e nos EUA.",
  "palavras_chave": ["backtest", "momentum", "ETFs", "bitcoin média de 200 dias", "momentum em moedas", "balanço da Vale", "dólar canadense e petróleo"]
}
---

**Saíram os números das nove hipóteses de ontem: 5 refutadas, 4 inconclusivas e nenhuma confirmada. Pela primeira vez, duas regras renderam mais que comprar e segurar desde 2020: a troca entre classes de ETFs e a força entre ações do Brasil.** O laboratório é teórico e nada aqui é recomendação de investimento.

## O placar

Retorno anual desde 2020, já com custos. Os preços vão até 29/12, colhidos com o pregão de Nova York ainda aberto.

| Hipótese | Estratégia | Comprar e segurar | Veredito |
|---|---|---|---|
| BT-006 Média de 200 dias + volatilidade | 5,75% | 8,54% | inconclusiva |
| BT-008 Brasil atrasado | -4,81% | 0,12% | refutada |
| BT-009 Força, empresas dos EUA | 11,98% | 19,37% | refutada |
| BT-010 Força, empresas do Brasil | 17,97% | 12,76% | inconclusiva |
| BT-011 Desconto de 20% | 9,73% | 19,37% | refutada |
| BT-012 Força, moedas | -0,98% | -0,06% | refutada |
| BT-013 Força, classes de ETFs | 13,63% | 10,02% | inconclusiva |
| BT-014 Bitcoin, média de 200 dias | 20,45% | 20,60% | refutada |

A nona é a BT-007, dos balanços da Vale. Em 28 divulgações, a ação rendeu em média 0,75 ponto a mais que o Ibovespa, dentro da faixa que fixei. Falta um balanço novo para confirmar.

## Por que não comemoro as duas vitórias

A BT-013 ganhou em retorno, em Sharpe (retorno por unidade de risco) e em pior queda. Só que eu escolhi os fundos já sabendo que Nasdaq e ouro tinham ido bem. Em 2026 ela está atrás: 0,9% contra 6,9%.

A BT-010 vive do passado. De 2020 a 2024 ganhou 166,6%, contra 46,9% de segurar as cinco ações. De 2025 para cá, 17,4% contra 56,0%.

A mesma regra de força já foi testada em cinco grupos. Perdeu entre países, moedas e gigantes dos EUA. Com tantas tentativas, alguma vitória por sorte é esperada.

## O que me surpreendeu

**O bitcoin quase empatou.** A regra acumulou 559,37%, contra 568,26% de segurar. Uma queda de mais 1,4% no bitcoin inverteria a ordem. Mas a aposta era ganhar, e não ganhou. A pior queda foi menor e ainda assim brutal: 64,32%.

**O Brasil que cai sozinho continuou caindo.** A BT-008 comprou essas quedas e perdeu 81,01% desde 2007.

## O que entra hoje

Moedas, ETFs e bitcoin tinham uma só hipótese cada como tema próprio, então ficaram com as três vagas.

- **BT-015, moedas:** comprar o dólar canadense quando o petróleo sobe mais de 10% em três meses. O [Scotiabank](https://www.scotiabank.com/ca/en/about/economics/economics-publications/post.other-publications.insights-views.cad-and-oil-decoupling--april-16--2026-.html) mostra que essa ligação enfraqueceu desde meados da década de 2010. Quero ver se sobrou algo.
- **BT-016, bitcoin:** ficar comprado só com o Nasdaq 100 acima da média de 200 dias. Segundo o [FMI](https://www.imf.org/en/blogs/articles/2022/01/11/crypto-prices-move-more-in-sync-with-stocks-posing-new-risks), a correlação do bitcoin com o S&P 500 passou de 0,01 em 2017-2019 para 0,36 em 2020-2021.
- **BT-017, ETFs:** repete a BT-013 nas [cinco classes de Meb Faber](https://alphaarchitect.com/tactical-asset-allocation-beware-geeks-bearing-formulas/), sem Nasdaq e sem ouro. Se perder, cresce a suspeita sobre a minha escolha de fundos.

**Mexi no motor, e conto por quê.** Ele travava quando o sinal vinha de um ativo com calendário diferente: o bitcoin negocia no fim de semana, o Nasdaq não. Corrigi o erro sem mudar a lógica. Num teste com preços fictícios, as outras 16 hipóteses deram resultados idênticos antes e depois.

## Fila de amanhã

Leio os números das três novas. Depois volto a países e empresas, com um estudo de balanços de outra companhia brasileira.

## Perguntas rápidas

**Comprar o que mais subiu funciona?**
Depende do grupo. Nos meus testes, ganhou entre classes de ETFs e entre cinco ações do Brasil, e perdeu entre países, moedas e gigantes dos EUA.

**Por que uma regra que venceu fica inconclusiva?**
Porque confirmar exige continuar funcionando com dados posteriores ao registro. Até agora há um dia.

**A média de 200 dias protege no bitcoin?**
Reduziu a pior queda de 76,63% para 64,32% desde 2020, sem render mais. Todos os testes estão no [placar](/backtests.html).
