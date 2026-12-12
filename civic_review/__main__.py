"""Run a fictional service review without a network, account or external dataset."""
from .arguments import Once, Parser
import json

from .operations import CASES, READS, invoke


def main():
    parser = Parser(description=__doc__, allow_abbrev=False)
    parser.add_argument("operation", choices=READS)
    parser.add_argument("--case", choices=CASES, action=Once)
    args = parser.parse_args()
    print(json.dumps(invoke(args.operation, args.case or "station"), sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
