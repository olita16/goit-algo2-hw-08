import random
import time
import matplotlib.pyplot as plt

# LRU-кеш 
class Node:
    def __init__(self, key, value):
        self.key = key
        self.value = value
        self.prev = None
        self.next = None

class DoublyLinkedList:
    def __init__(self):
        self.head = Node(None, None)
        self.tail = Node(None, None)
        self.head.next = self.tail
        self.tail.prev = self.head

    def add_to_tail(self, node):
        prev = self.tail.prev
        prev.next = node
        node.prev = prev
        node.next = self.tail
        self.tail.prev = node

    def remove(self, node):
        node.prev.next = node.next
        node.next.prev = node.prev
        node.prev = None
        node.next = None

    def remove_head(self):
        if self.head.next == self.tail:
            return None
        node = self.head.next
        self.remove(node)
        return node

class LRUCache:
    def __init__(self, capacity):
        self.capacity = capacity
        self.cache = {} 
        self.list = DoublyLinkedList()

    def get(self, key):
        if key not in self.cache:
            return -1
        node = self.cache[key]
        self.list.remove(node)
        self.list.add_to_tail(node)
        return node.value

    def put(self, key, value):
        if key in self.cache:
            node = self.cache[key]
            node.value = value
            self.list.remove(node)
            self.list.add_to_tail(node)
        else:
            node = Node(key, value)
            self.cache[key] = node
            self.list.add_to_tail(node)
            if len(self.cache) > self.capacity:
                old = self.list.remove_head()
                if old:
                    del self.cache[old.key]

    def invalidate_indices(self, index):
        keys_to_delete = [key for key in self.cache if key[0] <= index <= key[1]]
        for key in keys_to_delete:
            node = self.cache.pop(key)
            self.list.remove(node)

# Префіксні суми
def build_prefix_sums(array):
    prefix = [0] * (len(array) + 1)
    for i, val in enumerate(array):
        prefix[i+1] = prefix[i] + val
    return prefix

def update_prefix_sums(prefix, index, diff):
    for i in range(index+1, len(prefix)):
        prefix[i] += diff

# Запити без кешу
def range_sum_no_cache(array, left, right):
    return sum(array[left:right+1])

def update_no_cache(array, index, value):
    array[index] = value

# Запити з кешем
cache = None
prefix_sums = []

def range_sum_with_cache(array, left, right):
    key = (left, right)
    val = cache.get(key)
    if val != -1:
        return val
    val = prefix_sums[right+1] - prefix_sums[left]
    cache.put(key, val)
    return val

def update_with_cache(array, index, value):
    diff = value - array[index]
    array[index] = value
    update_prefix_sums(prefix_sums, index, diff)
    cache.invalidate_indices(index)

# Генератор запитів (багато повторів)
def make_queries(n, q, hot_pool=10, p_hot=0.99, p_update=0.005):
    hot = [(random.randint(0, n//4), random.randint(3*n//4, n-1)) for _ in range(hot_pool)]
    queries = []
    for _ in range(q):
        if random.random() < p_update:
            idx = random.randint(0, n-1)
            val = random.randint(1, 100)
            queries.append(("Update", idx, val))
        else:
            if random.random() < p_hot:
                left, right = random.choice(hot)
            else:
                left = random.randint(0, n-1)
                right = random.randint(left, n-1)
            queries.append(("Range", left, right))
    return queries

# Основна функція
def main():
    n = 100_000
    q = 50_000
    array = [random.randint(1, 100) for _ in range(n)]
    queries = make_queries(n, q)

    # --- Без кешу ---
    no_cache_times = []
    start_total = time.time()
    for query in queries:
        start = time.time()
        if query[0] == "Range":
            range_sum_no_cache(array, query[1], query[2])
        else:
            update_no_cache(array, query[1], query[2])
        no_cache_times.append(time.time() - start)
    total_no_cache = time.time() - start_total

    # --- З кешем ---
    array_cache = array.copy()
    global prefix_sums, cache
    prefix_sums = build_prefix_sums(array_cache)
    cache = LRUCache(capacity=1000)

    cache_times = []
    start_total = time.time()
    for query in queries:
        start = time.time()
        if query[0] == "Range":
            range_sum_with_cache(array_cache, query[1], query[2])
        else:
            update_with_cache(array_cache, query[1], query[2])
        cache_times.append(time.time() - start)
    total_cache = time.time() - start_total

    # --- Вивід ---
    print(f"Без кешу :  {total_no_cache:.2f} c")
    print(f"LRU-кеш  :  {total_cache:.2f} c  (прискорення ×{total_no_cache / total_cache:.1f})")

    # --- Графік накопиченого часу ---
    import matplotlib.pyplot as plt
    acc_no_cache = [sum(no_cache_times[:i+1]) for i in range(len(no_cache_times))]
    acc_cache = [sum(cache_times[:i+1]) for i in range(len(cache_times))]

    plt.figure(figsize=(12,6))
    plt.plot(acc_no_cache, label="Без кешу", alpha=0.7)
    plt.plot(acc_cache, label="LRU-кеш", alpha=0.7)
    plt.xlabel("Кількість запитів")
    plt.ylabel("Накопичений час (сек.)")
    plt.title("Прискорення роботи з LRU-кешем")
    plt.legend()
    plt.grid(True)
    plt.show()

if __name__ == "__main__":
    main()
