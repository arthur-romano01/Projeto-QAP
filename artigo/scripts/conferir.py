import re

import numpy as np

from dados import ALGORITMOS, RESULTADOS, ler_matrizes, tabela_readme_metaheuristicas

ROTULO_RESUMO = {"GRASP": "grasp", "SA": "sa", "Tabu": "tabu"}


def resumo_benchmark_md():
    texto = (RESULTADOS / "benchmark" / "resumo.md").read_text(encoding="utf-8")
    linhas = {}
    for bloco in re.split(r"\n## ", texto)[1:]:
        instancia = re.match(r"`(\w+)`", bloco)[1]
        for rotulo, *valores in re.findall(r"\| (GRASP|SA|Tabu) \| ([\d.]+) \| ([\d.]+) \| ([\d.]+) \| ([\d.]+) \| (\d+)/30 \| ([\d.]+) \|", bloco):
            linhas[(instancia, ROTULO_RESUMO[rotulo])] = [float(v) for v in valores]
    return linhas


def conferir_benchmark(resumo):
    problemas = []
    md = resumo_benchmark_md()
    for linha in resumo.itertuples():
        esperado = md[(linha.instancia, linha.modelo)]
        calculado = [linha.desvio_medio, linha.desvio_dp, linha.desvio_melhor, None, linha.acertos, linha.tempo]
        casas = [2, 2, 2, None, 0, 3]
        for nome, e, c, k in zip(["média", "dp", "melhor", "pior", "acertos", "tempo"], esperado, calculado, casas):
            if c is not None and round(c, k) != round(e, k):
                problemas.append(f"benchmark/resumo.md {linha.instancia}/{linha.modelo} {nome}: md={e} csv={c:.4f}")
    return problemas, len(md)


def conferir_readme(resumo):
    problemas = []
    readme = tabela_readme_metaheuristicas()
    for linha in readme.itertuples():
        alvo = resumo.query("instancia == @linha.instancia and modelo == @linha.modelo").iloc[0]
        if round(alvo.desvio_medio, 2) != linha.gap or alvo.acertos != linha.acertos:
            problemas.append(f"README {linha.instancia}/{linha.modelo}: readme={linha.gap}/{linha.acertos} csv={alvo.desvio_medio:.2f}/{alvo.acertos}")
    return problemas, len(readme)


def conferir_gurobi(exatos, execucoes):
    problemas = []
    melhores = execucoes.groupby("instancia")["custo"].min()
    for l in exatos.query("fonte == 'resumo'").itertuples():
        desvio = 100 * (l.solucao - l.otimo) / l.otimo
        gap = 100 * (l.solucao - l.limitante) / l.solucao
        if round(desvio, 2) != l.desvio:
            problemas.append(f"gurobi {l.instancia}/{l.modelo} desvio: md={l.desvio} calculado={desvio:.4f}")
        if abs(gap - l.gap) > 0.011:
            problemas.append(f"gurobi {l.instancia}/{l.modelo} gap: md={l.gap} calculado={gap:.4f}")
        if l.melhor_meta_md != melhores[l.instancia]:
            problemas.append(f"gurobi {l.instancia} melhor metaheurística: md={l.melhor_meta_md} csv={melhores[l.instancia]}")
        if l.limitante > l.otimo or l.solucao < l.otimo:
            problemas.append(f"gurobi {l.instancia}/{l.modelo}: limitante ou solução incompatível com o ótimo")
    return problemas


def custo(algoritmo, permutacao, primeira, segunda):
    p = np.array(permutacao)
    if algoritmo == "grasp":
        return int((segunda[np.ix_(p, p)] * primeira).sum())
    return int((segunda * primeira[np.ix_(p, p)]).sum())


def conferir_resultados_individuais():
    problemas = []
    registros = {}
    for algoritmo in ALGORITMOS:
        texto = (RESULTADOS / f"resultados_{algoritmo}.md").read_text(encoding="utf-8")
        padrao = r"Instância\s+: (\w+)\.dat\nCusto Encontrado : (\d+)\nAlocação Final\s+: \[([\d, ]+)\]\nTempo Decorrido\s+: ([\d.]+) segundos\nGap p/ Exato\s+: ([\d.]+)%"
        for instancia, valor, alocacao, tempo, gap in re.findall(padrao, texto):
            permutacao = [int(v) for v in alocacao.split(",")]
            _, primeira, segunda = ler_matrizes(instancia)
            recalculado = custo(algoritmo, permutacao, primeira, segunda)
            if sorted(permutacao) != list(range(len(permutacao))):
                problemas.append(f"resultados_{algoritmo}.md {instancia}: alocação não é permutação")
            if recalculado != int(valor):
                problemas.append(f"resultados_{algoritmo}.md {instancia}: custo={valor} recalculado={recalculado}")
            registros[(instancia, algoritmo)] = (int(valor), float(tempo), float(gap))
    return problemas, registros


def conferir_comparativo(registros):
    problemas = []
    texto = (RESULTADOS / "comparativo_geral.md").read_text(encoding="utf-8")
    for linha in re.findall(r"^\| `(\w+)\.dat` \| (.+) \|$", texto, flags=re.M):
        instancia, resto = linha
        celulas = [c.strip() for c in resto.split("|")]
        for i, algoritmo in enumerate(ALGORITMOS):
            valor = int(celulas[2 + 3 * i])
            tempo = float(celulas[4 + 3 * i].rstrip("s"))
            gravado = registros[(instancia, algoritmo)]
            if valor != gravado[0] or abs(tempo - gravado[1]) > 0.0006:
                problemas.append(f"comparativo_geral {instancia}/{algoritmo}: {valor},{tempo} vs resultados_{algoritmo}.md {gravado[:2]}")
    return problemas


def conferir_orcamento(execucoes):
    folga = execucoes.assign(folga=execucoes["orcamento"] - execucoes["avaliacoes"])
    return folga.groupby("modelo")["folga"].agg(["min", "max"])


def relatorio(execucoes, resumo, exatos):
    saida = []
    problemas, total = conferir_benchmark(resumo)
    saida.append(f"benchmark/resumo.md x execucoes.csv: {total} linhas, {len(problemas)} divergências")
    saida += problemas
    problemas, total = conferir_readme(resumo)
    saida.append(f"README (metaheurísticas) x execucoes.csv: {total} células, {len(problemas)} divergências")
    saida += problemas
    problemas = conferir_gurobi(exatos, execucoes)
    saida.append(f"gurobi/resumo.md (desvio, gap, melhor metaheurística): {len(problemas)} divergências")
    saida += problemas
    problemas, registros = conferir_resultados_individuais()
    saida.append(f"resultados_*.md (custo recalculado da alocação): {len(registros)} soluções, {len(problemas)} divergências")
    saida += problemas
    problemas = conferir_comparativo(registros)
    saida.append(f"comparativo_geral.md x resultados_*.md: {len(problemas)} divergências")
    saida += problemas
    saida.append("avaliações não usadas do orçamento (orcamento - avaliacoes), por algoritmo:")
    saida.append(conferir_orcamento(execucoes).to_string())
    return "\n".join(saida)
