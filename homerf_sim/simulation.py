"""Сборка сети SWAP и демонстрационный сценарий.

`run_demo()` создаёт сеть с двумя голосовыми узлами и тремя узлами
данных, прогоняет несколько суперкадров подряд и печатает в консоль
подробный протокол действий Connection Point и узлов — так же, как
это делает демонстрационный режим программной модели «Учебный
Multics», но применительно к механизмам SWAP/HomeRF.
"""

from __future__ import annotations

import argparse
import random

from .connection_point import CapacityError, ConnectionPoint
from .node import make_data_node, make_voice_node


def build_demo_network(network_id: int = 1, seed: int = 42) -> ConnectionPoint:
    cp = ConnectionPoint(network_id=network_id)
    cp.csma.rng = random.Random(seed)

    cp.register(make_voice_node("V1"))
    cp.register(make_voice_node("V2"))
    cp.register(make_data_node("D1", pending_frames=3))
    cp.register(make_data_node("D2", pending_frames=2))
    cp.register(make_data_node("D3", pending_frames=1))
    return cp


def run_demo(superframes: int = 5, network_id: int = 1, seed: int = 42) -> ConnectionPoint:
    cp = build_demo_network(network_id=network_id, seed=seed)
    for _ in range(superframes):
        cp.run_superframe()
    return cp


def main() -> None:
    parser = argparse.ArgumentParser(prog="homerf_sim", description=__doc__)
    parser.add_argument("--demo", action="store_true", help="запустить демонстрационный сценарий")
    parser.add_argument("--superframes", type=int, default=5, help="число суперкадров в демонстрации")
    args = parser.parse_args()

    if args.demo or True:
        run_demo(superframes=args.superframes)


if __name__ == "__main__":
    main()
