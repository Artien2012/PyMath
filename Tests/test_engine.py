
import unittest
import math

from pymath import (
    MathEngine,
    LexerError,
    ParserError,
    EvaluationError,
    ConfigurationError
)


class TestMathEngine(unittest.TestCase):

    def setUp(self):
        self.engine = MathEngine()

    def evaluate(self, expression):
        return self.engine.evaluate(expression)

    # --------------------------------------------------------
    # Arithmetic
    # --------------------------------------------------------

    def test_arithmetic(self):

        self.assertEqual(
            self.evaluate("2 + 3 * 4"),
            14
        )

        self.assertEqual(
            self.evaluate("(2 + 3) * 4"),
            20
        )

        self.assertEqual(
            self.evaluate("10 / 2"),
            5
        )

        self.assertEqual(
            self.evaluate("10 // 3"),
            3
        )

        self.assertEqual(
            self.evaluate("10 % 3"),
            1
        )

    # --------------------------------------------------------
    # Powers and Unary Operators
    # --------------------------------------------------------

    def test_powers(self):

        self.assertEqual(
            self.evaluate("2^3^2"),
            512
        )

        self.assertEqual(
            self.evaluate("-2^2"),
            -4
        )

        self.assertEqual(
            self.evaluate("(-2)^2"),
            4
        )

        self.assertEqual(
            self.evaluate("2^-2"),
            0.25
        )

        self.assertEqual(
            self.evaluate("2**3"),
            8
        )

    # --------------------------------------------------------
    # Factorial
    # --------------------------------------------------------

    def test_factorial(self):

        self.assertEqual(
            self.evaluate("5!"),
            120
        )

        self.assertEqual(
            self.evaluate("0!"),
            1
        )

        self.assertEqual(
            self.evaluate("3!!"),
            720
        )

        with self.assertRaises(EvaluationError):
            self.evaluate("(-1)!")

        with self.assertRaises(EvaluationError):
            self.evaluate("5.5!")

    # --------------------------------------------------------
    # Roots
    # --------------------------------------------------------

    def test_roots(self):

        self.assertEqual(
            self.evaluate("sqrt(144)"),
            12
        )

        self.assertEqual(
            self.evaluate("cbrt(-27)"),
            -3
        )

        self.assertEqual(
            self.evaluate("root(27, 3)"),
            3
        )

        self.assertEqual(
            self.evaluate("root(-8, 3)"),
            -2
        )

        with self.assertRaises(EvaluationError):
            self.evaluate("sqrt(-1)")

        with self.assertRaises(EvaluationError):
            self.evaluate("root(-16, 2)")

    # --------------------------------------------------------
    # Trigonometry
    # --------------------------------------------------------

    def test_trigonometry(self):

        self.assertAlmostEqual(
            self.evaluate("sin(30)"),
            0.5
        )

        self.assertAlmostEqual(
            self.evaluate("cos(60)"),
            0.5
        )

        self.assertAlmostEqual(
            self.evaluate("asin(0.5)"),
            30
        )

        self.assertAlmostEqual(
            self.evaluate("atan(1)"),
            45
        )

        with self.assertRaises(EvaluationError):
            self.evaluate("asin(2)")

    def test_radians(self):

        self.engine.set_angle_mode("rad")

        self.assertAlmostEqual(
            self.evaluate("sin(pi/2)"),
            1
        )

        self.assertAlmostEqual(
            self.evaluate("cos(pi)"),
            -1
        )

    # --------------------------------------------------------
    # Logarithms
    # --------------------------------------------------------

    def test_logarithms(self):

        self.assertAlmostEqual(
            self.evaluate("log(1000)"),
            3
        )

        self.assertAlmostEqual(
            self.evaluate("log(8, 2)"),
            3
        )

        self.assertAlmostEqual(
            self.evaluate("ln(e)"),
            1
        )

        with self.assertRaises(EvaluationError):
            self.evaluate("log(-1)")

        with self.assertRaises(EvaluationError):
            self.evaluate("log(10, 1)")

    # --------------------------------------------------------
    # Constants and Variables
    # --------------------------------------------------------

    def test_constants(self):

        self.assertAlmostEqual(
            self.evaluate("pi"),
            math.pi
        )

        self.assertAlmostEqual(
            self.evaluate("phi"),
            (1 + math.sqrt(5)) / 2
        )

    def test_ans(self):

        self.evaluate("10 + 5")

        self.assertEqual(
            self.evaluate("ans * 2"),
            30
        )

    # --------------------------------------------------------
    # Special Functions
    # --------------------------------------------------------

    def test_special_functions(self):

        self.assertEqual(
            self.evaluate("clamp(15, 0, 10)"),
            10
        )

        self.assertEqual(
            self.evaluate("lerp(10, 20, 0.5)"),
            15
        )

        self.assertEqual(
            self.evaluate("gcd(12, 18)"),
            6
        )

        self.assertEqual(
            self.evaluate("lcm(4, 6)"),
            12
        )

        self.assertEqual(
            self.evaluate("sum(1, 2, 3, 4)"),
            10
        )

        self.assertEqual(
            self.evaluate("avg(10, 20, 30)"),
            20
        )

        self.assertEqual(
            self.evaluate("percent(25)"),
            0.25
        )

    # --------------------------------------------------------
    # Custom Functions and Constants
    # --------------------------------------------------------

    def test_custom_function(self):

        self.engine.register_function(
            "double",
            lambda x: x * 2
        )

        self.assertEqual(
            self.evaluate("double(21)"),
            42
        )

    def test_custom_constant(self):

        self.engine.register_constant(
            "gravity",
            9.81
        )

        self.assertEqual(
            self.evaluate("gravity * 2"),
            19.62
        )

    def test_duplicate_registration(self):

        with self.assertRaises(ConfigurationError):
            self.engine.register_function(
                "sin",
                lambda x: x
            )

        with self.assertRaises(ConfigurationError):
            self.engine.register_constant(
                "pi",
                3
            )

    # --------------------------------------------------------
    # Invalid Expressions
    # --------------------------------------------------------

    def test_invalid_characters(self):

        with self.assertRaises(LexerError):
            self.evaluate("2 + @")

        with self.assertRaises(LexerError):
            self.evaluate("2 $ 3")

    def test_invalid_syntax(self):

        invalid = [
            "",
            "2 +",
            "* 3",
            "(2 + 3",
            "2 + 3)",
            "2 3",
            "1..2",
            "sin(30"
        ]

        for expression in invalid:

            with self.subTest(expression=expression):

                with self.assertRaises(
                    (LexerError, ParserError)
                ):

                    self.evaluate(expression)

    # --------------------------------------------------------
    # Mathematical Errors
    # --------------------------------------------------------

    def test_division_by_zero(self):

        with self.assertRaises(EvaluationError):
            self.evaluate("10 / 0")

        with self.assertRaises(EvaluationError):
            self.evaluate("10 // 0")

        with self.assertRaises(EvaluationError):
            self.evaluate("10 % 0")

    def test_invalid_functions(self):

        with self.assertRaises(ParserError):
            self.evaluate("unknown(10)")

        with self.assertRaises(EvaluationError):
            self.evaluate("sqrt(1, 2)")

        with self.assertRaises(EvaluationError):
            self.evaluate("min()")

    def test_complex_results(self):

        with self.assertRaises(EvaluationError):
            self.evaluate("(-1)^0.5")

    # --------------------------------------------------------
    # Resource Limits
    # --------------------------------------------------------

    def test_large_factorial(self):

        with self.assertRaises(EvaluationError):
            self.evaluate("171!")

    def test_large_exponent(self):

        with self.assertRaises(EvaluationError):
            self.evaluate("2^10001")

    def test_invalid_engine_configuration(self):

        with self.assertRaises(ConfigurationError):
            MathEngine(angle_mode="invalid")

    def test_failed_evaluation_preserves_ans(self):

        self.evaluate("10")

        with self.assertRaises(EvaluationError):
            self.evaluate("1 / 0")

        self.assertEqual(
            self.engine.ans,
            10
        )


if __name__ == "__main__":
    unittest.main()
