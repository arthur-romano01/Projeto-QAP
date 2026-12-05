import conferir
import estatistica
import figuras
import tabelas
from dados import TABELAS, execucoes, gurobi, instancias


def main():
    corridas = execucoes()
    exatos = gurobi()
    base = instancias()
    resumo = estatistica.resumo_metaheuristicas(corridas)
    global_ = estatistica.teste_global(resumo)
    testes = estatistica.testes_por_instancia(corridas)
    vencedores = estatistica.vencedores(resumo, testes)

    tabelas.gerar(base, exatos, resumo, testes, global_, vencedores)
    figuras.gerar(corridas, exatos, resumo, base[["instancia", "n"]].to_numpy())

    texto = conferir.relatorio(corridas, resumo, exatos)
    correlacoes = estatistica.correlacao_dominancia(resumo, base)
    texto += "\n\nSpearman entre dominância e δ médio (N=10):\n" + "\n".join(
        f"{algoritmo}: rho={rho:.3f} p={p:.4f}" for algoritmo, (rho, p) in correlacoes.items()
    )
    texto += (
        f"\n\nFriedman: chi2={global_['chi2']:.3f} p={global_['p']:.4f}; Iman-Davenport F={global_['iman_davenport']:.3f} p={global_['p_iman']:.4f}"
        f"\npostos médios: {global_['postos'].round(2).to_dict()}"
        f"\n{global_['pares'].round(4).to_string()}"
        f"\n\ncomparações por instância com p_holm < 0,05: {(testes['p_holm'] < 0.05).sum()} de {len(testes)}"
        f"\n{vencedores.to_string()}\n"
    )
    (TABELAS / "dados" / "conferencia.txt").write_text(texto, encoding="utf-8")
    print(texto)


if __name__ == "__main__":
    main()
