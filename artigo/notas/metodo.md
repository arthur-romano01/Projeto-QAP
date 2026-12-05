# Método: o que está implementado

Referências no formato `arquivo:linha`, relativas à raiz do repositório. Itens marcados **Pergunta** não dá para responder pelo código.

## Instâncias e leitura

- Dez instâncias em `data/instances/*.dat`. Formato: `n`, depois duas matrizes `n×n`. A primeira é lida como distâncias e a segunda como fluxos, tanto nas metaheurísticas (`Metaheurísticas/leitor.py:12-17`) quanto nos modelos exatos (`Modelo-Matemático/main.py:7-14`, `Modelo-Matemático/qap_quadratic.py:7-14`).
- Valores ótimos usados como referência: `Metaheurísticas/config.py:7-18`. Todos os custos e desvios do benchmark são calculados contra essa tabela (`Metaheurísticas/benchmark.py:39,49`).
- `bur26a` é a única com matrizes assimétricas e diagonal não nula (verificado lendo os arquivos; ver `tabelas/dados/instancias.csv`). A fórmula do delta trata esse caso (conferido numericamente, abaixo).
- **Pergunta:** o valor de `sko42` (15812) é ótimo provado ou melhor conhecido na QAPLIB? O código chama todos de "ótimo" (`config.py:7`).

## Representação e avaliação delta (`Metaheurísticas/algoritmos/delta.py`)

- Solução: permutação `p` de `0..n-1`. Vizinhança: troca de duas posições (2-troca), com `n(n-1)/2` vizinhos. O README chama de "2-opt"; no artigo convém dizer "troca de pares".
- `delta_troca` (`delta.py:5-14`): variação de custo de trocar `p[r]` e `p[s]` em O(n), válida para matrizes assimétricas e diagonal não nula.
- `matriz_deltas` (`delta.py:17-24`) e `atualizar_deltas` (`delta.py:27-41`): matriz com o delta de todas as trocas; após a troca `(r,s)`, os pares que tocam `r` ou `s` são recalculados em O(n) e os demais atualizados em O(1) (Taillard). Custo por iteração: O(n²).
- Tudo compilado com `@njit(cache=True)` do Numba (`delta.py:5,17,27,44,67`).
- Conferência feita para este documento: reimplementei as três funções em Python puro e comparei com o custo recalculado do zero em 200 instâncias aleatórias assimétricas com diagonal não nula (n de 4 a 8): zero divergências, tanto no delta quanto na atualização incremental.
- Convenção de custo difere entre algoritmos, sem efeito no valor: GRASP usa `p[local] = instalação` e custo `Σ F[p,p]·D` (`grasp.py:13-15`, delta chamado com `a=D, b=F` em `grasp.py:54-56`); SA e BT usam `p[instalação] = local` e custo `Σ F·D[p,p]` (`sa.py:14-16`, `busca_tabu.py:13-15`, delta com `a=F, b=D`).

## GRASP (`Metaheurísticas/algoritmos/grasp.py`)

- **Construção** (`grasp.py:28-50`): `n` passos. Em cada um, calcula o custo incremental de todos os pares (instalação livre, local livre) em relação às já alocadas (`grasp.py:17-26`), ordena (`argsort` estável, `grasp.py:35`) e sorteia uniformemente um par da RCL = pares com custo `≤ c_min + α(c_max − c_min)` (`grasp.py:37-41`). No primeiro passo todos os custos são 0, então o primeiro par é sorteado entre os `n²`.
- **Busca local** (`delta.py:44-64`): primeira melhora na 2-troca, varrendo `(i,j)` em ordem lexicográfica e recomeçando do início após cada troca aceita (`delta.py:57-63`). Para em ótimo local ou quando o orçamento acaba (`delta.py:53-54`).
- **Laço** (`grasp.py:59-79`): repete construção + busca local e guarda a melhor. Com orçamento, o número de iterações deixa de limitar (`grasp.py:63`) e a parada é só pelo orçamento de avaliações (`grasp.py:62,67,72`).
- **Parâmetros usados**: `alfa = 0.35`, `max_iteracoes = 150` (`grasp.py:87`). A assinatura tem `alfa=0.15` como padrão (`grasp.py:59`), mas o registro passa 0.35 e é isso que o benchmark usa (`benchmark.py:35`; também impresso em `results/benchmark/resumo.md`).
- **Contagem do orçamento**: só as avaliações de delta da busca local contam (`grasp.py:72-73`). A construção não consome orçamento.
- **Pergunta:** quantas iterações de GRASP cabem no orçamento? O CSV não registra.

## Simulated Annealing (`Metaheurísticas/algoritmos/sa.py`)

- **Solução inicial**: permutação aleatória (`sa.py:24-26`).
- **Vizinho**: par `(i,j)` sorteado com `random.sample` (`sa.py:40`), delta em O(n) (`sa.py:41`).
- **Aceitação**: Metropolis, aceita se `Δ < 0` ou com probabilidade `exp(−Δ/T)` (`sa.py:43`).
- **Temperatura**: `T0 = 0.05 × custo inicial`, `Tf = T0 × 10⁻⁶` (`sa.py:32-33`); resfriamento geométrico `T ← 0.95 T` (`sa.py:51`).
- **Iterações por temperatura**: com orçamento, `níveis = ⌈ln(10⁻⁶)/ln(0.95)⌉ = 270` e `iter_por_temp = ⌊orçamento/270⌋` (`sa.py:19-21`). O parâmetro `iter_por_temp = 150` (`sa.py:65`) só vale sem orçamento.
- **Parada**: `T ≤ Tf` ou orçamento esgotado (`sa.py:35`). Na prática, 270 níveis; sobram de 30 a 260 avaliações do orçamento por causa da divisão inteira (CSV, coluna `avaliacoes`).
- **Parâmetros**: `taxa_temp_inicial = 0.05`, `fator_resfriamento = 1e-6`, `alfa = 0.95`, `iter_por_temp = 150` (`sa.py:61-66`).
- O laço interno é Python puro e chama `delta_troca` uma vez por avaliação (`sa.py:39-49`); só o delta é compilado.

## Busca Tabu (`Metaheurísticas/algoritmos/busca_tabu.py` e `delta.py:67-102`)

- **Solução inicial**: permutação aleatória (`busca_tabu.py:23-24`).
- **Movimento**: a cada iteração, a melhor troca de toda a vizinhança (melhor aprimorante ou menos piorante), lida da matriz de deltas (`delta.py:80-86`).
- **Memória tabu**: matriz `n×n` sobre o par trocado. A troca feita na iteração `it` fica tabu enquanto `it' < it + 10` (`delta.py:83,93-94`), ou seja, nas 9 iterações seguintes. Prazo fixo, sem sorteio.
- **Aspiração**: troca tabu é aceita se levar a custo menor que o melhor global (`delta.py:83`).
- **Todos tabu sem aspiração**: a iteração passa sem movimento (`delta.py:88-89`), mas conta no orçamento.
- **Parada**: número fixo de iterações `max_iteracoes = orçamento // (n(n-1)/2)`, ou seja, 800 (`busca_tabu.py:19-21`). Avaliações contadas = iterações × tamanho da vizinhança (`busca_tabu.py:21`).
- **Parâmetros**: `max_iteracoes = 800`, `tamanho_lista_tabu = 10` (`busca_tabu.py:42`).
- O laço inteiro roda em Numba (`delta.py:67`).

## Protocolo do benchmark (`Metaheurísticas/benchmark.py`)

- **Execuções**: 30 sementes, 0 a 29 (`benchmark.py:98,100,116`), para cada algoritmo e instância: 900 linhas no CSV.
- **Semente**: `random.seed(semente)` antes de cada execução (`benchmark.py:32`). Só o `random` do Python é usado como fonte de aleatoriedade; as rotinas Numba são determinísticas. Consequência: com a mesma semente, SA e BT partem da **mesma** permutação inicial (os dois chamam `random.shuffle` primeiro, `sa.py:24-25`, `busca_tabu.py:23-24`); o GRASP não.
- **Orçamento igual**: `800 × n(n−1)/2` avaliações de troca (`benchmark.py:30,99`). GRASP e BT usam o orçamento inteiro; SA usa de 99,7 % a 99,99 %.
- **Tempo**: `time.perf_counter()` só em volta de `executar` (`benchmark.py:34-36`); leitura da instância e conversão para `numpy` ficam de fora (`benchmark.py:29,33`).
- **Aquecimento do JIT**: cada processo do pool roda `aquecer_compilacao` ao iniciar (`benchmark.py:125`), que executa os três algoritmos numa instância 4×4 com orçamento 12 (`benchmark.py:19-23`). A compilação não entra no tempo medido. Há também cache em disco (`cache=True`).
- **Paralelismo**: `ProcessPoolExecutor` com `--processos` (padrão: metade dos núcleos lógicos, `benchmark.py:101`). O `resumo.md` registra 8 processos e 156 s no total. As execuções medidas competem entre si pela CPU.
- **Desvio**: `gap_pct = 100 (custo − ótimo)/ótimo` (`benchmark.py:49`). No artigo é o δ da Eq. (desvio); o "gap" fica reservado ao gap do Gurobi.

## Modelos exatos (`Modelo-Matemático/`)

### Kaufman–Broeckx, MILP (`main.py`)

- Variáveis: `x[i,j]` binária (instalação `i` no local `j`) e `w[i,j] ≥ 0` contínua (`main.py:33-34`). Total: `2n²`.
- Restrições de atribuição: `Σ_j x_ij = 1` e `Σ_i x_ij = 1` (`main.py:37-41`).
- Linearização: `w_ij ≥ Σ_k Σ_l f_ik d_jl x_kl − M_ij (1 − x_ij)` para todo `(i,j)` (`main.py:44-53`), com `M_ij = Σ_k Σ_l f_ik d_jl` (`main.py:46`), isto é, o produto da soma da linha `i` de F pela soma da linha `j` de D. Total: `n² + 2n` restrições.
- Objetivo: `min Σ w_ij` (`main.py:56-57`).

### Koopmans–Beckmann, MIQP (`qap_quadratic.py`)

- Variáveis: `x[i,j]` binária (`qap_quadratic.py:34`), `n²` no total; mesmas restrições de atribuição (`qap_quadratic.py:37-41`).
- Objetivo quadrático `min Σ f_ik d_jl x_ij x_kl` sobre os `n⁴` índices (`qap_quadratic.py:44-51`).
- `NonConvex = 2` (`qap_quadratic.py:32`).

### Parâmetros do Gurobi

- O código só define `TimeLimit` (`main.py:30-31`, `qap_quadratic.py:30-31`) e, no MIQP, `NonConvex = 2`. Todo o resto fica no padrão do Gurobi (tolerância de gap, número de threads, presolve).
- Execução registrada em `results/gurobi/resumo.md`: Gurobi 14.0.0, licença WLS acadêmica; `nug12` com limite de 600 s, um modelo por vez, 12 threads; demais com 300 s, os dois modelos em paralelo "dividindo 12 threads".
- **Pergunta:** o parâmetro `Threads` foi definido fora do código (`gurobi.env`, variável de ambiente)? Pelo código, cada processo usa o padrão do Gurobi (todos os núcleos lógicos), então dois em paralelo disputam os mesmos 12 threads em vez de dividi-los.
- **Pergunta:** `chr15a` só foi rodada num teste de 15 s. Vale rodar no mesmo protocolo das outras?

## Hardware e versões

- Gurobi 14.0.0 (`results/gurobi/resumo.md`). Requisitos mínimos: `gurobipy>=11.0.0`, `numpy>=1.24.0`, `numba>=0.68.0` (`requirements.txt`). README: "testado no 3.14".
- A máquina onde este documento foi gerado tem Intel Core i5-12400F (6 núcleos, 12 threads) e Python 3.14.7. É compatível com os "12 threads" do Gurobi.
- **Pergunta:** o benchmark rodou nesta máquina? O padrão de `--processos` nela seria 6, mas o `resumo.md` registra 8. Ou foi passado `--processos 8`, ou foi outra máquina (16 núcleos lógicos). Precisamos do processador, da RAM e das versões exatas de numpy e numba para a seção de experimentos.

## Análise estatística (`artigo/scripts/estatistica.py`)

- **Por que não paramétrico**: δ é limitado em 0, assimétrico e cheio de empates (GRASP atinge o ótimo em 29/30 execuções em `nug12` e `had18`). Média e desvio padrão descrevem, mas testes t não se aplicam.
- **Global**: teste de Friedman com as instâncias como blocos e o δ médio de cada algoritmo como valor (N = 10, k = 3), seguido de Wilcoxon pareado exato entre os pares de algoritmos sobre os mesmos 10 δ médios, com correção de Holm. É o procedimento recomendado para comparar algoritmos em várias instâncias (Demšar, 2006; Derrac et al., 2011). Também calculo a correção de Iman–Davenport. Limite: com 10 blocos o poder é baixo.
- **Por instância**: as 30 execuções de cada algoritmo são tratadas como amostras independentes. Não pareei por semente porque a semente só produz a mesma solução inicial para SA e BT, não para o GRASP, e as trajetórias divergem logo depois. Kruskal–Wallis como teste geral, Mann–Whitney bilateral para cada par e correção de Holm sobre as 30 comparações (10 instâncias × 3 pares). Tamanho de efeito: Â12 de Vargha–Delaney, a probabilidade de o primeiro algoritmo ter δ menor que o segundo (empates valem meio).
- **Tempo**: sem teste. As diferenças são de uma a duas ordens de grandeza e foram medidas com 8 processos concorrentes, então servem como indicação.
- **Dominância** (coluna da Tabela de instâncias): maior coeficiente de variação `100 σ/μ` entre as duas matrizes, sobre as `n²` entradas. Correlação com o δ médio: Spearman, N = 10, exploratória.

## Como reproduzir

```
python3 -m venv artigo/scripts/.venv
artigo/scripts/.venv/bin/pip install -r artigo/scripts/requirements.txt
artigo/scripts/.venv/bin/python artigo/scripts/gerar.py
```

Lê `results/benchmark/execucoes.csv`, `results/gurobi/resumo.md`, `results/resultados_*.md`, `results/comparativo_geral.md`, `README.md` e `data/instances/`. Escreve `artigo/tabelas/*.tex`, `artigo/tabelas/dados/*.csv`, `artigo/tabelas/dados/conferencia.txt` e `artigo/figuras/*.pdf`. A linha de `chr15a` dos exatos não está no `resumo.md` como tabela; vem da nota "ótimo provado em menos de 15 s pelos dois modelos" e está fixada em `artigo/scripts/dados.py` (`TEMPO_CHR15A`).

## Referências sugeridas para a estatística

- Demšar, J. (2006). Statistical comparisons of classifiers over multiple data sets. *JMLR* 7, 1–30.
- Derrac, J., García, S., Molina, D., Herrera, F. (2011). A practical tutorial on the use of nonparametric statistical tests as a methodology for comparing evolutionary and swarm intelligence algorithms. *Swarm and Evolutionary Computation* 1(1), 3–18.
- Vargha, A., Delaney, H. D. (2000). A critique and improvement of the CL common language effect size statistics of McGraw and Wong. *J. Educational and Behavioral Statistics* 25(2), 101–132.
- Holm, S. (1979). A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics* 6(2), 65–70.
