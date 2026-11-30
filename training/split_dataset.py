"""Create a deterministic, group-isolated train/validation/test JSONL split."""

import argparse

from training.data import read_jsonl, split_groups, write_jsonl


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source")
    parser.add_argument("destination", help="New path; existing files are never overwritten")
    parser.add_argument("--seed", type=int, default=20261130)
    args = parser.parse_args()
    rows = split_groups(read_jsonl(args.source), args.seed)
    write_jsonl(rows, args.destination)
    print(f"Wrote {len(rows)} validated examples; groups kept within one split.")


if __name__ == "__main__":
    main()
