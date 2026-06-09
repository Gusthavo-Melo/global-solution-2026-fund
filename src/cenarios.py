
from src.data_structures import GrafoMunicipios, BinarySearchTree


def construir_cenario_rs():
    g = GrafoMunicipios()
    bst = BinarySearchTree()

    municipios = [
        (4314902, "Porto Alegre", 0.45, 1850.0, 1400000),
        (4300406, "Alegrete", 0.62, 420.0, 77000),
        (4307005, "Caxias do Sul", 0.38, 780.0, 500000),
        (4316808, "Pelotas", 0.55, 650.0, 340000),
        (4313409, "Novo Hamburgo", 0.48, 590.0, 250000),
        (4310801, "Lajeado", 0.78, 310.0, 80000),
        (4304606, "Canoas", 0.50, 720.0, 350000),
        (4301602, "Bento Gonçalves", 0.42, 380.0, 120000),
        (4317608, "Rio Grande", 0.60, 510.0, 210000),
        (4314407, "Passo Fundo", 0.53, 470.0, 200000),
        (4303103, "Cachoeirinha", 0.67, 290.0, 130000),
        (4312401, "Montenegro", 0.82, 270.0, 60000),
    ]

    for m in municipios:
        g.adicionar_vertice(*m)
        bst.inserir(m)

    arestas = [
        (4314902, 4304606, 0.5),   # POA → Canoas
        (4314902, 4313409, 0.6),   # POA → Novo Hamburgo
        (4314902, 4316808, 1.8),   # POA → Pelotas
        (4314902, 4307005, 1.7),   # POA → Caxias
        (4313409, 4301602, 0.8),   # NH → Bento Gonçalves
        (4313409, 4312401, 0.4),   # NH → Montenegro
        (4312401, 4310801, 0.5),   # Montenegro → Lajeado
        (4310801, 4314407, 1.2),   # Lajeado → Passo Fundo
        (4307005, 4301602, 0.9),   # Caxias → Bento
        (4316808, 4317608, 0.7),   # Pelotas → Rio Grande
        (4300406, 4314902, 3.5),   # Alegrete → POA
        (4303103, 4304606, 0.2),   # Cachoeirinha → Canoas
        (4303103, 4312401, 0.6),   # Cachoeirinha → Montenegro
    ]

    for u, v, p in arestas:
        g.adicionar_aresta(u, v, p)

    return g, bst


def construir_cenario_matopiba():
    g = GrafoMunicipios()
    bst = BinarySearchTree()

    municipios = [
        (2111300, "São Luís", 0.30, 2100.0, 1100000),
        (2105302, "Imperatriz", 0.65, 540.0, 260000),
        (2111532, "São Raimundo", 0.80, 210.0, 40000),
        (1721000, "Palmas", 0.40, 980.0, 310000),
        (1714203, "Gurupi", 0.55, 420.0, 80000),
        (1716505, "Paraíso do TO", 0.72, 290.0, 50000),
        (2207702, "Teresina", 0.35, 1350.0, 870000),
        (2203909, "Floriano", 0.68, 310.0, 58000),
        (2922250, "Barreiras", 0.85, 480.0, 160000),
        (2910727, "Correntina", 0.90, 195.0, 33000),
        (2933307, "Vitória da Conq.", 0.42, 770.0, 340000),
        (2104701, "Balsas", 0.77, 265.0, 83000),
    ]

    for m in municipios:
        g.adicionar_vertice(*m)
        bst.inserir(m)

    arestas = [
        (2111300, 2105302, 630),   # São Luís → Imperatriz
        (2105302, 2111532, 160),   # Imperatriz → São Raimundo
        (2105302, 1721000, 580),   # Imperatriz → Palmas
        (1721000, 1714203, 240),   # Palmas → Gurupi
        (1714203, 1716505, 90),    # Gurupi → Paraíso
        (1716505, 2203909, 420),   # Paraíso → Floriano
        (2207702, 2203909, 240),   # Teresina → Floriano
        (2203909, 2104701, 350),   # Floriano → Balsas
        (2104701, 2111532, 280),   # Balsas → São Raimundo
        (2203909, 2922250, 700),   # Floriano → Barreiras
        (2922250, 2910727, 310),   # Barreiras → Correntina
        (2922250, 2933307, 420),   # Barreiras → Vitória da Conq.
    ]

    for u, v, p in arestas:
        g.adicionar_aresta(u, v, p)

    return g, bst
