import ast
import os
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from estruturas.b_tree import BTree
from estruturas.graph import Graph
from estruturas.hashmap import Hashmap
from estruturas.huffman import encode, get_huffman_data
from estruturas.trie import Trie


def carregar_main():
    caminho = os.path.join(RAIZ, "main.py")
    if not os.path.exists(caminho):
        caminho = os.path.join(RAIZ, "sistema", "main.py")
    with open(caminho, encoding="utf-8") as arquivo:
        arvore = ast.parse(arquivo.read())
    mantidos = [no for no in arvore.body
                if isinstance(no, (ast.Import, ast.ImportFrom, ast.FunctionDef))
                or (isinstance(no, ast.Assign) and getattr(no.targets[0], "id", "")
                    in ("DAYS_PER_UNIT_DISTANCE", "graph"))]
    espaco = {}
    exec(compile(ast.Module(body=mantidos, type_ignores=[]), "main.py", "exec"), espaco)
    return espaco


MAIN = carregar_main()


class TestHashmap(unittest.TestCase):
    def test_insere_e_busca(self):
        tabela = Hashmap()
        tabela.insert("planeta1", "Tatooine")
        self.assertEqual(tabela.get_val("planeta1"), "Tatooine")

    def test_chave_inexistente(self):
        self.assertIsNone(Hashmap().get_val("x"))

    def test_colisao(self):
        tabela = Hashmap()
        tabela.insert(1, "a")
        tabela.insert(21, "b")
        self.assertEqual(tabela.collisions, 1)
        self.assertEqual(tabela.get_val(21), "b")

    def test_cem_chaves(self):
        tabela = Hashmap()
        for chave in range(100):
            tabela.insert(chave, chave * 2)
        self.assertEqual(tabela.collisions, 80)
        self.assertTrue(all(tabela.get_val(c) == c * 2 for c in range(100)))


class TestTrie(unittest.TestCase):
    def setUp(self):
        self.trie = Trie()
        for nome in ["Luke Skywalker", "Darth Vader", "Darth Maul"]:
            self.trie.insert(nome)

    def test_busca_nome_existente(self):
        self.assertTrue(self.trie.search_word("luke skywalker"))

    def test_busca_nome_inexistente(self):
        self.assertFalse(self.trie.search_word("han solo"))

    def test_busca_por_prefixo(self):
        self.assertCountEqual(self.trie.search_prefix("darth"),
                              ["Darth Vader", "Darth Maul"])

    def test_prefixo_inexistente(self):
        self.assertEqual(self.trie.search_prefix("xyz"), [])

    def test_prefixo_vazio_devolve_todos_os_nomes(self):
        self.assertEqual(len(self.trie.search_prefix("")), 3)


class TestBTree(unittest.TestCase):
    def setUp(self):
        self.arvore = BTree()
        for massa in [10, 20, 30, 40, 50]:
            self.arvore.insert(massa, f"pessoa{massa}")

    def test_busca_por_intervalo(self):
        resultado = self.arvore.search_range(20, 40)
        self.assertEqual([massa for massa, _ in resultado], [20, 30, 40])

    def test_intervalo_sem_resultado(self):
        self.assertEqual(self.arvore.search_range(60, 90), [])

    def test_intervalo_invertido(self):
        with self.assertRaises(ValueError):
            self.arvore.search_range(40, 20)

    def test_massas_repetidas(self):
        self.arvore.insert(30, "outra pessoa")
        self.assertEqual(len(self.arvore.search_range(30, 30)), 2)

    def test_500_massas_conferem_com_busca_linear(self):
        arvore = BTree()
        massas = [(i * 37) % 300 + 1 for i in range(500)]
        for i, massa in enumerate(massas):
            arvore.insert(massa, i)
        esperado = sorted((m, i) for i, m in enumerate(massas) if 50 <= m <= 120)
        obtido = arvore.search_range(50, 120)
        self.assertEqual(sorted(obtido), esperado)
        self.assertEqual([m for m, _ in obtido], sorted(m for m, _ in obtido))


class TestHuffman(unittest.TestCase):
    def test_mensagem_vazia(self):
        self.assertEqual(encode(""), "")

    def test_um_unico_caractere(self):
        self.assertEqual(encode("aaaa"), "0000")

    def test_tamanho_da_mensagem_codificada(self):
        self.assertEqual(len(encode("abracadabra")), 23)

    def test_decodificar_devolve_a_mensagem_original(self):
        mensagem = "abracadabra"
        bits = encode(mensagem)
        inverso = {codigo: letra for letra, codigo in get_huffman_data()["encode_map"].items()}
        texto, atual = "", ""
        for bit in bits:
            atual += bit
            if atual in inverso:
                texto += inverso[atual]
                atual = ""
        self.assertEqual(texto, mensagem)


class TestMochila(unittest.TestCase):
    def resolver(self, capacidade):
        return MAIN["solve_packaging"]([10, 20, 30], [60, 100, 120], capacidade)

    def test_capacidade_50(self):
        self.assertEqual(self.resolver(50), (220, [2, 3]))

    def test_capacidade_30(self):
        self.assertEqual(self.resolver(30), (160, [1, 2]))

    def test_capacidade_para_todas_as_caixas(self):
        self.assertEqual(self.resolver(60), (280, [1, 2, 3]))

    def test_capacidade_menor_que_todas_as_caixas(self):
        self.assertEqual(self.resolver(5), (0, "Nenhuma"))

    def test_capacidade_desconhecida(self):
        self.assertIsNone(self.resolver("unknown")[0])


class TestGrafo(unittest.TestCase):
    def setUp(self):
        self.grafo = Graph(MAIN["graph"])

    def test_menor_caminho(self):
        self.assertEqual(self.grafo.shortest_path("Tatooine", "Mustafar"),
                         (["Tatooine", "Dagobah", "Mustafar"], 9))

    def test_outro_menor_caminho(self):
        self.assertEqual(self.grafo.shortest_path("Coruscant", "Hoth"),
                         (["Coruscant", "Alderaan", "Endor", "Hoth"], 15))

    def test_origem_igual_ao_destino(self):
        self.assertEqual(self.grafo.shortest_path("Hoth", "Hoth"), (["Hoth"], 0))

    def test_planeta_inexistente(self):
        with self.assertRaises(ValueError):
            self.grafo.shortest_path("Tatooine", "Krypton")

    def test_sem_caminho(self):
        self.assertIsNone(Graph({"A": {"B": 1}, "C": {"D": 2}}).shortest_path("A", "D"))


class TestRoteiro(unittest.TestCase):
    def test_triangulo(self):
        import networkx as nx
        G = nx.Graph()
        G.add_weighted_edges_from([("A", "B", 1), ("B", "C", 2), ("A", "C", 4)])
        _, distancia = MAIN["traveling_salesman_brute_force"](G, "A")
        self.assertEqual(distancia, 7)

    def test_sem_roteiro_possivel(self):
        import networkx as nx
        G = nx.Graph()
        G.add_weighted_edges_from([("A", "B", 1), ("A", "C", 1)])
        rota, distancia = MAIN["traveling_salesman_brute_force"](G, "A")
        self.assertIsNone(rota)
        self.assertEqual(distancia, float("inf"))


class TestUsoNoSistema(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        caminho = os.path.join(RAIZ, "main.py")
        if not os.path.exists(caminho):
            caminho = os.path.join(RAIZ, "sistema", "main.py")
        with open(caminho, encoding="utf-8") as arquivo:
            cls.codigo = arquivo.read()

    def test_main_usa_cada_estrutura_e_algoritmo(self):
        chamadas = [
            "people_trie.insert(", "people_trie.search_word(", "people_trie.search_prefix(",
            "people_mass_tree.insert(", "people_mass_tree.search_range(",
            "vehicle_ids.insert(", "vehicle_ids.get_val(", "planets.get_val(",
            "encode(planets_string)", "get_huffman_data()",
            "solve_packaging(", "planet_graph.shortest_path(",
            "traveling_salesman_brute_force(G, start_planet)",
        ]
        for chamada in chamadas:
            self.assertIn(chamada, self.codigo, chamada)


if __name__ == "__main__":
    unittest.main()