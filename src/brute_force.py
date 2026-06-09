"""
brute_force.py
Força Bruta — enumeração exaustiva de todos os caminhos (backtracking).
Usado como baseline de validação para instâncias com N <= 12 vértices.
Global Solution 2026 — FIAP
"""

import math
from src.data_structures import GrafoMunicipios


def forca_bruta_caminho_minimo(grafo: GrafoMunicipios, origem: int, destino: int):
    """
    Enumera todos os caminhos simples entre origem e destino via backtracking.
    Retorna o caminho de menor custo total e estatísticas de execução.

    Complexidade: O(V!) no pior caso — torna-se inviável para N > 12.

    Parâmetros
    ----------
    grafo   : GrafoMunicipios
    origem  : id do vértice de origem
    destino : id do vértice de destino

    Retorno
    -------
    dict com:
      melhor_caminho    : list[int]
      menor_custo       : float
      total_caminhos    : int
      chamadas_recursivas: int
      todos_caminhos    : list[(custo, caminho)]
    """

    melhor_custo = [math.inf]
    melhor_caminho = [[]]
    total_caminhos = [0]
    chamadas_rec = [0]
    todos_caminhos = []

    def backtrack(atual: int, caminho: list[int], custo_acumulado: float, visitados: set[int]):
        chamadas_rec[0] += 1

        if atual == destino:
            total_caminhos[0] += 1
            todos_caminhos.append((custo_acumulado, list(caminho)))
            if custo_acumulado < melhor_custo[0]:
                melhor_custo[0] = custo_acumulado
                melhor_caminho[0] = list(caminho)
            return

        for (vizinho, peso) in grafo.vizinhos(atual):
            if vizinho not in visitados:
                visitados.add(vizinho)
                caminho.append(vizinho)
                backtrack(vizinho, caminho, custo_acumulado + peso, visitados)
                caminho.pop()
                visitados.remove(vizinho)

    visitados_iniciais = {origem}
    backtrack(origem, [origem], 0.0, visitados_iniciais)

    return {
        "melhor_caminho": melhor_caminho[0],
        "menor_custo": melhor_custo[0],
        "total_caminhos": total_caminhos[0],
        "chamadas_recursivas": chamadas_rec[0],
        "todos_caminhos": todos_caminhos,
    }


def forca_bruta_mst(grafo: GrafoMunicipios):
    """
    Força Bruta para encontrar a Árvore Geradora Mínima (MST) enumerando
    todas as subárvores espanhadoras possíveis.
    Viável apenas para N <= 12.
    
    Usa bitmask sobre o conjunto de arestas para enumerar subconjuntos.
    """
    ids = list(grafo.adjacencia.keys())
    n = len(ids)
    idx = {v: i for i, v in enumerate(ids)}

    # Coletar arestas únicas
    arestas = []
    vistas: set[frozenset] = set()
    for u, vizinhos in grafo.adjacencia.items():
        for (v, w) in vizinhos:
            chave = frozenset([u, v])
            if chave not in vistas:
                vistas.add(chave)
                arestas.append((u, v, w))

    m = len(arestas)
    melhor_custo = math.inf
    melhor_arvore = []
    total_subconjuntos = 0

    def eh_arvore_geradora(subset_arestas):
        """Verifica se o subconjunto forma uma árvore geradora (conexa + sem ciclo = V-1 arestas)."""
        if len(subset_arestas) != n - 1:
            return False
        adj: dict[int, list[int]] = {v: [] for v in ids}
        for (u, v, _) in subset_arestas:
            adj[u].append(v)
            adj[v].append(u)
        # BFS para verificar conexidade
        visitados: set[int] = set()
        fila = [ids[0]]
        visitados.add(ids[0])
        while fila:
            cur = fila.pop()
            for nb in adj[cur]:
                if nb not in visitados:
                    visitados.add(nb)
                    fila.append(nb)
        return len(visitados) == n

    # Enumerar todos os subconjuntos de tamanho n-1
    from itertools import combinations
    total_subconjuntos = 0
    for subset in combinations(range(m), n - 1):
        total_subconjuntos += 1
        sub = [arestas[i] for i in subset]
        if eh_arvore_geradora(sub):
            custo = sum(w for (_, _, w) in sub)
            if custo < melhor_custo:
                melhor_custo = custo
                melhor_arvore = sub

    return {
        "mst": melhor_arvore,
        "custo_total": melhor_custo,
        "total_subconjuntos_avaliados": total_subconjuntos,
    }
