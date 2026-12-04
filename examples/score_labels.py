"""Aggregate fictional, already established labels; no model or study calls."""

import json

from support_rate import score_statuses


def main() -> None:
    result = score_statuses(
        ["supported", "supported", "supported", "unsupported"]
    )
    print(json.dumps(result.to_dict(), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
