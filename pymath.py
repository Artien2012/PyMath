
import math
import re
from typing import Callable, Any


# ============================================================
# Configuration
# ============================================================

DEFAULT_MAX_EXPRESSION_LENGTH = 10_000
DEFAULT_MAX_TOKENS = 5_000
DEFAULT_MAX_DEPTH = 200
DEFAULT_MAX_FACTORIAL = 170
DEFAULT_MAX_EXPONENT = 10_000
DEFAULT_MAX_ABS_RESULT = 1e308


# ============================================================
# Exceptions
# ============================================================

class MathEngineError(Exception):
    """Base exception for the math engine."""


class LexerError(MathEngineError):
    """Raised when an invalid character or token is found."""


class ParserError(MathEngineError):
    """Raised when the expression syntax is invalid."""


class EvaluationError(MathEngineError):
    """Raised when a mathematical operation cannot be evaluated."""


class ConfigurationError(MathEngineError):
    """Raised when an engine configuration is invalid."""


# ============================================================
# Lexer
# ============================================================

TOKEN_PATTERN = re.compile(
    r"""
    (?P<NUMBER>
        (?:
            \d+(?:\.\d*)?
            |
            \.\d+
        )
        (?:[eE][+-]?\d+)?
    )
    |
    (?P<IDENTIFIER>
        [a-zA-Z_][a-zA-Z_0-9]*
    )
    |
    (?P<OPERATOR>
        \*\*
        |
        //
        |
        [+\-*/%^(),!]
    )
    """,
    re.VERBOSE
)


class Lexer:

    def __init__(
        self,
        max_length=DEFAULT_MAX_EXPRESSION_LENGTH,
        max_tokens=DEFAULT_MAX_TOKENS
    ):

        if max_length <= 0 or max_tokens <= 0:
            raise ConfigurationError(
                "Lexer limits must be positive"
            )

        self.max_length = max_length
        self.max_tokens = max_tokens

    def tokenize(self, expression):

        if not isinstance(expression, str):
            raise LexerError(
                "Expression must be a string"
            )

        if len(expression) > self.max_length:
            raise LexerError(
                "Expression exceeds maximum allowed length"
            )

        tokens = []
        position = 0

        while position < len(expression):

            if expression[position].isspace():
                position += 1
                continue

            match = TOKEN_PATTERN.match(
                expression,
                position
            )

            if not match:

                raise LexerError(
                    f"Unknown character "
                    f"{expression[position]!r} "
                    f"at position {position}"
                )

            kind = match.lastgroup
            value = match.group()

            if kind == "NUMBER":

                try:
                    number = float(value)

                except ValueError:
                    raise LexerError(
                        f"Invalid number at position {position}"
                    ) from None

                if not math.isfinite(number):
                    raise LexerError(
                        f"Number out of range at position {position}"
                    )

            tokens.append({
                "type": kind,
                "value": value,
                "position": position
            })

            if len(tokens) > self.max_tokens:
                raise LexerError(
                    "Expression contains too many tokens"
                )

            position = match.end()

        tokens.append({
            "type": "EOF",
            "value": "",
            "position": len(expression)
        })

        return tokens


# ============================================================
# Parser
# ============================================================

class Parser:

    PRECEDENCE = {
        "+": 10,
        "-": 10,

        "*": 20,
        "/": 20,
        "//": 20,
        "%": 20,

        "^": 30,
        "**": 30
    }

    RIGHT_ASSOCIATIVE = {
        "^",
        "**"
    }

    POSTFIX_PRECEDENCE = 40

    def __init__(self, tokens, engine):

        self.tokens = tokens
        self.engine = engine
        self.index = 0

    def current(self):
        return self.tokens[self.index]

    def advance(self):

        token = self.current()
        self.index += 1

        return token

    def expect(self, value):

        token = self.current()

        if token["value"] != value:

            raise ParserError(
                f"Expected {value!r} at position "
                f"{token['position']}"
            )

        return self.advance()

    def parse(self):

        if self.current()["type"] == "EOF":
            raise ParserError(
                "Expression cannot be empty"
            )

        result = self.expression()

        if self.current()["type"] != "EOF":

            token = self.current()

            raise ParserError(
                f"Unexpected token {token['value']!r} "
                f"at position {token['position']}"
            )

        return result

    # --------------------------------------------------------
    # Pratt Parser
    # --------------------------------------------------------

    def expression(self, min_precedence=0, depth=0):

        if depth > self.engine.max_depth:
            raise ParserError(
                "Maximum expression nesting depth exceeded"
            )

        token = self.advance()

        # Numbers

        if token["type"] == "NUMBER":

            left = float(token["value"])

        # Identifiers: constants and functions

        elif token["type"] == "IDENTIFIER":

            name = token["value"].lower()

            if self.current()["value"] == "(":

                if name not in self.engine.functions:
                    raise ParserError(
                        f"Unknown function: {name}"
                    )

                self.advance()

                arguments = []

                if self.current()["value"] != ")":

                    while True:

                        arguments.append(
                            self.expression(
                                0,
                                depth + 1
                            )
                        )

                        if self.current()["value"] != ",":
                            break

                        self.advance()

                self.expect(")")

                left = self.engine.call_function(
                    name,
                    arguments
                )

            else:

                if name not in self.engine.constants:
                    raise ParserError(
                        f"Unknown constant: {name}"
                    )

                left = self.engine.constants[name]

        # Parentheses

        elif token["value"] == "(":

            left = self.expression(
                0,
                depth + 1
            )

            self.expect(")")

        # Unary operators

        elif token["value"] in ("+", "-"):

            value = self.expression(
                25,
                depth + 1
            )

            left = (
                value
                if token["value"] == "+"
                else -value
            )

        else:

            raise ParserError(
                f"Unexpected token {token['value']!r} "
                f"at position {token['position']}"
            )

        # Infix and postfix operators

        while True:

            operator = self.current()["value"]

            # Factorial

            if (
                operator == "!"
                and self.POSTFIX_PRECEDENCE >= min_precedence
            ):

                self.advance()

                left = self.engine.factorial(left)

                continue

            precedence = self.PRECEDENCE.get(
                operator,
                -1
            )

            if precedence < min_precedence:
                break

            self.advance()

            if operator in self.RIGHT_ASSOCIATIVE:

                next_precedence = precedence

            else:

                next_precedence = precedence + 1

            right = self.expression(
                next_precedence,
                depth + 1
            )

            left = self.engine.apply_operator(
                operator,
                left,
                right
            )

        return left


# ============================================================
# Math Engine
# ============================================================

class MathEngine:

    def __init__(
        self,
        angle_mode="deg",
        max_depth=DEFAULT_MAX_DEPTH,
        max_factorial=DEFAULT_MAX_FACTORIAL,
        max_exponent=DEFAULT_MAX_EXPONENT,
        max_abs_result=DEFAULT_MAX_ABS_RESULT
    ):

        self._validate_configuration(
            angle_mode,
            max_depth,
            max_factorial,
            max_exponent,
            max_abs_result
        )

        self.angle_mode = angle_mode

        self.max_depth = max_depth
        self.max_factorial = max_factorial
        self.max_exponent = max_exponent
        self.max_abs_result = max_abs_result

        self.ans = 0.0

        self.lexer = Lexer()

        self.constants = {
            "pi": math.pi,
            "e": math.e,
            "tau": math.tau,
            "phi": (1 + math.sqrt(5)) / 2,
            "inf": math.inf,
            "ans": 0.0
        }

        # Infinity is intentionally not accepted as a
        # normal finite result. It is not exposed as a
        # usable constant by default.
        self.constants.pop("inf")

        self.functions = {}

        self._register_builtin_functions()

    # --------------------------------------------------------
    # Configuration
    # --------------------------------------------------------

    @staticmethod
    def _validate_configuration(
        angle_mode,
        max_depth,
        max_factorial,
        max_exponent,
        max_abs_result
    ):

        if angle_mode not in ("deg", "rad"):
            raise ConfigurationError(
                "Angle mode must be 'deg' or 'rad'"
            )

        for name, value in (
            ("max_depth", max_depth),
            ("max_factorial", max_factorial),
            ("max_exponent", max_exponent)
        ):

            if (
                isinstance(value, bool)
                or not isinstance(value, int)
                or value <= 0
            ):

                raise ConfigurationError(
                    f"{name} must be a positive integer"
                )

        if (
            isinstance(max_abs_result, bool)
            or not isinstance(max_abs_result, (int, float))
            or not math.isfinite(max_abs_result)
            or max_abs_result <= 0
        ):

            raise ConfigurationError(
                "max_abs_result must be positive and finite"
            )

    # --------------------------------------------------------
    # Numerical Validation
    # --------------------------------------------------------

    def check_result(self, value):

        if isinstance(value, bool):
            raise EvaluationError(
                "Boolean results are not supported"
            )

        if isinstance(value, complex):
            raise EvaluationError(
                "Complex numbers are not supported"
            )

        if not isinstance(value, (int, float)):
            raise EvaluationError(
                "Operation did not return a real number"
            )

        try:
            finite = math.isfinite(value)

        except (OverflowError, TypeError):
            finite = False

        if not finite:
            raise EvaluationError(
                "Result is not finite"
            )

        if abs(value) > self.max_abs_result:
            raise EvaluationError(
                "Result exceeds the configured magnitude limit"
            )

        return value

    def to_radians(self, value):

        if self.angle_mode == "deg":
            return math.radians(value)

        return value

    def from_radians(self, value):

        if self.angle_mode == "deg":
            return math.degrees(value)

        return value

    # --------------------------------------------------------
    # Trigonometry
    # --------------------------------------------------------

    def sin(self, x):
        return math.sin(self.to_radians(x))

    def cos(self, x):
        return math.cos(self.to_radians(x))

    def tan(self, x):

        angle = self.to_radians(x)

        if abs(math.cos(angle)) < 1e-15:
            raise EvaluationError(
                "Tangent is undefined at this angle"
            )

        return math.tan(angle)

    def asin(self, x):
        return self.from_radians(math.asin(x))

    def acos(self, x):
        return self.from_radians(math.acos(x))

    def atan(self, x):
        return self.from_radians(math.atan(x))

    # --------------------------------------------------------
    # Hyperbolic Trigonometry
    # --------------------------------------------------------

    @staticmethod
    def sinh(x):
        return math.sinh(x)

    @staticmethod
    def cosh(x):
        return math.cosh(x)

    @staticmethod
    def tanh(x):
        return math.tanh(x)

    # --------------------------------------------------------
    # Roots
    # --------------------------------------------------------

    @staticmethod
    def sqrt(x):

        if x < 0:
            raise EvaluationError(
                "Square root of a negative number"
            )

        return math.sqrt(x)

    @staticmethod
    def cbrt(x):
        return math.cbrt(x)

    @staticmethod
    def root(x, n):

        if n == 0:
            raise EvaluationError(
                "Root degree cannot be zero"
            )

        if x < 0:

            if (
                not float(n).is_integer()
                or int(n) % 2 == 0
            ):

                raise EvaluationError(
                    "Negative numbers require an odd integer root degree"
                )

            return -((-x) ** (1 / n))

        return x ** (1 / n)

    # --------------------------------------------------------
    # Logarithms
    # --------------------------------------------------------

    @staticmethod
    def log(x, base=10):

        if x <= 0:
            raise EvaluationError(
                "Logarithm input must be positive"
            )

        if base <= 0 or base == 1:
            raise EvaluationError(
                "Logarithm base must be positive and different from 1"
            )

        return math.log(x, base)

    @staticmethod
    def ln(x):

        return math.log(x)

    # --------------------------------------------------------
    # Factorial
    # --------------------------------------------------------

    def factorial(self, x):

        if x < 0 or not float(x).is_integer():

            raise EvaluationError(
                "Factorial requires a non-negative integer"
            )

        if x > self.max_factorial:

            raise EvaluationError(
                f"Factorial input exceeds limit "
                f"({self.max_factorial})"
            )

        return math.factorial(int(x))

    # --------------------------------------------------------
    # General Utilities
    # --------------------------------------------------------

    @staticmethod
    def sign(x):

        if x > 0:
            return 1

        if x < 0:
            return -1

        return 0

    @staticmethod
    def clamp(x, minimum, maximum):

        if minimum > maximum:
            raise EvaluationError(
                "Minimum cannot exceed maximum"
            )

        return max(minimum, min(x, maximum))

    @staticmethod
    def lerp(start, end, amount):

        return start + (end - start) * amount

    @staticmethod
    def percent(x):
        return x / 100

    @staticmethod
    def gcd(*values):

        if not values:
            raise EvaluationError(
                "gcd requires at least one argument"
            )

        if any(not float(x).is_integer() for x in values):
            raise EvaluationError(
                "gcd requires integer arguments"
            )

        result = 0

        for value in values:
            result = math.gcd(result, int(value))

        return result

    @staticmethod
    def lcm(*values):

        if not values:
            raise EvaluationError(
                "lcm requires at least one argument"
            )

        if any(not float(x).is_integer() for x in values):
            raise EvaluationError(
                "lcm requires integer arguments"
            )

        result = 1

        for value in values:
            result = math.lcm(result, int(value))

        return result

    @staticmethod
    def average(*values):

        if not values:
            raise EvaluationError(
                "average requires at least one argument"
            )

        return math.fsum(values) / len(values)

    @staticmethod
    def sum_values(*values):

        return math.fsum(values)

    # --------------------------------------------------------
    # Function Registry
    # --------------------------------------------------------

    def _register_builtin_functions(self):

        self.functions = {

            # Trigonometry
            "sin": self.sin,
            "cos": self.cos,
            "tan": self.tan,

            "asin": self.asin,
            "acos": self.acos,
            "atan": self.atan,

            # Hyperbolic
            "sinh": self.sinh,
            "cosh": self.cosh,
            "tanh": self.tanh,

            # Roots
            "sqrt": self.sqrt,
            "cbrt": self.cbrt,
            "root": self.root,

            # Logarithms
            "log": self.log,
            "log10": math.log10,
            "log2": math.log2,
            "ln": self.ln,

            # General
            "abs": abs,
            "floor": math.floor,
            "ceil": math.ceil,
            "round": round,

            "exp": math.exp,
            "sign": self.sign,

            # Special
            "fact": self.factorial,
            "factorial": self.factorial,
            "percent": self.percent,

            "min": min,
            "max": max,
            "sum": self.sum_values,
            "avg": self.average,
            "mean": self.average,

            "hypot": math.hypot,
            "gcd": self.gcd,
            "lcm": self.lcm,

            "clamp": self.clamp,
            "lerp": self.lerp,

            "deg": math.degrees,
            "rad": math.radians
        }

    def register_function(
        self,
        name: str,
        function: Callable,
        overwrite=False
    ):

        if not isinstance(name, str):
            raise ConfigurationError(
                "Function name must be a string"
            )

        if not re.fullmatch(
            r"[a-zA-Z_][a-zA-Z_0-9]*",
            name
        ):

            raise ConfigurationError(
                "Invalid function name"
            )

        name = name.lower()

        if not callable(function):
            raise ConfigurationError(
                "Function must be callable"
            )

        if name in self.functions and not overwrite:
            raise ConfigurationError(
                f"Function '{name}' already exists"
            )

        if name in self.constants:
            raise ConfigurationError(
                f"Name '{name}' is already a constant"
            )

        self.functions[name] = function

    def unregister_function(self, name):

        name = name.lower()

        if name not in self.functions:
            raise ConfigurationError(
                f"Function '{name}' does not exist"
            )

        del self.functions[name]

    def register_constant(
        self,
        name: str,
        value: float,
        overwrite=False
    ):

        if not isinstance(name, str):
            raise ConfigurationError(
                "Constant name must be a string"
            )

        if not re.fullmatch(
            r"[a-zA-Z_][a-zA-Z_0-9]*",
            name
        ):

            raise ConfigurationError(
                "Invalid constant name"
            )

        name = name.lower()

        if not overwrite and (
            name in self.constants
            or name in self.functions
            or name == "ans"
        ):

            raise ConfigurationError(
                f"Name '{name}' is already registered"
            )

        self.constants[name] = self.check_result(value)

    def unregister_constant(self, name):

        name = name.lower()

        if name not in self.constants:
            raise ConfigurationError(
                f"Constant '{name}' does not exist"
            )

        del self.constants[name]

    # --------------------------------------------------------
    # Binary Operators
    # --------------------------------------------------------

    def apply_operator(self, operator, a, b):

        try:

            if operator == "+":
                result = a + b

            elif operator == "-":
                result = a - b

            elif operator == "*":
                result = a * b

            elif operator == "/":
                result = a / b

            elif operator == "//":
                result = a // b

            elif operator == "%":
                result = a % b

            elif operator in ("^", "**"):

                if abs(b) > self.max_exponent:
                    raise EvaluationError(
                        "Exponent exceeds configured limit"
                    )

                if a == 0 and b < 0:
                    raise EvaluationError(
                        "Zero cannot be raised to a negative power"
                    )

                result = a ** b

            else:

                raise EvaluationError(
                    f"Unknown operator: {operator}"
                )

            return self.check_result(result)

        except MathEngineError:
            raise

        except ZeroDivisionError:
            raise EvaluationError(
                "Division by zero"
            ) from None

        except OverflowError:
            raise EvaluationError(
                "Numerical overflow"
            ) from None

        except ValueError:
            raise EvaluationError(
                "Invalid mathematical operation"
            ) from None

        except TypeError:
            raise EvaluationError(
                "Invalid operand types"
            ) from None

    # --------------------------------------------------------
    # Function Calls
    # --------------------------------------------------------

    def call_function(self, name, arguments):

        function = self.functions[name]

        try:

            result = function(*arguments)

            return self.check_result(result)

        except MathEngineError:
            raise

        except ZeroDivisionError:
            raise EvaluationError(
                f"Division by zero in '{name}'"
            ) from None

        except OverflowError:
            raise EvaluationError(
                f"Numerical overflow in '{name}'"
            ) from None

        except ValueError:
            raise EvaluationError(
                f"Invalid mathematical domain in '{name}'"
            ) from None

        except TypeError:
            raise EvaluationError(
                f"Invalid arguments for '{name}'"
            ) from None

    # --------------------------------------------------------
    # Evaluation
    # --------------------------------------------------------

    def evaluate(self, expression):

        tokens = self.lexer.tokenize(expression)

        parser = Parser(tokens, self)

        result = parser.parse()

        result = self.check_result(result)

        self.ans = result
        self.constants["ans"] = result

        return result

    # --------------------------------------------------------
    # Angle Mode
    # --------------------------------------------------------

    def set_angle_mode(self, mode):

        if mode not in ("deg", "rad"):
            raise ConfigurationError(
                "Angle mode must be 'deg' or 'rad'"
            )

        self.angle_mode = mode


# ============================================================
# CLI
# ============================================================

HELP_TEXT = """
PyMath Engine - Scientific Expression Evaluator

OPERATORS:
    +       Addition
    -       Subtraction
    *       Multiplication
    /       Division
    //      Floor division
    %       Modulo
    ^       Power
    **      Power
    !       Factorial

TRIGONOMETRY:
    sin(x)  cos(x)  tan(x)
    asin(x) acos(x) atan(x)

HYPERBOLIC:
    sinh(x) cosh(x) tanh(x)

ROOTS:
    sqrt(x)
    cbrt(x)
    root(x, n)

LOGARITHMS:
    log(x)       Base 10
    log(x, base)
    log10(x)
    log2(x)
    ln(x)

GENERAL:
    abs(x)
    floor(x)
    ceil(x)
    round(x, digits)
    exp(x)
    sign(x)

SPECIAL:
    fact(x)
    percent(x)
    min(x, ...)
    max(x, ...)
    sum(x, ...)
    avg(x, ...)
    hypot(x, y)
    gcd(x, ...)
    lcm(x, ...)
    clamp(x, min, max)
    lerp(start, end, amount)

CONSTANTS:
    pi
    e
    tau
    phi
    ans

COMMANDS:
    :help
    :deg
    :rad
    :functions
    :constants
    :clear
    :quit

EXAMPLES:
    2 + 3 * 4
    -2^2
    2^-2
    2^3^2
    sqrt(144)
    root(-8, 3)
    sin(30)
    log(1000)
    5!
    clamp(15, 0, 10)
    lerp(10, 20, 0.5)
"""


def main():

    engine = MathEngine()

    print("=" * 50)
    print("               PyMath Engine")
    print("=" * 50)

    print("Scientific Expression Evaluator")
    print("Angle mode: DEG")
    print("Type :help for help.")

    while True:

        try:

            expression = input(
                f"\nMath [{engine.angle_mode.upper()}] > "
            ).strip()

            if not expression:
                continue

            command = expression.lower()

            if command in (":quit", ":exit"):
                print("Goodbye!")
                break

            elif command == ":help":
                print(HELP_TEXT)
                continue

            elif command == ":deg":
                engine.set_angle_mode("deg")
                print("Angle mode set to DEG")
                continue

            elif command == ":rad":
                engine.set_angle_mode("rad")
                print("Angle mode set to RAD")
                continue

            elif command == ":clear":
                print("\033[2J\033[H", end="")
                continue

            elif command == ":functions":

                print(
                    ", ".join(sorted(engine.functions))
                )

                continue

            elif command == ":constants":

                for name, value in engine.constants.items():
                    print(f"{name} = {value}")

                print(f"ans = {engine.ans}")

                continue

            result = engine.evaluate(expression)

            print("=", result)

        except MathEngineError as error:

            print(
                f"Error: {error}"
            )

        except (KeyboardInterrupt, EOFError):

            print("\nGoodbye!")
            break


if __name__ == "__main__":
    main()
