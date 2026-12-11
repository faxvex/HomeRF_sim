"""Технический эксперимент: частота коллизий CSMA/CA в зависимости
от числа конкурирующих узлов данных при фиксированном числе
минислотов асинхронного периода.

Каждый узел данных постоянно имеет кадр на передачу (насыщенный
режим), что позволяет измерить установившуюся долю коллизий —
стандартная постановка при анализе CSMA/CA в сетевой литературе.
"""
from __future__ import annotations

import random
import statistics

from homerf_sim.csma import CsmaController
from homerf_sim.node import make_data_node

SUPERFRAMES = 2000
MINISLOTS = 8
SEEDS = [1, 2, 3, 4, 5]


def collision_rate(n_nodes: int, seed: int) -> float:
    ctrl = CsmaController(minislots=MINISLOTS, rng=random.Random(seed))
    nodes = [make_data_node(f"D{i}", pending_frames=1) for i in range(n_nodes)]
    attempts = 0
    collisions = 0
    for _ in range(SUPERFRAMES):
        for n in nodes:
            n.pending_frames = 1  # насыщенный режим: всегда есть что передать
        result = ctrl.run_contention_period(nodes)
        attempts += n_nodes
        collisions += len(result.collided)
    return collisions / attempts


def main() -> None:
    print(f"{'узлов':>6} | {'мин.':>6} | {'доля коллизий (среднее по 5 seed)':>36}")
    for n_nodes in (2, 3, 4, 5, 6, 8, 10):
        rates = [collision_rate(n_nodes, seed) for seed in SEEDS]
        mean = statistics.mean(rates)
        stdev = statistics.pstdev(rates)
        print(f"{n_nodes:>6} | {MINISLOTS:>6} | {mean:>8.3f}  (σ={stdev:.3f})")


if __name__ == "__main__":
    main()
