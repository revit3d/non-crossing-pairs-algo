import math
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import time
import random


class NonCrossingMatching:
    def __init__(self):
        self.black_points = []
        self.white_points = []
        self.matching = []

    def load_from_file(self, filename):
        self.black_points = []
        self.white_points = []

        try:
            with open(filename, "r", encoding="utf-8") as f:
                lines = f.readlines()
                if not lines:
                    return

                start_idx = 0
                first_parts = lines[0].split()
                if len(first_parts) == 1:
                    start_idx = 1

                for line in lines[start_idx:]:
                    parts = line.split()
                    if len(parts) < 4:
                        continue

                    try:
                        idx, x, y, color = map(float, parts[:4])
                        idx = int(idx)

                        if abs(color - 1) < 1e-9:
                            self.black_points.append((x, y, idx))
                        else:
                            self.white_points.append((x, y, idx))
                    except ValueError:
                        continue

        except FileNotFoundError:
            print(f"Ошибка: Файл {filename} не найден.")
            return

        if len(self.black_points) != len(self.white_points):
            print(
                f"Предупреждение: количество точек не совпадает (B={len(self.black_points)}, W={len(self.white_points)})"
            )

    def angle(self, p1, p2):
        return math.atan2(p2[1] - p1[1], p2[0] - p1[0])

    def build_matching(self, points=None):
        if points is None:
            self.matching = []
            points = []
            for x, y, idx in self.black_points:
                points.append(
                    {"x": x, "y": y, "id": idx, "type": "B", "orig": (x, y, idx)}
                )
            for x, y, idx in self.white_points:
                points.append(
                    {"x": x, "y": y, "id": idx, "type": "W", "orig": (x, y, idx)}
                )

            if not points:
                return []

            result = self.build_matching(points)
            self.matching = result
            return result

        if len(points) == 0:
            return []

        if len(points) == 2:
            p0, p1 = points[0], points[1]
            if p0["type"] == "B":
                return [(p0["orig"], p1["orig"])]
            else:
                return [(p1["orig"], p0["orig"])]

        pivot = min(points, key=lambda p: (p["y"], p["x"]))

        others = [p for p in points if p is not pivot]

        pivot_coords = (pivot["x"], pivot["y"])
        others.sort(key=lambda p: self.angle(pivot_coords, (p["x"], p["y"])))

        target_color = "W" if pivot["type"] == "B" else "B"

        balance = 0
        target_idx = -1

        for i, p in enumerate(others):
            if p["type"] == target_color:
                if balance == 0:
                    target_idx = i
                    break

            if p["type"] == "B":
                balance += 1
            else:
                balance -= 1

        if target_idx == -1:
            return []

        target = others[target_idx]

        if pivot["type"] == "B":
            current_pair = [(pivot["orig"], target["orig"])]
        else:
            current_pair = [(target["orig"], pivot["orig"])]

        left_subset = others[:target_idx]
        right_subset = others[target_idx + 1 :]

        return (
            current_pair
            + self.build_matching(left_subset)
            + self.build_matching(right_subset)
        )

    def compute_average_length(self, pairs):
        if not pairs:
            return 0.0
        total = sum(math.hypot(b[0] - w[0], b[1] - w[1]) for b, w in pairs)
        return total / len(pairs)

    def save_result(self, filename):
        avg = self.compute_average_length(self.matching)
        try:
            with open(filename, "w", encoding="utf-8") as f:
                f.write(f"{len(self.matching)}\n")
                f.write(f"Средняя длина: {avg:.3f}\n")
                for b, w in self.matching:
                    f.write(f"{int(b[2])} - {int(w[2])}\n")
        except IOError as e:
            print(f"Ошибка записи результата: {e}")

    def validate_matching(self):
        if len(self.matching) != len(self.black_points):
            return False, f"Размер: {len(self.matching)} != {len(self.black_points)}"
        return True, "OK"


class DataGenerator:
    @staticmethod
    def are_collinear(p1, p2, p3, epsilon=1e-6):
        cross = (p2[0] - p1[0]) * (p3[1] - p1[1]) - (p2[1] - p1[1]) * (p3[0] - p1[0])
        return abs(cross) < epsilon

    @staticmethod
    def check_no_three_collinear(points):
        n = len(points)
        for i in range(n):
            for j in range(i + 1, n):
                for k in range(j + 1, n):
                    if DataGenerator.are_collinear(points[i], points[j], points[k]):
                        return False
        return True

    @staticmethod
    def generate_random(n, min_coord=0, max_coord=1000, max_attempts=1000):
        for attempt in range(max_attempts):
            black_points = []
            white_points = []

            used_positions = set()

            for i in range(n):
                retry_count = 0
                while retry_count < 100:
                    x = random.uniform(min_coord, max_coord)
                    y = random.uniform(min_coord, max_coord)
                    pos = (round(x, 2), round(y, 2))
                    if pos not in used_positions:
                        used_positions.add(pos)
                        black_points.append((x, y, i))
                        break
                    retry_count += 1

            for i in range(n):
                retry_count = 0
                while retry_count < 100:
                    x = random.uniform(min_coord, max_coord)
                    y = random.uniform(min_coord, max_coord)
                    pos = (round(x, 2), round(y, 2))
                    if pos not in used_positions:
                        used_positions.add(pos)
                        white_points.append((x, y, n + i))
                        break
                    retry_count += 1

            all_points = black_points + white_points
            if DataGenerator.check_no_three_collinear(all_points):
                return black_points, white_points

        raise Exception("Не удалось сгенерировать точки без коллинеарных троек")

    @staticmethod
    def generate_circle(n, center_x=500, center_y=500, radius=300):
        black_points = []
        white_points = []

        angle_step = 2 * math.pi / (2 * n)

        for i in range(n):
            angle = i * angle_step * 2
            r = radius + random.uniform(-10, 10)
            a = angle + random.uniform(-0.02, 0.02)
            x = center_x + r * math.cos(a)
            y = center_y + r * math.sin(a)
            black_points.append((x, y, i))

        for i in range(n):
            angle = i * angle_step * 2 + angle_step
            r = radius + random.uniform(-10, 10)
            a = angle + random.uniform(-0.02, 0.02)
            x = center_x + r * math.cos(a)
            y = center_y + r * math.sin(a)
            white_points.append((x, y, n + i))

        all_points = black_points + white_points
        if not DataGenerator.check_no_three_collinear(all_points):
            return DataGenerator.generate_circle(n, center_x, center_y, radius)

        return black_points, white_points

    @staticmethod
    def generate_grid(n, min_coord=100, max_coord=900):
        black_points = []
        white_points = []

        grid_size = math.ceil(math.sqrt(2 * n))
        step_x = (max_coord - min_coord) / (grid_size + 1)
        step_y = (max_coord - min_coord) / (grid_size + 1)

        positions = []
        for i in range(grid_size):
            for j in range(grid_size):
                noise = step_x * 0.2
                x = min_coord + (i + 1) * step_x + random.uniform(-noise, noise)
                y = min_coord + (j + 1) * step_y + random.uniform(-noise, noise)
                positions.append((x, y))

        random.shuffle(positions)

        for i in range(min(n, len(positions))):
            x, y = positions[i]
            black_points.append((x, y, i))

        for i in range(min(n, len(positions) - n)):
            x, y = positions[n + i]
            white_points.append((x, y, n + i))

        all_points = black_points + white_points
        if not DataGenerator.check_no_three_collinear(all_points):
            return DataGenerator.generate_grid(n, min_coord, max_coord)

        return black_points, white_points

    @staticmethod
    def generate_two_clusters(n, center1=(300, 500), center2=(700, 500), radius=200):
        black_points = []
        white_points = []

        n_half = n // 2

        for i in range(n_half):
            angle = random.uniform(0, 2 * math.pi)
            r = random.uniform(0, radius)
            x = center1[0] + r * math.cos(angle)
            y = center1[1] + r * math.sin(angle)
            black_points.append((x, y, i))

        for i in range(n - n_half):
            angle = random.uniform(0, 2 * math.pi)
            r = random.uniform(0, radius)
            x = center2[0] + r * math.cos(angle)
            y = center2[1] + r * math.sin(angle)
            black_points.append((x, y, n_half + i))

        for i in range(n_half):
            angle = random.uniform(0, 2 * math.pi)
            r = random.uniform(0, radius)
            x = center1[0] + r * math.cos(angle)
            y = center1[1] + r * math.sin(angle)
            white_points.append((x, y, n + i))

        for i in range(n - n_half):
            angle = random.uniform(0, 2 * math.pi)
            r = random.uniform(0, radius)
            x = center2[0] + r * math.cos(angle)
            y = center2[1] + r * math.sin(angle)
            white_points.append((x, y, n + n_half + i))

        all_points = black_points + white_points
        if not DataGenerator.check_no_three_collinear(all_points):
            return DataGenerator.generate_two_clusters(n, center1, center2, radius)

        return black_points, white_points

    @staticmethod
    def save_to_file(filename, black_points, white_points):
        with open(filename, "w", encoding="utf-8") as f:
            n = len(black_points)
            f.write(f"{n * 2}\n")
            for x, y, idx in black_points:
                f.write(f"{idx} {x:.2f} {y:.2f} 1\n")
            for x, y, idx in white_points:
                f.write(f"{idx} {x:.2f} {y:.2f} 0\n")


class GeneratorDialog(tk.Toplevel):
    def __init__(self, parent, callback):
        super().__init__(parent)
        self.callback = callback
        self.title("Генератор данных")
        self.geometry("400x350")
        self.resizable(False, False)

        self.result = None

        self.create_widgets()

        self.transient(parent)
        self.grab_set()

    def create_widgets(self):
        ttk.Label(self, text="Количество пар точек:").pack(pady=(10, 5))
        self.n_var = tk.IntVar(value=10)
        ttk.Spinbox(self, from_=3, to=1000, textvariable=self.n_var, width=20).pack()

        ttk.Label(self, text="Тип распределения:").pack(pady=(10, 5))
        self.distribution_var = tk.StringVar(value="random")

        distributions = [
            ("Случайное", "random"),
            ("На окружности", "circle"),
            ("На сетке", "grid"),
            ("Два кластера", "clusters"),
        ]

        for text, value in distributions:
            ttk.Radiobutton(
                self, text=text, variable=self.distribution_var, value=value
            ).pack(anchor=tk.W, padx=20)

        button_frame = ttk.Frame(self)
        button_frame.pack(pady=20)

        ttk.Button(button_frame, text="Генерировать", command=self.generate).pack(
            side=tk.LEFT, padx=5
        )
        ttk.Button(button_frame, text="Отмена", command=self.cancel).pack(
            side=tk.LEFT, padx=5
        )

    def generate(self):
        n = self.n_var.get()
        dist_type = self.distribution_var.get()

        if n < 3:
            messagebox.showwarning("Предупреждение", "Минимальное количество точек - 3")
            return

        try:
            if dist_type == "random":
                black, white = DataGenerator.generate_random(n)
            elif dist_type == "circle":
                black, white = DataGenerator.generate_circle(n)
            elif dist_type == "grid":
                black, white = DataGenerator.generate_grid(n)
            elif dist_type == "clusters":
                black, white = DataGenerator.generate_two_clusters(n)
            else:
                black, white = DataGenerator.generate_random(n)

            self.result = (black, white)
            self.callback(black, white)
            self.destroy()

        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при генерации:\n{str(e)}")

    def cancel(self):
        self.destroy()


class MatchingGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Непересекающееся паросочетание")
        self.root.geometry("1200x800")

        self.matcher = NonCrossingMatching()
        self.input_file = None
        self.canvas_scale = 1.0
        self.canvas_offset_x = 50
        self.canvas_offset_y = 50

        self.show_grid = tk.BooleanVar(value=True)
        self.point_size = 6

        self.create_widgets()

    def create_widgets(self):
        left_panel = ttk.Frame(self.root, width=250)
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)
        left_panel.pack_propagate(False)

        title_label = ttk.Label(
            left_panel, text="Управление", font=("Arial", 14, "bold")
        )
        title_label.pack(pady=(10, 20))

        data_frame = ttk.LabelFrame(left_panel, text="Данные", padding=10)
        data_frame.pack(fill=tk.X, padx=5, pady=5)

        ttk.Button(data_frame, text="Загрузить файл", command=self.load_file).pack(
            fill=tk.X, pady=2
        )
        ttk.Button(data_frame, text="Генерировать", command=self.generate_data).pack(
            fill=tk.X, pady=2
        )
        ttk.Button(data_frame, text="Сохранить данные", command=self.save_data).pack(
            fill=tk.X, pady=2
        )

        algo_frame = ttk.LabelFrame(left_panel, text="Алгоритм", padding=10)
        algo_frame.pack(fill=tk.X, padx=5, pady=5)

        ttk.Button(
            algo_frame, text="Построить паросочетание", command=self.build_matching
        ).pack(fill=tk.X, pady=2)
        ttk.Button(
            algo_frame, text="Проверить корректность", command=self.validate
        ).pack(fill=tk.X, pady=2)
        ttk.Button(
            algo_frame, text="Сохранить результат", command=self.save_result
        ).pack(fill=tk.X, pady=2)

        vis_frame = ttk.LabelFrame(left_panel, text="Визуализация", padding=10)
        vis_frame.pack(fill=tk.X, padx=5, pady=5)

        ttk.Checkbutton(
            vis_frame,
            text="Показать сетку",
            variable=self.show_grid,
            command=self.redraw,
        ).pack(anchor=tk.W)

        info_frame = ttk.LabelFrame(left_panel, text="Информация", padding=10)
        info_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.info_labels = {}

        labels = [
            ("Черных точек:", "black_count"),
            ("Белых точек:", "white_count"),
            ("Пар:", "pairs_count"),
            ("Средняя длина:", "avg_length"),
            ("Время (сек):", "time"),
            ("Статус:", "status"),
        ]

        for i, (text, key) in enumerate(labels):
            ttk.Label(info_frame, text=text, font=("Arial", 9, "bold")).grid(
                row=i, column=0, sticky=tk.W, pady=2
            )
            label = ttk.Label(info_frame, text="-", font=("Arial", 9))
            label.grid(row=i, column=1, sticky=tk.W, padx=5, pady=2)
            self.info_labels[key] = label

        right_panel = ttk.Frame(self.root)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)

        canvas_container = ttk.LabelFrame(
            right_panel, text="Визуализация паросочетания", padding=5
        )
        canvas_container.pack(fill=tk.BOTH, expand=True)

        self.canvas = tk.Canvas(
            canvas_container,
            bg="#f5f5f5",
            highlightthickness=1,
            highlightbackground="#cccccc",
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)

        self.update_info()

    def update_info(self, **kwargs):
        defaults = {
            "black_count": (
                len(self.matcher.black_points) if self.matcher.black_points else "-"
            ),
            "white_count": (
                len(self.matcher.white_points) if self.matcher.white_points else "-"
            ),
            "pairs_count": len(self.matcher.matching) if self.matcher.matching else "-",
            "avg_length": (
                f"{self.matcher.compute_average_length(self.matcher.matching):.2f}"
                if self.matcher.matching
                else "-"
            ),
            "time": "-",
            "status": "Готов",
        }

        defaults.update(kwargs)

        for key, value in defaults.items():
            if key in self.info_labels:
                self.info_labels[key].config(text=str(value))

        self.root.update()

    def load_file(self):
        filename = filedialog.askopenfilename(
            title="Выберите файл с данными",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
        )

        if filename:
            try:
                self.matcher.load_from_file(filename)
                self.input_file = filename
                self.matcher.matching = []
                self.update_info(status="Файл загружен")
                self.draw_points()
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось загрузить файл:\n{str(e)}")
                self.update_info(status="Ошибка загрузки")

    def generate_data(self):
        GeneratorDialog(self.root, self.on_data_generated)

    def on_data_generated(self, black_points, white_points):
        self.matcher.black_points = black_points
        self.matcher.white_points = white_points
        self.matcher.matching = []
        self.input_file = None

        self.update_info(status="Данные сгенерированы")
        self.draw_points()

    def save_data(self):
        if not self.matcher.black_points or not self.matcher.white_points:
            messagebox.showwarning("Предупреждение", "Нет данных для сохранения")
            return

        filename = filedialog.asksaveasfilename(
            title="Сохранить данные",
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
        )

        if filename:
            try:
                DataGenerator.save_to_file(
                    filename, self.matcher.black_points, self.matcher.white_points
                )
                self.update_info(status="Данные сохранены")
                messagebox.showinfo("Успех", "Данные успешно сохранены")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось сохранить:\n{str(e)}")

    def build_matching(self):
        if not self.matcher.black_points or not self.matcher.white_points:
            messagebox.showwarning(
                "Предупреждение", "Сначала загрузите или сгенерируйте данные"
            )
            return

        try:
            self.update_info(status="Построение...")

            start_time = time.time()
            self.matcher.matching = self.matcher.build_matching()
            end_time = time.time()

            elapsed = end_time - start_time

            self.update_info(time=f"{elapsed:.4f}", status="Построено")

            self.draw_matching()

        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при построении:\n{str(e)}")
            self.update_info(status="Ошибка")

    def save_result(self):
        if not self.matcher.matching:
            messagebox.showwarning("Предупреждение", "Сначала постройте паросочетание")
            return

        filename = filedialog.asksaveasfilename(
            title="Сохранить результат",
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
        )

        if filename:
            try:
                self.matcher.save_result(filename)
                self.update_info(status="Результат сохранен")
                messagebox.showinfo("Успех", "Результат успешно сохранен")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось сохранить:\n{str(e)}")

    def validate(self):
        if not self.matcher.matching:
            messagebox.showwarning("Предупреждение", "Сначала постройте паросочетание")
            return

        is_valid, message = self.matcher.validate_matching()

        if is_valid:
            messagebox.showinfo("Проверка", message)
            self.update_info(status="Корректно")
        else:
            messagebox.showwarning("Проверка", message)
            self.update_info(status="Некорректно")

    def calculate_scale(self):
        if not self.matcher.black_points and not self.matcher.white_points:
            return

        all_points = self.matcher.black_points + self.matcher.white_points

        min_x = min(p[0] for p in all_points)
        max_x = max(p[0] for p in all_points)
        min_y = min(p[1] for p in all_points)
        max_y = max(p[1] for p in all_points)

        width = max_x - min_x
        height = max_y - min_y

        margin = 60
        canvas_width = self.canvas.winfo_width() - 2 * margin
        canvas_height = self.canvas.winfo_height() - 2 * margin

        if width == 0 or height == 0:
            self.canvas_scale = 1.0
        else:
            scale_x = canvas_width / width if width > 0 else 1
            scale_y = canvas_height / height if height > 0 else 1
            self.canvas_scale = min(scale_x, scale_y)

        self.canvas_offset_x = margin - min_x * self.canvas_scale
        self.canvas_offset_y = margin - min_y * self.canvas_scale

    def transform_point(self, p):
        x = p[0] * self.canvas_scale + self.canvas_offset_x
        y = p[1] * self.canvas_scale + self.canvas_offset_y
        return x, y

    def draw_grid(self):
        if not self.show_grid.get():
            return

        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()

        step = 50
        for x in range(0, width, step):
            self.canvas.create_line(x, 0, x, height, fill="#e0e0e0", width=1)

        for y in range(0, height, step):
            self.canvas.create_line(0, y, width, y, fill="#e0e0e0", width=1)

    def draw_points(self):
        self.canvas.delete("all")
        self.calculate_scale()

        self.draw_grid()

        for p in self.matcher.black_points:
            x, y = self.transform_point(p)
            self.canvas.create_oval(
                x - self.point_size,
                y - self.point_size,
                x + self.point_size,
                y + self.point_size,
                fill="black",
                outline="white",
                width=2,
            )

        for p in self.matcher.white_points:
            x, y = self.transform_point(p)
            self.canvas.create_oval(
                x - self.point_size,
                y - self.point_size,
                x + self.point_size,
                y + self.point_size,
                fill="#FF4444",
                outline="white",
                width=2,
            )

    def draw_matching(self):
        self.canvas.delete("all")
        self.calculate_scale()

        self.draw_grid()

        for b, w in self.matcher.matching:
            x1, y1 = self.transform_point(b)
            x2, y2 = self.transform_point(w)
            self.canvas.create_line(
                x1, y1, x2, y2, fill="#2196F3", width=2, smooth=True
            )

        for p in self.matcher.black_points:
            x, y = self.transform_point(p)
            self.canvas.create_oval(
                x - self.point_size,
                y - self.point_size,
                x + self.point_size,
                y + self.point_size,
                fill="black",
                outline="white",
                width=2,
            )

        for p in self.matcher.white_points:
            x, y = self.transform_point(p)
            self.canvas.create_oval(
                x - self.point_size,
                y - self.point_size,
                x + self.point_size,
                y + self.point_size,
                fill="#FF4444",
                outline="white",
                width=2,
            )

    def redraw(self):
        if self.matcher.matching:
            self.draw_matching()
        elif self.matcher.black_points or self.matcher.white_points:
            self.draw_points()


if __name__ == "__main__":
    root = tk.Tk()
    app = MatchingGUI(root)
    root.mainloop()
