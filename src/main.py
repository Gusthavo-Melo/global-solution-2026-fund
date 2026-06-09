"""
main.py
Ponto de entrada principal — executa todos os módulos e gera as figuras.
Global Solution 2026 — FIAP — Estruturas de Dados e Algoritmos
"""

import os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import random
import math
from src.data_structures import GrafoMunicipios, BinarySearchTree
from src.brute_force import forca_bruta_caminho_minimo
from src.greedy import dijkstra, prim, rota_priorizada_por_risco
from src.performance_monitor import medir, benchmark_escalabilidade
from src.visualizations import (
    plotar_grafo_mst, plotar_bst, plotar_desempenho,
    plotar_gap_otimalidade, plotar_explosao_combinatoria,
)
from src.cenarios import construir_cenario_rs, construir_cenario_matopiba

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "report")
os.makedirs(OUTPUT_DIR, exist_ok=True)


# ---------------------------------------------------------------------------
# Helper: grafo sintético de tamanho N (para benchmark)
# ---------------------------------------------------------------------------

def _gerar_grafo_n(n: int, semente: int = 0) -> GrafoMunicipios:
    rng = random.Random(semente)
    g = GrafoMunicipios(direcionado=False)
    for i in range(n):
        g.adicionar_vertice(i, f"Mun{i}", round(rng.uniform(0.1, 1.0), 2),
                            round(rng.uniform(100, 2000), 1), rng.randint(5000, 500000))
    # Garantir conexidade (caminho hamiltoniano + arestas extras)
    for i in range(n - 1):
        g.adicionar_aresta(i, i + 1, round(rng.uniform(0.5, 5.0), 2))
    for _ in range(n):
        u, v = rng.randint(0, n - 1), rng.randint(0, n - 1)
        if u != v:
            g.adicionar_aresta(u, v, round(rng.uniform(0.5, 5.0), 2))
    return g


# ===========================================================================
# BLOCO 1 — Cenário A: RS Enchentes
# ===========================================================================

def executar_cenario_rs():
    print("\n" + "=" * 60)
    print("CENÁRIO A — Enchentes no Rio Grande do Sul")
    print("=" * 60)

    g_rs, bst_rs = construir_cenario_rs()
    print(f"Grafo RS: {g_rs}")
    print(f"BST RS: {bst_rs}")

    # MST via Prim
    hub = 4314902  # Porto Alegre
    mst_arestas, custo_mst, ops_prim = prim(g_rs, hub)
    print(f"\nMST (Prim) — custo total: {custo_mst:.2f} horas | operações heap: {ops_prim}")
    for (u, v, w) in mst_arestas:
        nome_u = g_rs.vertices[u][1]
        nome_v = g_rs.vertices[v][1]
        print(f"  {nome_u} → {nome_v}: {w:.2f}h")

    # Municípios de alto risco (BST)
    print("\nMunicípios com índice de risco >= 0.60:")
    for v in bst_rs.buscar(0.60, 1.0):
        print(f"  {v[1]:25s} risco={v[2]:.2f}  custo=R${v[3]:,.0f}k")

    # Rota priorizada
    print("\nRotas priorizadas por risco (Dijkstra + BST):")
    rotas = rota_priorizada_por_risco(g_rs, bst_rs, hub)
    for r in rotas:
        print(f"  {r['nome']:25s} risco={r['indice_risco']:.2f}  dist={r['distancia_hub']:.2f}h")

    # Validação Força Bruta (instância pequena)
    print("\nValidação Força Bruta (POA → Montenegro):")
    destino = 4312401
    res_fb = forca_bruta_caminho_minimo(g_rs, hub, destino)
    res_dij, _, _ = dijkstra(g_rs, hub)
    print(f"  FB   — custo: {res_fb['menor_custo']:.2f}h | caminhos avaliados: {res_fb['total_caminhos']} | recursões: {res_fb['chamadas_recursivas']}")
    print(f"  Dijk — custo: {res_dij[destino]:.2f}h")
    gap = abs(res_dij[destino] - res_fb['menor_custo']) / res_fb['menor_custo'] * 100
    print(f"  Gap de otimalidade: {gap:.2f}%")

    # Figuras
    fig1 = plotar_grafo_mst(g_rs, mst_arestas, "Cenário A — Grafo RS com MST (Prim)")
    fig1.savefig(os.path.join(OUTPUT_DIR, "fig1_grafo_mst_rs.png"), dpi=150)
    print("\nFig.1 salva: fig1_grafo_mst_rs.png")

    fig2 = plotar_bst(bst_rs, "BST — Municípios RS por Índice de Risco")
    fig2.savefig(os.path.join(OUTPUT_DIR, "fig2_bst_rs.png"), dpi=150)
    print("Fig.2 salva: fig2_bst_rs.png")

    return g_rs, bst_rs, mst_arestas


# ===========================================================================
# BLOCO 2 — Cenário B: MATOPIBA Seca
# ===========================================================================

def executar_cenario_matopiba():
    print("\n" + "=" * 60)
    print("CENÁRIO B — Seca na região MATOPIBA")
    print("=" * 60)

    g_mat, bst_mat = construir_cenario_matopiba()
    print(f"Grafo MATOPIBA: {g_mat}")
    print(f"BST MATOPIBA: {bst_mat}")

    hub = 1721000  # Palmas
    mst_arestas, custo_mst, ops_prim = prim(g_mat, hub)
    print(f"\nMST (Prim) — custo total: {custo_mst:.0f} km | operações heap: {ops_prim}")

    print("\nMunicípios com risco de seca crítico (>= 0.70):")
    for v in bst_mat.buscar(0.70, 1.0):
        print(f"  {v[1]:25s} risco={v[2]:.2f}")

    fig3 = plotar_grafo_mst(g_mat, mst_arestas, "Cenário B — Grafo MATOPIBA com MST (Prim)")
    fig3.savefig(os.path.join(OUTPUT_DIR, "fig3_grafo_mst_matopiba.png"), dpi=150)
    print("Fig.3 salva: fig3_grafo_mst_matopiba.png")

    return g_mat, bst_mat


# ===========================================================================
# BLOCO 3 — Benchmark de Escalabilidade
# ===========================================================================

def executar_benchmark():
    print("\n" + "=" * 60)
    print("BENCHMARK DE ESCALABILIDADE")
    print("=" * 60)

    tamanhos = [5, 8, 10, 12, 20, 50, 100]

    def origem_fn(g): return list(g.adjacencia.keys())[0]
    def destino_fn(g): return list(g.adjacencia.keys())[-1]

    from src.brute_force import forca_bruta_caminho_minimo as fb
    from src.greedy import dijkstra as dij

    registros = benchmark_escalabilidade(
        construir_grafo_fn=_gerar_grafo_n,
        algoritmo_fb=fb,
        algoritmo_guloso=dij,
        tamanhos=tamanhos,
        origem_fn=origem_fn,
        destino_fn=destino_fn,
    )

    fig4 = plotar_desempenho(registros)
    fig4.savefig(os.path.join(OUTPUT_DIR, "fig4_desempenho.png"), dpi=150)
    print("Fig.4 salva: fig4_desempenho.png")

    fig5 = plotar_gap_otimalidade(registros)
    if fig5:
        fig5.savefig(os.path.join(OUTPUT_DIR, "fig5_gap_otimalidade.png"), dpi=150)
        print("Fig.5 salva: fig5_gap_otimalidade.png")

    # Explosão combinatória
    ns_fb = [r["N"] for r in registros if r["fb_tempo_ms"] is not None]
    caminhos_fb = [r["fb_operacoes"] or 1 for r in registros if r["fb_tempo_ms"] is not None]
    fig6 = plotar_explosao_combinatoria(ns_fb, caminhos_fb)
    fig6.savefig(os.path.join(OUTPUT_DIR, "fig6_explosao_combinatoria.png"), dpi=150)
    print("Fig.6 salva: fig6_explosao_combinatoria.png")

    return registros


# ===========================================================================
# MAIN
# ===========================================================================

if __name__ == "__main__":
    executar_cenario_rs()
    executar_cenario_matopiba()
    executar_benchmark()
    print("\n✅  Execução completa. Figuras salvas em /report/")
