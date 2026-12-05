import matplotlib.pyplot as plt
import networkx as nx
from collections import deque


class Graph:
    # Створює порожній граф з іменем.
    def __init__(self, name="Graph"):
        self.name = name
        self.vertices = set()
        self.edges = []

    # Додає ребро u-v (без дублікатів).
    def add_edge(self, u, v):
        self.vertices.add(str(u))
        self.vertices.add(str(v))
        edge = tuple(sorted([str(u), str(v)]))
        if edge not in self.edges:
            self.edges.append(edge)

    # Читає ребра з першого рядка файлу у форматі "u-v u-v ...".
    def load_from_file(self, filename):
        with open(filename, 'r', encoding='utf-8') as f:
            lines = [line.strip() for line in f if line.strip()]

        if not lines:
            raise ValueError(f"Файл '{filename}' порожній.")

        edge_parts = lines[0].split()
        if not edge_parts:
            raise ValueError(f"Файл '{filename}' не містить ребер у першому рядку.")

        for part in edge_parts:
            if '-' in part:
                u, v = part.split('-')
                self.add_edge(u, v)

        if not self.edges:
            raise ValueError(
                f"Файл '{filename}' не містить жодного коректного ребра у форматі 'u-v'."
            )

    # Записує ребра в файл одним рядком "u-v u-v ...".
    def save_to_file(self, filename):
        edges_line = " ".join([f"{u}-{v}" for u, v in self.edges])
        with open(filename, "w", encoding='utf-8') as f:
            f.write(edges_line + "\n")

    # Показує граф у вікні matplotlib.
    def draw(self):
        G = nx.Graph()
        G.add_nodes_from(sorted(list(self.vertices)))
        G.add_edges_from(self.edges)

        plt.figure(num=f"Візуалізація: {self.name}")
        pos = nx.spring_layout(G)
        nx.draw(G, pos, with_labels=True, node_color='lightblue', node_size=700, font_weight='bold')
        plt.title(self.name)
        plt.show()

    # Повертає список сусідів кожної вершини.
    def get_adjacency(self):
        adj = {v: [] for v in self.vertices}
        for u, v in self.edges:
            adj[u].append(v)
            adj[v].append(u)
        return adj

    # Будує матрицю найкоротших відстаней пошуком в ширину з кожної вершини.
    def get_distance_matrix(self):
        nodes = sorted(self.vertices)
        node_to_idx = {node: i for i, node in enumerate(nodes)}
        adj = self.get_adjacency()
        n = len(nodes)

        dist = [[float('inf')] * n for _ in range(n)]
        for start in nodes:
            s = node_to_idx[start]
            dist[s][s] = 0
            queue = deque([start])
            while queue:
                cur = queue.popleft()
                for nxt in adj[cur]:
                    j = node_to_idx[nxt]
                    if dist[s][j] == float('inf'):
                        dist[s][j] = dist[s][node_to_idx[cur]] + 1
                        queue.append(nxt)

        return nodes, dist
