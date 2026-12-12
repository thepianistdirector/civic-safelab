"""Run a fictional service review without a network, account or external dataset."""
import argparse
import json

from .operations import CASES, READS, invoke


class Once(argparse.Action):
    def __call__(self, parser, namespace, values, option_string=None):
        if getattr(namespace, self.dest, None) is not None:
            parser.error("repeated option")
        setattr(namespace, self.dest, values)


class Parser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(2, "REFUSED. Use --help for the permitted operations and cases.\n")


def main():
    parser = Parser(description=__doc__, allow_abbrev=False)
    parser.add_argument("operation", choices=READS)
    parser.add_argument("--case", choices=CASES, action=Once)
    args = parser.parse_args()
    print(json.dumps(invoke(args.operation, args.case or "station"), sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
