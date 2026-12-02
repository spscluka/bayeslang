import unittest
from pathlib import Path

from bayeslang.lexer import LexerError, tokenize

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


def kinds(source):
    return [t.kind for t in tokenize(source)]


class LexerTests(unittest.TestCase):
    def test_keywords_and_identifiers(self):
        self.assertEqual(
            kinds("model M { int x = 1; }"),
            ["model", "IDENT", "{", "int", "IDENT", "=", "INT_LITERAL", ";", "}", "EOF"],
        )

    def test_range_is_not_a_float(self):
        self.assertEqual(kinds("0..3"), ["INT_LITERAL", "..", "INT_LITERAL", "EOF"])

    def test_float_literal(self):
        self.assertEqual(kinds("0.95"), ["FLOAT_LITERAL", "EOF"])

    def test_two_character_operators(self):
        self.assertEqual(
            kinds("a <= b && c != d || !e -> f == g"),
            ["IDENT", "<=", "IDENT", "&&", "IDENT", "!=", "IDENT", "||", "!",
             "IDENT", "->", "IDENT", "==", "IDENT", "EOF"],
        )

    def test_comment_is_skipped_and_lines_are_counted(self):
        tokens = tokenize("x // komentar\ny")
        self.assertEqual([t.kind for t in tokens], ["IDENT", "IDENT", "EOF"])
        self.assertEqual((tokens[1].line, tokens[1].col), (2, 1))

    def test_division_is_not_a_comment(self):
        self.assertEqual(kinds("a / b"), ["IDENT", "/", "IDENT", "EOF"])

    def test_unknown_character_is_an_error(self):
        with self.assertRaises(LexerError) as ctx:
            tokenize("int x = 3 $ 4;")
        self.assertEqual((ctx.exception.line, ctx.exception.col), (1, 11))

    def test_number_with_trailing_dot_is_an_error(self):
        with self.assertRaises(LexerError):
            tokenize("float x = 3.;")


class ExampleFilesTests(unittest.TestCase):
    def test_all_examples_tokenize(self):
        files = sorted(EXAMPLES.glob("*.bayes"))
        self.assertGreaterEqual(len(files), 10)
        for path in files:
            with self.subTest(example=path.name):
                tokens = tokenize(path.read_text(encoding="utf-8"))
                self.assertEqual(tokens[-1].kind, "EOF")
                self.assertIn(tokens[0].kind, ("fn", "model"))


if __name__ == "__main__":
    unittest.main()
