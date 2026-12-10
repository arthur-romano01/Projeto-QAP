# Modelos exatos - Gurobi (600 s)

- **Gerado em:** 07/12/2026
- **Modelos:** Kaufman-Broeckx (MILP, `Modelo-Matemático/main.py`) e Koopmans-Beckmann quadrático (MIQP, `Modelo-Matemático/qap_quadratic.py`)
- **Gurobi:** 14.0.0, licença acadêmica WLS
- **Todas as instâncias:** limite de 600 s, um modelo por vez, 12 threads. Logs em `logs/`, tempos de parede em `run.txt`.
- **Desvio** é a distância da melhor solução encontrada ao ótimo da QAPLIB. **Gap** é o gap do Gurobi entre a solução e o limitante inferior.
- **Melhor metaheurística** é o menor custo entre GRASP, SA e Busca Tabu nas 30 sementes de `results/benchmark/`.
- **Tempo** é o runtime do Gurobi no log. Nenhuma execução passou de 600,1 s.

| Instância | n | Ótimo | Modelo | Solução | Desvio (%) | Limitante | Gap (%) | Tempo (s) | Melhor metaheurística |
| :--- | :---: | ---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `nug12` | 12 | 578 | Kaufman-Broeckx | 578 | 0.00 | 578 | 0.00 | 91.0 | 578 |
| `nug12` | 12 | 578 | Quadrático | 578 | 0.00 | 578 | 0.00 | 15.4 | 578 |
| `chr15a` | 15 | 9896 | Kaufman-Broeckx | 9896 | 0.00 | 9896 | 0.00 | 11.6 | 9896 |
| `chr15a` | 15 | 9896 | Quadrático | 9896 | 0.00 | 9896 | 0.00 | 9.3 | 9896 |
| `had18` | 18 | 5358 | Kaufman-Broeckx | 5400 | 0.78 | 678 | 87.44 | 600.0 | 5358 |
| `had18` | 18 | 5358 | Quadrático | 5358 | 0.00 | 1690 | 68.46 | 600.0 | 5358 |
| `els19` | 19 | 17212548 | Kaufman-Broeckx | 17212548 | 0.00 | 15302538 | 11.10 | 600.0 | 17212548 |
| `els19` | 19 | 17212548 | Quadrático | 17212548 | 0.00 | 17212548 | 0.00 | 4.9 | 17212548 |
| `rou20` | 20 | 725522 | Kaufman-Broeckx | 750688 | 3.47 | 77229 | 89.71 | 600.0 | 725522 |
| `rou20` | 20 | 725522 | Quadrático | 752988 | 3.79 | 68672 | 90.88 | 600.0 | 725522 |
| `bur26a` | 26 | 5426670 | Kaufman-Broeckx | 5438944 | 0.23 | 3113012 | 42.76 | 600.0 | 5426670 |
| `bur26a` | 26 | 5426670 | Quadrático | 5437831 | 0.21 | 4315301 | 20.64 | 600.0 | 5426670 |
| `nug30` | 30 | 6124 | Kaufman-Broeckx | 6228 | 1.70 | 177 | 97.16 | 600.0 | 6128 |
| `nug30` | 30 | 6124 | Quadrático | 6436 | 5.09 | 1010 | 84.31 | 600.0 | 6128 |
| `kra30a` | 30 | 88900 | Kaufman-Broeckx | 92550 | 4.11 | 9100 | 90.17 | 600.0 | 88900 |
| `kra30a` | 30 | 88900 | Quadrático | 93520 | 5.20 | 26210 | 71.97 | 600.0 | 88900 |
| `ste36a` | 36 | 9526 | Kaufman-Broeckx | 9946 | 4.41 | 954 | 90.41 | 600.0 | 9548 |
| `ste36a` | 36 | 9526 | Quadrático | 9818 | 3.07 | 3420 | 65.17 | 600.0 | 9548 |
| `sko42` | 42 | 15812 | Kaufman-Broeckx | 16476 | 4.20 | 0 | 100.00 | 600.0 | 15812 |
| `sko42` | 42 | 15812 | Quadrático | 16628 | 5.16 | 2 | 99.99 | 600.1 | 15812 |

Reexecuções: `els19` MILP (a primeira tentativa foi estrangulada pelo limite de memória da sessão e registrou 2270 s), `nug30` MIQP (o processo foi parado no meio) e `ste36a` MIQP (a primeira tentativa teve a prioridade de CPU rebaixada no meio). Todas as execuções rodaram com o desktop em uso.
