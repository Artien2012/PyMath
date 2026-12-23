# PyMath Engine

**A lightweight, extensible scientific expression evaluator written in pure Python.**

PyMath Engine is a custom mathematical expression engine built from scratch using a Lexer, a Pratt Parser, and a dedicated Math Engine.

It evaluates mathematical expressions without relying on third-party packages and provides support for scientific operations, configurable angle modes, custom functions, and user-defined constants.

## Features

- **Expression Parsing:** Tokenization and Pratt parsing with operator precedence.
- **Scientific Operations:** Trigonometry, logarithms, roots, factorials, and more.
- **Angle Modes:** Supports both degrees and radians.
- **Custom Functions:** Register your own Python functions.
- **Custom Constants:** Define additional mathematical constants.
- **Previous Result:** Access the last successful calculation through `ans`.
- **Error Handling:** Dedicated exceptions for lexical, parsing, evaluation, and configuration errors.
- **Input Protection:** Configurable limits for expression length, token count, nesting depth, factorials, and exponent size.
- **Interactive CLI:** Built-in commands for changing modes and inspecting available functions and constants.

## Requirements

- Python 3.11 or newer
- No external dependencies

## Installation

Clone the repository:

```bash
git clone https://github.com/Artien2012/PyMath-Engine.git
cd PyMath-Engine
```

Run the engine:

```bash
python pymath.py
```

## Usage

### Basic Calculations

```python
from pymath import MathEngine

engine = MathEngine()

print(engine.evaluate("2 + 3 * 4"))
# 14

print(engine.evaluate("(10 + 5) / 3"))
# 5.0

print(engine.evaluate("2 ** 8"))
# 256
```

### Scientific Functions

```python
engine.evaluate("sqrt(144)")
# 12.0

engine.evaluate("log(1000)")
# 3.0

engine.evaluate("sin(30)")
# 0.49999999999999994
```

### Angle Modes

The engine uses radians by default.

```python
engine.set_angle_mode("deg")

engine.evaluate("sin(30)")
# Approximately 0.5

engine.set_angle_mode("rad")

engine.evaluate("sin(pi / 2)")
# Approximately 1.0
```

### Previous Result

The `ans` constant stores the result of the last successful evaluation.

```python
engine.evaluate("25 * 4")
# 100

engine.evaluate("ans + 50")
# 150
```

### Custom Functions

Functions can be registered dynamically:

```python
engine.register_function(
    "square",
    lambda x: x ** 2
)

engine.evaluate("square(12)")
# 144
```

### Custom Constants

You can also register your own constants:

```python
engine.register_constant("gravity", 9.81)

engine.evaluate("gravity * 2")
# 19.62
```

## Supported Operations

| Category | Operations |
|---|---|
| Arithmetic | `+`, `-`, `*`, `/`, `//`, `%` |
| Exponentiation | `^`, `**` |
| Unary | `+`, `-` |
| Factorial | `!` |
| Constants | `pi`, `e`, `tau`, `phi`, `ans` |
| Trigonometry | `sin`, `cos`, `tan` |
| Inverse Trigonometry | `asin`, `acos`, `atan` |
| Hyperbolic | `sinh`, `cosh`, `tanh` |
| Roots | `sqrt`, `cbrt`, `root` |
| Logarithms | `log`, `ln`, `log10`, `log2` |
| Other | `abs`, `floor`, `ceil`, `round`, `exp`, `sign` |
| Aggregation | `min`, `max`, `sum`, `avg`, `mean` |
| Utilities | `hypot`, `gcd`, `lcm`, `clamp`, `lerp`, `deg`, `rad` |

## Interactive CLI

The engine includes an interactive command-line interface.

Available commands:

| Command | Description |
|---|---|
| `:help` | Display help information |
| `:deg` | Switch to degree mode |
| `:rad` | Switch to radian mode |
| `:functions` | List registered functions |
| `:constants` | List registered constants |
| `:clear` | Clear the terminal |
| `:quit` | Exit the application |

## Architecture

PyMath Engine is divided into three main components:

```text
              Mathematical Expression
                         |
                         v
                    +---------+
                    |  Lexer  |
                    +---------+
                         |
                         v
                    +---------+
                    |  Parser |
                    +---------+
                         |
                         v
                   +------------+
                   | Math Engine|
                   +------------+
                         |
                         v
                       Result
```

- **Lexer:** Converts raw expressions into tokens.
- **Parser:** Interprets tokens using a Pratt parsing algorithm and constructs an expression representation.
- **Math Engine:** Evaluates expressions, manages functions and constants, and validates results.

## Error Handling

The engine defines a structured exception hierarchy:

- `MathEngineError`
- `LexerError`
- `ParserError`
- `EvaluationError`
- `ConfigurationError`

Invalid expressions, undefined identifiers, mathematical domain errors, and invalid configurations are handled through these exceptions.

## Running Tests

Run the test suite with Python's built-in `unittest` framework:

```bash
python -m unittest discover -s tests -v
```

## Project Structure

```text
PyMath-Engine/
│
├── pymath.py
├── tests/
│   └── test_engine.py
├── README.md
├── LICENSE
└── .gitignore
```

## Design Goals

PyMath Engine was designed around the following principles:

- Build the expression evaluation pipeline from scratch.
- Keep parsing and evaluation responsibilities separate.
- Make the engine extensible without modifying its core implementation.
- Handle invalid input and mathematical edge cases explicitly.
- Avoid unnecessary external dependencies.

## License

This project is distributed under the MIT License. See [LICENSE](LICENSE) for details.

---

**Built with Python.**