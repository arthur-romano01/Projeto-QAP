import pandas as pd

from dados import ALGORITMOS, ROTULOS, ROTULOS_MODELO, TABELAS
from estatistica import PARES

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
            if l.fonte == "nota":
                tempo = "$<$15$^{\\dagger}$"
            else:
                tempo = decimal(l.tempo, 1) + ("$^{*}$" if l.tempo_suspeito else "")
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
        notas=[
            "Limite de tempo de 600\\,s em \\texttt{nug12} e de 300\\,s nas demais.",
            "$^{\\dagger}$Resolvida apenas em teste com limite de 15\\,s; os dois modelos provaram o ótimo dentro desse limite.",
            "$^{*}$Execução a refazer: o processo ficou parado e o relógio registrou cerca de 19\\,165\\,s,",
            "mas o trabalho realizado (\\emph{work units}) equivale ao de uma execução normal de 300\\,s.",
        ],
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
            "$^{\\ddagger}$Diferença significativa em relação aos outros dois algoritmos",
            "(Mann--Whitney bilateral com correção de Holm sobre as 30 comparações, $\\alpha=0{,}05$).",
            "BT: Busca Tabu.",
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
        if exato["fonte"] == "nota":
            tempo_exato = "$<$15"
        else:
            tempo_exato = decimal(exato["tempo"], 1) + ("$^{*}$" if exato["tempo_suspeito"] else "")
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
        "lrlrrrrrrrrr",
        [
            " & & \\multicolumn{4}{c}{Exato (Gurobi)} & \\multicolumn{3}{c}{$\\delta$ médio (\\%)} & \\multicolumn{3}{c}{Tempo médio (s)} \\\\",
            "\\cmidrule(lr){3-6}\\cmidrule(lr){7-9}\\cmidrule(lr){10-12}",
            f"Instância & $n$ & Modelo & $\\delta$ (\\%) & Gap (\\%) & Tempo (s) & {rotulos} & {rotulos} \\\\",
        ],
        corpo,
        notas=[
            "Gap: gap de otimalidade do Gurobi ao fim do limite de tempo (0 indica ótimo provado).",
            "Em negrito, o menor $\\delta$ médio entre as metaheurísticas.",
        ]
        + (["$^{*}$Ver nota da Tabela~\\ref{tab:exatos}."] if any("$^{*}$" in linha for linha in corpo) else []),
        fonte="\\footnotesize",
        espaco="3pt",
    )


def tabela_testes(testes, global_):
    corpo = []
    for instancia, grupo in testes.groupby("instancia", sort=False):
        celulas = [instancia_tt(instancia)]
        for a, b in PARES:
            linha = grupo.query("a == @a and b == @b").iloc[0]
            celulas += [negrito(valor_p(linha.p_holm), linha.p_holm < 0.05), decimal(linha.a12)]
        corpo.append(" & ".join(celulas) + " \\\\")
    cabecalho_pares = " & ".join(
        f"\\multicolumn{{2}}{{c}}{{{ROTULOS[a]} $\\times$ {ROTULOS[b]}}}" for a, b in PARES
    )
    regras = "".join(f"\\cmidrule(lr){{{2 + 2 * i}-{3 + 2 * i}}}" for i in range(len(PARES)))
    pares = global_["pares"].set_index(["a", "b"])
    resumo_pares = "; ".join(
        f"{ROTULOS[a]}$\\times${ROTULOS[b]}: $p_{{\\text{{Holm}}}}={decimal_mat(pares.loc[(a, b), 'p_holm'], 2)}$"
        for a, b in PARES
    )
    postos = ", ".join(f"{ROTULOS[a]} {decimal(global_['postos'][a], 2)}" for a in ALGORITMOS)
    return ambiente(
        "tab:testes",
        "Comparação par a par por instância: valor $p$ do teste de Mann--Whitney bilateral com correção de Holm "
        "(30 comparações) e efeito $\\hat{A}_{12}$ de Vargha--Delaney sobre os desvios $\\delta$ das 30 execuções.",
        "lrrrrrr",
        [
            f" & {cabecalho_pares} \\\\",
            regras,
            "Instância & $p$ & $\\hat{A}_{12}$ & $p$ & $\\hat{A}_{12}$ & $p$ & $\\hat{A}_{12}$ \\\\",
        ],
        corpo,
        notas=[
            "$\\hat{A}_{12}$ estima a probabilidade de o primeiro algoritmo do par obter $\\delta$ menor que o segundo;",
            "valores acima de 0,5 favorecem o primeiro. Em negrito, $p<0{,}05$.",
            f"Teste de Friedman sobre o $\\delta$ médio por instância ($N={global_['blocos']}$):",
            f"$\\chi^2_F={decimal_mat(global_['chi2'], 2)}$, $p={decimal_mat(global_['p'], 2)}$;",
            f"postos médios {postos}. Wilcoxon pareado com Holm: {resumo_pares}.",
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
    global_["pares"].to_csv(dados / "testes_globais.csv", index=False, float_format="%.6g")
    exatos.to_csv(dados / "exatos.csv", index=False)
    instancias.to_csv(dados / "instancias.csv", index=False, float_format="%.4g")
    pd.DataFrame(
        [{"chi2": global_["chi2"], "p": global_["p"], "iman_davenport": global_["iman_davenport"], "p_iman": global_["p_iman"],
          **{f"posto_{a}": global_["postos"][a] for a in ALGORITMOS}}]
    ).to_csv(dados / "friedman.csv", index=False, float_format="%.6g")
