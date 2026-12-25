
import ast
import operator
import logging


logger = logging.getLogger(__name__)


class CalculatorError(Exception):
    """Raised when a calculation is invalid."""


class Calculator:

    OPERATORS = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.FloorDiv: operator.floordiv,
        ast.Mod: operator.mod,
        ast.Pow: operator.pow,
        ast.USub: operator.neg,
        ast.UAdd: operator.pos
    }

    def calculate(self, expression: str):

        if not isinstance(expression, str) or not expression.strip():
            raise CalculatorError("Expression cannot be empty.")

        if len(expression) > 200:
            raise CalculatorError("Expression is too long.")

        try:
            tree = ast.parse(expression, mode="eval")
            result = self._evaluate(tree.body)

            if isinstance(result, (int, float)):
                if abs(result) > 1e100:
                    raise CalculatorError("Result is too large.")

            logger.info("Calculation completed.")

            return result

        except CalculatorError:
            raise

        except ZeroDivisionError as error:
            raise CalculatorError(
                "Division by zero is not allowed."
            ) from error

        except Exception as error:
            raise CalculatorError(
                "Invalid mathematical expression."
            ) from error

    def _evaluate(self, node):

        if isinstance(node, ast.Constant):
            if type(node.value) not in (int, float):
                raise CalculatorError("Only numbers are allowed.")

            return node.value

        if isinstance(node, ast.BinOp):

            operator_type = type(node.op)

            if operator_type not in self.OPERATORS:
                raise CalculatorError("Unsupported operator.")

            left = self._evaluate(node.left)
            right = self._evaluate(node.right)

            if isinstance(node.op, ast.Pow) and abs(right) > 100:
                raise CalculatorError("Exponent is too large.")

            return self.OPERATORS[operator_type](left, right)

        if isinstance(node, ast.UnaryOp):

            operator_type = type(node.op)

            if operator_type not in self.OPERATORS:
                raise CalculatorError("Unsupported operator.")

            value = self._evaluate(node.operand)

            return self.OPERATORS[operator_type](value)

        raise CalculatorError("Invalid expression.")
