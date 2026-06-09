"""
data_structures.py
Implementação das estruturas de dados do sistema de monitoramento de riscos ambientais.
Global Solution 2026 — FIAP — Estruturas de Dados e Algoritmos
"""

import heapq
from collections import deque


# ===========================================================================
# 1. GRAFO DE MUNICÍPIOS — dicionário de listas de adjacência
# ===========================================================================

class GrafoMunicipios:
    """
    Grafo ponderado G = (V, E) representando municípios e rotas entre eles.

    Justificativa da escolha — lista de adjacência vs. matriz de adjacência:
    - Espaço: O(V + E) vs O(V²). Para grafos esparsos (municípios reais), E << V²,
      portanto lista economiza memória significativa.
    - Iteração sobre vizinhos: O(grau(v)) vs O(V). Dijkstra/Prim se beneficiam muito.
    - Inserção de aresta: O(1) amortizado.
    """

    def __init__(self, direcionado: bool = False):
        self.direcionado = direcionado
        # {id_municipio: [(vizinho_id, peso), ...]}
        self.adjacencia: dict[int, list[tuple[int, float]]] = {}
        # {id_municipio: (id, nome, indice_risco, custo_atendimento, populacao)}
        self.vertices: dict[int, tuple] = {}

    def adicionar_vertice(self, id_mun: int, nome: str, indice_risco: float,
                          custo_atendimento: float, populacao: int):
        v = (id_mun, nome, indice_risco, custo_atendimento, populacao)
        self.vertices[id_mun] = v
        if id_mun not in self.adjacencia:
            self.adjacencia[id_mun] = []

    def adicionar_aresta(self, u: int, v: int, peso: float):
        if u not in self.adjacencia:
            self.adjacencia[u] = []
        if v not in self.adjacencia:
            self.adjacencia[v] = []
        self.adjacencia[u].append((v, peso))
        if not self.direcionado:
            self.adjacencia[v].append((u, peso))

    def vizinhos(self, u: int) -> list[tuple[int, float]]:
        return self.adjacencia.get(u, [])

    def num_vertices(self) -> int:
        return len(self.adjacencia)

    def num_arestas(self) -> int:
        total = sum(len(v) for v in self.adjacencia.values())
        return total if self.direcionado else total // 2

    def bfs(self, origem: int) -> list[int]:
        """Busca em Largura — usa deque para O(1) por operação."""
        visitados: set[int] = set()
        fila: deque[int] = deque([origem])
        ordem: list[int] = []
        visitados.add(origem)
        while fila:
            u = fila.popleft()
            ordem.append(u)
            for (v, _) in self.adjacencia.get(u, []):
                if v not in visitados:
                    visitados.add(v)
                    fila.append(v)
        return ordem

    def dfs(self, origem: int) -> list[int]:
        """Busca em Profundidade — recursiva."""
        visitados: set[int] = set()
        ordem: list[int] = []

        def _dfs(u):
            visitados.add(u)
            ordem.append(u)
            for (v, _) in self.adjacencia.get(u, []):
                if v not in visitados:
                    _dfs(v)

        _dfs(origem)
        return ordem

    def __repr__(self):
        return f"GrafoMunicipios(V={self.num_vertices()}, E={self.num_arestas()})"


# ===========================================================================
# 2. ÁRVORE BINÁRIA DE BUSCA (BST) por índice de risco
# ===========================================================================

class Node:
    """Nó da BST. Chave = índice_risco (float). Payload = tupla do vértice."""

    def __init__(self, vertice: tuple):
        # vertice = (id, nome, indice_risco, custo, populacao)
        self.vertice = vertice
        self.chave: float = vertice[2]       # índice_risco
        self.esquerda: "Node | None" = None
        self.direita: "Node | None" = None


class BinarySearchTree:
    """
    BST sobre municípios ordenada por índice_risco.
    Implementada do zero — sem bibliotecas externas.
    Complexidade:
      - Inserção/Busca/Remoção: O(h), onde h = altura da árvore.
      - Caso médio (balanceada): O(log N).
      - Pior caso (degenerada): O(N).
    """

    def __init__(self):
        self.raiz: Node | None = None

    # ---------- inserção ----------
    def inserir(self, vertice: tuple):
        novo = Node(vertice)
        if self.raiz is None:
            self.raiz = novo
            return
        atual = self.raiz
        while True:
            if novo.chave < atual.chave:
                if atual.esquerda is None:
                    atual.esquerda = novo
                    return
                atual = atual.esquerda
            else:
                if atual.direita is None:
                    atual.direita = novo
                    return
                atual = atual.direita

    # ---------- busca por intervalo ----------
    def buscar(self, r_min: float, r_max: float) -> list[tuple]:
        """Retorna todos os municípios com índice_risco em [r_min, r_max]."""
        resultado: list[tuple] = []

        def _buscar(no: Node | None):
            if no is None:
                return
            if no.chave > r_min:
                _buscar(no.esquerda)
            if r_min <= no.chave <= r_max:
                resultado.append(no.vertice)
            if no.chave < r_max:
                _buscar(no.direita)

        _buscar(self.raiz)
        return resultado

    # ---------- percurso in-order ----------
    def percurso_in_order(self) -> list[tuple]:
        """Retorna municípios em ordem crescente de risco."""
        resultado: list[tuple] = []

        def _in_order(no: Node | None):
            if no is None:
                return
            _in_order(no.esquerda)
            resultado.append(no.vertice)
            _in_order(no.direita)

        _in_order(self.raiz)
        return resultado

    # ---------- altura ----------
    def altura(self) -> int:
        def _altura(no: Node | None) -> int:
            if no is None:
                return 0
            return 1 + max(_altura(no.esquerda), _altura(no.direita))
        return _altura(self.raiz)

    # ---------- remoção por id_municipio ----------
    def remover(self, id_municipio: int):
        """Remove o nó cujo vertice[0] == id_municipio (busca em toda a árvore)."""
        self.raiz = self._remover_por_id(self.raiz, id_municipio)

    def _remover_por_id(self, no: Node | None, id_mun: int) -> Node | None:
        """Percorre toda a árvore procurando o nó com o id dado."""
        if no is None:
            return None
        if no.vertice[0] == id_mun:
            # Sem filhos
            if no.esquerda is None and no.direita is None:
                return None
            # Um filho
            if no.esquerda is None:
                return no.direita
            if no.direita is None:
                return no.esquerda
            # Dois filhos — substitui pelo sucessor in-order (mínimo da sub-direita)
            sucessor = self._minimo(no.direita)
            no.vertice = sucessor.vertice
            no.chave = sucessor.chave
            # Remove o sucessor da sub-árvore direita pelo seu próprio id
            no.direita = self._remover_por_id(no.direita, sucessor.vertice[0])
        else:
            # Procura nos dois lados (não sabemos a chave, então visitamos ambos)
            no.esquerda = self._remover_por_id(no.esquerda, id_mun)
            no.direita = self._remover_por_id(no.direita, id_mun)
        return no

    def _minimo(self, no: Node) -> Node:
        while no.esquerda is not None:
            no = no.esquerda
        return no

    def __repr__(self):
        return f"BinarySearchTree(altura={self.altura()})"
