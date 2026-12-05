# Modelos exatos - Gurobi

- **Gerado em:** 23/11/2026
- **Modelos:** Kaufman-Broeckx (MILP, `Modelo-Matemático/main.py`) e Koopmans-Beckmann quadrático (MIQP, `Modelo-Matemático/qap_quadratic.py`)
- **Gurobi:** 14.0.0, licença acadêmica WLS
- **nug12:** limite de 600 s, um modelo por vez, 12 threads
- **Demais instâncias:** limite de 300 s, os dois modelos em paralelo, cada um no padrão do Gurobi (até 12 threads, sem parâmetro `Threads`), disputando os 12 processadores lógicos
- `chr15a` foi resolvida só num teste rápido de 15 s (ótimo provado em menos de 15 s pelos dois modelos)
- **Desvio** é a distância da melhor solução encontrada ao ótimo da QAPLIB. **Gap** é o gap do Gurobi entre a solução e o limitante inferior.
- **Melhor metaheurística** é o menor custo entre GRASP, SA e Busca Tabu nas 30 sementes de `results/benchmark/`.

| Instância | n | Ótimo | Modelo | Solução | Desvio (%) | Limitante | Gap (%) | Tempo (s) | Work units | Melhor metaheurística |
| :--- | :---: | ---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `nug12` | 12 | 578 | Kaufman-Broeckx | 578 | 0.00 | 578 | 0.00 | 110.6 | 35.61 | 578 |
| `nug12` | 12 | 578 | Quadrático | 578 | 0.00 | 578 | 0.00 | 21.5 | 7.14 | 578 |
| `had18` | 18 | 5358 | Kaufman-Broeckx | 5400 | 0.78 | 613 | 88.65 | 300.0 | 240.44 | 5358 |
| `had18` | 18 | 5358 | Quadrático | 5360 | 0.04 | 1270 | 76.31 | 300.0 | 165.40 | 5358 |
| `els19` | 19 | 17212548 | Kaufman-Broeckx | 17212548 | 0.00 | 14666080 | 14.79 | 300.0 | 154.26 | 17212548 |
| `els19` | 19 | 17212548 | Quadrático | 17212548 | 0.00 | 17212548 | 0.00 | 6.3 | 4.19 | 17212548 |
| `rou20` | 20 | 725522 | Kaufman-Broeckx | 759108 | 4.63 | 70199 | 90.75 | 300.0 | 258.28 | 725522 |
| `rou20` | 20 | 725522 | Quadrático | 752988 | 3.79 | 59944 | 92.04 | 300.3 | 204.46 | 725522 |
| `bur26a` | 26 | 5426670 | Kaufman-Broeckx | 5438944 | 0.23 | 1036554 | 80.94 | 301.3 | 277.12 | 5426670 |
| `bur26a` | 26 | 5426670 | Quadrático | 5437831 | 0.21 | 531137 | 90.23 | 300.0 | 197.59 | 5426670 |
| `nug30` | 30 | 6124 | Kaufman-Broeckx | 6242 | 1.93 | 119 | 98.09 | 300.0 | 265.06 | 6128 |
| `nug30` | 30 | 6124 | Quadrático | 6466 | 5.58 | 434 | 93.29 | 300.0 | 242.05 | 6128 |
| `kra30a` | 30 | 88900 | Kaufman-Broeckx | 93450 | 5.12 | 6405 | 93.15 | 301.0 | 234.86 | 88900 |
| `kra30a` | 30 | 88900 | Quadrático | 93520 | 5.20 | 14450 | 84.55 | 300.3 | 226.69 | 88900 |
| `ste36a` | 36 | 9526 | Kaufman-Broeckx | 9954 | 4.49 | 744 | 92.53 | 300.0 | 226.83 | 9548 |
| `ste36a` | 36 | 9526 | Quadrático | 9904 | 3.97 | 2896 | 70.76 | 300.0 | 171.09 | 9548 |
| `sko42` | 42 | 15812 | Kaufman-Broeckx | 16654 | 5.33 | 0 | 100.00 | 300.0 | 268.02 | 15812 |
| `sko42` | 42 | 15812 | Quadrático | 16766 | 6.03 | 0 | 100.00 | 300 (*) | 160.11 | 15812 |

- `ste36a` foi refeita em 05/12/2026 com o mesmo protocolo (logs em `logs/`). Antes: Kaufman-Broeckx 9946, limitante 744, 266.14 work units; quadrático 9904, limitante 2990, 181.10 work units.

(*) `sko42` com o quadrático continua pendente. Em 23/11 o processo ficou parado cerca de 5h20 (19.165 s de relógio, work units de uma execução normal). A nova execução de 05/12 também travou: a sessão que rodou o Gurobi tinha limite de memória de 3,2 GiB (`memory.high` do cgroup), e os dois modelos de `sko42` juntos precisam de cerca de 3,5 GB (1,26 GB o Kaufman-Broeckx e 2,27 GB o quadrático, medidos rodando cada um sozinho). O kernel segurou os processos, e as duas execuções passaram de 300 s com poucos work units (94,19 e 48,63). Os logs estão em `logs/*_sko42_invalido.log` e os números não entram na tabela.
