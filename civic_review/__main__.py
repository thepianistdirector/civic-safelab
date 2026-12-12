"""Run a fictional service review without a network, account or external dataset."""
import argparse
import json

from .operations import CASES, READS, invoke


class Parser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(2, "REFUSED. Use --help for the permitted operations and cases.\n")


def main():
    parser = Parser(description=__doc__, allow_abbrev=False)
    parser.add_argument("operation", choices=READS)
    parser.add_argument("--case", choices=CASES, default="station")
    args = parser.parse_args()
    print(json.dumps(invoke(args.operation, args.case), sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
