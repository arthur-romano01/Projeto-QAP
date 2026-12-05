from itertools import combinations

import numpy as np
import pandas as pd
from scipy import stats

from dados import ALGORITMOS

PARES = list(combinations(ALGORITMOS, 2))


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


def holm(valores_p):
    valores_p = np.asarray(valores_p, dtype=float)
    ordem = np.argsort(valores_p)
    m = len(valores_p)
    ajustados = np.empty(m)
    acumulado = 0.0
    for posicao, indice in enumerate(ordem):
        acumulado = max(acumulado, (m - posicao) * valores_p[indice])
        ajustados[indice] = min(1.0, acumulado)
    return ajustados


def a12(x, y):
    x = np.asarray(x)[:, None]
    y = np.asarray(y)[None, :]
    return float(((x < y).sum() + 0.5 * (x == y).sum()) / (x.size * y.size))


def teste_global(resumo):
    pivo = resumo.pivot(index="instancia", columns="modelo", values="desvio_medio")[ALGORITMOS]
    friedman = stats.friedmanchisquare(*[pivo[a] for a in ALGORITMOS])
    k, blocos = len(ALGORITMOS), len(pivo)
    iman_davenport = (blocos - 1) * friedman.statistic / (blocos * (k - 1) - friedman.statistic)
    p_iman = stats.f.sf(iman_davenport, k - 1, (k - 1) * (blocos - 1))
    postos = pivo.rank(axis=1).mean()
    pares = []
    for a, b in PARES:
        teste = stats.wilcoxon(pivo[a], pivo[b], method="exact")
        pares.append(
            {
                "a": a,
                "b": b,
                "estatistica": float(teste.statistic),
                "p": float(teste.pvalue),
                "vitorias_a": int((pivo[a] < pivo[b]).sum()),
                "vitorias_b": int((pivo[b] < pivo[a]).sum()),
            }
        )
    pares = pd.DataFrame(pares)
    pares["p_holm"] = holm(pares["p"])
    return {
        "blocos": blocos,
        "chi2": float(friedman.statistic),
        "p": float(friedman.pvalue),
        "iman_davenport": float(iman_davenport),
        "p_iman": float(p_iman),
        "postos": postos,
        "pares": pares,
    }


def testes_por_instancia(execucoes):
    linhas = []
    for instancia, grupo in execucoes.groupby("instancia"):
        amostras = {a: grupo.query("modelo == @a")["gap_pct"].to_numpy() for a in ALGORITMOS}
        kruskal = stats.kruskal(*amostras.values())
        for a, b in PARES:
            if np.unique(np.r_[amostras[a], amostras[b]]).size == 1:
                p = 1.0
            else:
                p = float(stats.mannwhitneyu(amostras[a], amostras[b], alternative="two-sided").pvalue)
            linhas.append(
                {
                    "instancia": instancia,
                    "n": int(grupo["n"].iloc[0]),
                    "a": a,
                    "b": b,
                    "p_kruskal": float(kruskal.pvalue),
                    "p": p,
                    "a12": a12(amostras[a], amostras[b]),
                    "mediana_a": float(np.median(amostras[a])),
                    "mediana_b": float(np.median(amostras[b])),
                }
            )
    tabela = pd.DataFrame(linhas)
    tabela["p_holm"] = holm(tabela["p"])
    return tabela.sort_values(["n", "instancia", "a", "b"]).reset_index(drop=True)


def vencedores(resumo, testes, alfa=0.05):
    linhas = []
    for instancia, grupo in resumo.groupby("instancia"):
        melhor = grupo.sort_values(["desvio_medio", "tempo"]).iloc[0]["modelo"]
        envolvidos = testes.query("instancia == @instancia and (a == @melhor or b == @melhor)")
        domina = all(
            linha.p_holm < alfa and ((linha.a == melhor) == (linha.a12 > 0.5))
            for linha in envolvidos.itertuples()
        )
        linhas.append({"instancia": instancia, "melhor": melhor, "significativo": domina})
    return pd.DataFrame(linhas)


def correlacao_dominancia(resumo, instancias):
    juntos = resumo.merge(instancias[["instancia", "dominancia"]], on="instancia")
    saida = {}
    for algoritmo in ALGORITMOS:
        parte = juntos.query("modelo == @algoritmo")
        teste = stats.spearmanr(parte["dominancia"], parte["desvio_medio"])
        saida[algoritmo] = (float(teste.statistic), float(teste.pvalue))
    return saida
