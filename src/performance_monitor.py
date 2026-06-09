"""
performance_monitor.py
Monitoramento de desempenho: tempo, memória e operações elementares.
Global Solution 2026 — FIAP
"""

import time
import tracemalloc
from typing import Callable, Any


def medir(func: Callable, *args, **kwargs) -> dict[str, Any]:
    """
    Executa func(*args, **kwargs) e retorna:
    - resultado   : valor de retorno da função
    - tempo_ms    : tempo de execução em milissegundos
    - memoria_mb  : memória pico alocada em MB
    """
    tracemalloc.start()
    t0 = time.perf_counter()
    resultado = func(*args, **kwargs)
    t1 = time.perf_counter()
    _, pico = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return {
        "resultado": resultado,
        "tempo_ms": (t1 - t0) * 1000,
        "memoria_mb": pico / (1024 ** 2),
    }


def benchmark_escalabilidade(
    construir_grafo_fn: Callable[[int], Any],
    algoritmo_fb: Callable,
    algoritmo_guloso: Callable,
    tamanhos: list[int],
    origem_fn: Callable[[Any], int],
    destino_fn: Callable[[Any], int],
) -> list[dict]:
    """
    Roda FB e Guloso para cada N em tamanhos.
    Retorna lista de registros com tempo, memória e operações por algoritmo e N.

    Parâmetros
    ----------
    construir_grafo_fn : função que recebe N e retorna GrafoMunicipios
    algoritmo_fb       : função (grafo, origem, destino) -> resultado
    algoritmo_guloso   : função (grafo, origem) -> resultado
    tamanhos           : lista de valores de N a testar
    origem_fn          : função(grafo) -> id_origem
    destino_fn         : função(grafo) -> id_destino
    """
    registros = []

    for n in tamanhos:
        grafo = construir_grafo_fn(n)
        origem = origem_fn(grafo)
        destino = destino_fn(grafo)

        # --- Força Bruta (só para N <= 12) ---
        if n <= 12:
            m_fb = medir(algoritmo_fb, grafo, origem, destino)
            res_fb = m_fb["resultado"]
            ops_fb = res_fb.get("chamadas_recursivas", 0)
            custo_fb = res_fb.get("menor_custo", float("inf"))
        else:
            m_fb = {"tempo_ms": None, "memoria_mb": None}
            ops_fb = None
            custo_fb = None

        # --- Guloso (Dijkstra) ---
        m_guloso = medir(algoritmo_guloso, grafo, origem)
        dist_g, _, ops_g = m_guloso["resultado"]
        custo_g = dist_g.get(destino, float("inf"))

        # Gap de otimalidade (%) — calculável quando FB rodou
        if custo_fb is not None and custo_fb > 0 and custo_g is not None:
            gap = abs(custo_g - custo_fb) / custo_fb * 100
        else:
            gap = None

        registros.append({
            "N": n,
            "fb_tempo_ms": m_fb["tempo_ms"],
            "fb_memoria_mb": m_fb["memoria_mb"],
            "fb_operacoes": ops_fb,
            "fb_custo": custo_fb,
            "guloso_tempo_ms": m_guloso["tempo_ms"],
            "guloso_memoria_mb": m_guloso["memoria_mb"],
            "guloso_operacoes": ops_g,
            "guloso_custo": custo_g,
            "gap_otimalidade_%": gap,
        })

        # Print separado — evita avaliação de gap como bool
        fb_str = f"{m_fb['tempo_ms']:.3f}" if m_fb["tempo_ms"] is not None else "N/A"
        gap_str = f"{gap:.2f}%" if gap is not None else "N/A"
        print(f"N={n:3d} | FB: {fb_str:>10} ms | Guloso: {m_guloso['tempo_ms']:.3f} ms | gap: {gap_str}")

    return registros
