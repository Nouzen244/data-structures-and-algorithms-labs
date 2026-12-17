"""ДЗ 4. Косинусный поиск вакансий и LSH. Основа — заготовка КИМ-04."""

from __future__ import annotations

import argparse
import csv
import heapq
import json
import math
import random
import statistics
import time
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

Vector = list[float] | np.ndarray
K = 10
M_BITS = [4, 8, 12, 16]
REPEATS = 5


def normalize(values):
    array = np.asarray(values, dtype=float)
    norms = np.linalg.norm(array, axis=-1, keepdims=True)
    if np.any(norms == 0) or not np.isfinite(norms).all():
        raise ValueError("Ожидаются конечные ненулевые векторы")
    return array / norms


def cosine_similarity(u: Vector, v: Vector) -> float:
    return float(normalize(u) @ normalize(v))


def rank(query: np.ndarray, base: np.ndarray, ids, k: int) -> list[int]:
    """Отбор среди выбранных строк нормированной базы."""
    if k <= 0 or not len(ids):
        return []
    vectors = base if isinstance(ids, range) and ids == range(len(base)) else base[ids]
    scores = np.einsum("ij,j->i", vectors, query)
    heap = []
    for i, score in zip(ids, scores):
        pair = (score, -i)
        if len(heap) < k:
            heapq.heappush(heap, pair)
        elif pair > heap[0]:
            heapq.heapreplace(heap, pair)
    return [-index for _, index in sorted(heap, reverse=True)]


def exact_top_k(query: Vector, base: list[Vector], k: int) -> list[int]:
    if not len(base) or k <= 0:
        return []
    return rank(normalize(query), normalize(base), range(len(base)), k)


def random_hyperplanes(m: int, dim: int, rng: random.Random) -> list[Vector]:
    return [[rng.gauss(0, 1) for _ in range(dim)] for _ in range(m)]


def lsh_signature(v: Vector, planes: list[Vector]) -> int:
    return sum(1 << i for i, x in enumerate(np.dot(planes, v)) if x >= 0)


class BucketHashTable:
    """Цепочки пар (подпись, индексы вакансий) с разрешением коллизий."""

    def __init__(self, n_slots: int = 1024):
        if n_slots < 1:
            raise ValueError("Число слотов должно быть положительным")
        self._slots: list[list[tuple[int, list[int]]]] = [[] for _ in range(n_slots)]

    def _slot_index(self, signature: int) -> int:
        return signature % len(self._slots)

    def add(self, signature: int, index: int) -> None:
        slot = self._slots[self._slot_index(signature)]
        for key, ids in slot:
            if key == signature:
                ids.append(index)
                return
        slot.append((signature, [index]))

    def get(self, signature: int) -> list[int]:
        for key, ids in self._slots[self._slot_index(signature)]:
            if key == signature:
                return ids
        return []


def lsh_top_k(
    query: Vector,
    base: list[Vector],
    k: int,
    planes: list[Vector],
    table: BucketHashTable,
) -> list[int]:
    ids = table.get(lsh_signature(query, planes))
    if not ids or k <= 0:
        return []
    candidates = sorted(ids)
    return [candidates[i] for i in exact_top_k(query, [base[j] for j in candidates], k)]


def recall_at_k(exact_ids: list[int], approx_ids: list[int]) -> float:
    if not exact_ids:
        return float(not approx_ids)
    return len(set(exact_ids).intersection(approx_ids)) / len(exact_ids)


def _reference_cosine(u: Vector, v: Vector) -> float:
    """Эталон из стандартной библиотеки: косинус через math.fsum и math.sqrt."""
    dot = math.fsum(x * y for x, y in zip(u, v))
    norm_u = math.sqrt(math.fsum(x * x for x in u))
    norm_v = math.sqrt(math.fsum(y * y for y in v))
    return dot / (norm_u * norm_v)


def _reference_top_k(query: Vector, base: list[Vector], k: int) -> list[int]:
    """Эталон точного поиска: sorted() по убыванию косинуса, при равенстве — индекс."""
    order = sorted(
        range(len(base)), key=lambda i: (-_reference_cosine(query, base[i]), i)
    )
    return order[:k]


def self_check() -> None:
    """Граничные и типовые случаи + сверка с эталонами из стандартной библиотеки."""
    # --- косинусная близость: сонаправленные, ортогональные, противоположные ---
    assert math.isclose(cosine_similarity([1.0, 0.0], [2.0, 0.0]), 1.0)
    assert math.isclose(cosine_similarity([1.0, 0.0], [0.0, 3.0]), 0.0, abs_tol=1e-12)
    assert math.isclose(cosine_similarity([1.0, 2.0], [-1.0, -2.0]), -1.0)

    # --- точный поиск: граничные случаи ---
    assert exact_top_k([1.0, 0.0], [[5.0, 0.0]], 1) == [0]  # база из одного
    assert exact_top_k([1.0, 0.0], [[1.0, 1.0], [1.0, 0.1]], 5) == [1, 0]  # k > базы

    # --- точный поиск: сверка с эталоном sorted()+math на случайных входах ---
    rng = random.Random(0)
    for _ in range(200):
        base = [
            [rng.gauss(0.0, 1.0) for _ in range(5)] for _ in range(rng.randint(1, 40))
        ]
        query = [rng.gauss(0.0, 1.0) for _ in range(5)]
        k = rng.randint(1, len(base) + 2)
        assert exact_top_k(query, base, k) == _reference_top_k(query, base, k)

    # --- LSH-подпись: диапазон и инвариантность к масштабу ---
    planes = random_hyperplanes(6, 5, random.Random(2))
    assert len(planes) == 6 and all(len(p) == 5 for p in planes)
    vec = [0.5, -1.0, 2.0, 0.1, -0.3]
    sig = lsh_signature(vec, planes)
    assert 0 <= sig < 2**6
    assert lsh_signature([2.0 * x for x in vec], planes) == sig

    # --- собственная хеш-таблица против эталона dict (мало слотов => коллизии) ---
    table = BucketHashTable(n_slots=8)
    reference: dict[int, list[int]] = {}
    rng = random.Random(1)
    for idx in range(300):
        signature = rng.randrange(64)
        table.add(signature, idx)
        reference.setdefault(signature, []).append(idx)
    for signature in range(64):
        assert table.get(signature) == reference.get(signature, [])

    # --- recall@k: полное совпадение, пустое пересечение, половина ---
    assert recall_at_k([1, 2, 3, 4], [1, 2, 3, 4]) == 1.0
    assert recall_at_k([1, 2, 3, 4], [5, 6, 7, 8]) == 0.0
    assert recall_at_k([1, 2, 3, 4], [1, 2, 9, 9]) == 0.5
    assert exact_top_k([1, 0], [], 3) == []
    assert exact_top_k([1, 0], [[1, 0], [1, 0]], 1) == [0]
    assert exact_top_k([1, 0], [[1, 0]], 0) == []
    assert lsh_signature([1, 0], [[1, 0], [0, 1], [-1, 0]]) == 3
    table = BucketHashTable(1)
    table.add(1, 2)
    table.add(1, 0)
    table.add(0, 1)
    base = [[1, 0], [-1, 0], [1, 0]]
    assert lsh_top_k([1, 0], base, 5, [[1, 0]], table) == [0, 2]
    assert lsh_top_k([1, 0], base, 5, [[1, 0]], BucketHashTable()) == []
    try:
        cosine_similarity([0, 0], [1, 0])
    except ValueError:
        pass
    else:
        raise AssertionError("Не обнаружен нулевой вектор")
    print("self_check: OK (200 баз, 300 вставок, коллизии, границы и равенства)")


def load_vectors(path: Path):
    with path.open(encoding="utf-8", newline="") as stream:
        rows = csv.reader(stream)
        header = next(rows)
        ids, vectors = [], []
        for key, *coords in rows:
            ids.append(key)
            vectors.append([float(x) for x in coords])
    if not ids or len(ids) != len(set(ids)) or len(vectors[0]) != len(header) - 1:
        raise ValueError(f"Ошибка структуры {path}")
    return ids, normalize(vectors)


def bench_per_query(fn, queries):
    for query in queries:
        fn(query)
    times = []
    for _ in range(REPEATS):
        start = time.perf_counter()
        for query in queries:
            fn(query)
        times.append((time.perf_counter() - start) * 1e6 / len(queries))
    return statistics.median(times)


def build_index(base, planes):
    table = BucketHashTable()
    for i, v in enumerate(base):
        table.add(lsh_signature(v, planes), i)
    return table


def run_experiment(seed: int, data: Path, out: Path) -> None:
    manifest = json.loads((data / "manifest.json").read_text(encoding="utf-8"))
    if (
        manifest["seed"] != seed
        or manifest["variant"] != seed - 30
        or "embeddings" not in manifest["sets"]
    ):
        raise ValueError("Сгенерируйте embeddings для заданного варианта")
    jobs, base = load_vectors(data / "embeddings_vacancies.csv")
    people, queries = load_vectors(data / "embeddings_resumes.csv")
    truth = json.loads(
        (data / "embeddings_ground_truth.json").read_text(encoding="utf-8")
    )
    print(
        f"seed={seed}, вакансий={len(jobs)}, резюме={len(people)}, d={base.shape[1]}, профессий={truth['k']}"
    )
    ids = range(len(base))

    def scan(q):
        return rank(q, base, ids, K)

    answers = [scan(q) for q in queries]
    for q, found in zip(queries, answers):
        distances = np.linalg.norm(base - q, axis=1)
        assert found == np.argsort(distances, kind="stable")[:K].tolist()
    print("Полное совпадение с сортировкой по расстоянию:", len(answers))
    hits = sum(
        len({jobs[j] for j in found}.intersection(truth["matches"][key]))
        for key, found in zip(people, answers)
    )
    print(f"Соответствие профессии: {hits}/{sum(map(len, answers))}")
    print("Пример", people[0], *(jobs[i] for i in answers[0]))
    with (out / "dz04_top10.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["resume_id"] + [f"top{i + 1}" for i in range(K)])
        for person, found in zip(people, answers):
            writer.writerow([person] + [jobs[i] for i in found])
    full = bench_per_query(scan, queries)
    print(f"Скан: {full:.2f} мкс")
    print("Вакансии / мкс (первые 200 резюме)")
    for n in (125, 250, 500, 1000, 2000):
        if n <= len(jobs):
            portion = base[:n]
            t = bench_per_query(
                lambda q, b=portion: rank(q, b, range(len(b)), K), queries[:200]
            )
            print(n, f"{t:.2f}")
    planes_all = np.asarray(
        random_hyperplanes(max(M_BITS), base.shape[1], random.Random(seed))
    )
    results = []
    print("m  бакеты  кандидаты  пустые  мкс  recall@10  ускорение")
    for m in M_BITS:
        planes = planes_all[:m]
        table = build_index(base, planes)

        def candidates(q, table=table, planes=planes):
            return table.get(lsh_signature(q, planes))

        def search(q, candidates=candidates):
            return rank(q, base, candidates(q), K)

        approx = [search(q) for q in queries]
        sizes = [len(candidates(q)) for q in queries]
        groups = 0
        all_ids = []
        for slot, chain in enumerate(table._slots):
            for sig, indices in chain:
                groups += 1
                assert table._slot_index(sig) == slot
                assert all(lsh_signature(base[j], planes) == sig for j in indices)
                all_ids.extend(indices)
        assert sorted(all_ids) == list(ids)
        for q, found in zip(queries, approx):
            pool = candidates(q)
            assert len(found) == min(K, len(pool))
            assert found == sorted(pool, key=lambda j: (-float(q @ base[j]), j))[:K]
        t = bench_per_query(search, queries)
        recall = statistics.fmean(recall_at_k(a, b) for a, b in zip(answers, approx))
        print(
            m,
            groups,
            f"{statistics.fmean(sizes):.2f}",
            sizes.count(0),
            f"{t:.2f} {recall:.5f} {full / t:.2f}",
        )
        results.append((m, t, recall))
    fig, ax = plt.subplots(figsize=(7.8, 3.8), layout="constrained")
    for m, t, r in results + [(0, full, 1.0)]:
        ax.scatter(t, r, s=55, color="#1b5779" if m else "#a94c25")
        ax.annotate(
            f"m = {m}" if m else "Точный поиск",
            (t, r),
            xytext=(7, -4) if m else (-8, -4),
            ha="left" if m else "right",
            textcoords="offset points",
        )
    ax.set(xlabel="Время запроса, мкс", ylabel="Полнота recall@10", ylim=(0, 1.08))
    ax.grid(alpha=0.25)
    fig.savefig(out / "dz04_recall.png", dpi=210)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variant", type=int, required=True)
    parser.add_argument(
        "--data",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "data/generated",
    )
    parser.add_argument("--out", type=Path, default=Path(__file__).parent / "report")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    self_check()
    run_experiment(30 + args.variant, args.data, args.out)


if __name__ == "__main__":
    main()
