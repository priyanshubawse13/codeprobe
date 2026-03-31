"""AST-based structural analysis of generated code."""

import ast
from codeprobe.models import StructuralCheck


def check_structure(code: str, checks: list[StructuralCheck]) -> list[str]:
    """Run structural checks on code AST. Returns list of violations."""
    violations = []

    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return [f"Syntax error: {e}"]

    for check in checks:
        if check.name == "no_builtin_sort":
            if _uses_builtin_sort(tree):
                violations.append("Uses builtin sort (not allowed)")

        elif check.name == "must_use_recursion":
            if not _uses_recursion(tree):
                violations.append("Must use recursion but doesn't")

        elif check.name == "no_global_variables":
            if _has_global_variables(tree):
                violations.append("Uses global variables (not allowed)")

        elif check.name == "max_functions":
            max_count = int(check.value) if check.value else 5
            func_count = sum(1 for node in ast.walk(tree) if isinstance(node, ast.FunctionDef))
            if func_count > max_count:
                violations.append(f"Too many functions: {func_count} > {max_count}")

    return violations


def _uses_builtin_sort(tree: ast.AST) -> bool:
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Attribute) and node.func.attr == "sort":
                return True
            if isinstance(node.func, ast.Name) and node.func.id == "sorted":
                return True
    return False


def _uses_recursion(tree: ast.AST) -> bool:
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            func_name = node.name
            for child in ast.walk(node):
                if isinstance(child, ast.Call):
                    if isinstance(child.func, ast.Name) and child.func.id == func_name:
                        return True
    return False


def _has_global_variables(tree: ast.AST) -> bool:
    for node in tree.body:
        if isinstance(node, ast.Assign):
            return True
    return False
