import csv
import random
import sys
import time
import tracemalloc
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from main import (SORT_ALGORITHMS, BinarySearchTree, SeparateChainingHash,
                  generate_products, is_sorted_by, is_stable, same_elements)

RESULTS_DIR = Path(__file__).resolve().parents[3] / "results"

N_VALUES = [500, 1000, 2000, 4000, 8000, 16000]
INPUT_TYPES = ("random", "ascending", "descending")
HEIGHT_N_VALUES = [100, 250, 500, 1000, 2000]
LOOKUP_ROUNDS = 1000
LINEAR_LOOKUP_ROUNDS = 100
RANGE_ROUNDS = 20
SORT_SEED = 42
STRUCTURE_SEED = 7


def price_key(product):
    return product.price


def build_arrangements(count):
    base = SORT_ALGORITHMS["merge"](
        generate_products(count, seed=SORT_SEED),
        key=lambda product: -product.rating,
    )
    ascending = SORT_ALGORITHMS["merge"](base, key=price_key)
    shuffled = list(base)
    random.Random(count).shuffle(shuffled)
    return {
        "random": shuffled,
        "ascending": ascending,
        "descending": list(reversed(ascending)),
    }


def run_sorting_benchmark(path):
    rows = []
    for count in N_VALUES:
        arrangements = build_arrangements(count)
        for input_type in INPUT_TYPES:
            data = arrangements[input_type]
            for name, algorithm in SORT_ALGORITHMS.items():
                start = time.perf_counter()
                result = algorithm(data, key=price_key)
                elapsed_ms = (time.perf_counter() - start) * 1000.0
                valid = is_sorted_by(result, key=price_key) and same_elements(data, result)
                stable = is_stable(data, result, key=price_key)
                rows.append({
                    "algorithm": name,
                    "input_type": input_type,
                    "n": count,
                    "time_ms": "%.3f" % elapsed_ms,
                    "valid": int(valid),
                    "stable": int(stable),
                })
                print("sort n=%6d input=%-10s algorithm=%-9s %10.3f ms  stable=%s"
                      % (count, input_type, name, elapsed_ms, stable))
    write_csv(path, ["algorithm", "input_type", "n", "time_ms", "valid", "stable"], rows)
    return rows


def build_hash(products):
    table = SeparateChainingHash(11)
    for product in products:
        table.insert(product.name, product)
    return table


def build_tree(products):
    tree = BinarySearchTree()
    for product in products:
        tree.insert(product.price, product)
    return tree


def linear_find(products, name):
    for product in products:
        if product.name == name:
            return product
    return None


def linear_range(products, low, high):
    return [product for product in products if low <= product.price <= high]


def measure_build_memory(builder, products):
    tracemalloc.start()
    builder(products)
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    return peak


def run_structure_benchmark(path):
    rows = []
    for count in N_VALUES:
        products = generate_products(count, seed=STRUCTURE_SEED)
        names = [product.name for product in products]
        rng = random.Random(STRUCTURE_SEED + count)
        half = LOOKUP_ROUNDS // 2
        queries = rng.sample(names, half) + ["Yoxdur-%d" % index for index in range(half)]
        rng.shuffle(queries)

        start = time.perf_counter()
        table = build_hash(products)
        hash_build_ms = (time.perf_counter() - start) * 1000.0

        start = time.perf_counter()
        tree = build_tree(products)
        bst_build_ms = (time.perf_counter() - start) * 1000.0

        start = time.perf_counter()
        hits = 0
        for name in queries:
            if table.find(name) is not None:
                hits += 1
        hash_lookup_ms = (time.perf_counter() - start) * 1000.0
        assert hits == half

        linear_names = queries[:LINEAR_LOOKUP_ROUNDS]
        start = time.perf_counter()
        for name in linear_names:
            linear_find(products, name)
        linear_lookup_ms = (time.perf_counter() - start) * 1000.0

        prices = [product.price for product in products]
        price_min = min(prices)
        price_max = max(prices)
        width = max(1, (price_max - price_min) // 20)
        ranges = []
        for index in range(RANGE_ROUNDS):
            low = price_min + index * width
            ranges.append((low, low + width))

        start = time.perf_counter()
        tree_total = 0
        for low, high in ranges:
            for _, values in tree.range_query(low, high):
                tree_total += len(values)
        bst_range_ms = (time.perf_counter() - start) * 1000.0

        start = time.perf_counter()
        linear_total = 0
        for low, high in ranges:
            linear_total += len(linear_range(products, low, high))
        linear_range_ms = (time.perf_counter() - start) * 1000.0
        assert tree_total == linear_total

        list_memory = measure_build_memory(lambda items: list(items), products)
        hash_memory = measure_build_memory(build_hash, products)
        tree_memory = measure_build_memory(build_tree, products)

        rows.append({
            "n": count,
            "hash_build_ms": "%.3f" % hash_build_ms,
            "bst_build_ms": "%.3f" % bst_build_ms,
            "hash_lookup_avg_us": "%.3f" % (hash_lookup_ms * 1000.0 / len(queries)),
            "linear_lookup_avg_us": "%.3f" % (linear_lookup_ms * 1000.0 / len(linear_names)),
            "bst_range_avg_ms": "%.4f" % (bst_range_ms / RANGE_ROUNDS),
            "linear_range_avg_ms": "%.4f" % (linear_range_ms / RANGE_ROUNDS),
            "range_results": tree_total,
            "list_memory_kb": "%.1f" % (list_memory / 1024.0),
            "hash_memory_kb": "%.1f" % (hash_memory / 1024.0),
            "bst_memory_kb": "%.1f" % (tree_memory / 1024.0),
        })
        print("structures n=%6d hash_build=%8.2f ms  bst_build=%8.2f ms  "
              "hash_lookup=%8s us  linear_lookup=%10s us  "
              "bst_range=%8s ms  linear_range=%8s ms"
              % (count, hash_build_ms, bst_build_ms,
                 rows[-1]["hash_lookup_avg_us"], rows[-1]["linear_lookup_avg_us"],
                 rows[-1]["bst_range_avg_ms"], rows[-1]["linear_range_avg_ms"]))
    write_csv(path, list(rows[0].keys()), rows)
    return rows


def run_height_benchmark(path):
    rows = []
    for count in HEIGHT_N_VALUES:
        rng = random.Random(HEIGHT_N_VALUES[0] + count)
        keys = rng.sample(range(count * 50), count)
        random_tree = BinarySearchTree()
        for key in keys:
            random_tree.insert(key, key)
        sorted_tree = BinarySearchTree()
        for key in SORT_ALGORITHMS["merge"](keys):
            sorted_tree.insert(key, key)
        rows.append({
            "n": count,
            "random_height": random_tree.height(),
            "sorted_height": sorted_tree.height(),
        })
        print("height n=%5d random=%4d sorted=%4d"
              % (count, rows[-1]["random_height"], rows[-1]["sorted_height"]))
    write_csv(path, ["n", "random_height", "sorted_height"], rows)
    return rows


def write_csv(path, fieldnames, rows):
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main():
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode in ("sorting", "all"):
        run_sorting_benchmark(RESULTS_DIR / "benchmark_sorting.csv")
    if mode in ("structures", "all"):
        run_structure_benchmark(RESULTS_DIR / "benchmark_structures.csv")
    if mode in ("height", "all"):
        run_height_benchmark(RESULTS_DIR / "benchmark_bst_height.csv")


if __name__ == "__main__":
    main()
