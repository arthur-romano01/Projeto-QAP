import numpy as np
import pandas as pd
from scipy import stats

from dados import ALGORITMOS

PAR = tuple(ALGORITMOS)


def resumo_metaheuristicas(execucoes):
    grupos = execucoes.groupby(["instancia", "modelo"])
    resumo = grupos.agg(
        n=("n", "first"),
        otimo=("otimo", "first"),
        melhor=("custo", "min"),
        media=("custo", "mean"),
        dp=("custo", "std"),
        desvio_medio=("gap_pct", "mean"),
        desvio_dp=("gap_pct", "std"),
        desvio_melhor=("gap_pct", "min"),
        desvio_mediano=("gap_pct", "median"),
        acertos=("acertou", "sum"),
        execucoes=("semente", "count"),
        tempo=("tempo_s", "mean"),
        tempo_dp=("tempo_s", "std"),
        avaliacoes=("avaliacoes", "mean"),
    ).reset_index()
    resumo["us_por_avaliacao"] = 1e6 * resumo["tempo"] / resumo["avaliacoes"]
    return resumo.sort_values(["n", "instancia", "modelo"]).reset_index(drop=True)


def a12(x, y):
    x = np.asarray(x)[:, None]
    y = np.asarray(y)[None, :]
    return float(((x < y).sum() + 0.5 * (x == y).sum()) / (x.size * y.size))


def teste_global(resumo):
    a, b = PAR
    pivo = resumo.pivot(index="instancia", columns="modelo", values="desvio_medio")[ALGORITMOS]
    teste = stats.wilcoxon(pivo[a], pivo[b], method="exact")
    return {
        "a": a,
        "b": b,
        "blocos": len(pivo),
        "estatistica": float(teste.statistic),
        "p": float(teste.pvalue),
        "vitorias_a": int((pivo[a] < pivo[b]).sum()),
        "vitorias_b": int((pivo[b] < pivo[a]).sum()),
    }


def testes_por_instancia(execucoes):
    a, b = PAR
    linhas = []
    for instancia, grupo in execucoes.groupby("instancia"):
        x = grupo.query("modelo == @a")["gap_pct"].to_numpy()
        y = grupo.query("modelo == @b")["gap_pct"].to_numpy()
        if np.unique(np.r_[x, y]).size == 1:
            p = 1.0
        else:
            p = float(stats.mannwhitneyu(x, y, alternative="two-sided").pvalue)
        linhas.append(
            {
                "instancia": instancia,
                "n": int(grupo["n"].iloc[0]),
                "a": a,
                "b": b,
                "p": p,
                "a12": a12(x, y),
                "mediana_a": float(np.median(x)),
                "mediana_b": float(np.median(y)),
            }
        )
    return pd.DataFrame(linhas).sort_values(["n", "instancia"]).reset_index(drop=True)


def vencedores(resumo, testes, alfa=0.05):
    linhas = []
    for instancia, grupo in resumo.groupby("instancia"):
        melhor = grupo.sort_values(["desvio_medio", "tempo"]).iloc[0]["modelo"]
        linha = testes.query("instancia == @instancia").iloc[0]
        domina = linha.p < alfa and ((linha.a == melhor) == (linha.a12 > 0.5))
        linhas.append({"instancia": instancia, "melhor": melhor, "significativo": bool(domina)})
    return pd.DataFrame(linhas)


def correlacao_dominancia(resumo, instancias):
    juntos = resumo.merge(instancias[["instancia", "dominancia"]], on="instancia")
    saida = {}
    for algoritmo in ALGORITMOS:
        parte = juntos.query("modelo == @algoritmo")
        teste = stats.spearmanr(parte["dominancia"], parte["desvio_medio"])
        saida[algoritmo] = (float(teste.statistic), float(teste.pvalue))
    return saida
