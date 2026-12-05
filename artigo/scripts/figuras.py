import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

from dados import ALGORITMOS, FIGURAS, ROTULOS, ROTULOS_MODELO

LARGURA = 5.9
CINZAS = {"grasp": "0.95", "sa": "0.70", "tabu": "0.40"}
HACHURAS = {"grasp": "", "sa": "////", "tabu": ""}
MARCADORES_META = {"grasp": "o", "sa": "s", "tabu": "^"}
MARCADORES_EXATO = {"milp": "D", "miqp": "v"}
TINTA = "0.15"
GRADE = "0.85"


def estilo():
    plt.rcParams.update(
        {
            "font.family": "serif",
            "font.serif": ["STIXGeneral", "Nimbus Roman", "Times New Roman", "DejaVu Serif"],
            "mathtext.fontset": "stix",
            "font.size": 8.5,
            "axes.titlesize": 8.5,
            "axes.labelsize": 8.5,
            "xtick.labelsize": 7.5,
            "ytick.labelsize": 7.5,
            "legend.fontsize": 7.5,
            "axes.edgecolor": "0.35",
            "axes.linewidth": 0.6,
            "xtick.color": "0.25",
            "ytick.color": "0.25",
            "xtick.major.width": 0.6,
            "ytick.major.width": 0.6,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "axes.grid.axis": "y",
            "grid.color": GRADE,
            "grid.linewidth": 0.5,
            "pdf.fonttype": 42,
            "savefig.bbox": "tight",
            "savefig.pad_inches": 0.02,
        }
    )


def virgula(eixo):
    formatador = matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}".replace(".", ","))
    eixo.yaxis.set_major_formatter(formatador)


def boxplot_desvios(execucoes, ordem):
    figura, eixos = plt.subplots(2, 5, figsize=(LARGURA, 2.9))
    for eixo, (instancia, n) in zip(eixos.flat, ordem):
        dados = [
            execucoes.query("instancia == @instancia and modelo == @a")["gap_pct"].to_numpy() for a in ALGORITMOS
        ]
        caixas = eixo.boxplot(
            dados,
            widths=0.62,
            patch_artist=True,
            medianprops={"color": TINTA, "linewidth": 1.1},
            whiskerprops={"color": "0.3", "linewidth": 0.6},
            capprops={"color": "0.3", "linewidth": 0.6},
            boxprops={"edgecolor": "0.2", "linewidth": 0.6},
            flierprops={"marker": "o", "markersize": 2.2, "markerfacecolor": "none", "markeredgecolor": "0.35", "markeredgewidth": 0.5},
        )
        for caixa, algoritmo in zip(caixas["boxes"], ALGORITMOS):
            caixa.set_facecolor(CINZAS[algoritmo])
            caixa.set_hatch(HACHURAS[algoritmo])
        eixo.scatter(range(1, 4), [d.mean() for d in dados], marker="x", s=9, color=TINTA, linewidths=0.7, zorder=3)
        eixo.set_title(f"{instancia} ($n={n}$)", pad=3)
        eixo.set_xticks(range(1, 4), [ROTULOS[a] for a in ALGORITMOS])
        eixo.set_ylim(bottom=min(0, eixo.get_ylim()[0]))
        virgula(eixo)
    for eixo in eixos[:, 0]:
        eixo.set_ylabel(r"$\delta$ (%)")
    legenda = [Patch(facecolor=CINZAS[a], edgecolor="0.2", hatch=HACHURAS[a], linewidth=0.6, label=ROTULOS[a]) for a in ALGORITMOS]
    legenda.append(Line2D([], [], marker="x", linestyle="none", color=TINTA, markersize=4, label="média"))
    figura.legend(handles=legenda, loc="lower center", ncol=4, frameon=False, bbox_to_anchor=(0.5, -0.03))
    figura.tight_layout(h_pad=0.9, w_pad=0.5, rect=(0, 0.04, 1, 1))
    figura.savefig(FIGURAS / "boxplot_desvios.pdf")
    plt.close(figura)


def gap_gurobi(exatos):
    ordem = exatos.drop_duplicates("instancia")[["instancia", "n"]].to_numpy()
    posicoes = {instancia: i for i, (instancia, _) in enumerate(ordem)}
    figura, eixo = plt.subplots(figsize=(LARGURA, 1.9))
    deslocamento = {"milp": -0.12, "miqp": 0.12}
    preenchimento = {"milp": "0.25", "miqp": "white"}
    for modelo in ["milp", "miqp"]:
        parte = exatos.query("modelo == @modelo")
        x = np.array([posicoes[i] for i in parte["instancia"]]) + deslocamento[modelo]
        eixo.vlines(x, 0, parte["gap"], color="0.6", linewidth=0.8, zorder=1)
        eixo.scatter(
            x,
            parte["gap"],
            marker=MARCADORES_EXATO[modelo],
            s=26,
            facecolor=preenchimento[modelo],
            edgecolor=TINTA,
            linewidths=0.8,
            zorder=3,
            label=f"{ROTULOS_MODELO[modelo]}",
        )
    eixo.set_xticks(range(len(ordem)), [f"{i}\n($n={n}$)" for i, n in ordem])
    eixo.set_ylim(-3, 105)
    eixo.set_ylabel("gap do Gurobi (%)")
    eixo.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), frameon=False, ncol=2)
    virgula(eixo)
    figura.tight_layout()
    figura.savefig(FIGURAS / "gap_gurobi.pdf")
    plt.close(figura)


def tempos(exatos, resumo):
    figura, eixo = plt.subplots(figsize=(LARGURA, 2.4))
    for algoritmo in ALGORITMOS:
        parte = resumo.query("modelo == @algoritmo").groupby("n")["tempo"].mean()
        eixo.plot(
            parte.index,
            parte.to_numpy(),
            marker=MARCADORES_META[algoritmo],
            markersize=4.5,
            color=TINTA,
            markerfacecolor=CINZAS[algoritmo],
            markeredgewidth=0.7,
            linewidth=0.8,
            linestyle={"grasp": "-", "sa": "--", "tabu": ":"}[algoritmo],
            label=f"{ROTULOS[algoritmo]} (média de 30)",
        )
    exatos_medidos = exatos.query("fonte == 'resumo'")
    for modelo, desloc in [("milp", -0.35), ("miqp", 0.35)]:
        parte = exatos_medidos.query("modelo == @modelo")
        for provado, face in [(True, "0.25"), (False, "white")]:
            sub = parte[parte["provado"] == provado]
            eixo.scatter(
                sub["n"] + desloc,
                sub["tempo"],
                marker=MARCADORES_EXATO[modelo],
                s=24,
                facecolor=face,
                edgecolor=TINTA,
                linewidths=0.8,
                zorder=3,
            )
    eixo.axhline(300, color="0.5", linewidth=0.6, linestyle=(0, (4, 2)))
    eixo.text(42.6, 300, "limite\n300 s", va="center", ha="left", fontsize=7, color="0.3")
    eixo.set_yscale("log")
    eixo.set_ylim(2e-3, 1e3)
    eixo.set_xlim(10.5, 46.5)
    eixo.set_xticks([12, 15, 18, 20, 26, 30, 36, 42])
    eixo.set_xlabel("$n$")
    eixo.set_ylabel("tempo de relógio (s)")
    eixo.grid(True, which="major", axis="y")
    manipuladores, rotulos = eixo.get_legend_handles_labels()
    extras = [
        Line2D([], [], marker=MARCADORES_EXATO[m], linestyle="none", markerfacecolor="0.25", markeredgecolor=TINTA, markersize=5, label=f"{ROTULOS_MODELO[m]}")
        for m in ["milp", "miqp"]
    ]
    extras.append(Line2D([], [], marker="o", linestyle="none", markerfacecolor="white", markeredgecolor=TINTA, markersize=5, label="vazio: sem prova de otimalidade"))
    eixo.legend(handles=manipuladores + extras, labels=rotulos + [e.get_label() for e in extras], loc="lower center", bbox_to_anchor=(0.5, 1.0), frameon=False, ncol=3)
    figura.tight_layout()
    figura.savefig(FIGURAS / "tempos.pdf")
    plt.close(figura)


def gerar(execucoes, exatos, resumo, ordem):
    FIGURAS.mkdir(parents=True, exist_ok=True)
    estilo()
    boxplot_desvios(execucoes, ordem)
    gap_gurobi(exatos)
    tempos(exatos, resumo)
