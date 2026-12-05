# Achados

Números gerados por `artigo/scripts/gerar.py`; a conferência completa está em `artigo/tabelas/dados/conferencia.txt`.

## O que bate

- `results/benchmark/resumo.md` × `execucoes.csv`: as 30 linhas (média, DP, melhor, ótimos, tempo) batem.
- Tabela de metaheurísticas do README × CSV: as 30 células batem.
- `results/gurobi/resumo.md`: desvio, gap (`(solução − limitante)/solução`) e a coluna "Melhor metaheurística" batem com o recálculo e com o mínimo do CSV.
- `results/resultados_*.md`: recalculei o custo das 30 alocações publicadas a partir das matrizes; todas são permutações válidas e todos os custos batem. Isso confirma que o custo acumulado pelos deltas não deriva.
- O código do benchmark não mudou desde o commit que gerou o CSV (`229350a`); o único arquivo de `Metaheurísticas/` alterado depois foi `main.py` (`31043bd`), que o benchmark não usa.

## Inconsistências e pontos em aberto

1. **Nota (\*) do Gurobi** (`ste36a` MILP e `sko42` MIQP). O relógio marcou ~19 170 s, mas o trabalho é o de uma execução de 300 s. Com `TimeLimit` medido em tempo de relógio, o Gurobi para assim que retoma, então solução e limitante correspondem a no máximo 300 s de trabalho e podem ser usados. Duas observações:
   - As duas execuções afetadas são de instâncias diferentes. Isso não bate com "os dois modelos em paralelo" por instância descrito no próprio `resumo.md`. Como foi o agendamento?
   - Dois processos parando e retomando no mesmo segundo também é compatível com suspensão da máquina, não só com a renovação do token WLS. O `journalctl` da data mostraria uma suspensão, se houve.
2. **"Dividindo 12 threads"**. O código não define `Threads` (`Modelo-Matemático/main.py:30-31`, `qap_quadratic.py:30-32`). Se nada foi configurado fora do código, cada processo usou o padrão (todos os núcleos lógicos) e os dois disputaram os 12 threads. Os tempos de 300 s não mudam, mas o progresso de cada modelo dentro do limite fica menor que numa execução isolada.
3. **`chr15a` fora da tabela do Gurobi**. Só houve um teste de 15 s. O README (`0d5173d`) traz 8 s (MIQP) e 12 s (MILP), de outra rodada com limite de 600 s e a máquina livre. As tabelas geradas usam "< 15 s". Sugestão: rodar `chr15a` no mesmo protocolo das demais.
4. **README × `gurobi/resumo.md` em `nug12` e `had18`**. São rodadas diferentes: `nug12` 17 s / 88 s no README contra 21,5 s / 110,6 s no resumo; `had18` MIQP 5358 com limitante 1664 (600 s, README) contra 5360 com limitante 1270 (300 s, resumo). O artigo deve citar uma única rodada. As tabelas usam o `resumo.md`.
5. **Máquina e concorrência do benchmark**. O `resumo.md` registra 8 processos. Nesta máquina (i5-12400F, 12 threads) o padrão seria 6. Se foi aqui com `--processos 8`, há mais processos que núcleos físicos, e os tempos da tabela de metaheurísticas incluem essa disputa.
6. **`comparativo_geral.md` e `resultados_*.md` não são comparáveis ao benchmark**. `Metaheurísticas/main.py:12` chama `executar` sem orçamento e sem semente. Com isso, o SA faz sempre 270 × 150 = 40 500 avaliações (contra 688 800 no benchmark em `sko42`) e o GRASP faz 150 iterações sem limite de avaliações. Os resultados são de uma execução e não reproduzíveis. Melhor não usar no artigo. O rótulo "Gap p/ Exato" (`relatorio.py:19`) é o desvio ao ótimo da QAPLIB, não a distância ao método exato.
7. **α do GRASP**. O padrão da assinatura é 0,15 (`grasp.py:59`), o valor usado é 0,35 (`grasp.py:87`). O README não diz o valor. O artigo deve dizer 0,35.
8. **"Orçamento igual" tem três ressalvas pequenas**: o SA usa de 99,7 % a 99,99 % do orçamento (divisão por 270 níveis, `sa.py:19-21`); a construção do GRASP não conta no orçamento (`grasp.py:70-73`); a BT conta como avaliação uma leitura da matriz de deltas, cujo custo real é bem menor que o de um `delta_troca` (ver achado 3).
9. **Prazo tabu**. "Lista tabu de tamanho 10" proíbe a troca nas 9 iterações seguintes (`delta.py:83,93-94`). Vale escrever assim no artigo.
10. **Mesma solução inicial para SA e BT**. Com a mesma semente, os dois começam da mesma permutação (`sa.py:24-25`, `busca_tabu.py:23-24`). Não é erro; vale uma frase no protocolo.

## Achados mais fortes

1. **O Gurobi só prova o ótimo até n = 15, e em `els19` pela formulação quadrática.** Nas outras sete instâncias (n de 18 a 42), o gap final em 300 s fica entre 69,8 % e 100 %; em `sko42` o limitante dos dois modelos é 0. Na mesma faixa, o δ da melhor solução do Gurobi chega a 5,33 % (`sko42`) e 5,12 % (`kra30a`).
2. **Mesmo sem escolher o melhor algoritmo por instância, o GRASP supera o Gurobi nessas sete instâncias.** O δ médio do GRASP em 30 execuções é menor que o δ da melhor solução do Gurobi em 7 de 7 (por exemplo, `sko42`: 1,32 % contra 5,33 %; `rou20`: 1,00 % contra 3,79 %; a margem mais estreita é `ste36a`: 3,91 % contra 3,97 %), gastando no máximo 0,92 s contra 300 s. Considerando as 90 execuções de cada instância, alguma metaheurística atinge o ótimo em 8 das 10; as exceções são `nug30` (melhor δ 0,07 %) e `ste36a` (0,23 %).
3. **Nenhuma metaheurística vence no geral; o vencedor depende da instância.** Friedman sobre os δ médios: χ² = 1,80, p = 0,41; postos médios GRASP 1,7, SA 2,0, BT 2,3; Wilcoxon com Holm, todos os pares com p ≥ 0,48. Por instância, 20 das 30 comparações são significativas (Mann–Whitney com Holm, 5 %), e o melhor algoritmo supera os outros dois com significância em 4 instâncias: `had18` (GRASP), `rou20` (BT), `ste36a` e `sko42` (SA). Padrão descritivo: o GRASP tem o menor δ médio em 5 das 6 instâncias com n ≤ 26, e o SA em 3 das 4 maiores.
4. **Mesmo orçamento de avaliações não significa mesmo tempo.** Tempo por avaliação: BT 0,09–0,16 µs, GRASP 1,3–8,4 µs, SA 10,6–14,7 µs. O SA leva de 68 a 172 vezes o tempo da BT (`sko42`: 9,29 s contra 0,088 s). A causa está no código: o laço do SA é Python puro e chama o delta uma vez por avaliação (`sa.py:39-49`), enquanto a BT roda inteira em Numba e lê deltas já calculados (`delta.py:67-102`). Com orçamento de tempo, em vez de avaliações, a BT teria ordens de grandeza mais iterações, então o ranking do achado 3 vale só para orçamento de avaliações.
5. **A formulação quadrática dá limitantes melhores que a Kaufman–Broeckx na maioria dos casos.** Nas oito instâncias em que ao menos um modelo não prova o ótimo, o MIQP tem limitante maior em 5 (`had18`, `els19`, `kra30a`, `nug30`, `ste36a`), o MILP em 2 (`rou20`, `bur26a`), e há empate em 0 em `sko42`. Em `els19` o MIQP prova o ótimo em 6,3 s, enquanto o MILP termina com gap de 14,79 %; em `nug12` o MIQP prova em 21,5 s contra 110,6 s. Os limitantes do MILP são muito fracos (`nug30`: 119 para um ótimo de 6124), o que é coerente com a fraqueza conhecida da relaxação linear de Kaufman–Broeckx. Nas soluções, nenhum domina: o MIQP é melhor em 4 instâncias, o MILP em 3, e há 3 empates.

Exploratório, sem força para afirmação causal: as instâncias de maior dominância são as mais difíceis para os três algoritmos (`els19` 530, `ste36a` 400, `chr15a` 327). Spearman entre dominância e δ médio, N = 10: GRASP ρ = 0,71 (p = 0,02), BT ρ = 0,70 (p = 0,03), SA ρ = 0,60 (p = 0,07). A BT é a mais instável nessas instâncias (`els19`: DP de 16,5 pontos, pior execução 57,4 %).
