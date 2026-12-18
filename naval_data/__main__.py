"""Print a reproducible dataset profile as JSON."""

import argparse
import json

from . import DatasetError, load_dataset, profile_dataset


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", help="Path to the headerless whitespace-delimited payload")
    parser.add_argument(
        "--skip-hash-check", action="store_true",
        help="Allow alternate file bytes while still checking fields and profiling the grid",
    )
    args = parser.parse_args()
    try:
        dataset = load_dataset(args.path, verify_integrity=not args.skip_hash_check)
        profile = profile_dataset(dataset)
    except DatasetError as exc:
        parser.exit(1, f"{exc}\n")
    print(json.dumps(profile, indent=2))


if __name__ == "__main__":
    main()
