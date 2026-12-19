import random
from dataclasses import dataclass


@dataclass
class Product:
    product_id: int
    name: str
    price: int
    rating: float


BRANDS = [
    "TechnoLine", "SmartPro", "UltraTech", "NextGen", "AlphaCore",
    "VertexPlus", "NovaTech", "PrimeEdge", "ZenithLab", "Orbita",
]

CATEGORIES = [
    "Smartfon", "Noutbuk", "Planşet", "Qulaqlıq", "Klaviatura",
    "Siçan", "Monitor", "Printer", "Web-kamera", "Powerbank",
    "SSD Disk", "Wi-Fi Router",
]


def generate_products(count, seed=None, min_price=5, max_price=2000):
    rng = random.Random(seed)
    products = []
    for index in range(count):
        name = "%s %s %d" % (rng.choice(BRANDS), rng.choice(CATEGORIES), 10000 + index)
        products.append(Product(
            product_id=index + 1,
            name=name,
            price=rng.randint(min_price, max_price),
            rating=round(rng.uniform(1.0, 5.0), 1),
        ))
    return products


SORT_ALGORITHMS = {}


def insertion_sort(items, key=None):
    result = list(items)
    if key is None:
        keys = list(result)
    else:
        keys = [key(item) for item in result]
    for i in range(1, len(result)):
        current = result[i]
        current_key = keys[i]
        j = i - 1
        while j >= 0 and keys[j] > current_key:
            result[j + 1] = result[j]
            keys[j + 1] = keys[j]
            j -= 1
        result[j + 1] = current
        keys[j + 1] = current_key
    return result


def merge_sort(items, key=None):
    if key is None:
        pairs = [(item, item) for item in items]
    else:
        pairs = [(key(item), item) for item in items]
    ordered = _merge_ordered(pairs)
    return [item for _, item in ordered]


def _merge_ordered(pairs):
    if len(pairs) <= 1:
        return pairs
    middle = len(pairs) // 2
    left = _merge_ordered(pairs[:middle])
    right = _merge_ordered(pairs[middle:])
    return _merge(left, right)


def _merge(left, right):
    merged = []
    i = 0
    j = 0
    while i < len(left) and j < len(right):
        if left[i][0] <= right[j][0]:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def quick_sort(items, key=None):
    size = len(items)
    if key is None:
        keys = list(items)
    else:
        keys = [key(item) for item in items]
    order = list(range(size))
    stack = [(0, size - 1)]
    while stack:
        low, high = stack.pop()
        if low >= high:
            continue
        pivot_index = _partition(keys, order, low, high)
        stack.append((low, pivot_index - 1))
        stack.append((pivot_index + 1, high))
    return [items[index] for index in order]


def _partition(keys, order, low, high):
    pivot = keys[order[high]]
    boundary = low - 1
    for current in range(low, high):
        if keys[order[current]] <= pivot:
            boundary += 1
            order[boundary], order[current] = order[current], order[boundary]
    order[boundary + 1], order[high] = order[high], order[boundary + 1]
    return boundary + 1


def is_sorted_by(items, key=None):
    if key is None:
        for index in range(1, len(items)):
            if items[index - 1] > items[index]:
                return False
        return True
    for index in range(1, len(items)):
        if key(items[index - 1]) > key(items[index]):
            return False
    return True


def is_stable(original, result, key=None):
    if len(original) != len(result):
        return False
    get_key = key if key is not None else _identity
    position = {}
    for index, item in enumerate(original):
        position[id(item)] = index
    previous_key = None
    previous_position = -1
    for item in result:
        current_key = get_key(item)
        current_position = position[id(item)]
        if current_key == previous_key and current_position < previous_position:
            return False
        previous_key = current_key
        previous_position = current_position
    return True


def _identity(item):
    return item


def same_elements(first, second):
    if len(first) != len(second):
        return False
    counts = {}
    for item in first:
        marker = id(item)
        counts[marker] = counts.get(marker, 0) + 1
    for item in second:
        marker = id(item)
        if counts.get(marker, 0) == 0:
            return False
        counts[marker] -= 1
    return True


SORT_ALGORITHMS = {
    "insertion": insertion_sort,
    "merge": merge_sort,
    "quick": quick_sort,
}


def is_prime(n):
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    i = 3
    while i * i <= n:
        if n % i == 0:
            return False
        i += 2
    return True


def next_prime(n):
    while not is_prime(n):
        n += 1
    return n


class SeparateChainingHash:

    def __init__(self, initial_size=11):
        self._n = next_prime(initial_size)
        self._p = next_prime(initial_size * 10 + 7)
        self._a = 37
        self._b = 11
        self._count = 0
        self._table = [[] for _ in range(self._n)]

    @staticmethod
    def poly_hash_code(key, a=37):
        h = 0
        for ch in key:
            h = h * a + ord(ch)
        return h

    def mad_index(self, k):
        return ((self._a * k + self._b) % self._p) % self._n

    def div_index(self, k):
        return k % self._n

    def insert(self, key, value):
        k = self.poly_hash_code(key, 37)
        idx = self.mad_index(k)
        for existing_key, _ in self._table[idx]:
            if existing_key == key:
                return False
        self._table[idx].append((key, value))
        self._count += 1
        if self.load_factor() >= 1.0:
            self._rehash(next_prime(2 * self._n))
        return True

    def remove(self, key):
        k = self.poly_hash_code(key, 37)
        idx = self.mad_index(k)
        chain = self._table[idx]
        for i, (existing_key, _) in enumerate(chain):
            if existing_key == key:
                chain.pop(i)
                self._count -= 1
                if self._n > 11 and self.load_factor() < 0.25:
                    self._rehash(max(11, next_prime(self._n // 2)))
                return True
        return False

    def find(self, key):
        k = self.poly_hash_code(key, 37)
        idx = self.mad_index(k)
        for existing_key, value in self._table[idx]:
            if existing_key == key:
                return value
        return None

    def load_factor(self):
        return self._count / self._n if self._n else 0.0

    def table_size(self):
        return self._n

    def size(self):
        return self._count

    def chain_lengths(self):
        return [len(chain) for chain in self._table]

    def _rehash(self, new_n):
        old_table = self._table
        self._n = new_n
        self._p = next_prime(new_n * 10 + 7)
        self._count = 0
        self._table = [[] for _ in range(new_n)]
        for chain in old_table:
            for key, value in chain:
                self.insert(key, value)


class BSTNode:
    def __init__(self, key, value):
        self.key = key
        self.values = [value]
        self.left = None
        self.right = None


class BinarySearchTree:
    def __init__(self):
        self._root = None
        self._node_count = 0
        self._value_count = 0

    def __len__(self):
        return self._value_count

    def insert(self, key, value):
        if self._root is None:
            self._root = BSTNode(key, value)
            self._node_count += 1
            self._value_count += 1
            return
        current = self._root
        while True:
            if key == current.key:
                current.values.append(value)
                self._value_count += 1
                return
            if key < current.key:
                if current.left is None:
                    current.left = BSTNode(key, value)
                    self._node_count += 1
                    self._value_count += 1
                    return
                current = current.left
            else:
                if current.right is None:
                    current.right = BSTNode(key, value)
                    self._node_count += 1
                    self._value_count += 1
                    return
                current = current.right

    def find(self, key):
        current = self._root
        while current is not None:
            if key == current.key:
                return list(current.values)
            if key < current.key:
                current = current.left
            else:
                current = current.right
        return None

    def contains(self, key):
        return self.find(key) is not None

    def min_key(self):
        if self._root is None:
            return None
        current = self._root
        while current.left is not None:
            current = current.left
        return current.key

    def max_key(self):
        if self._root is None:
            return None
        current = self._root
        while current.right is not None:
            current = current.right
        return current.key

    def inorder(self):
        result = []
        stack = []
        current = self._root
        while current is not None or stack:
            while current is not None:
                stack.append(current)
                current = current.left
            node = stack.pop()
            result.append((node.key, list(node.values)))
            current = node.right
        return result

    def range_query(self, low, high):
        result = []
        stack = []
        current = self._root
        while current is not None or stack:
            while current is not None:
                if current.key >= low:
                    stack.append(current)
                    current = current.left
                else:
                    current = current.right
            if not stack:
                break
            node = stack.pop()
            if node.key > high:
                break
            result.append((node.key, list(node.values)))
            current = node.right
        return result

    def height(self):
        if self._root is None:
            return 0
        level = [self._root]
        depth = 0
        while level:
            depth += 1
            next_level = []
            for node in level:
                if node.left is not None:
                    next_level.append(node.left)
                if node.right is not None:
                    next_level.append(node.right)
            level = next_level
        return depth

    def node_count(self):
        return self._node_count


class ProductCatalog:

    def __init__(self):
        self._products = []
        self._name_index = SeparateChainingHash()
        self._price_tree = BinarySearchTree()

    def __len__(self):
        return len(self._products)

    def add_product(self, product):
        if self._name_index.find(product.name) is not None:
            return False
        self._products.append(product)
        self._name_index.insert(product.name, product)
        self._price_tree.insert(product.price, product)
        return True

    def all_products(self):
        return list(self._products)

    def find_by_name(self, name):
        return self._name_index.find(name)

    def search_by_price_range(self, low, high):
        result = []
        for _, values in self._price_tree.range_query(low, high):
            result.extend(values)
        return result

    def cheapest_price(self):
        return self._price_tree.min_key()

    def most_expensive_price(self):
        return self._price_tree.max_key()

    def sort_by_price(self, algorithm="merge"):
        if algorithm not in SORT_ALGORITHMS:
            raise ValueError("Naməlum alqoritm: %s" % algorithm)
        return SORT_ALGORITHMS[algorithm](self._products, key=lambda product: product.price)

    def sort_by_rating(self, algorithm="merge"):
        if algorithm not in SORT_ALGORITHMS:
            raise ValueError("Naməlum alqoritm: %s" % algorithm)
        return SORT_ALGORITHMS[algorithm](self._products, key=lambda product: -product.rating)


if __name__ == "__main__":
    catalog = ProductCatalog()
    for product in generate_products(10, seed=1):
        catalog.add_product(product)

    print("Kataloqda məhsul sayı:", len(catalog))
    print("Ən ucuz qiymət:", catalog.cheapest_price())
    print("Ən bahalı qiymət:", catalog.most_expensive_price())

    first = catalog.all_products()[0]
    found = catalog.find_by_name(first.name)
    print("Ad üzrə axtarış:", found.name)

    print("100-300 arası məhsullar:")
    for product in catalog.search_by_price_range(100, 300):
        print(" ", product.name, "-", product.price, "AZN")

    print("Qiymət üzrə ilk 5 (merge sort):")
    for product in catalog.sort_by_price("merge")[:5]:
        print(" ", product.price, "AZN -", product.name)
