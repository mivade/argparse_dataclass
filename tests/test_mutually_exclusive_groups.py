import argparse
import contextlib
import io
from dataclasses import dataclass, field

import unittest

from argparse_dataclass import ArgumentParser


@dataclass
class Opt:
    verbose: bool = field(default=False, metadata={"mutually_exclusive_group": "out"})
    quiet: bool = field(default=False, metadata={"mutually_exclusive_group": "out"})
    name: str = "x"


class MutuallyExclusiveGroupsTests(unittest.TestCase):
    def test_help_matches_argparse(self):
        parser = argparse.ArgumentParser()
        group = parser.add_mutually_exclusive_group()
        group.add_argument("--verbose", action="store_true")
        group.add_argument("--quiet", action="store_true")
        parser.add_argument("--name", type=str)
        expected = parser.format_help()

        self.assertEqual(expected, ArgumentParser(Opt).format_help())

    def test_single_option(self):
        parser = ArgumentParser(Opt)
        self.assertEqual(
            parser.parse_args(["--quiet"]), Opt(verbose=False, quiet=True, name="x")
        )
        self.assertEqual(parser.parse_args([]), Opt())

    def test_conflict(self):
        parser = ArgumentParser(Opt)
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                parser.parse_args(["--verbose", "--quiet"])

    def test_required(self):
        @dataclass
        class Required:
            a: int = field(
                default=0,
                metadata={"mutually_exclusive_group": {"name": "g", "required": True}},
            )
            b: int = field(default=0, metadata={"mutually_exclusive_group": "g"})

        parser = ArgumentParser(Required)
        self.assertEqual(parser.parse_args(["--b", "2"]), Required(a=0, b=2))
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                parser.parse_args([])

    def test_inside_argument_group(self):
        parser = argparse.ArgumentParser()
        group = parser.add_argument_group("output")
        mutex = group.add_mutually_exclusive_group()
        mutex.add_argument("--a", type=int)
        mutex.add_argument("--b", type=int)
        expected = parser.format_help()

        @dataclass
        class Grouped:
            a: int = field(
                default=0,
                metadata={"group": "output", "mutually_exclusive_group": "g"},
            )
            b: int = field(
                default=0,
                metadata={"group": "output", "mutually_exclusive_group": "g"},
            )

        self.assertEqual(expected, ArgumentParser(Grouped).format_help())

    def test_invalid_metadata(self):
        @dataclass
        class Invalid:
            a: int = field(default=0, metadata={"mutually_exclusive_group": 1})

        with self.assertRaises(TypeError):
            ArgumentParser(Invalid)


if __name__ == "__main__":
    unittest.main()
