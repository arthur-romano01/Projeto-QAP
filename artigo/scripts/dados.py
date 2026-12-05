import re
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
RESULTADOS = RAIZ / "results"
INSTANCIAS = RAIZ / "data" / "instances"
ARTIGO = RAIZ / "artigo"
TABELAS = ARTIGO / "tabelas"
FIGURAS = ARTIGO / "figuras"

ALGORITMOS = ["grasp", "sa", "tabu"]
ROTULOS = {"grasp": "GRASP", "sa": "SA", "tabu": "BT"}
MODELOS = {"Kaufman-Broeckx": "milp", "Quadrático": "miqp"}
ROTULOS_MODELO = {"milp": "MILP", "miqp": "MIQP"}

ORIGENS = {
    "nug12": "Nugent et al. (1968)",
    "chr15a": "Christofides e Benavent (1989)",
    "had18": "Hadley et al. (1992)",
    "els19": "Elshafei (1977)",
    "rou20": "Roucairol (1987)",
    "bur26a": "Burkard e Offermann (1977)",
    "nug30": "Nugent et al. (1968)",
    "kra30a": "Krarup e Pruzan (1978)",
    "ste36a": "Steinberg (1961)",
    "sko42": "Skorin-Kapov (1990)",
}

TEMPO_CHR15A = 15.0


def ler_matrizes(nome):
    valores = list(map(int, (INSTANCIAS / f"{nome}.dat").read_text().split()))
    n = valores[0]
    primeira = np.array(valores[1 : 1 + n * n]).reshape(n, n)
    segunda = np.array(valores[1 + n * n : 1 + 2 * n * n]).reshape(n, n)
    return n, primeira, segunda


def dominancia(matriz):
    return 100 * matriz.std() / matriz.mean()


def execucoes():
    tabela = pd.read_csv(RESULTADOS / "benchmark" / "execucoes.csv")
    tabela["acertou"] = tabela["custo"] == tabela["otimo"]
    return tabela


def instancias():
    base = execucoes().groupby("instancia").agg(n=("n", "first"), otimo=("otimo", "first")).reset_index()
    linhas = []
    for linha in base.itertuples():
        _, primeira, segunda = ler_matrizes(linha.instancia)
        linhas.append(
            {
                "instancia": linha.instancia,
                "n": linha.n,
                "otimo": linha.otimo,
                "origem": ORIGENS[linha.instancia],
                "simetrica": bool((primeira == primeira.T).all() and (segunda == segunda.T).all()),
                "dominancia": max(dominancia(primeira), dominancia(segunda)),
            }
        )
    return pd.DataFrame(linhas).sort_values(["n", "instancia"]).reset_index(drop=True)


def _numero(texto):
    return float(texto.replace("(*)", "").strip())


def gurobi():
    texto = (RESULTADOS / "gurobi" / "resumo.md").read_text(encoding="utf-8")
    linhas = []
    for bruta in texto.splitlines():
        partes = [parte.strip() for parte in bruta.strip().strip("|").split("|")]
        if len(partes) != 11 or not partes[0].startswith("`"):
            continue
        instancia, n, otimo, modelo, solucao, desvio, limitante, gap, tempo, work_units, melhor_meta = partes
        linhas.append(
            {
                "instancia": instancia.strip("`"),
                "n": int(n),
                "otimo": int(otimo),
                "modelo": MODELOS[modelo],
                "solucao": int(solucao),
                "desvio": float(desvio),
                "limitante": int(limitante),
                "gap": float(gap),
                "tempo": _numero(tempo),
                "tempo_suspeito": "(*)" in tempo,
                "work_units": float(work_units),
                "melhor_meta_md": int(melhor_meta),
                "fonte": "resumo",
            }
        )
    tabela = pd.DataFrame(linhas)
    otimo_chr = int(execucoes().query("instancia == 'chr15a'")["otimo"].iloc[0])
    extras = [
        {
            "instancia": "chr15a",
            "n": 15,
            "otimo": otimo_chr,
            "modelo": modelo,
            "solucao": otimo_chr,
            "desvio": 0.0,
            "limitante": otimo_chr,
            "gap": 0.0,
            "tempo": TEMPO_CHR15A,
            "tempo_suspeito": False,
            "work_units": np.nan,
            "melhor_meta_md": np.nan,
            "fonte": "nota",
        }
        for modelo in MODELOS.values()
    ]
    tabela = pd.concat([tabela, pd.DataFrame(extras)], ignore_index=True)
    tabela["provado"] = tabela["gap"] == 0
    return tabela.sort_values(["n", "instancia", "modelo"]).reset_index(drop=True)


def tabela_readme_metaheuristicas():
    texto = (RAIZ / "README.md").read_text(encoding="utf-8")
    padrao = re.compile(r"\| `(\w+)` \| (\d+) \| (.+?) \| (.+?) \| (.+?) \|")
    celula = re.compile(r"\**([\d.]+)%\** \((\d+)/30\)")
    linhas = []
    for instancia, _, *celulas in padrao.findall(texto):
        for algoritmo, conteudo in zip(ALGORITMOS, celulas):
            achado = celula.search(conteudo)
            if achado:
                linhas.append(
                    {"instancia": instancia, "modelo": algoritmo, "gap": float(achado[1]), "acertos": int(achado[2])}
                )
    return pd.DataFrame(linhas)
