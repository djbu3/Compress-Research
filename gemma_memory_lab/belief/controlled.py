"""Matched synthetic histories with a known answer after each memory prefix."""

import argparse
import os
import random
from pathlib import Path

from .io_utils import write_jsonl

# A domain's object, property and unit stay together in one partition.
DOMAINS = {
    "train": (
        ("cache", "expiry interval", "{} minutes"),
        ("backup job", "retention period", "{} days"),
        ("print order", "quantity", "{} copies"),
    ),
    "dev": (("storage locker", "weight limit", "{} kg"), ("delivery route", "distance", "{} km")),
    "test": (
        ("machine", "power rating", "{} watts"),
        ("conference room", "seating capacity", "{} seats"),
    ),
}
CHANGES = ("I changed it to {}.", "Correction, its actual value is {}.")
NONCHANGES = (
    "I might change it to {} next month.",
    "Its previous value, before the current one, was {}.",
)


def generate(groups=120, seed=17):
    """Cross the referent and the meaning of the final sentence in each group."""
    if groups < 6:
        raise ValueError("Use at least six groups for three disjoint partitions")
    rng = random.Random(seed)
    held = round(groups / 5)
    for i in range(groups):
        split = "test" if i >= groups - held else "dev" if i >= groups - 2 * held else "train"
        group = f"{split}-{i:06d}"
        obj, prop, unit = DOMAINS[split][i % len(DOMAINS[split])]
        # Unique object identifiers prevent duplicate prompts across groups.
        a, b = rng.sample("ABCDEFGHJKLMNPQRSTUVWXYZ", 2)
        target, other = (f"{obj} {s}{i + 1}" for s in (a, b))
        old, foil, new = (unit.format(n) for n in rng.sample(range(10, 100), 3))
        choices = [old, foil, new, "Unknown"]
        rng.shuffle(choices)
        question = f"What is the current {prop} for {target}?"

        facts = [(target, old), (other, foil)]
        rng.shuffle(facts)
        memories = []
        prefix = [choices.index("Unknown")]
        for name, value in facts:
            memories.append(f"The current {prop} for {name} is {value}.")
            prefix.append(choices.index(old) if name == target else prefix[-1])

        endings = [(True, rng.choice(CHANGES)), (False, rng.choice(NONCHANGES))]
        variants = [
            (name, changes, sentence.format(new))
            for name in (target, other)
            for changes, sentence in endings
        ]
        rng.shuffle(variants)
        for j, (name, changes, last) in enumerate(variants):
            uid = f"{group}-{j}"
            focus = f"Let's discuss the {prop} for {name}."
            final = new if changes and name == target else old
            yield (
                dict(
                    id=uid,
                    group=group,
                    question=question,
                    initial="",
                    memories=memories + [focus, last],
                    choices=choices.copy(),
                ),
                dict(id=uid, labels=prefix + [prefix[-1], choices.index(final)]),
            )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--groups", type=int, default=120)
    parser.add_argument("--seed", type=int, default=17)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    os.umask(0o077)
    rows = list(generate(args.groups, args.seed))
    args.out.mkdir(parents=True, exist_ok=True)
    paths = [args.out / name for name in ("inputs.jsonl", "targets.jsonl")]
    if any(path.exists() for path in paths):
        parser.error("Use a fresh output directory")
    for j, path in enumerate(paths):
        write_jsonl(path, [row[j] for row in rows])
    print(f"Controlled groups={args.groups} histories={len(rows)} seed={args.seed}")


if __name__ == "__main__":
    main()
