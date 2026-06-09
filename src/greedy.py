"""
greedy.py
Algoritmos Gulosos: Dijkstra (caminho mínimo) e Prim (MST).
Global Solution 2026 — FIAP
"""

import heapq
import math
from src.data_structures import GrafoMunicipios, BinarySearchTree


# ===========================================================================
# DIJKSTRA — Caminho mínimo de fonte única
# ===========================================================================

def dijkstra(grafo: GrafoMunicipios, origem: int):
    """
    Algoritmo de Dijkstra — estratégia gulosa: a cada passo extrai o vértice
    de menor custo acumulado do heap, garantindo que ao ser extraído seu
    custo mínimo já foi determinado (prova de corretude por indução).

    Estruturas utilizadas:
    - heapq  : fila de prioridade para extrair mínimo em O(log V)
    - dict   : armazena custos e predecessores
    - set    : controla vértices já processados (finalizado)

    Complexidade: O((V + E) log V)

    Retorno
    -------
    dist : dict {id -> custo mínimo desde origem}
    pred : dict {id -> predecessor no caminho mínimo}
    ops  : contagem de operações (relaxamentos)
    """
    dist: dict[int, float] = {v: math.inf for v in grafo.adjacencia}
    pred: dict[int, int | None] = {v: None for v in grafo.adjacencia}
    dist[origem] = 0.0
    finalizado: set[int] = set()
    heap: list[tuple[float, int]] = [(0.0, origem)]
    ops = 0

    while heap:
        custo_u, u = heapq.heappop(heap)
        if u in finalizado:
            continue
        finalizado.add(u)

        for (v, peso) in grafo.vizinhos(u):
            ops += 1
            novo_custo = custo_u + peso
            if novo_custo < dist[v]:
                dist[v] = novo_custo
                pred[v] = u
                heapq.heappush(heap, (novo_custo, v))

    return dist, pred, ops


def reconstruir_caminho(pred: dict, origem: int, destino: int) -> list[int]:
    """Reconstrói o caminho mínimo a partir do dicionário de predecessores."""
    caminho = []
    atual = destino
    while atual is not None:
        caminho.append(atual)
        atual = pred.get(atual)
    caminho.reverse()
    if caminho[0] != origem:
        return []   # destino inacessível
    return caminho


# ===========================================================================
# PRIM — Árvore Geradora Mínima (MST)
# ===========================================================================

def prim(grafo: GrafoMunicipios, origem: int):
    """
    Algoritmo de Prim — estratégia gulosa: a cada passo adiciona a aresta
    de menor peso que conecta um vértice novo à árvore já construída.

    Justificativa da escolha do critério local:
    - A decisão ótima local (aresta mais barata para expandir a árvore)
      é globalmente ótima pela propriedade do corte (Cut Property das MSTs).

    Estruturas utilizadas:
    - heapq : fila de prioridade (peso, vizinho, origem)
    - set   : controle de vértices na MST (evita ciclos)
    - dict  : predecessores para reconstrução da árvore

    Complexidade: O((V + E) log V) com heap binário.

    Retorno
    -------
    mst_arestas : list[(u, v, peso)]
    custo_total : float
    ops         : contagem de inserções no heap
    """
    na_mst: set[int] = set()
    na_mst.add(origem)
    heap: list[tuple[float, int, int]] = []   # (peso, vizinho, de_onde)
    mst_arestas: list[tuple[int, int, float]] = []
    custo_total = 0.0
    ops = 0

    for (v, peso) in grafo.vizinhos(origem):
        heapq.heappush(heap, (peso, v, origem))
        ops += 1

    while heap and len(na_mst) < grafo.num_vertices():
        peso, v, u = heapq.heappop(heap)
        if v in na_mst:
            continue
        na_mst.add(v)
        mst_arestas.append((u, v, peso))
        custo_total += peso

        for (vizinho, p) in grafo.vizinhos(v):
            if vizinho not in na_mst:
                heapq.heappush(heap, (p, vizinho, v))
                ops += 1

    return mst_arestas, custo_total, ops


# ===========================================================================
# INTEGRAÇÃO COM BST — priorização de municípios de alto risco
# ===========================================================================

def rota_priorizada_por_risco(
    grafo: GrafoMunicipios,
    bst: BinarySearchTree,
    hub: int,
    r_min: float = 0.6,
    r_max: float = 1.0,
) -> list[dict]:
    """
    Usa a BST para consultar municípios de alto risco [r_min, r_max] e
    aplica Dijkstra para encontrar o caminho mínimo do hub a cada um.

    Retorna lista ordenada por custo de atendimento (menor primeiro).
    """
    alvos = bst.buscar(r_min, r_max)
    dist, pred, _ = dijkstra(grafo, hub)

    rotas = []
    for v in alvos:
        id_mun = v[0]
        rotas.append({
            "id": id_mun,
            "nome": v[1],
            "indice_risco": v[2],
            "custo_atendimento": v[3],
            "distancia_hub": dist.get(id_mun, math.inf),
            "caminho": reconstruir_caminho(pred, hub, id_mun),
        })

    rotas.sort(key=lambda x: x["distancia_hub"])
    return rotas
