import ast
import json
from typing import Dict, List, Tuple


class SafeFormulaEvaluator(ast.NodeVisitor):
    ALLOWED_BINOPS = {
        ast.Add: lambda a, b: a + b,
        ast.Sub: lambda a, b: a - b,
        ast.Mult: lambda a, b: a * b,
        ast.Div: lambda a, b: a / b,
        ast.Pow: lambda a, b: a ** b,
        ast.Mod: lambda a, b: a % b,
    }

    ALLOWED_UNARYOPS = {
        ast.UAdd: lambda a: +a,
        ast.USub: lambda a: -a,
    }

    ALLOWED_FUNCS = {
        "abs": abs,
        "max": max,
        "min": min,
        "round": round,
    }

    def __init__(self, variables: Dict[str, float]):
        self.variables = variables

    def evaluate(self, expression: str) -> float:
        tree = ast.parse(expression, mode="eval")
        return float(self.visit(tree.body))

    def visit_Constant(self, node: ast.Constant):  # type: ignore[override]
        if isinstance(node.value, (int, float)):
            return float(node.value)
        raise ValueError("Solo se permiten constantes numéricas en la fórmula.")

    def visit_Num(self, node: ast.Num):  # pragma: no cover - compatibilidad py<3.8
        return float(node.n)

    def visit_Name(self, node: ast.Name):  # type: ignore[override]
        if node.id in self.variables:
            return float(self.variables[node.id])
        raise ValueError(f"Variable no definida en fórmula: {node.id}")

    def visit_BinOp(self, node: ast.BinOp):  # type: ignore[override]
        op_type = type(node.op)
        if op_type not in self.ALLOWED_BINOPS:
            raise ValueError(f"Operador no permitido: {op_type.__name__}")
        left = self.visit(node.left)
        right = self.visit(node.right)
        return self.ALLOWED_BINOPS[op_type](left, right)

    def visit_UnaryOp(self, node: ast.UnaryOp):  # type: ignore[override]
        op_type = type(node.op)
        if op_type not in self.ALLOWED_UNARYOPS:
            raise ValueError(f"Operador unario no permitido: {op_type.__name__}")
        operand = self.visit(node.operand)
        return self.ALLOWED_UNARYOPS[op_type](operand)

    def visit_Call(self, node: ast.Call):  # type: ignore[override]
        if not isinstance(node.func, ast.Name):
            raise ValueError("La llamada de función no es válida.")
        func_name = node.func.id
        if func_name not in self.ALLOWED_FUNCS:
            raise ValueError(f"Función no permitida: {func_name}")
        args = [self.visit(arg) for arg in node.args]
        return float(self.ALLOWED_FUNCS[func_name](*args))

    def generic_visit(self, node):  # type: ignore[override]
        raise ValueError(f"Expresión no permitida en fórmula: {type(node).__name__}")


class RulesEngine:
    def __init__(self, rules_file: str):
        with open(rules_file, "r", encoding="utf-8") as f:
            self.rules = json.load(f)

    def apply(self, classified_elements: List[object]) -> Tuple[List[dict], List[str]]:
        results = []
        observations = []

        for element in classified_elements:
            rule = self.rules.get(element.element_type)

            if not rule:
                observations.append(
                    f"No hay regla definida para '{element.element_type}' en capa '{element.source_layer}'."
                )
                continue

            formula = str(rule["formula"]).strip()
            env = {
                "longitud": float(element.length or 0.0),
                "area": float(element.area or 0.0),
                "ancho": float(element.width or 0.0),
                "alto": float(element.height or 0.0),
                "espesor": float(element.thickness or 0.0),
                "cantidad": float(element.quantity or 0.0),
            }

            env.update({k: float(v) for k, v in rule.get("variables", {}).items()})

            try:
                evaluator = SafeFormulaEvaluator(env)
                quantity_value = evaluator.evaluate(formula)
            except Exception as exc:
                observations.append(
                    f"Error al aplicar la fórmula '{formula}' para '{element.element_type}': {exc}"
                )
                continue

            results.append(
                {
                    "codigo": rule.get("codigo", ""),
                    "partida": rule["partida"],
                    "unidad": rule["unidad"],
                    "cantidad": float(quantity_value),
                    "elemento": element.element_type,
                    "fuente_capa": element.source_layer,
                    "geometria": element.geometry_type,
                    "formula": formula,
                    "variables": env,
                    "notas": list(getattr(element, "source_notes", [])),
                }
            )

        return results, observations
