import math
import time
import tkinter as tk
from tkinter import ttk
from collections import Counter

INF = float('inf')


# Форматує значення відстані (∞ для недосяжних вершин).
def fmt(val):
    return "∞" if val == INF else str(val)


# Повертає (n, m) графа.
def get_size(graph):
    return len(graph.vertices), len(graph.edges)


# Повертає відсортований за незростанням вектор ступенів.
def get_degree_vector(graph):
    adj = graph.get_adjacency()
    return tuple(sorted((len(adj[v]) for v in adj), reverse=True))


# Обчислює індекс Рандіча R_{-1/2}.
def get_randic(graph):
    adj = graph.get_adjacency()
    return sum(1 / math.sqrt(len(adj[u]) * len(adj[v])) for u, v in graph.edges)


# Повертає матрицю відстаней, радіус, діаметр, частоти відстаней та індекс Вінера.
def get_metrics(graph):
    nodes, dist = graph.get_distance_matrix()
    ecc = [max(row) for row in dist]
    freq = Counter(val for row in dist for val in row)
    wiener = sum(val for row in dist for val in row if val != INF)
    return nodes, dist, min(ecc), max(ecc), dict(sorted(freq.items())), wiener


# Перевіряє ациклічність (ліс або дерево): m = n - c, де c — кількість компонент, O(n + m).
def is_forest(graph):
    adj = graph.get_adjacency()
    seen = set()
    components = 0
    for start in adj:
        if start in seen:
            continue
        components += 1
        seen.add(start)
        stack = [start]
        while stack:
            cur = stack.pop()
            for nxt in adj[cur]:
                if nxt not in seen:
                    seen.add(nxt)
                    stack.append(nxt)
    return len(graph.edges) == len(adj) - components


# Одна ітерація уточнення кольорів для пари графів зі спільним словником кортежів.
def refine_once(adjs, colors, r):
    tuples = []
    for adj, col in zip(adjs, colors):
        t = {}
        for v in adj:
            counts = [0] * r
            for u in adj[v]:
                counts[col[u] - 1] += 1
            t[v] = (col[v], *counts)
        tuples.append(t)

    palette = sorted({tp for t in tuples for tp in t.values()})
    index = {tp: i + 1 for i, tp in enumerate(palette)}
    new_colors = [{v: index[tp] for v, tp in t.items()} for t in tuples]
    return new_colors, palette


# Виконує 1-WL для двох графів до стабілізації; повертає ітерації та підсумок збігу.
def run_color_refinement(g1, g2):
    adjs = [g1.get_adjacency(), g2.get_adjacency()]
    colors = [{v: 1 for v in a} for a in adjs]
    r = 1
    iterations = [{'t': 0, 'palette': [(1, )], 'sizes': [(len(adjs[0]), len(adjs[1]))]}]
    match = len(adjs[0]) == len(adjs[1])

    while match:
        colors, palette = refine_once(adjs, colors, r)
        cnt = [Counter(c.values()) for c in colors]
        sizes = [(cnt[0].get(i, 0), cnt[1].get(i, 0)) for i in range(1, len(palette) + 1)]
        iterations.append({'t': len(iterations), 'palette': palette, 'sizes': sizes})
        if any(a != b for a, b in sizes):
            match = False
        elif len(palette) == r:
            break
        r = len(palette)

    return iterations, match


# Крок 1: порівняння (n, m).
def step_size(g1, g2):
    s1, s2 = get_size(g1), get_size(g2)
    text = (f"(n, m) для {g1.name} = {s1}\n"
            f"(n, m) для {g2.name} = {s2}\n\n"
            f"Результат: {'збіг' if s1 == s2 else 'розбіжність'}")
    return s1 == s2, text


# Крок 2: порівняння відсортованих векторів ступенів.
def step_degrees(g1, g2):
    d1, d2 = get_degree_vector(g1), get_degree_vector(g2)
    text = (f"Deg({g1.name}) = {d1}\n"
            f"Deg({g2.name}) = {d2}\n\n"
            f"Результат: {'збіг' if d1 == d2 else 'розбіжність'}")
    return d1 == d2, text


# Крок 3: порівняння індексів Рандіча.
def step_randic(g1, g2):
    r1, r2 = get_randic(g1), get_randic(g2)
    same = math.isclose(r1, r2, abs_tol=1e-9)
    text = (f"R(-1/2)({g1.name}) = {r1:.6f}\n"
            f"R(-1/2)({g2.name}) = {r2:.6f}\n\n"
            f"Результат: {'збіг' if same else 'розбіжність'}")
    return same, text


# Форматує матрицю відстаней для виводу.
def format_matrix(nodes, dist):
    header = "    " + " ".join(f"{n:>3}" for n in nodes) + "\n"
    sep = "    " + "-" * (4 * len(nodes)) + "\n"
    rows = ""
    for i, node in enumerate(nodes):
        rows += f"{node:>3}|" + " ".join(f"{fmt(val):>3}" for val in dist[i]) + "\n"
    return header + sep + rows


# Крок 4: порівняння r, d, Freq(D) та індексу Вінера.
def step_metrics(g1, g2):
    res = [get_metrics(g1), get_metrics(g2)]
    graphs = [g1, g2]
    text = ""
    for g, (nodes, dist, r, d, freq, w) in zip(graphs, res):
        text += f"Матриця відстаней {g.name}:\n{format_matrix(nodes, dist)}\n"
        text += f"r({g.name}) = {fmt(r)},  d({g.name}) = {fmt(d)}\n"
        freq_str = ", ".join(f"{fmt(k)}: {v}" for k, v in freq.items())
        text += f"Freq({g.name}) = {{{freq_str}}}\n"
        text += f"W({g.name}) = {w}\n\n"

    a, b = res[0][2:], res[1][2:]
    labels = ["радіус", "діаметр", "частоти відстаней", "індекс Вінера"]
    for label, x, y in zip(labels, a, b):
        text += f"• {label}: {'збіг' if x == y else 'розбіжність'}\n"
    return a == b, text


# Крок 5: порівняння стабільного розбиття вершин (1-WL).
def step_refinement(g1, g2):
    iterations, match = run_color_refinement(g1, g2)
    text = ""
    for it in iterations:
        text += f"Ітерація t = {it['t']}\n"
        text += f"  {'колір':<22}{g1.name:>6}{g2.name:>6}\n"
        for tp, (a, b) in zip(it['palette'], it['sizes']):
            mark = "" if a == b else "  ≠"
            text += f"  {str(tp):<22}{a:>6}{b:>6}{mark}\n"
        text += "\n"

    if match:
        last = [s for s in zip(*iterations[-1]['sizes'])]
        text += f"C_ref({g1.name}) = {last[0]}\nC_ref({g2.name}) = {last[1]}\n\n"
        text += "Результат: розбиття стабілізувалось, збіг"
    else:
        text += f"Результат: розбіжність на ітерації t = {iterations[-1]['t']}"
    return match, text


STEPS = [
    ("1. (n, m)", step_size),
    ("2. Deg", step_degrees),
    ("3. Рандіч", step_randic),
    ("4. Метрика", step_metrics),
    ("5. C_ref", step_refinement),
]


MATCH, MISMATCH, SKIPPED, NOT_RUN = "збіг", "розбіжність", "пропущено", "не виконувався"

SKIP_TEXT = ("Крок пропущено: обидва графи ациклічні (ліси), тому стабільного розбиття C_ref\n"
             "достатньо для встановлення ізоморфізму, а матриця відстаней не будується.")


# Виконує кроки каскаду до першої розбіжності, вимірюючи час; для двох лісів пропускає крок 4.
def run_cascade(g1, g2):
    t_start = time.perf_counter()
    both_forests = is_forest(g1) and is_forest(g2)
    timings = {'acyclic': time.perf_counter() - t_start}
    results = []
    failed_at = None
    for i, (title, func) in enumerate(STEPS, start=1):
        if failed_at is not None:
            results.append((title, NOT_RUN, None))
        elif i == 4 and both_forests:
            results.append((title, SKIPPED, SKIP_TEXT))
        else:
            t0 = time.perf_counter()
            passed, text = func(g1, g2)
            timings[title] = time.perf_counter() - t0
            results.append((title, MATCH if passed else MISMATCH, text))
            if not passed:
                failed_at = i
    timings['total'] = time.perf_counter() - t_start
    return results, failed_at, both_forests, timings


# Виводить в консоль час виконання кожного кроку та загальний час.
def print_timings(g1, g2, results, timings):
    print(f"\nЧас виконання комбінованого інваріанта ({g1.name} та {g2.name}):")
    print(f"  Перевірка ациклічності: {timings['acyclic'] * 1000:.3f} мс")
    for title, status, _ in results:
        if title in timings:
            print(f"  Крок {title}: {timings[title] * 1000:.3f} мс")
        else:
            print(f"  Крок {title}: {status}")
    print(f"  Загальний час: {timings['total'] * 1000:.3f} мс")


# Формує текст підсумкового порівняння та висновку.
def build_summary(g1, g2, results, failed_at, both_forests):
    lines = [f"Порівняння графів {g1.name} та {g2.name}\n"]
    for title, status, _ in results:
        lines.append(f"Крок {title}: {status}")

    if failed_at is not None:
        lines.append(f"\nВИСНОВОК: графи НЕ ізоморфні (розбіжність на кроці {failed_at}).")
    elif both_forests:
        lines.append("\nВИСНОВОК: графи ациклічні (дерева або ліси), усі виконані кроки "
                     "збіглися — графи ізоморфні.")
    else:
        lines.append("\nВИСНОВОК: усі 5 кроків збіглися — графи, ймовірно, ізоморфні "
                     "(збіг інваріантів є необхідною, але не достатньою умовою).")
    return "\n".join(lines)


# Додає вкладку з прокручуваним текстом.
def add_text_tab(notebook, title, text, font, wrap):
    frame = ttk.Frame(notebook)
    notebook.add(frame, text=title)

    area = tk.Text(frame, wrap=wrap, font=font)
    ys = ttk.Scrollbar(frame, orient='vertical', command=area.yview)
    area.configure(yscrollcommand=ys.set)
    ys.pack(side='right', fill='y')
    if wrap == 'none':
        xs = ttk.Scrollbar(frame, orient='horizontal', command=area.xview)
        area.configure(xscrollcommand=xs.set)
        xs.pack(side='bottom', fill='x')
    area.pack(fill='both', expand=True, padx=5, pady=5)

    area.insert(tk.END, text)
    area.config(state='disabled')


# Відкриває вікно комбінованого інваріанта з 6 вкладками.
def show_combined_window(parent, graphs):
    g1, g2 = graphs[0], graphs[1]
    results, failed_at, both_forests, timings = run_cascade(g1, g2)
    print_timings(g1, g2, results, timings)

    window = tk.Toplevel(parent)
    window.title("Комбінований інваріант")
    window.geometry("700x500")

    notebook = ttk.Notebook(window)
    notebook.pack(fill='both', expand=True, padx=10, pady=10)

    summary = build_summary(g1, g2, results, failed_at, both_forests)
    add_text_tab(notebook, "Результат порівняння", summary, ("Times New Roman", 13), 'word')

    for title, status, text in results:
        if status == NOT_RUN:
            text = f"Крок не виконувався: каскад зупинено на кроці {failed_at}."
        add_text_tab(notebook, title, text, ("Courier", 10), 'none')