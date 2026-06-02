import ast
import operator
import math
from tools.base import Tool

SAFE_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}

SAFE_FUNCTIONS = {
    "sqrt": math.sqrt,
    "abs": abs,
    "round": round,
    "ceil": math.ceil,
    "floor": math.floor,
    "log": math.log,
    "log10": math.log10,
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "pi": math.pi,
    "e": math.e,
}


class Calculator(Tool):
    @property
    def name(self) -> str:
        return "Calculator"

    @property
    def description(self) -> str:
        return (
            "Evaluates mathematical expressions safely. "
            "Input should be a mathematical expression like '2 + 3 * 4' or 'sqrt(144)'. "
            "Supports: +, -, *, /, //, **, %, sqrt, abs, round, ceil, floor, log, sin, cos, tan, pi, e."
        )

    def run(self, input_text: str) -> str:
        expression = input_text.strip()
        try:
            tree = ast.parse(expression, mode="eval")
            result = self._eval_node(tree.body)
            return f"{expression} = {result}"
        except (ValueError, TypeError, ZeroDivisionError) as e:
            return f"Math error: {e}"
        except Exception:
            return f"Could not evaluate expression: '{expression}'. Please use valid math syntax."

    def _eval_node(self, node):
        if isinstance(node, ast.Constant):
            if isinstance(node.value, (int, float)):
                return node.value
            raise ValueError(f"Unsupported constant: {node.value}")

        if isinstance(node, ast.BinOp):
            op_type = type(node.op)
            if op_type not in SAFE_OPERATORS:
                raise ValueError(f"Unsupported operator: {op_type.__name__}")
            left = self._eval_node(node.left)
            right = self._eval_node(node.right)
            return SAFE_OPERATORS[op_type](left, right)

        if isinstance(node, ast.UnaryOp):
            op_type = type(node.op)
            if op_type not in SAFE_OPERATORS:
                raise ValueError(f"Unsupported unary operator: {op_type.__name__}")
            operand = self._eval_node(node.operand)
            return SAFE_OPERATORS[op_type](operand)

        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id in SAFE_FUNCTIONS:
                func = SAFE_FUNCTIONS[node.func.id]
                args = [self._eval_node(arg) for arg in node.args]
                if callable(func):
                    return func(*args)
                return func
            raise ValueError(f"Unsupported function: {ast.dump(node.func)}")

        if isinstance(node, ast.Name):
            if node.id in SAFE_FUNCTIONS:
                val = SAFE_FUNCTIONS[node.id]
                if not callable(val):
                    return val
            raise ValueError(f"Unknown variable: {node.id}")

        raise ValueError(f"Unsupported expression type: {type(node).__name__}")
