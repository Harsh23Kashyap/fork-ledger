"""Create the outcome-free cohort specified in PROTOCOL.md."""
import hashlib
import json
import random
from pathlib import Path


def make_case(seed):
    rng = random.Random(int.from_bytes(hashlib.sha256(f"fork-budget-v1:{seed}".encode()).digest(), "big"))
    nodes = []

    def build(n):
        ident = len(nodes)
        node = {"id": ident, "scratch": rng.randint(1, 32), "output": rng.randint(1, 24),
                "pre": rng.randint(1, 16), "post": rng.randint(1, 16), "children": []}
        nodes.append(node)
        if n == 1:
            node["leaf_work"] = rng.randint(1, 64)
        else:
            left = n // 2 if seed < 32 else n - 1
            node["children"] = [build(left), build(n - left)]
        return ident

    build(8)
    return {"seed": seed, "shape": "balanced" if seed < 32 else "left-heavy", "nodes": nodes}


if __name__ == "__main__":
    p = Path("inputs")
    p.mkdir(exist_ok=True)
    (p / "trees.json").write_text(json.dumps([make_case(s) for s in range(64)], indent=2) + "\n")
