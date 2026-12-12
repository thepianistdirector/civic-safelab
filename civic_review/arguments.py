"""Keep rejected command arguments out of error messages."""
import argparse


class Parser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(2, "REFUSED. Use --help for the permitted operations and cases.\n")
