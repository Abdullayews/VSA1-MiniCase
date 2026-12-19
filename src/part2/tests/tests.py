import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from main import (SORT_ALGORITHMS, BinarySearchTree, Product, ProductCatalog,
                  SeparateChainingHash, generate_products, insertion_sort,
                  is_sorted_by, is_stable, merge_sort, quick_sort,
                  same_elements)


def make_products(pairs):
    return [
        Product(product_id=index + 1, name="Məhsul %d" % (index + 1),
                price=price, rating=rating)
        for index, (price, rating) in enumerate(pairs)
    ]


def test_sorting_empty_list():
    assert insertion_sort([]) == []
    assert merge_sort([]) == []
    assert quick_sort([]) == []
    assert insertion_sort([], key=lambda item: item) == []
    assert merge_sort([], key=lambda item: item) == []
    assert quick_sort([], key=lambda item: item) == []


def test_sorting_single_element():
    for algorithm in SORT_ALGORITHMS.values():
        assert algorithm([7]) == [7]
        assert algorithm([7], key=lambda item: item) == [7]


def test_sorting_duplicate_keys():
    products = make_products([(5, 4.0), (3, 2.0), (5, 3.5), (3, 4.5), (5, 2.5)])
    for algorithm in SORT_ALGORITHMS.values():
        result = algorithm(products, key=lambda product: product.price)
        assert is_sorted_by(result, key=lambda product: product.price)
        assert same_elements(products, result)
        assert [product.price for product in result] == [3, 3, 5, 5, 5]


def test_sorting_negative_and_zero_values():
    data = [-3, 0, 7, -1, 0, 5, -8, 2]
    for algorithm in SORT_ALGORITHMS.values():
        assert algorithm(data) == [-8, -3, -1, 0, 0, 2, 5, 7]


def test_sorting_already_sorted():
    data = [1, 2, 3, 4, 5, 6, 7, 8]
    for algorithm in SORT_ALGORITHMS.values():
        assert algorithm(data) == data


def test_sorting_reverse_sorted():
    data = [8, 7, 6, 5, 4, 3, 2, 1]
    for algorithm in SORT_ALGORITHMS.values():
        assert algorithm(data) == [1, 2, 3, 4, 5, 6, 7, 8]


def test_stability_insertion_sort():
    products = make_products([(5, 4.0), (3, 2.0), (5, 3.5), (5, 2.5), (3, 4.5)])
    result = insertion_sort(products, key=lambda product: product.price)
    assert is_stable(products, result, key=lambda product: product.price)
    equal_group = [product.rating for product in result if product.price == 5]
    assert equal_group == [4.0, 3.5, 2.5]


def test_stability_merge_sort():
    products = make_products([(5, 4.0), (3, 2.0), (5, 3.5), (5, 2.5), (3, 4.5)])
    result = merge_sort(products, key=lambda product: product.price)
    assert is_stable(products, result, key=lambda product: product.price)
    equal_group = [product.rating for product in result if product.price == 5]
    assert equal_group == [4.0, 3.5, 2.5]


def test_quick_sort_stability_not_guaranteed():
    products = make_products([(2, 4.0), (2, 3.0), (1, 2.0)])
    result = quick_sort(products, key=lambda product: product.price)
    assert is_sorted_by(result, key=lambda product: product.price)
    assert same_elements(products, result)
    assert not is_stable(products, result, key=lambda product: product.price)


def test_sorting_algorithms_agree():
    products = generate_products(300, seed=99)
    reference = None
    for name, algorithm in SORT_ALGORITHMS.items():
        result = algorithm(products, key=lambda product: product.price)
        assert is_sorted_by(result, key=lambda product: product.price)
        assert same_elements(products, result)
        keys = [product.price for product in result]
        if reference is None:
            reference = keys
        else:
            assert keys == reference


def test_is_stable_helper():
    a = make_products([(1, 3.0), (2, 4.0), (2, 5.0)])
    assert is_stable(a, [a[0], a[1], a[2]], key=lambda product: product.price)
    swapped = [a[0], a[2], a[1]]
    assert not is_stable(a, swapped, key=lambda product: product.price)
    assert is_stable([1, 2, 3], [1, 2, 3])


def test_hash_separate_chaining():
    table = SeparateChainingHash(11)
    assert table.find("heç nə") is None
    assert table.remove("heç nə") is False

    assert table.insert("alma", 1) is True
    assert table.insert("armud", 2) is True
    assert table.insert("alma", 3) is False
    assert table.size() == 2
    assert table.find("alma") == 1
    assert table.find("armud") == 2

    assert table.remove("alma") is True
    assert table.find("alma") is None
    assert table.size() == 1

    big = SeparateChainingHash(11)
    names = ["ad-%d" % index for index in range(300)]
    for index, name in enumerate(names):
        assert big.insert(name, index) is True
    assert big.size() == 300
    assert big.load_factor() <= 1.0
    for index, name in enumerate(names):
        assert big.find(name) == index
    assert max(big.chain_lengths()) < 10


def test_bst_operations():
    tree = BinarySearchTree()
    assert len(tree) == 0
    assert tree.find(10) is None
    assert tree.contains(10) is False
    assert tree.min_key() is None
    assert tree.max_key() is None
    assert tree.height() == 0
    assert tree.inorder() == []
    assert tree.range_query(0, 100) == []

    tree.insert(50, "kök")
    assert tree.height() == 1
    assert tree.min_key() == 50
    assert tree.max_key() == 50
    assert tree.find(50) == ["kök"]

    for key, value in [(30, "sol"), (70, "sağ"), (20, "sol-sol"),
                       (40, "sol-sağ"), (60, "sağ-sol"), (80, "sağ-sağ")]:
        tree.insert(key, value)
    assert tree.height() == 3
    assert [key for key, _ in tree.inorder()] == [20, 30, 40, 50, 60, 70, 80]
    assert [key for key, _ in tree.range_query(30, 60)] == [30, 40, 50, 60]
    assert tree.range_query(31, 59) == [(40, ["sol-sağ"]), (50, ["kök"])]


def test_bst_duplicate_keys():
    tree = BinarySearchTree()
    first = Product(1, "A", 100, 4.0)
    second = Product(2, "B", 100, 3.0)
    third = Product(3, "C", 100, 2.0)
    other = Product(4, "D", 200, 1.0)
    tree.insert(first.price, first)
    tree.insert(second.price, second)
    tree.insert(third.price, third)
    tree.insert(other.price, other)
    assert len(tree) == 4
    assert tree.find(100) == [first, second, third]
    assert tree.min_key() == 100
    assert tree.max_key() == 200


def test_bst_height_random_vs_sorted():
    rng = random.Random(5)
    keys = rng.sample(range(100000), 400)
    random_tree = BinarySearchTree()
    for key in keys:
        random_tree.insert(key, key)
    sorted_tree = BinarySearchTree()
    for key in merge_sort(keys):
        sorted_tree.insert(key, key)
    assert sorted_tree.height() == 400
    assert random_tree.height() < 100


def test_catalog_integration():
    catalog = ProductCatalog()
    assert len(catalog) == 0
    assert catalog.find_by_name("yoxdur") is None

    products = generate_products(500, seed=3)
    for product in products:
        assert catalog.add_product(product) is True
    assert catalog.add_product(products[0]) is False
    assert len(catalog) == 500

    probe = products[123]
    assert catalog.find_by_name(probe.name) is probe
    assert catalog.find_by_name("Yoxdur 1") is None

    low, high = 200, 600
    ranged = catalog.search_by_price_range(low, high)
    expected = [product for product in products if low <= product.price <= high]
    assert len(ranged) == len(expected)
    assert same_elements(expected, ranged)
    assert is_sorted_by(ranged, key=lambda product: product.price)

    prices = merge_sort([product.price for product in products])
    assert catalog.cheapest_price() == prices[0]
    assert catalog.most_expensive_price() == prices[-1]

    for name in SORT_ALGORITHMS:
        result = catalog.sort_by_price(name)
        assert is_sorted_by(result, key=lambda product: product.price)
        assert same_elements(products, result)
    stable_result = catalog.sort_by_price("merge")
    assert is_stable(catalog.all_products(), stable_result, key=lambda product: product.price)


def test_catalog_unknown_algorithm():
    catalog = ProductCatalog()
    try:
        catalog.sort_by_price("bubble")
        assert False
    except ValueError:
        assert True


def run_tests():
    tests = [value for name, value in sorted(globals().items())
             if name.startswith("test_") and callable(value)]
    passed = 0
    for test in tests:
        try:
            test()
            print("PASS: %s" % test.__name__)
            passed += 1
        except AssertionError as error:
            print("FAIL: %s %s" % (test.__name__, error))
    print("%d / %d test uğurla keçdi" % (passed, len(tests)))
    return passed == len(tests)


if __name__ == "__main__":
    raise SystemExit(0 if run_tests() else 1)
