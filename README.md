# Global Solution 2026 — Monitoramento de Riscos Ambientais

**FIAP | Estruturas de Dados e Algoritmos | 1º Semestre 2026**

## Identificação
| RM | Nome |
|----|------|
| 561330 | Gusthavo Costa de Melo |
| 565863 | Guilherme Rodrigues de Andrade |

## Estrutura
```
global-solution-2026-fund/
│
├── README.md
├── requirements.txt
├── data/
│   ├── raw/
│   │   └── dados_brutos.json
│   └── processed/
│       ├── arestas_matopiba.json
│       ├── arestas_rs.json
│       ├── grafo_bst_matopiba.json
│       ├── grafo_bst_rs.json
│       ├── municipios_matopiba.json
│       └── municipios_rs.json
├── src/
│   ├── brute_force.py
│   ├── cenarios.py
│   ├── data_structures.py
│   ├── greedy.py
│   ├── main.py
│   ├── performance_monitor.py
│   └── visualizations.py
├── tests/
│   └── test_algorithms.py
├── notebooks/
│   └── analise_resultados.ipynb
└── report/
    ├── fig1_grafo_mst_rs.png
    ├── fig2_bst_rs.png
    ├── fig3_grafo_mst_matopiba.png
    ├── fig4_desempenho.png
    ├── fig5_gap_otimalidade.png
    ├── fig6_explosao_combinatoria.png
    └── relatorio_final.pdf
```

## Como executar

1. Instalar Dependências
```bash
pip install -r requirements.txt
```

2. Executar o Projeto
```bash
python -m src.main              # executa e gera figuras
```

3. Executar Testes Automatizados
```bash              
pytest tests/ -v                 # roda 45 testes unitários
```

## Resultados principais
- **Cenário RS:** MST cobre 12 municípios com 11,1h de deslocamento (hub: Porto Alegre)
- **Cenário MATOPIBA:** MST cobre 12 municípios com 3.840 km (hub: Palmas)
- **Gap de otimalidade:** Dijkstra = 0,00% vs Força Bruta (N=5..12)
- **Speedup:** Dijkstra é até 50x mais rápido que Força Bruta para N=12

## Estruturas de dados utilizadas
| Estrutura | Uso no Sistema | Justificativa / Complexidade |
|-----------|--------|-----|
| list | Lista de adjacência, caminhos e resultados | Inserção no final O(1) amortizado; iteração eficiente |
| tuple | Representação de vértices e arestas | Imutável; acesso O(1) |
| dict | Grafo, distâncias e predecessores | Busca média O(1) |
| set | Controle de visitados | Pertencimento O(1) |
| heapq | Fila de prioridade do Dijkstra e Prim | Inserção/remoção O(log V) |
| deque | BFS | enqueue/dequeue O(1) |
| BST | Municípios ordenados por risco | Busca O(log N) médio; O(N) pior caso |
| Grafo (lista de adjacência) | Rede de municípios | Espaço O(V+E), melhor que matriz O(V²) para grafos esparsos |

## Referências
- Cormen et al. (2022). Introduction to Algorithms, 4ª Ed. MIT Press.
- NASA Earthdata MODIS NDVI: https://earthdata.nasa.gov
- INMET BDMEP: https://bdmep.inmet.gov.br
- IBGE Malha Municipal: https://ibge.gov.br/geociencias
