import pandas as pd

from dados import ALGORITMOS, ROTULOS, ROTULOS_MODELO, TABELAS
from estatistica import PAR

CITACOES = {
    "nug12": "nugent:68",
    "chr15a": "christofides:89",
    "had18": "hadley:92",
    "els19": "elshafei:77",
    "rou20": "roucairol:87",
    "bur26a": "burkard:77",
    "nug30": "nugent:68",
    "kra30a": "krarup:78",
    "ste36a": "steinberg:61",
    "sko42": "skorinkapov:90",
}


def inteiro(valor):
    return f"{int(round(valor)):,}".replace(",", "\\,")


def decimal(valor, casas=2):
    texto = f"{valor:,.{casas}f}"
    return texto.replace(",", "@").replace(".", ",").replace("@", "\\,")


def decimal_mat(valor, casas=2):
    return decimal(valor, casas).replace(",", "{,}")


def valor_p(p):
    return "$<$0,001" if p < 0.001 else decimal(p, 3)


def negrito(texto, condicao):
    return f"\\textbf{{{texto}}}" if condicao else texto


def instancia_tt(nome):
    return f"\\texttt{{{nome}}}"


def ambiente(rotulo, legenda, colunas, cabecalho, corpo, notas=None, fonte="\\small", espaco="5pt"):
    linhas = [
        "\\begin{table}[htbp]",
        "\\centering",
        f"\\caption{{{legenda}}}",
        f"\\label{{{rotulo}}}",
        fonte,
        f"\\setlength{{\\tabcolsep}}{{{espaco}}}",
        f"\\begin{{tabular}}{{{colunas}}}",
        "\\toprule",
        *cabecalho,
        "\\midrule",
        *corpo,
        "\\bottomrule",
        "\\end{tabular}",
    ]
    if notas:
        linhas += ["", "\\smallskip", "\\parbox{\\linewidth}{\\footnotesize " + " ".join(notas) + "}"]
    linhas.append("\\end{table}")
    return "\n".join(linhas) + "\n"


def escrever(nome, conteudo):
    TABELAS.mkdir(parents=True, exist_ok=True)
    (TABELAS / nome).write_text(conteudo, encoding="utf-8")


def tabela_instancias(instancias):
    corpo = [
        f"{instancia_tt(l.instancia)} & {l.n} & {inteiro(l.otimo)} & \\citet{{{CITACOES[l.instancia]}}} & {decimal(l.dominancia, 0)} \\\\"
        for l in instancias.itertuples()
    ]
    return ambiente(
        "tab:instancias",
        "Instâncias da QAPLIB utilizadas, valor ótimo $z^*$ e dominância.",
        "lrrlr",
        ["Instância & $n$ & $z^*$ & Origem & Dom. (\\%) \\\\"],
        corpo,
        notas=[
            "Dom.: maior coeficiente de variação $100\\,\\sigma/\\mu$ entre as duas matrizes da instância,",
            "calculado sobre todas as $n^2$ entradas.",
        ],
    )


def tabela_exatos(exatos):
    corpo = []
    for posicao, (instancia, grupo) in enumerate(exatos.groupby("instancia", sort=False)):
        if posicao:
            corpo.append("\\addlinespace[1pt]")
        for indice, l in enumerate(grupo.itertuples()):
            nome = f"{instancia_tt(instancia)} & {l.n}" if indice == 0 else "&"
            tempo = decimal(l.tempo, 1)
            corpo.append(
                f"{nome} & {ROTULOS_MODELO[l.modelo]} & {inteiro(l.solucao)} & {decimal(l.desvio)} & "
                f"{inteiro(l.limitante)} & {decimal(l.gap)} & {tempo} \\\\"
            )
    return ambiente(
        "tab:exatos",
        "Resultados do Gurobi para as duas formulações: melhor solução encontrada, desvio $\\delta$ ao ótimo, "
        "limitante inferior, gap de otimalidade reportado pelo Gurobi e tempo de relógio.",
        "lrlrrrrr",
        ["Instância & $n$ & Modelo & Solução & $\\delta$ (\\%) & Limitante & Gap (\\%) & Tempo (s) \\\\"],
        corpo,
        notas=["Limite de tempo de 600\\,s por modelo em todas as instâncias."],
    )


def tabela_metaheuristicas(resumo, vencedores):
    destaque = vencedores.set_index("instancia")
    corpo = []
    for posicao, (instancia, grupo) in enumerate(resumo.groupby("instancia", sort=False)):
        if posicao:
            corpo.append("\\addlinespace[1pt]")
        melhor = destaque.loc[instancia, "melhor"]
        marca = "$^{\\ddagger}$" if destaque.loc[instancia, "significativo"] else ""
        for indice, l in enumerate(grupo.set_index("modelo").loc[ALGORITMOS].reset_index().itertuples()):
            nome = instancia_tt(instancia) if indice == 0 else ""
            media = negrito(decimal(l.desvio_medio), l.modelo == melhor) + (marca if l.modelo == melhor else "")
            corpo.append(
                f"{nome} & {ROTULOS[l.modelo]} & {inteiro(l.melhor)} & {decimal(l.media, 1)} & {decimal(l.dp, 1)} & "
                f"{media} & {decimal(l.desvio_dp)} & {decimal(l.desvio_melhor)} & {l.acertos} & {decimal(l.tempo, 3)} \\\\"
            )
    return ambiente(
        "tab:meta",
        "Metaheurísticas em 30 execuções por instância (sementes 0 a 29) com o mesmo orçamento de "
        "$800\\,n(n-1)/2$ avaliações de troca: custo mínimo, médio e desvio padrão; desvio $\\delta$ médio, "
        "seu desvio padrão e o melhor $\\delta$; execuções que atingiram o ótimo e tempo médio.",
        "llrrrrrrrr",
        [
            " & & \\multicolumn{3}{c}{Custo} & \\multicolumn{3}{c}{$\\delta$ (\\%)} & & \\\\",
            "\\cmidrule(lr){3-5}\\cmidrule(lr){6-8}",
            "Instância & Alg. & Melhor & Médio & DP & Médio & DP & Melhor & Ót. & Tempo (s) \\\\",
        ],
        corpo,
        notas=[
            "Em negrito, o menor $\\delta$ médio da instância.",
            "$^{\\ddagger}$Diferença significativa em relação ao outro algoritmo",
            "(Mann--Whitney bilateral, $\\alpha=0{,}05$).",
        ],
        fonte="\\footnotesize",
        espaco="3.5pt",
    )


def escolher_exato(grupo):
    ordenado = grupo.sort_values(["solucao", "tempo"])
    primeiro = ordenado.iloc[0]
    empatados = ordenado[(ordenado["solucao"] == primeiro["solucao"]) & (ordenado["tempo"] == primeiro["tempo"])]
    rotulo = "ambos" if len(empatados) > 1 else ROTULOS_MODELO[primeiro["modelo"]]
    return primeiro, rotulo


def tabela_sintese(exatos, resumo):
    pivo_desvio = resumo.pivot(index="instancia", columns="modelo", values="desvio_medio")
    pivo_tempo = resumo.pivot(index="instancia", columns="modelo", values="tempo")
    corpo = []
    for instancia, grupo in exatos.groupby("instancia", sort=False):
        exato, rotulo = escolher_exato(grupo)
        tempo_exato = decimal(exato["tempo"], 1)
        desvios = pivo_desvio.loc[instancia, ALGORITMOS]
        menor = desvios.min()
        celulas_desvio = [negrito(decimal(v), v == menor) for v in desvios]
        celulas_tempo = [decimal(v, 3) for v in pivo_tempo.loc[instancia, ALGORITMOS]]
        corpo.append(
            " & ".join(
                [
                    instancia_tt(instancia),
                    str(exato["n"]),
                    rotulo,
                    decimal(exato["desvio"]),
                    decimal(exato["gap"]),
                    tempo_exato,
                    *celulas_desvio,
                    *celulas_tempo,
                ]
            )
            + " \\\\"
        )
    rotulos = " & ".join(ROTULOS[a] for a in ALGORITMOS)
    return ambiente(
        "tab:sintese",
        "Comparação entre o método exato e as metaheurísticas. Para o Gurobi, a formulação com a melhor solução "
        "(desempate pelo menor tempo); para as metaheurísticas, médias de 30 execuções.",
        "lrlrrrrrrr",
        [
            " & & \\multicolumn{4}{c}{Exato (Gurobi)} & \\multicolumn{2}{c}{$\\delta$ médio (\\%)} & \\multicolumn{2}{c}{Tempo médio (s)} \\\\",
            "\\cmidrule(lr){3-6}\\cmidrule(lr){7-8}\\cmidrule(lr){9-10}",
            f"Instância & $n$ & Modelo & $\\delta$ (\\%) & Gap (\\%) & Tempo (s) & {rotulos} & {rotulos} \\\\",
        ],
        corpo,
        notas=[
            "Gap: gap de otimalidade do Gurobi ao fim do limite de tempo (0 indica ótimo provado).",
            "Em negrito, o menor $\\delta$ médio entre as metaheurísticas.",
        ],
        fonte="\\footnotesize",
        espaco="3pt",
    )


def tabela_testes(testes, global_):
    a, b = PAR
    corpo = [
        f"{instancia_tt(l.instancia)} & {decimal(l.mediana_a)} & {decimal(l.mediana_b)} & "
        f"{negrito(valor_p(l.p), l.p < 0.05)} & {decimal(l.a12)} \\\\"
        for l in testes.itertuples()
    ]
    return ambiente(
        "tab:testes",
        f"Comparação entre {ROTULOS[a]} e {ROTULOS[b]} por instância: mediana de $\\delta$ nas 30 execuções, "
        "valor $p$ do teste de Mann--Whitney bilateral e efeito $\\hat{A}_{12}$ de Vargha--Delaney.",
        "lrrrr",
        [
            " & \\multicolumn{2}{c}{Mediana de $\\delta$ (\\%)} & & \\\\",
            "\\cmidrule(lr){2-3}",
            f"Instância & {ROTULOS[a]} & {ROTULOS[b]} & $p$ & $\\hat{{A}}_{{12}}$ \\\\",
        ],
        corpo,
        notas=[
            f"$\\hat{{A}}_{{12}}$ estima a probabilidade de o {ROTULOS[a]} obter $\\delta$ menor que o {ROTULOS[b]};",
            f"valores acima de 0,5 favorecem o {ROTULOS[a]}. Em negrito, $p<0{{,}}05$.",
            f"Wilcoxon pareado exato sobre o $\\delta$ médio por instância ($N={global_['blocos']}$):",
            f"$W={decimal_mat(global_['estatistica'], 0)}$, $p={decimal_mat(global_['p'], 2)}$;",
            f"{ROTULOS[a]} com menor $\\delta$ médio em {global_['vitorias_a']} instâncias e {ROTULOS[b]} em {global_['vitorias_b']}.",
        ],
    )


def gerar(instancias, exatos, resumo, testes, global_, vencedores):
    escrever("instancias.tex", tabela_instancias(instancias))
    escrever("exatos.tex", tabela_exatos(exatos))
    escrever("metaheuristicas.tex", tabela_metaheuristicas(resumo, vencedores))
    escrever("sintese.tex", tabela_sintese(exatos, resumo))
    escrever("testes.tex", tabela_testes(testes, global_))
    dados = TABELAS / "dados"
    dados.mkdir(parents=True, exist_ok=True)
    resumo.to_csv(dados / "metaheuristicas.csv", index=False, float_format="%.6g")
    testes.to_csv(dados / "testes_por_instancia.csv", index=False, float_format="%.6g")
    exatos.to_csv(dados / "exatos.csv", index=False)
    instancias.to_csv(dados / "instancias.csv", index=False, float_format="%.4g")
    pd.DataFrame([global_]).to_csv(dados / "wilcoxon_global.csv", index=False, float_format="%.6g")
