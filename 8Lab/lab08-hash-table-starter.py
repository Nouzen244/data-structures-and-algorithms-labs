"""ЛР 8. Хеш-таблица с цепочками. Основа — заготовка КИМ-08."""

from __future__ import annotations

import argparse
import json
import random
import statistics
import string
import time
from collections import Counter
from pathlib import Path

import matplotlib.pyplot as plt

P = 31
CAPACITY = 4096
ALPHAS = [0.1, 0.25, 0.5, 0.75, 1, 2]
REPEATS = 5
N_PROBES = 10000


def poly_hash(key: str, mod: int) -> int:
    h = 0
    for char in key:
        h = (h * P + ord(char)) % mod
    return h


def bad_hash(key: str, mod: int) -> int:
    return ord(key[0]) % mod if key else 0


class HashTable:
    """Каждый бакет хранит список пар (ключ, значение)."""

    INITIAL_CAPACITY = 8

    def __init__(
        self, capacity=INITIAL_CAPACITY, hash_fn=poly_hash, max_load_factor=0.75
    ):
        if capacity <= 0 or not max_load_factor > 0:
            raise ValueError("Ёмкость и порог загрузки должны быть положительными")
        self._buckets = [[] for _ in range(capacity)]
        self._size = 0
        self._hash_fn = hash_fn
        self._max_load_factor = max_load_factor

    def _bucket_index(self, key: str) -> int:
        return self._hash_fn(key, len(self._buckets))

    @property
    def load_factor(self):
        return self._size / len(self._buckets)

    def put(self, key: str, value: object) -> None:
        bucket = self._buckets[self._bucket_index(key)]
        for i, (stored, _) in enumerate(bucket):
            if stored == key:
                bucket[i] = (key, value)
                return
        bucket.append((key, value))
        self._size += 1
        while self.load_factor > self._max_load_factor:
            self._rehash()

    def get(self, key: str, default: object = None) -> object:
        for stored, value in self._buckets[self._bucket_index(key)]:
            if stored == key:
                return value
        return default

    def delete(self, key: str) -> None:
        bucket = self._buckets[self._bucket_index(key)]
        for i, (stored, _) in enumerate(bucket):
            if stored == key:
                del bucket[i]
                self._size -= 1
                return
        raise KeyError(key)

    def __len__(self) -> int:
        return self._size

    def _rehash(self) -> None:
        old = self._buckets
        self._buckets = [[] for _ in range(2 * len(old))]
        for bucket in old:
            for pair in bucket:
                self._buckets[self._bucket_index(pair[0])].append(pair)

    def chain_lengths(self):
        return [len(bucket) for bucket in self._buckets]


def check_invariants(table: HashTable) -> None:
    """Программная проверка инвариантов таблицы (см. docstring HashTable)."""
    n_buckets = len(table._buckets)
    seen: set[str] = set()
    for i, bucket in enumerate(table._buckets):
        for key, _value in bucket:
            assert table._hash_fn(key, n_buckets) == i, (
                f"ключ {key!r} лежит не в своём бакете"
            )
            assert key not in seen, f"ключ {key!r} встречается дважды"
            seen.add(key)
    assert sum(table.chain_lengths()) == len(table), (
        "сумма длин цепочек не равна размеру таблицы"
    )


def random_keys(rng: random.Random, n: int, length: int = 8) -> list[str]:
    """n различных случайных строковых ключей фиксированной длины."""
    keys: set[str] = set()
    while len(keys) < n:
        keys.add("".join(rng.choice(string.ascii_lowercase) for _ in range(length)))
    result = sorted(keys)
    rng.shuffle(result)
    return result


def self_check(seed=47) -> None:
    """Граничные и типовые случаи + сверка поведения с эталоном dict."""
    t = HashTable()
    assert len(t) == 0
    assert t.get("нет") is None  # отсутствующий ключ -> default
    t.put("a", 1)
    t.put("a", 2)  # обновление значения, а не дубликат
    assert len(t) == 1 and t.get("a") == 2
    t.delete("a")
    assert len(t) == 0
    try:
        t.delete("a")
        raise AssertionError("delete отсутствующего ключа обязан дать KeyError")
    except KeyError:
        pass

    # rehash: после массовой вставки α не превышает порога, ключи не теряются
    t = HashTable()
    rng = random.Random(seed)
    for key in random_keys(rng, 100):
        t.put(key, 0)
    assert len(t) == 100 and t.load_factor <= t._max_load_factor
    check_invariants(t)
    assert poly_hash("ab", 13) == (97 * P + 98) % 13
    t = HashTable(hash_fn=bad_hash)
    keys = ["", "ёж", "ёжик", "ёж1", "ёж2", "ёж3", "ёж4"]
    for i, key in enumerate(keys):
        t.put(key, i)
        assert len(t._buckets) == (8 if i < 6 else 16)
        check_invariants(t)
    t.delete("ёж1")
    assert t.get("ёж1", -1) == -1 and all(
        t.get(k) == i for i, k in enumerate(keys) if k != "ёж1"
    )
    t, ref = HashTable(), {}
    keys = random_keys(rng, 40)
    for _ in range(2000):
        key, op = rng.choice(keys), rng.random()
        if op < 0.5:
            ref[key] = rng.randint(0, 999)
            t.put(key, ref[key])
        elif op < 0.8:
            assert t.get(key, -1) == ref.get(key, -1)
        elif key in ref:
            t.delete(key)
            del ref[key]
        else:
            try:
                t.delete(key)
            except KeyError as exc:
                assert exc.args == (key,)
            else:
                raise AssertionError("Ожидался KeyError")
        check_invariants(t)
        assert len(t) == len(ref) and all(t.get(k) == v for k, v in ref.items())
    print(f"self_check: OK, seed={seed}, 2000 операций, граница 6/8 → 7/16, коллизии")


def check_pairs(path, variant):
    info = json.loads(path.with_name("manifest.json").read_text(encoding="utf-8"))
    if info["variant"] != variant or "pairs" not in info["sets"]:
        raise ValueError("Набор pairs не соответствует варианту")
    keys = path.read_text(encoding="utf-8").splitlines()
    table = HashTable()
    for key in keys:
        table.put(key, table.get(key, 0) + 1)
    check_invariants(table)
    ref = Counter(keys)
    assert len(ref) == len(table) and all(table.get(k) == v for k, v in ref.items())
    print(
        f"pairs: {len(keys)} записей, {len(table)} ключей, {len(table._buckets)} бакетов, max={max(table.chain_lengths())}, Counter: OK"
    )


def bench(fn):
    fn()
    samples = []
    for _ in range(REPEATS):
        start = time.perf_counter()
        fn()
        samples.append(time.perf_counter() - start)
    return statistics.median(samples)


def chain_length_experiment(seed, n_keys=2000, capacity=512, out=Path(".")):
    keys = random_keys(random.Random(seed), n_keys)
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.8), layout="constrained")
    for ax, fn, title in zip(
        axes, (poly_hash, bad_hash), ("Полиномиальный хеш", "Первый символ")
    ):
        table = HashTable(capacity, fn, float("inf"))
        for key in keys:
            table.put(key, 0)
        check_invariants(table)
        sizes = table.chain_lengths()
        counts = Counter(sizes)
        print(
            fn.__name__,
            max(sizes),
            sizes.count(0),
            f"{bench(lambda t=table: [t.get(k) for k in keys]) * 1e6 / n_keys:.3f}",
        )
        print("длина → число бакетов:", sorted(counts.items()))
        ax.bar(
            list(counts),
            list(counts.values()),
            color="#24577b" if fn == poly_hash else "#b05221",
        )
        ax.set(title=title, xlabel="Длина цепочки", ylabel="Число бакетов")
        if fn == bad_hash:
            ax.set_yscale("log")
            ax.set_ylabel("Число бакетов (лог. шкала)")
        ax.grid(axis="y", alpha=0.22)
    fig.savefig(out / "lab08_chains.png", dpi=200)
    plt.close(fig)


def measure(keys, n, probes, builtin):
    samples = []
    batch = keys[n : n + 128]
    for _ in range(REPEATS + 1):
        table = {} if builtin else HashTable(CAPACITY, max_load_factor=float("inf"))
        put = table.__setitem__ if builtin else table.put
        for key in keys[:n]:
            put(key, 0)
        start = time.perf_counter()
        for key in batch:
            put(key, 1)
        samples.append((time.perf_counter() - start) / len(batch))
        assert len(table) == n + len(batch)
    for key in batch:
        if builtin:
            del table[key]
        else:
            table.delete(key)

    def lookup():
        for key in probes:
            table.get(key)

    def update():
        for key in probes:
            put(key, 1)

    times = (
        bench(lookup) / len(probes),
        bench(update) / len(probes),
        statistics.median(samples[1:]),
    )
    assert len(table) == n and all(table.get(k) == 1 for k in probes)
    return [t * 1e6 for t in times]


def run_benchmarks(seed, out=Path(".")):
    rng = random.Random(seed)
    keys = random_keys(rng, CAPACITY * 2 + 128)
    rows = []
    print("α n get_HT get_dict update_HT update_dict insert_HT insert_dict (мкс)")
    for alpha in ALPHAS:
        n = round(alpha * CAPACITY)
        probes = rng.choices(keys[:n], k=N_PROBES)
        ht = measure(keys, n, probes, False)
        ref = measure(keys, n, probes, True)
        row = [x for pair in zip(ht, ref) for x in pair]
        print(alpha, n, *(f"{x:.3f}" for x in row))
        rows.append(row)
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.8), layout="constrained")
    for offset, ax in enumerate(axes):
        for i, label, marker in zip(
            (0, 2, 4), ("Поиск", "Обновление", "Вставка"), "os^"
        ):
            ax.plot(ALPHAS, [r[i + offset] for r in rows], marker=marker, label=label)
        ax.set(
            xlabel="Начальная загрузка HashTable, α",
            ylabel="Время операции, мкс",
            title=("HashTable", "dict")[offset],
        )
        ax.set_ylim(bottom=0)
        ax.grid(alpha=0.25)
        ax.legend(fontsize=9)
    fig.savefig(out / "lab08_timings.png", dpi=200)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variant", type=int, required=True)
    parser.add_argument("--out", type=Path, default=Path(__file__).parent / "report")
    parser.add_argument("--pairs", type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    seed = 30 + args.variant
    self_check(seed)
    if args.pairs:
        check_pairs(args.pairs, args.variant)
    print("Хеш-функция, максимальная длина, пустые бакеты, время поиска (мкс)")
    chain_length_experiment(seed, out=args.out)
    run_benchmarks(seed, args.out)


if __name__ == "__main__":
    main()
