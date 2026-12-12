"""Keep rejected command arguments out of error messages."""
import argparse


class Once(argparse.Action):
    def __call__(self, parser, namespace, values, option_string=None):
        if getattr(namespace, self.dest, None) is not None:
            parser.error("repeated option")
        setattr(namespace, self.dest, values)


class Parser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(2, "REFUSED. Use --help for the permitted operations and cases.\n")
