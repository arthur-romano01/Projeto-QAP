# Revisão bibliográfica

Todas as 36 entradas de `artigo/refs.bib` foram conferidas em 2026-12-05 pelo DOI (Crossref ou DataCite) ou pela URL. O arquivo compila com `sbpo.bst` sem avisos do BibTeX. O campo `doi` é ignorado pelo `sbpo.bst` e fica só para conferência; `url` só aparece nas duas referências web, para não gastar espaço.

O template carrega `natbib`: use `\citet{}` (Autor (ano)) e `\citep{}` ([Autor, ano]).

Nome do problema: a literatura brasileira usa "Problema Quadrático de Alocação (PQA)" \citep{loiola:04, rangel:99}; o repositório usa "Problema de Atribuição Quadrática". Decisão do grupo.

## Referências

### Clássicos e formulação

| Chave | O que traz | Onde |
|---|---|---|
| `koopmans:57` | Define o QAP (formulação Koopmans-Beckmann) para localizar atividades econômicas com fluxos entre si. | Introdução, formulação (MIQP) |
| `lawler:63` | Generaliza o QAP (custos de quatro índices) e propõe a primeira linearização, com $O(n^4)$ variáveis. | Formulação, contraste com KB |
| `sahni:76` | QAP é NP-difícil, e até obter solução $\varepsilon$-aproximada é NP-difícil. | Introdução |
| `kaufman:78` | Linearização compacta: $n^2$ binárias, $n^2$ contínuas, $O(n^2)$ restrições. É o MILP do repositório. | Formulação (MILP) |
| `zhang:13` | Estuda a família KB em resolvedores MILP de propósito geral; KB é a menor linearização, mas de relaxação fraca, e propõem versões apertadas. Explica o limitante baixo do MILP em `had18`. | Formulação, discussão dos resultados exatos |
| `burkard:09` | Livro de referência sobre problemas de atribuição, com capítulos sobre o QAP. | Introdução |
| `loiola:07` | Survey amplo: formulações, limitantes, métodos exatos e heurísticos. | Introdução, revisão |
| `loiola:04` | Revisão em português, na revista da SOBRAPO. | Revisão |

### Instâncias e aplicações

| Chave | O que traz | Onde |
|---|---|---|
| `burkard:97` | Artigo da QAPLIB; descreve origem das instâncias e valores conhecidos. | Experimentos |
| `qaplib:web` | Site atual da QAPLIB (espelho Lehigh, tabela de 2012). | Experimentos |
| `nugent:68` | Origem das instâncias `nug`. | Experimentos (opcional) |
| `elshafei:77` | Layout de hospital como QAP; origem da instância `els19`. | Introdução (aplicação), experimentos |
| `cubukcuoglu:21` | Aplicação recente: reforma de layout hospitalar 3D como QAP com distâncias geodésicas. | Introdução (aplicação) |

### Métodos exatos e limitantes

| Chave | O que traz | Onde |
|---|---|---|
| `anstreicher:02` | Branch-and-bound com limitantes de programação quadrática convexa em grade computacional; primeira prova de otimalidade de `nug30`. | Introdução, revisão |
| `hahn:12` | Limitante RLT nível 3, entre os mais fortes conhecidos. | Revisão |
| `oliveira:18` | ADMM para a relaxação SDP do QAP: limitantes fortes a custo menor. | Revisão |
| `date:19` | Dual ascent do RLT2 paralelizado em GPUs (Blue Waters) para limitantes e soluções exatas de instâncias grandes. | Revisão |
| `fujii:21` | Branch-and-bound com relaxação DNN Lagrangiana em paralelo massivo; resolve `tai30a` e `sko42` pela primeira vez. Relatório técnico ZIB, sem versão em periódico encontrada. | Revisão, experimentos (ótimo do `sko42`) |

### Metaheurísticas

| Chave | O que traz | Onde |
|---|---|---|
| `kirkpatrick:83` | Simulated Annealing. | Metaheurísticas (SA) |
| `burkard:84` | Primeira aplicação de SA ao QAP. | Metaheurísticas (SA) |
| `connolly:90` | Esquema de resfriamento melhorado de SA para o QAP. | Metaheurísticas (SA) |
| `feo:95` | GRASP: construção gulosa aleatorizada com RCL + busca local. | Metaheurísticas (GRASP) |
| `li:94` | GRASP para o QAP. | Metaheurísticas (GRASP) |
| `rangel:99` | GRASP para o PQA, com busca local modificada; em português. | Revisão (opcional) |
| `resende:16` | Livro sobre GRASP. | Metaheurísticas (GRASP), opcional |
| `glover:86` | Origem do termo busca tabu. | Metaheurísticas (BT) |
| `glover:89` | Busca tabu, parte I: lista tabu, aspiração. | Metaheurísticas (BT) |
| `taillard:91` | Robust tabu search para o QAP; avaliação de trocas em $O(n)$ e atualização da matriz de $\Delta$ em $O(1)$ por par não afetado. Base do `delta.py` e da Busca Tabu do repositório. | Metaheurísticas (BT, avaliação delta) |
| `benlic:13` | Breakout Local Search: perturbação adaptativa; referência do estado da arte por anos. | Revisão |
| `mihic:18` | Solver genérico por decomposição aleatória + perturbação, testado em mais de 400 instâncias do QAP. | Revisão |
| `dokeroglu:19` | Colônia de abelhas artificial com busca tabu, paralela; 125 das 134 instâncias da QAPLIB resolvidas até o ótimo/melhor conhecido. | Revisão |
| `silva:21` | Survey de variantes do QAP e busca tabu iterada memética paralela (PMITS). | Revisão |
| `misevicius:24` | Algoritmo genético híbrido com busca tabu iterada hierárquica; instâncias até $n=729$. | Revisão |
| `panwar:26` | Grey wolf optimizer híbrido com busca tabu; melhor conhecido em 110 das 134 instâncias da QAPLIB (dado do resumo, tabelas não conferidas). | Revisão |

### Ferramentas

| Chave | O que traz | Onde |
|---|---|---|
| `gurobi:25` | Manual do Gurobi. O repositório pede `gurobipy>=11`; ajuste o ano/versão para o usado nos testes. | Experimentos |
| `lam:15` | Numba, compilador JIT para Python. | Implementação |

### Deixadas de fora

- Abdel-Basset et al. (2018), *A comprehensive review of quadratic assignment problem* (J. Ambient Intell. Humaniz. Comput., doi 10.1007/s12652-018-0917-x): **retratado**, segundo o Crossref.
- Wang, Yan e Yang (2021), redes neurais para o QAP de Lawler (IEEE TPAMI): confirmado, mas fora do escopo e o Crossref ainda não traz volume e páginas.
- Fujii et al. (2024), `tai256c` (arXiv 2401.09439): só preprint.
- Glover, Kochenberger e Du (2019), QUBO (4OR): confirmado, mas tangencial.
- Huber e Riedl (arXiv 1710.02472), comparação de linearizações: não achei versão publicada.
- Não encontrei survey de QAP de 2022–2026 em periódico, nem artigo de QAP nos anais do SBPO.

## Ótimos conhecidos (`Metaheurísticas/config.py`)

Conferidos contra a tabela da QAPLIB no espelho de Lehigh (atualizada em 20/04/2012). O espelho da Polytechnique Montréal (`qaplib.mgi.polymtl.ca`) não resolveu DNS em 2026-12-05.

| Instância | `config.py` | QAPLIB | Status |
|---|---|---|---|
| nug12 | 578 | 578 | ótimo |
| chr15a | 9896 | 9896 | ótimo |
| had18 | 5358 | 5358 | ótimo |
| els19 | 17212548 | 17212548 | ótimo |
| rou20 | 725522 | 725522 | ótimo |
| bur26a | 5426670 | 5426670 | ótimo |
| kra30a | 88900 | 88900 | ótimo |
| nug30 | 6124 | 6124 | ótimo |
| ste36a | 9526 | 9526 | ótimo |
| sko42 | 15812 | 15812 | ver abaixo |

Os 10 valores batem. Em `sko42`, a tabela de 2012 marca 15812 como melhor solução conhecida (Ro-TS) com limitante 14934, sem prova. A otimalidade foi provada depois por \citet{fujii:21}. No artigo, chame os 10 valores de ótimos e cite `fujii:21` para o `sko42`.

## Texto proposto para a seção de Revisão Bibliográfica

Cerca de 730 palavras; cita as 36 entradas do `refs.bib`.

```latex
\section{Revis\~ao Bibliogr\'afica}

O Problema de Atribui\c{c}\~ao Quadr\'atica (QAP) foi proposto por \citet{koopmans:57} para modelar a localiza\c{c}\~ao de atividades econ\^omicas: $n$ instala\c{c}\~oes devem ocupar $n$ locais, e o custo de cada par depende do fluxo entre as instala\c{c}\~oes e da dist\^ancia entre os locais escolhidos. \citet{lawler:63} generalizou o problema para custos de quatro \'indices. \citet{sahni:76} mostraram que o QAP \'e NP-dif\'icil e que obter uma solu\c{c}\~ao $\varepsilon$-aproximada tamb\'em \'e, o que o coloca entre os problemas combinat\'orios mais dif\'iceis na pr\'atica. Panoramas do problema est\~ao em \citet{loiola:07}, \citet{loiola:04} e \citet{burkard:09}.

As aplica\c{c}\~oes cl\'assicas s\~ao de leiaute. \citet{elshafei:77} modelou a distribui\c{c}\~ao de departamentos de um hospital como um QAP, origem da inst\^ancia \texttt{els19} usada neste trabalho, e \citet{nugent:68} propuseram as inst\^ancias \texttt{nug}, ainda hoje refer\^encia. O tema segue atual: \citet{cubukcuoglu:21} tratam a reforma do leiaute de um hospital em tr\^es dimens\~oes como um QAP com dist\^ancias geod\'esicas. Para comparar m\'etodos, a comunidade usa a QAPLIB \citep{burkard:97, qaplib:web}, que re\'une as inst\^ancias e os melhores valores conhecidos.

\subsection{Formula\c{c}\~oes e m\'etodos exatos}

A formula\c{c}\~ao de Koopmans-Beckmann tem fun\c{c}\~ao objetivo quadr\'atica em vari\'aveis bin\'arias e restri\c{c}\~oes de atribui\c{c}\~ao. Para usar resolvedores lineares, o problema \'e linearizado. A lineariza\c{c}\~ao de \citet{lawler:63} introduz $O(n^4)$ vari\'aveis; a de \citet{kaufman:78} usa apenas $n^2$ vari\'aveis bin\'arias, $n^2$ cont\'inuas e $O(n^2)$ restri\c{c}\~oes, e por isso \'e a menor da literatura. O custo dessa compacidade \'e uma relaxa\c{c}\~ao linear fraca: \citet{zhang:13} estudam a fam\'ilia de Kaufman-Broeckx em resolvedores MILP de prop\'osito geral e prop\~oem vers\~oes apertadas dessas restri\c{c}\~oes.

Os m\'etodos exatos bem-sucedidos combinam \textit{branch-and-bound} com limitantes inferiores fortes. \citet{anstreicher:02} provaram pela primeira vez a otimalidade de \texttt{nug30} com limitantes de programa\c{c}\~ao quadr\'atica convexa em uma grade computacional. Limitantes baseados na t\'ecnica de reformula\c{c}\~ao-lineariza\c{c}\~ao (RLT) est\~ao entre os mais fortes conhecidos \citep{hahn:12}, e \citet{date:19} paralelizaram o RLT de n\'ivel 2 em GPUs para tratar inst\^ancias grandes. Relaxa\c{c}\~oes semidefinidas resolvidas por ADMM d\~ao limitantes de qualidade a custo menor \citep{oliveira:18}. Com relaxa\c{c}\~oes duplamente n\~ao negativas e paralelismo massivo, \citet{fujii:21} resolveram \texttt{tai30a} e \texttt{sko42} pela primeira vez. Mesmo assim, provar a otimalidade continua invi\'avel para muitas inst\^ancias com $n$ acima de 30, o que motiva o uso de metaheur\'isticas.

\subsection{Metaheur\'isticas}

As metaheur\'isticas para o QAP representam a solu\c{c}\~ao como uma permuta\c{c}\~ao e exploram a vizinhan\c{c}a de trocas de pares. O \textit{Simulated Annealing} \citep{kirkpatrick:83} aceita pioras com probabilidade que decresce com a temperatura; foi aplicado ao QAP por \citet{burkard:84}, e \citet{connolly:90} prop\^os um esquema de resfriamento espec\'ifico para o problema. O GRASP \citep{feo:95, resende:16} alterna uma constru\c{c}\~ao gulosa aleatorizada, guiada por uma lista restrita de candidatos, com busca local; \citet{li:94} o adaptaram ao QAP, e \citet{rangel:99} propuseram uma busca local modificada para a mesma vers\~ao.

A busca tabu \citep{glover:86, glover:89} usa mem\'oria de curto prazo para proibir movimentos recentes e um crit\'erio de aspira\c{c}\~ao para liberar movimentos tabu que melhoram a melhor solu\c{c}\~ao. A \textit{Robust Tabu Search} de \citet{taillard:91} tornou-se refer\^encia para o QAP. Al\'em de sortear a dura\c{c}\~ao tabu, ela calcula a varia\c{c}\~ao de custo de uma troca em $O(n)$ e atualiza em $O(1)$ a varia\c{c}\~ao das trocas que n\~ao envolvem as posi\c{c}\~oes alteradas, o que reduz o custo de uma varredura completa da vizinhan\c{c}a. Essa avalia\c{c}\~ao incremental \'e a base das tr\^es metaheur\'isticas deste trabalho.

Os m\'etodos mais competitivos dos \'ultimos anos s\~ao h\'ibridos que usam busca tabu como intensifica\c{c}\~ao. A \textit{Breakout Local Search} \citep{benlic:13} alterna busca local e perturba\c{c}\~oes de intensidade adaptativa. \citet{dokeroglu:19} combinam col\^onia de abelhas artificial e busca tabu em paralelo e atingem os melhores valores conhecidos em 125 das 134 inst\^ancias da QAPLIB. \citet{silva:21} revisam variantes do QAP e prop\~oem uma busca tabu iterada mem\'etica paralela que resolve todas elas no mesmo arcabou\c{c}o. \citet{misevicius:24} usam um algoritmo gen\'etico com busca tabu iterada hier\'arquica em inst\^ancias com at\'e 729 instala\c{c}\~oes, e \citet{panwar:26} hibridizam o \textit{grey wolf optimizer} com busca tabu. Em outra linha, \citet{mihic:18} mostram que um resolvedor gen\'erico por decomposi\c{c}\~ao aleat\'oria compete com heur\'isticas espec\'ificas para o QAP.

\subsection{Posicionamento deste trabalho}

Este trabalho compara, nas mesmas dez inst\^ancias da QAPLIB, as duas formula\c{c}\~oes exatas mais simples de implementar em um resolvedor comercial, a quadr\'atica de \citet{koopmans:57} e a linearizada de \citet{kaufman:78}, ambas no Gurobi \citep{gurobi:25}, e tr\^es metaheur\'isticas cl\'assicas (GRASP, \textit{Simulated Annealing} e busca tabu) com a avalia\c{c}\~ao incremental de \citet{taillard:91} compilada com Numba \citep{lam:15}. O objetivo n\~ao \'e superar o estado da arte, mas medir, com or\c{c}amento igual, at\'e onde cada abordagem chega e por qu\^e.
```

Ajustes antes de usar no artigo:

- O artigo final não usa a busca tabu: a revisão do artigo cita só GRASP e SA, e \citet{taillard:91} apenas pela avaliação de $\Delta$ em $O(n)$.
- "Essa avaliação incremental é a base das três metaheurísticas": o README diz que as três usam o delta em $O(n)$ e só a Busca Tabu mantém a matriz de $\Delta$. Confira e ajuste a frase.
- Espaço: com 36 entradas a bibliografia ocupa perto de 3 páginas. Se faltar espaço, corte primeiro `nugent:68`, `rangel:99`, `resende:16`, `loiola:04`, `connolly:90`, `glover:86` e `mihic:18`.
- O parágrafo de posicionamento descreve o projeto pelo README; o lead ou o grupo confirmam o objetivo.
