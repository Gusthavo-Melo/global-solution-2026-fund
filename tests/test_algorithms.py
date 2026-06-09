"""
test_algorithms.py
Testes unitários para data_structures, brute_force e greedy.
Global Solution 2026 — FIAP
Execute com: pytest tests/ -v
"""

import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import math
import pytest
from src.data_structures import GrafoMunicipios, BinarySearchTree
from src.brute_force import forca_bruta_caminho_minimo
from src.greedy import dijkstra, prim, reconstruir_caminho


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def grafo_simples():
    """
    Grafo de 5 vértices:
       0 --1.0-- 1 --2.0-- 4
       |         |
      3.0       1.5
       |         |
       2 --2.0-- 3
    Caminho mínimo 0→4: 0→1→4 custo=3.0
    """
    g = GrafoMunicipios(direcionado=False)
    for i in range(5):
        g.adicionar_vertice(i, f"Mun{i}", 0.5, 100.0, 10000)
    g.adicionar_aresta(0, 1, 1.0)
    g.adicionar_aresta(0, 2, 3.0)
    g.adicionar_aresta(1, 3, 1.5)
    g.adicionar_aresta(1, 4, 2.0)
    g.adicionar_aresta(2, 3, 2.0)
    g.adicionar_aresta(3, 4, 5.0)
    return g


@pytest.fixture
def bst_exemplo():
    bst = BinarySearchTree()
    dados = [
        (1, "A", 0.50, 100.0, 1000),
        (2, "B", 0.30, 200.0, 2000),
        (3, "C", 0.70, 150.0, 1500),
        (4, "D", 0.20, 300.0, 3000),
        (5, "E", 0.60, 120.0, 1200),
        (6, "F", 0.80, 110.0, 1100),
    ]
    for d in dados:
        bst.inserir(d)
    return bst


# ---------------------------------------------------------------------------
# Testes — GrafoMunicipios
# ---------------------------------------------------------------------------

class TestGrafo:
    def test_adicionar_vertice(self, grafo_simples):
        assert grafo_simples.num_vertices() == 5

    def test_adicionar_aresta_nao_direcionada(self, grafo_simples):
        assert grafo_simples.num_arestas() == 6

    def test_vizinhos(self, grafo_simples):
        viz = [v for (v, _) in grafo_simples.vizinhos(1)]
        assert 0 in viz and 3 in viz and 4 in viz

    def test_bfs_visita_todos(self, grafo_simples):
        ordem = grafo_simples.bfs(0)
        assert set(ordem) == {0, 1, 2, 3, 4}

    def test_dfs_visita_todos(self, grafo_simples):
        ordem = grafo_simples.dfs(0)
        assert set(ordem) == {0, 1, 2, 3, 4}


# ---------------------------------------------------------------------------
# Testes — BinarySearchTree
# ---------------------------------------------------------------------------

class TestBST:
    def test_in_order_crescente(self, bst_exemplo):
        nos = bst_exemplo.percurso_in_order()
        riscos = [n[2] for n in nos]
        assert riscos == sorted(riscos)

    def test_busca_intervalo(self, bst_exemplo):
        resultado = bst_exemplo.buscar(0.50, 0.75)
        riscos = [n[2] for n in resultado]
        assert all(0.50 <= r <= 0.75 for r in riscos)
        assert len(riscos) == 3  # 0.50, 0.60, 0.70

    def test_altura_valida(self, bst_exemplo):
        h = bst_exemplo.altura()
        assert h >= 3  # 6 nós → altura mínima = ceil(log2(7)) ≈ 3

    def test_remover_folha(self, bst_exemplo):
        bst_exemplo.remover(4)  # id=4, risco=0.20 (folha)
        nos = bst_exemplo.percurso_in_order()
        ids = [n[0] for n in nos]
        assert 4 not in ids
        assert len(ids) == 5

    def test_inserir_busca_precisa(self, bst_exemplo):
        res = bst_exemplo.buscar(0.80, 0.80)
        assert len(res) == 1
        assert res[0][1] == "F"


# ---------------------------------------------------------------------------
# Testes — Dijkstra
# ---------------------------------------------------------------------------

class TestDijkstra:
    def test_caminho_minimo_correto(self, grafo_simples):
        dist, pred, _ = dijkstra(grafo_simples, 0)
        assert dist[4] == pytest.approx(3.0)

    def test_reconstruir_caminho(self, grafo_simples):
        dist, pred, _ = dijkstra(grafo_simples, 0)
        caminho = reconstruir_caminho(pred, 0, 4)
        assert caminho[0] == 0 and caminho[-1] == 4

    def test_vertice_inalcancavel(self):
        g = GrafoMunicipios()
        g.adicionar_vertice(0, "A", 0.5, 100.0, 1000)
        g.adicionar_vertice(1, "B", 0.5, 100.0, 1000)
        dist, _, _ = dijkstra(g, 0)
        assert dist[1] == math.inf

    def test_operacoes_positivas(self, grafo_simples):
        _, _, ops = dijkstra(grafo_simples, 0)
        assert ops > 0


# ---------------------------------------------------------------------------
# Testes — Prim
# ---------------------------------------------------------------------------

class TestPrim:
    def test_mst_num_arestas(self, grafo_simples):
        mst, _, _ = prim(grafo_simples, 0)
        assert len(mst) == grafo_simples.num_vertices() - 1

    def test_mst_custo_positivo(self, grafo_simples):
        _, custo, _ = prim(grafo_simples, 0)
        assert custo > 0

    def test_mst_menor_que_soma_total(self, grafo_simples):
        _, custo_mst, _ = prim(grafo_simples, 0)
        total = sum(p for vizinhos in grafo_simples.adjacencia.values()
                    for (_, p) in vizinhos) / 2
        assert custo_mst <= total


# ---------------------------------------------------------------------------
# Testes — Força Bruta
# ---------------------------------------------------------------------------

class TestForcaBruta:
    def test_fb_igual_dijkstra(self, grafo_simples):
        """Para instâncias pequenas, FB e Dijkstra devem concordar."""
        res_fb = forca_bruta_caminho_minimo(grafo_simples, 0, 4)
        dist, _, _ = dijkstra(grafo_simples, 0)
        assert res_fb["menor_custo"] == pytest.approx(dist[4])

    def test_fb_encontra_pelo_menos_um_caminho(self, grafo_simples):
        res = forca_bruta_caminho_minimo(grafo_simples, 0, 4)
        assert res["total_caminhos"] >= 1

    def test_fb_conta_recursoes(self, grafo_simples):
        res = forca_bruta_caminho_minimo(grafo_simples, 0, 4)
        assert res["chamadas_recursivas"] > 0
