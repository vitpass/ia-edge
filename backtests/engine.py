# -*- coding: utf-8 -*-
"""Motor de backtest da IA Edge.

Lê data/backtests/hipoteses.json (hipóteses formuladas pelo robô em DSL JSON),
baixa preços TOTALMENTE AJUSTADOS (splits, inplits e dividendos) via yfinance,
com Stooq como reserva, roda cada hipótese ativa e grava
data/backtests/resultados.json.

Regras fixas do motor (não mudam para agradar resultado):
- Preço ajustado = retorno total. Nada de série nominal sem ajuste.
- Sinal calculado no fechamento de D vale para a posição a partir de D+1
  (sem olhar o futuro).
- Custo de transação cobrado a cada mudança de posição (custo_bps por lado).
- Todo teste reporta período completo E janela out-of-sample (oos_inicio).
- Universo tipo "acoes" carrega aviso de viés de sobrevivência no resultado.
- Benchmark padrão: comprar-e-segurar do MESMO universo, peso igual —
  comparar com o próprio universo cancela inflação e câmbio.

Roda no GitHub Actions (rede livre). Uso local: python backtests/engine.py
[--dados PASTA_CSV] para testar com CSVs locais (colunas: Date,Close).
"""
from __future__ import annotations

import argparse
import datetime as dt
import io
import json
import math
import sys
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
ARQ_HIPOTESES = RAIZ / "data" / "backtests" / "hipoteses.json"
ARQ_RESULTADOS = RAIZ / "data" / "backtests" / "resultados.json"

DIAS_ANO = 252


# ---------------------------------------------------------------- dados
def _stooq_simbolo(ticker: str) -> str | None:
    """Mapeia ticker estilo Yahoo para o Stooq. Cobertura parcial."""
    t = ticker.upper()
    if t.endswith(".SA"):
        return None  # B3 não é confiável no Stooq
    if "." not in t and "-" not in t:
        return t.lower() + ".us"
    return None


def _baixar_stooq(ticker: str, inicio: str) -> pd.Series | None:
    simbolo = _stooq_simbolo(ticker)
    if not simbolo:
        return None
    url = (f"https://stooq.com/q/d/l/?s={simbolo}&i=d"
           f"&d1={inicio.replace('-', '')}&d2={dt.date.today():%Y%m%d}")
    try:
        with urllib.request.urlopen(url, timeout=30) as resp:
            texto = resp.read().decode("utf-8", "replace")
        df = pd.read_csv(io.StringIO(texto), parse_dates=["Date"])
        if df.empty or "Close" not in df:
            return None
        s = df.set_index("Date")["Close"].astype(float).dropna()
        s.name = ticker
        return s if len(s) > 100 else None
    except Exception as e:  # noqa: BLE001
        print(f"[dados] stooq falhou para {ticker}: {e}")
        return None


def baixar_precos(tickers: list[str], inicio: str,
                  pasta_local: Path | None = None) -> tuple[pd.DataFrame, list, str]:
    """Fecha ajustado por ticker. Retorna (df, tickers_falha, fonte)."""
    if pasta_local:  # modo teste, sem rede
        series, falhas = [], []
        for t in tickers:
            arq = pasta_local / f"{t}.csv"
            if arq.exists():
                df = pd.read_csv(arq, parse_dates=["Date"]).set_index("Date")
                s = df["Close"].astype(float)
                s.name = t
                series.append(s)
            else:
                falhas.append(t)
        return pd.concat(series, axis=1).sort_index(), falhas, "csv-local"

    import yfinance as yf  # import tardio: só no CI

    bruto = yf.download(tickers, start=inicio, auto_adjust=True,
                        progress=False, group_by="ticker", threads=False)
    series, falhas = [], []
    for t in tickers:
        s = None
        try:
            # yfinance atual devolve colunas (ticker, campo) mesmo com 1 ticker
            col = (bruto[t]["Close"] if isinstance(bruto.columns, pd.MultiIndex)
                   else bruto["Close"])
            s = col.dropna()
        except Exception:  # noqa: BLE001
            s = None
        if s is None or len(s) < 100:
            s = _baixar_stooq(t, inicio)
        if s is None or len(s) < 100:
            falhas.append(t)
        else:
            s.name = t
            series.append(s)
    if not series:
        raise RuntimeError("nenhum ticker com dados")
    df = pd.concat(series, axis=1).sort_index()
    df.index = pd.to_datetime(df.index).tz_localize(None)
    return df, falhas, "yfinance+stooq"


# ---------------------------------------------------------- indicadores
def _rsi(close: pd.Series, n: int) -> pd.Series:
    delta = close.diff()
    ganho = delta.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
    perda = (-delta.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    rs = ganho / perda.replace(0, np.nan)
    return (100 - 100 / (1 + rs)).fillna(50.0)


def indicador(nome: str, close: pd.Series, p: dict) -> pd.Series:
    p = p or {}
    if nome == "close":
        return close
    if nome == "sma":
        return close.rolling(int(p["n"])).mean()
    if nome == "ema":
        return close.ewm(span=int(p["n"]), adjust=False).mean()
    if nome == "rsi":
        return _rsi(close, int(p["n"]))
    if nome == "ret":  # retorno acumulado em n dias (fração: 0.10 = 10%)
        return close.pct_change(int(p["n"]))
    if nome == "mom":  # momentum clássico: lookback até skip dias atrás
        lb, skip = int(p["lookback"]), int(p.get("skip", 0))
        return close.shift(skip) / close.shift(lb) - 1
    if nome == "vol":  # vol anualizada em n dias (fração)
        return close.pct_change().rolling(int(p["n"])).std() * math.sqrt(DIAS_ANO)
    if nome == "zscore":  # desvios da média de n dias (marcador analítico)
        med = close.rolling(int(p["n"])).mean()
        dp = close.rolling(int(p["n"])).std()
        return (close - med) / dp.replace(0, np.nan)
    if nome == "rolling_max":
        return close.rolling(int(p["n"])).max()
    if nome == "rolling_min":
        return close.rolling(int(p["n"])).min()
    raise ValueError(f"indicador desconhecido: {nome}")


def avaliar_condicao(cond: dict, ticker: str, precos: pd.DataFrame) -> pd.Series:
    """Série booleana da condição para um ticker. cond:
    {"ind": "sma", "p": {"n": 50}, "op": ">", "ref": 100 | {"ind": ...},
     "de": "GLD" (opcional: calcula o lado esquerdo sobre outro ticker),
     "mult": 0.9 (opcional, multiplica a referência)}"""
    base = cond.get("de", ticker)
    if base not in precos.columns:
        raise ValueError(f"ticker {base} sem dados para condição")
    esq = indicador(cond["ind"], precos[base].dropna(), cond.get("p"))
    ref = cond["ref"]
    if isinstance(ref, dict):
        base_ref = ref.get("de", base)
        dir_ = indicador(ref["ind"], precos[base_ref].dropna(), ref.get("p"))
    else:
        dir_ = pd.Series(float(ref), index=esq.index)
    dir_ = dir_.reindex(esq.index) * float(cond.get("mult", 1.0))
    if cond["op"] == ">":
        return (esq > dir_).fillna(False)
    if cond["op"] == "<":
        return (esq < dir_).fillna(False)
    raise ValueError(f"operador desconhecido: {cond['op']}")


# ------------------------------------------------------------- motores
def rodar_sinal(h: dict, precos: pd.DataFrame) -> tuple[pd.Series, pd.Series, int]:
    """Modo sinal: máquina de estados entrada/saída por ativo, peso igual.
    Retorna (ret_diario_estrategia, exposicao_media, n_trades)."""
    custo = float(h.get("custo_bps", 10)) / 10000.0
    tickers = [t for t in h["universo"]["tickers"] if t in precos.columns]
    rets, expos, trades = [], [], 0
    for t in tickers:
        close = precos[t].dropna()
        if len(close) < 260:
            continue
        idx = close.index
        entrada = np.ones(len(idx), dtype=bool)
        for c in h["regras"]["entrada"]:
            entrada &= avaliar_condicao(c, t, precos).reindex(idx, fill_value=False).values
        saida = np.ones(len(idx), dtype=bool)
        for c in h["regras"]["saida"]:
            saida &= avaliar_condicao(c, t, precos).reindex(idx, fill_value=False).values
        pos = np.zeros(len(idx))
        dentro = False
        for i in range(len(idx)):
            if dentro and saida[i]:
                dentro = False
            elif not dentro and entrada[i]:
                dentro = True
            pos[i] = 1.0 if dentro else 0.0
        pos = pd.Series(pos, index=idx).shift(1).fillna(0.0)  # executa em D+1
        viradas = pos.diff().abs().fillna(pos.iloc[0])
        trades += int((viradas > 0).sum())
        ret = close.pct_change().fillna(0.0) * pos - viradas * custo
        rets.append(ret)
        expos.append(pos)
    if not rets:
        raise RuntimeError("nenhum ativo com histórico suficiente")
    ret_port = pd.concat(rets, axis=1).mean(axis=1).dropna()
    expo = pd.concat(expos, axis=1).mean(axis=1).reindex(ret_port.index).fillna(0)
    return ret_port, expo, trades


def rodar_selecao(h: dict, precos: pd.DataFrame) -> tuple[pd.Series, pd.Series, int]:
    """Modo seleção: ranqueia pelo score, segura top_n, rebalanceio mensal."""
    custo = float(h.get("custo_bps", 10)) / 10000.0
    top_n = int(h["regras"]["top_n"])
    sc = h["regras"]["score"]
    tickers = [t for t in h["universo"]["tickers"] if t in precos.columns]
    close = precos[tickers].dropna(how="all")
    scores = pd.DataFrame({t: indicador(sc["ind"], close[t].dropna(), sc.get("p"))
                           for t in tickers})
    rets_d = close.pct_change()
    meses = close.groupby([close.index.year, close.index.month]).apply(
        lambda g: g.index[-1])  # último pregão de cada mês
    ret_port, expo, trades = [], [], 0
    datas_reb_set = set(pd.to_datetime(list(meses.values)))
    atual = set()
    for i, dia in enumerate(close.index):
        if i > 0:
            r = rets_d.loc[dia, sorted(atual)].mean() if atual else 0.0
            ret_port.append(0.0 if pd.isna(r) else r)
            expo.append(1.0 if atual else 0.0)
        if dia in datas_reb_set:  # decide no fechamento, vale de amanhã em diante
            linha = scores.loc[:dia].iloc[-1].dropna()
            nova = set(linha.sort_values(ascending=False).head(top_n).index)
            mudanca = nova.symmetric_difference(atual)
            if mudanca and i > 0:
                ret_port[-1] -= (len(mudanca) / max(top_n, 1)) * custo
                trades += len(mudanca)
            atual = nova
    serie = pd.Series(ret_port, index=close.index[1:])
    return serie, pd.Series(expo, index=close.index[1:]), trades


def rodar_evento(h: dict, precos: pd.DataFrame) -> dict:
    """Modo evento: reação média do preço em torno de datas de fatos relevantes.
    Retorno anormal = retorno do ativo menos o do benchmark_evento no mesmo dia.
    CAR = retorno anormal acumulado desde a véspera do evento (D-1)."""
    jan = h.get("janela", {"antes": 5, "depois": 20})
    antes, depois = int(jan["antes"]), int(jan["depois"])
    bench = h.get("benchmark_evento")
    curvas, usados, pulados = [], [], []
    for ev in h["eventos"]:
        t = ev["ticker"]
        if t not in precos.columns:
            pulados.append(ev)
            continue
        close = precos[t].dropna()
        ret = close.pct_change()
        if bench and bench in precos.columns:
            ret = ret - precos[bench].dropna().pct_change().reindex(ret.index).fillna(0)
        dia0 = pd.Timestamp(ev["data"])
        pos = ret.index.searchsorted(dia0)
        if pos - antes < 1 or pos + depois >= len(ret):
            pulados.append(ev)
            continue
        trecho = ret.iloc[pos - antes: pos + depois + 1].to_numpy()
        curvas.append(np.cumprod(1 + trecho) - 1)
        usados.append(ev)
    if len(curvas) < 3:
        raise RuntimeError(f"só {len(curvas)} evento(s) com dados — mínimo 3")
    matriz = np.vstack(curvas)
    media = matriz.mean(axis=0)
    offsets = list(range(-antes, depois + 1))
    idx0 = offsets.index(0)
    finais = matriz[:, -1] - matriz[:, idx0 - 1] if idx0 > 0 else matriz[:, -1]
    return {
        "id": h["id"], "ok": True, "modo": "evento",
        "n_eventos": len(usados), "n_pulados": len(pulados),
        "benchmark_evento": bench,
        "car_medio": [[d, round(float(v) * 100, 2)]
                      for d, v in zip(offsets, media)],
        "car_apos_evento_pct": round(float(np.mean(finais)) * 100, 2),
        "taxa_acerto_pct": round(float((finais > 0).mean()) * 100, 1),
        "avisos": (["eventos escolhidos a posteriori: risco de viés de seleção — "
                    "só datas levantadas por critério fixo valem veredito"]
                   + ([f"{len(pulados)} evento(s) sem dados na janela"] if pulados else [])),
        "veredito_bruto": "inconclusivo" if len(usados) < 10 else (
            "reacao_positiva" if np.mean(finais) > 0 else "reacao_negativa"),
    }


def ret_benchmark(h: dict, precos: pd.DataFrame) -> pd.Series:
    tickers = [t for t in h["universo"]["tickers"] if t in precos.columns]
    return precos[tickers].pct_change().mean(axis=1).dropna()


# -------------------------------------------------------------- métricas
def metricas(ret: pd.Series) -> dict:
    ret = ret.dropna()
    if len(ret) < 30:
        return {"dias": int(len(ret))}
    curva = (1 + ret).cumprod()
    anos = len(ret) / DIAS_ANO
    total = float(curva.iloc[-1] - 1)
    cagr = float(curva.iloc[-1] ** (1 / anos) - 1) if anos > 0.5 else total
    vol = float(ret.std() * math.sqrt(DIAS_ANO))
    sharpe = float(ret.mean() / ret.std() * math.sqrt(DIAS_ANO)) if ret.std() > 0 else 0.0
    dd = float((curva / curva.cummax() - 1).min())
    return {
        "dias": int(len(ret)),
        "retorno_total_pct": round(total * 100, 2),
        "cagr_pct": round(cagr * 100, 2),
        "vol_anual_pct": round(vol * 100, 2),
        "sharpe": round(sharpe, 2),
        "max_drawdown_pct": round(dd * 100, 2),
    }


def curva_mensal(ret: pd.Series) -> list:
    curva = (1 + ret.dropna()).cumprod()
    mensal = curva.groupby([curva.index.year, curva.index.month]).last()
    return [[f"{a}-{m:02d}", round(float(v), 4)] for (a, m), v in mensal.items()]


# ----------------------------------------------------------------- main
def rodar_hipotese(h: dict, pasta_local: Path | None) -> dict:
    extras = []
    for grupo in ("entrada", "saida"):
        for c in h.get("regras", {}).get(grupo, []):
            for lado in (c, c.get("ref") if isinstance(c.get("ref"), dict) else None):
                if lado and lado.get("de"):
                    extras.append(lado["de"])
    if h["modo"] == "evento":
        extras += [e["ticker"] for e in h.get("eventos", [])]
        if h.get("benchmark_evento"):
            extras.append(h["benchmark_evento"])
    tickers = list(dict.fromkeys(h["universo"]["tickers"] + extras))
    precos, falhas, fonte = baixar_precos(tickers, h["periodo"]["inicio"], pasta_local)
    fim = h["periodo"].get("fim")
    if fim and fim != "ultimo":
        precos = precos.loc[:fim]

    if h["modo"] == "evento":
        r = rodar_evento(h, precos)
        r["fonte_dados"] = fonte
        if falhas:
            r["avisos"].append(f"sem dados para: {', '.join(falhas)}")
        return r
    if h["modo"] == "sinal":
        ret_est, expo, trades = rodar_sinal(h, precos)
    elif h["modo"] == "selecao":
        ret_est, expo, trades = rodar_selecao(h, precos)
    else:
        raise ValueError(f"modo desconhecido: {h['modo']}")
    ret_bh = ret_benchmark(h, precos).reindex(ret_est.index).fillna(0.0)

    oos = h.get("oos_inicio")
    m_est, m_bh = metricas(ret_est), metricas(ret_bh)
    m_est_oos = metricas(ret_est.loc[oos:]) if oos else {}
    m_bh_oos = metricas(ret_bh.loc[oos:]) if oos else {}

    veredito = "inconclusivo"
    if m_est_oos.get("dias", 0) >= DIAS_ANO and trades >= 5:
        veredito = ("supera_oos"
                    if m_est_oos.get("cagr_pct", -99) > m_bh_oos.get("cagr_pct", 99)
                    else "nao_supera_oos")

    avisos = []
    if h["universo"].get("tipo") == "acoes":
        avisos.append("universo de ações atuais: viés de sobrevivência — "
                      "empresas que quebraram não estão na amostra")
    if falhas:
        avisos.append(f"sem dados para: {', '.join(falhas)}")

    return {
        "id": h["id"],
        "ok": True,
        "fonte_dados": fonte,
        "periodo_testado": [str(ret_est.index[0].date()), str(ret_est.index[-1].date())],
        "n_trades": trades,
        "exposicao_media_pct": round(float(expo.mean()) * 100, 1),
        "metricas": {
            "estrategia": m_est,
            "benchmark_buy_hold": m_bh,
            "estrategia_oos": m_est_oos,
            "benchmark_oos": m_bh_oos,
        },
        "excesso_cagr_total_pp": round(
            m_est.get("cagr_pct", 0) - m_bh.get("cagr_pct", 0), 2),
        "excesso_cagr_oos_pp": round(
            m_est_oos.get("cagr_pct", 0) - m_bh_oos.get("cagr_pct", 0), 2)
        if m_est_oos else None,
        "veredito_bruto": veredito,
        "avisos": avisos,
        "curva_mensal_estrategia": curva_mensal(ret_est),
        "curva_mensal_benchmark": curva_mensal(ret_bh),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dados", help="pasta com CSVs locais (teste sem rede)")
    ap.add_argument("--ids", help="rodar só estes ids, separados por vírgula")
    args = ap.parse_args()
    pasta_local = Path(args.dados) if args.dados else None

    doc = json.loads(ARQ_HIPOTESES.read_text(encoding="utf-8"))
    so_ids = set(args.ids.split(",")) if args.ids else None
    resultados = []
    for h in doc["hipoteses"]:
        if h.get("status") != "ativa":
            continue
        if so_ids and h["id"] not in so_ids:
            continue
        print(f"[engine] rodando {h['id']} — {h['titulo']}")
        try:
            resultados.append(rodar_hipotese(h, pasta_local))
        except Exception as e:  # noqa: BLE001
            print(f"[engine] ERRO em {h['id']}: {e}")
            resultados.append({"id": h["id"], "ok": False, "erro": str(e)})

    saida = {
        "gerado_em": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "nota": ("Resultados brutos do motor. Preços ajustados por splits, inplits e "
                 "dividendos (retorno total). Comparação sempre contra "
                 "comprar-e-segurar do mesmo universo, o que neutraliza inflação e "
                 "câmbio. Carteira teórica; nada aqui é recomendação."),
        "resultados": resultados,
    }
    ARQ_RESULTADOS.parent.mkdir(parents=True, exist_ok=True)
    ARQ_RESULTADOS.write_text(
        json.dumps(saida, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[engine] {len(resultados)} resultado(s) em {ARQ_RESULTADOS}")


if __name__ == "__main__":
    main()
