"""
visualizations.py
Visualizações obrigatórias: grafo com MST, BST, desempenho e gap de otimalidade.
Global Solution 2026 — FIAP
"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import networkx as nx
from src.data_structures import GrafoMunicipios, BinarySearchTree, Node


# ===========================================================================
# 1. GRAFO COM MST DESTACADA
# ===========================================================================

def plotar_grafo_mst(grafo: GrafoMunicipios, mst_arestas: list, titulo: str = "Grafo de Municípios com MST"):
    """
    Visualiza o grafo de municípios com as arestas da MST em destaque.
    Fonte dos dados: sintético — municípios brasileiros representativos.
    """
    G = nx.Graph()
    nomes = {id_: v[1] for id_, v in grafo.vertices.items()}
    riscos = {id_: v[2] for id_, v in grafo.vertices.items()}

    for id_, vizinhos in grafo.adjacencia.items():
        for (v, peso) in vizinhos:
            G.add_edge(id_, v, weight=round(peso, 2))

    pos = nx.spring_layout(G, seed=42)
    cores = [plt.cm.RdYlGn_r(riscos.get(n, 0.5)) for n in G.nodes()]

    mst_set = {frozenset([u, v]) for (u, v, _) in mst_arestas}
    arestas_mst = [(u, v) for (u, v) in G.edges() if frozenset([u, v]) in mst_set]
    arestas_outras = [(u, v) for (u, v) in G.edges() if frozenset([u, v]) not in mst_set]

    fig, ax = plt.subplots(figsize=(12, 8))
    nx.draw_networkx_nodes(G, pos, node_color=cores, node_size=600, ax=ax)
    nx.draw_networkx_labels(G, pos, labels={n: nomes.get(n, str(n)) for n in G.nodes()},
                            font_size=7, ax=ax)
    nx.draw_networkx_edges(G, pos, edgelist=arestas_outras, edge_color="lightgray",
                           width=1, ax=ax)
    nx.draw_networkx_edges(G, pos, edgelist=arestas_mst, edge_color="red",
                           width=2.5, ax=ax)
    edge_labels = {(u, v): f"{d['weight']}" for u, v, d in G.edges(data=True)}
    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_size=6, ax=ax)

    legend = [
        mpatches.Patch(color="red", label="Arestas MST (Prim)"),
        mpatches.Patch(color="lightgray", label="Outras arestas"),
        mpatches.Patch(color=plt.cm.RdYlGn_r(0.9), label="Alto risco"),
        mpatches.Patch(color=plt.cm.RdYlGn_r(0.1), label="Baixo risco"),
    ]
    ax.legend(handles=legend, loc="upper left", fontsize=8)
    ax.set_title(titulo, fontsize=13, fontweight="bold")
    ax.set_axis_off()
    fig.text(0.5, 0.01,
             "Fonte: dados sintéticos representativos do RS. "
             "Nós coloridos por índice de risco (verde=baixo, vermelho=alto). "
             "Arestas vermelhas compõem a MST de cobertura mínima (Algoritmo de Prim).",
             ha="center", fontsize=8, style="italic", wrap=True)
    plt.tight_layout()
    return fig


# ===========================================================================
# 2. REPRESENTAÇÃO VISUAL DA BST
# ===========================================================================

def _posicionar_bst(no: Node | None, x: float, y: float, dx: float,
                    posicoes: dict, arestas: list):
    if no is None:
        return
    posicoes[no] = (x, y)
    if no.esquerda:
        arestas.append((no, no.esquerda))
        _posicionar_bst(no.esquerda, x - dx, y - 1.2, dx / 2, posicoes, arestas)
    if no.direita:
        arestas.append((no, no.direita))
        _posicionar_bst(no.direita, x + dx, y - 1.2, dx / 2, posicoes, arestas)


def plotar_bst(bst: BinarySearchTree, titulo: str = "BST — Municípios por Índice de Risco"):
    """
    Diagrama de árvore com índices de risco.
    Fonte: instância de exemplo com 10–15 municípios.
    """
    posicoes: dict = {}
    arestas: list = []
    _posicionar_bst(bst.raiz, 0, 0, 4.0, posicoes, arestas)

    fig, ax = plt.subplots(figsize=(14, 6))

    for (pai, filho) in arestas:
        xp, yp = posicoes[pai]
        xf, yf = posicoes[filho]
        ax.plot([xp, xf], [yp, yf], "k-", lw=1)

    for no, (x, y) in posicoes.items():
        cor = plt.cm.RdYlGn_r(no.chave)
        circle = plt.Circle((x, y), 0.45, color=cor, zorder=3)
        ax.add_patch(circle)
        ax.text(x, y + 0.0, f"{no.chave:.2f}", ha="center", va="center",
                fontsize=7, fontweight="bold", zorder=4)
        ax.text(x, y - 0.65, no.vertice[1][:10], ha="center", va="center",
                fontsize=6, zorder=4)

    ax.set_aspect("equal")
    ax.autoscale()
    ax.set_axis_off()
    ax.set_title(titulo, fontsize=12, fontweight="bold")
    fig.text(0.5, 0.01,
             "Fonte: dados sintéticos. Cada nó exibe o índice de risco (chave BST). "
             "Propriedade BST: r_esquerda < r_pai ≤ r_direita. "
             "Cor do nó indica nível de risco (verde=baixo, vermelho=alto).",
             ha="center", fontsize=8, style="italic")
    plt.tight_layout()
    return fig


# ===========================================================================
# 3. GRÁFICO COMPARATIVO DE DESEMPENHO
# ===========================================================================

def plotar_desempenho(registros: list[dict]):
    """
    Tempo de execução × N para Força Bruta e Guloso (Dijkstra).
    Identifica o cruzamento das curvas (ponto onde FB se torna inviável).
    """
    ns_fb = [r["N"] for r in registros if r["fb_tempo_ms"] is not None]
    ts_fb = [r["fb_tempo_ms"] for r in registros if r["fb_tempo_ms"] is not None]
    ns_g = [r["N"] for r in registros]
    ts_g = [r["guloso_tempo_ms"] for r in registros]

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(ns_fb, ts_fb, "ro-", label="Força Bruta (backtracking)", linewidth=2, markersize=7)
    ax.plot(ns_g, ts_g, "bs-", label="Guloso — Dijkstra", linewidth=2, markersize=7)
    ax.set_xlabel("N (número de vértices)", fontsize=11)
    ax.set_ylabel("Tempo de execução (ms)", fontsize=11)
    ax.set_title("Escalabilidade: Força Bruta × Dijkstra", fontsize=13, fontweight="bold")
    ax.legend(fontsize=10)
    ax.grid(True, linestyle="--", alpha=0.5)
    fig.text(0.5, 0.01,
             "Fonte: benchmark interno (perf_counter). "
             "Força Bruta cresce fatorialmente (O(V!)), tornando-se inviável a partir de N≈12. "
             "Dijkstra mantém crescimento suave O((V+E)logV), viável para N=100+.",
             ha="center", fontsize=8, style="italic")
    plt.tight_layout()
    return fig


# ===========================================================================
# 4. GRÁFICO DE GAP DE OTIMALIDADE
# ===========================================================================

def plotar_gap_otimalidade(registros: list[dict]):
    """
    Gap percentual entre solução FB (ótima) e Gulosa em função de N.
    Gap = 0% para Dijkstra em grafos com pesos positivos (corretude garantida).
    Anotações nas barras garantem legibilidade mesmo com valores zero.
    """
    dados = [
        (r["N"], r["gap_otimalidade_%"])
        for r in registros
        if r["gap_otimalidade_%"] is not None
    ]
    if not dados:
        print("Nenhum dado de gap disponível.")
        return None

    ns, gaps = zip(*dados)
    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.bar(ns, gaps, color="steelblue", edgecolor="white", width=0.6)
    # Anotação em cada barra — essencial quando valores são zero
    for bar, g in zip(bars, gaps):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.02,
            f"{g:.2f}%",
            ha="center",
            va="bottom",
            fontsize=10,
            fontweight="bold",
        )
    ax.set_ylim(-0.5, max(max(gaps) + 1, 2))
    ax.axhline(0, color="black", linewidth=1)
    ax.set_xlabel("N (número de vértices)", fontsize=11)
    ax.set_ylabel("Gap de otimalidade (%)", fontsize=11)
    ax.set_title(
        "Gap entre Força Bruta (ótimo) e Dijkstra (guloso)",
        fontsize=12,
        fontweight="bold",
    )
    ax.grid(axis="y", linestyle="--", alpha=0.5)
    fig.text(
        0.5,
        0.01,
        "Fonte: benchmark interno. Gap = |custo_guloso - custo_fb| / custo_fb × 100%. "
        "Gap = 0% confirma que Dijkstra encontra o caminho ótimo para grafos com pesos positivos "
        "(teorema de corretude). Avaliado para N ≤ 12 (limite viável da Força Bruta).",
        ha="center",
        fontsize=8,
        style="italic",
    )
    plt.tight_layout()
    return fig


# ===========================================================================
# 5. GRÁFICO DE CRESCIMENTO DO NÚMERO DE CAMINHOS (FB)
# ===========================================================================

def plotar_explosao_combinatoria(ns: list[int], num_caminhos: list[int]):
    """
    Evidencia a explosão combinatória da Força Bruta.
    """
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.semilogy(ns, num_caminhos, "r^-", linewidth=2, markersize=8)
    ax.set_xlabel("N (número de vértices)", fontsize=11)
    ax.set_ylabel("Número de caminhos avaliados (escala log)", fontsize=11)
    ax.set_title("Explosão Combinatória — Força Bruta", fontsize=12, fontweight="bold")
    ax.grid(True, linestyle="--", alpha=0.5)
    fig.text(0.5, 0.01,
             "Fonte: contagem interna de caminhos avaliados pelo backtracking. "
             "Escala logarítmica no eixo Y evidencia crescimento fatorial. "
             "O número de caminhos cresce aproximadamente como (N-1)! — inviável para N>12.",
             ha="center", fontsize=8, style="italic")
    plt.tight_layout()
    return fig
