"""
AST Parser Module for CodeMelody.

This module provides functions to parse Python source code into an abstract
syntax tree (AST) and extract relevant structural information for music mapping.
"""

import ast


def parse_code(source: str) -> ast.AST:
    """
    Parse Python source code into an AST.

    Args:
        source: Python source code string.

    Returns:
        The root node of the parsed AST.
    """
    return ast.parse(source)


def get_functions(node: ast.AST) -> list[dict]:
    """
    Extract FunctionDef nodes from AST with metadata.

    Args:
        node: AST node to traverse.

    Returns:
        List of dictionaries containing function information:
        - name: Function name
        - args_count: Number of arguments
        - body_complexity: Estimated complexity (node count)
    """
    functions = []

    for child in ast.walk(node):
        if isinstance(child, ast.FunctionDef):
            func_info = {
                "name": child.name,
                "args_count": len(child.args.args),
                "body_complexity": sum(
                    1
                    for _ in ast.walk(child)
                    if not isinstance(_, (ast.FunctionDef, ast.ClassDef))
                ),
            }
            functions.append(func_info)

    return functions


def get_classes(node: ast.AST) -> list[dict]:
    """
    Extract ClassDef nodes from AST.

    Args:
        node: AST node to traverse.

    Returns:
        List of dictionaries containing class information:
        - name: Class name
        - bases: List of base class names
    """
    classes = []

    for child in ast.walk(node):
        if isinstance(child, ast.ClassDef):
            class_info = {
                "name": child.name,
                "bases": [base.id if isinstance(base, ast.Name) else str(base)
                         for base in child.bases],
            }
            classes.append(class_info)

    return classes


def get_operations(node: ast.AST) -> list[dict]:
    """
    Identify BinOp nodes for musical interval mapping.

    Args:
        node: AST node to traverse.

    Returns:
        List of dictionaries containing operation information:
        - operator: The operator type (Add, Sub, Mult, Div)
        - lineno: Line number in source code
    """
    operations = []

    for child in ast.walk(node):
        if isinstance(child, ast.BinOp):
            op_name = type(child.op).__name__
            operation_info = {
                "operator": op_name,
                "lineno": child.lineno if hasattr(child, 'lineno') else 0,
            }
            operations.append(operation_info)

    return operations


def get_recursion_depth(node: ast.AST) -> int:
    """
    Calculate the maximum nesting level in an AST.

    This measures control flow depth - how deeply nested conditional blocks,
    loops, function definitions, and class definitions are.

    Args:
        node: AST node to analyze.

    Returns:
        Maximum nesting depth (0 for empty node).
    """
    # Base case: empty node
    if node is None:
        return 0

    # Control flow nodes that increase nesting level
    control_flow_nodes = (ast.FunctionDef, ast.ClassDef, ast.If, ast.For, ast.While,
                          ast.Try, ast.With, ast.AsyncFunctionDef)

    # Handle FunctionDef: measure body depth + 1 for the function itself
    if isinstance(node, ast.FunctionDef):
        body_depths = [get_recursion_depth(child) for child in node.body]
        return 1 + max(body_depths) if body_depths else 1

    # Handle ClassDef: measure body depth + 1 for the class itself
    elif isinstance(node, ast.ClassDef):
        body_depths = [get_recursion_depth(child) for child in node.body]
        return 1 + max(body_depths) if body_depths else 1

    # For control flow nodes, count nesting
    elif isinstance(node, control_flow_nodes):
        child_depths = [get_recursion_depth(child) for child in ast.iter_child_nodes(node)]
        return 1 + max(child_depths) if child_depths else 1

    # For other nodes (expressions, statements), traverse children
    else:
        child_depths = [get_recursion_depth(child) for child in ast.iter_child_nodes(node)]
        return max(child_depths) if child_depths else 0
