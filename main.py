import tkinter as tk
from tkinter import messagebox, filedialog
from graph import Graph
from combined_invariant import show_combined_window

MAX_GRAPHS = 2


class App:
    # Ініціалізує головне вікно.
    def __init__(self, root):
        self.root = root
        self.root.title("Аналіз інваріантів графів")
        self.root.geometry("350x300")

        self.graphs = []

        self.create_main_menu()

    # Перебудовує головне меню.
    def create_main_menu(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        frame_list = tk.LabelFrame(self.root, text=f"Завантажені графи (1-{MAX_GRAPHS})",
                                   padx=10, pady=10)
        frame_list.pack(fill="x", padx=10, pady=5)

        self.graph_buttons_frame = tk.Frame(frame_list)
        self.graph_buttons_frame.pack(fill="x")

        self.update_graph_list_ui()

        frame_actions = tk.Frame(self.root, pady=10)
        frame_actions.pack(fill="x", padx=10)

        btn_load = tk.Button(frame_actions, text="Завантажити граф",
                             command=self.load_graph, width=25)
        btn_load.pack(pady=5)

        btn_create = tk.Button(frame_actions, text="Створити граф вручну",
                               command=self.open_create_graph, width=25)
        btn_create.pack(pady=5)

        state_inv = tk.NORMAL if len(self.graphs) == MAX_GRAPHS else tk.DISABLED

        self.btn_combined = tk.Button(frame_actions, text="Комбінований інваріант",
                                      command=lambda: show_combined_window(self.root, self.graphs),
                                      state=state_inv, width=25)
        self.btn_combined.pack(pady=5)

    # Оновлює список завантажених графів з кнопками перегляду та видалення.
    def update_graph_list_ui(self):
        for widget in self.graph_buttons_frame.winfo_children():
            widget.destroy()

        if not self.graphs:
            tk.Label(self.graph_buttons_frame, text="Немає завантажених графів").pack()
            return

        for i, g in enumerate(self.graphs):
            row = tk.Frame(self.graph_buttons_frame)
            row.pack(fill="x", pady=2)

            tk.Label(row, text=f"{g.name}: ", width=8, anchor="w").pack(side="left")

            btn_view = tk.Button(row, text="Переглянути", command=g.draw)
            btn_view.pack(side="left", padx=3)

            btn_delete = tk.Button(row, text="Видалити", fg="red",
                                   command=lambda idx=i: self.delete_graph(idx))
            btn_delete.pack(side="left", padx=3)

    # Видаляє граф за індексом і перейменовує решту.
    def delete_graph(self, index):
        del self.graphs[index]

        for i, g in enumerate(self.graphs):
            g.name = f"G_{i + 1}"

        self.create_main_menu()

    # Завантажує граф з файлу.
    def load_graph(self):
        if len(self.graphs) >= MAX_GRAPHS:
            messagebox.showwarning("Обмеження",
                                   f"Максимальна кількість графів ({MAX_GRAPHS}) вже завантажена!")
            return

        file_path = filedialog.askopenfilename(
            title="Оберіть файл графа",
            filetypes=(("Text files", "*.txt"), ("All files", "*.*"))
        )
        if not file_path:
            return

        try:
            g_name = f"G_{len(self.graphs) + 1}"
            g = Graph(name=g_name)
            g.load_from_file(file_path)
            self.graphs.append(g)
            self.create_main_menu()
        except Exception as e:
            messagebox.showerror("Помилка", f"Не вдалося завантажити файл: {str(e)}")

    # Відкриває вікно ручного створення графа.
    def open_create_graph(self):
        if len(self.graphs) >= MAX_GRAPHS:
            messagebox.showwarning("Обмеження",
                                   f"Максимальна кількість графів ({MAX_GRAPHS}) вже завантажена!")
            return

        top = tk.Toplevel(self.root)
        top.title("Створити новий граф")
        top.geometry("250x150")

        new_graph = Graph(name=f"G_{len(self.graphs) + 1}")

        tk.Label(top, text="Ребро (u-v):").pack(pady=2)
        edge_entry = tk.Entry(top)
        edge_entry.pack(pady=2)

        # Додає введене ребро до нового графа.
        def add_edge_gui():
            edge_text = edge_entry.get().strip()
            try:
                u, v = edge_text.split('-')
                new_graph.add_edge(u, v)
                edge_entry.delete(0, tk.END)
                messagebox.showinfo("Ок", f"Ребро {u}-{v} додано")
            except ValueError:
                messagebox.showerror("Помилка", "Формат повинен бути u-v (наприклад 1-2)")

        # Зберігає граф у файл і додає його до списку.
        def save_and_close():
            if not new_graph.edges:
                messagebox.showwarning("Увага", "Граф порожній!")
                return

            file_path = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=[("Text files", "*.txt")]
            )
            if file_path:
                new_graph.save_to_file(file_path)
                self.graphs.append(new_graph)
                top.destroy()
                self.create_main_menu()

        tk.Button(top, text="Додати ребро", command=add_edge_gui).pack(pady=5)
        tk.Button(top, text="Зберегти та додати граф", command=save_and_close).pack(pady=5)


if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()
