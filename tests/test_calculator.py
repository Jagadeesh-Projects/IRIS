
import pytest

from iris.tools.calculator import Calculator, CalculatorError


@pytest.fixture
def calculator():
    return Calculator()


def test_addition(calculator):
    assert calculator.calculate("10 + 20") == 30


def test_subtraction(calculator):
    assert calculator.calculate("50 - 15") == 35


def test_multiplication(calculator):
    assert calculator.calculate("10 * 5") == 50


def test_division(calculator):
    assert calculator.calculate("100 / 5") == 20


def test_floor_division(calculator):
    assert calculator.calculate("17 // 5") == 3


def test_modulus(calculator):
    assert calculator.calculate("17 % 5") == 2


def test_power(calculator):
    assert calculator.calculate("2 ** 10") == 1024


def test_parentheses(calculator):
    assert calculator.calculate("(10 + 20) * 2") == 60


def test_negative_number(calculator):
    assert calculator.calculate("-10 + 5") == -5


def test_decimal(calculator):
    assert calculator.calculate("2.5 * 2") == 5.0


def test_division_by_zero(calculator):
    with pytest.raises(CalculatorError):
        calculator.calculate("10 / 0")


def test_empty_expression(calculator):
    with pytest.raises(CalculatorError):
        calculator.calculate("")


def test_invalid_expression(calculator):
    with pytest.raises(CalculatorError):
        calculator.calculate("hello")


def test_reject_python_code(calculator):
    with pytest.raises(CalculatorError):
        calculator.calculate("__import__('os')")


def test_reject_function_calls(calculator):
    with pytest.raises(CalculatorError):
        calculator.calculate("print(10)")
