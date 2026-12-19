import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RESULTS_DIR = Path(__file__).resolve().parents[3] / "results"

ALGORITHM_LABELS = {
    "insertion": "Insertion Sort",
    "merge": "Merge Sort",
    "quick": "Quick Sort",
}
INPUT_LABELS = {
    "random": "Təsadüfi giriş",
    "ascending": "Artan sıralı giriş",
    "descending": "Azalan sıralı giriş",
}


def read_csv(name):
    with open(RESULTS_DIR / name, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def save_figure(figure, name):
    figure.savefig(RESULTS_DIR / name, dpi=150)
    plt.close(figure)


def sort_rows(rows, algorithm, input_type):
    selected = [row for row in rows
                if row["algorithm"] == algorithm and row["input_type"] == input_type]
    selected.sort(key=lambda row: int(row["n"]))
    return selected


def draw_sort_lines(axis, rows, input_type):
    for algorithm, label in ALGORITHM_LABELS.items():
        selected = sort_rows(rows, algorithm, input_type)
        axis.plot([int(row["n"]) for row in selected],
                  [float(row["time_ms"]) for row in selected],
                  marker="o", linewidth=1.8, label=label)


def chart_runtime_random(rows):
    figure, axis = plt.subplots(figsize=(8, 5), constrained_layout=True)
    draw_sort_lines(axis, rows, "random")
    axis.set_yscale("log")
    axis.set_xlabel("Məhsul sayı (N)")
    axis.set_ylabel("İcra müddəti, ms (loqarifmik şkala)")
    axis.set_title("Üç çeşidləmə alqoritmi — təsadüfi giriş")
    axis.grid(True, which="both", linestyle=":", alpha=0.6)
    figure.legend(loc="outside lower center", ncol=3, frameon=False)
    save_figure(figure, "chart_runtime_random.png")


def chart_runtime_inputs(rows):
    figure, axes = plt.subplots(1, 3, figsize=(13, 4.6), sharey=True,
                                constrained_layout=True)
    for axis, input_type in zip(axes, ("random", "ascending", "descending")):
        draw_sort_lines(axis, rows, input_type)
        axis.set_yscale("log")
        axis.set_title(INPUT_LABELS[input_type])
        axis.set_xlabel("Məhsul sayı (N)")
        axis.grid(True, which="both", linestyle=":", alpha=0.6)
    axes[0].set_ylabel("İcra müddəti, ms (loqarifmik şkala)")
    handles, labels = axes[0].get_legend_handles_labels()
    figure.legend(handles, labels, loc="outside lower center", ncol=3, frameon=False)
    save_figure(figure, "chart_runtime_inputs.png")


def chart_structures(rows):
    figure, axes = plt.subplots(1, 2, figsize=(12, 4.8), constrained_layout=True)

    axes[0].plot([int(row["n"]) for row in rows],
                 [float(row["hash_lookup_avg_us"]) for row in rows],
                 marker="s", linewidth=1.8, label="Heş cədvəli (ad üzrə)")
    axes[0].plot([int(row["n"]) for row in rows],
                 [float(row["linear_lookup_avg_us"]) for row in rows],
                 marker="^", linewidth=1.8, label="Xətti axtarış (ad üzrə)")
    axes[0].set_yscale("log")
    axes[0].set_title("Dəqiq axtarış — orta 1 sorğu")
    axes[0].set_xlabel("Məhsul sayı (N)")
    axes[0].set_ylabel("Müddət, µs (loqarifmik şkala)")
    axes[0].grid(True, which="both", linestyle=":", alpha=0.6)
    axes[0].legend(loc="upper left", frameon=False)

    axes[1].plot([int(row["n"]) for row in rows],
                 [float(row["bst_range_avg_ms"]) for row in rows],
                 marker="s", linewidth=1.8, label="BST aralıq sorğusu")
    axes[1].plot([int(row["n"]) for row in rows],
                 [float(row["linear_range_avg_ms"]) for row in rows],
                 marker="^", linewidth=1.8, label="Xətti filtr (siyahı)")
    axes[1].set_yscale("log")
    axes[1].set_title("Qiymət aralığı sorğusu — orta 1 sorğu")
    axes[1].set_xlabel("Məhsul sayı (N)")
    axes[1].set_ylabel("Müddət, ms (loqarifmik şkala)")
    axes[1].grid(True, which="both", linestyle=":", alpha=0.6)
    axes[1].legend(loc="upper left", frameon=False)

    save_figure(figure, "chart_structures.png")


def chart_bst_height(rows):
    figure, axis = plt.subplots(figsize=(8, 5), constrained_layout=True)
    sizes = [int(row["n"]) for row in rows]
    axis.plot(sizes, [int(row["random_height"]) for row in rows],
              marker="o", linewidth=1.8, label="Təsadüfi əlavə sırası")
    axis.plot(sizes, [int(row["sorted_height"]) for row in rows],
              marker="s", linewidth=1.8, label="Sıralı əlavə sırası")
    axis.plot(sizes, sizes, linestyle="--", linewidth=1.2, color="gray",
              label="y = N (degenerasiya xətti)")
    axis.set_title("BST hündürlüyü: təsadüfi və sıralı girişlər")
    axis.set_xlabel("Daxil edilən açar sayı (N)")
    axis.set_ylabel("Ağacın hündürlüyü")
    axis.grid(True, linestyle=":", alpha=0.6)
    figure.legend(loc="outside lower center", ncol=3, frameon=False)
    save_figure(figure, "chart_bst_height.png")


def main():
    chart_runtime_random(read_csv("benchmark_sorting.csv"))
    chart_runtime_inputs(read_csv("benchmark_sorting.csv"))
    chart_structures(read_csv("benchmark_structures.csv"))
    chart_bst_height(read_csv("benchmark_bst_height.csv"))
    print("Qrafiklər yaradıldı:", RESULTS_DIR)


if __name__ == "__main__":
    main()
