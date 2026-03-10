"""
Unit tests for the AST parser module.
"""

import ast
import pytest
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
from src.parser import (
    parse_code,
    get_functions,
    get_classes,
    get_operations,
    get_recursion_depth,
)


class TestParseCode:
    """Tests for parse_code function."""

    def test_parse_simple_function(self):
        """Parse a simple function definition."""
        source = """
def add(a, b):
    return a + b
"""
        tree = parse_code(source)
        assert isinstance(tree, ast.Module)
        assert len(tree.body) == 1

    def test_parse_multiple_functions(self):
        """Parse multiple function definitions."""
        source = """
def foo():
    pass

def bar():
    return 42
"""
        tree = parse_code(source)
        assert len(tree.body) == 2

    def test_parse_empty_string(self):
        """Parse an empty string."""
        tree = parse_code("")
        assert isinstance(tree, ast.Module)
        assert len(tree.body) == 0

    def test_parse_class_definition(self):
        """Parse a class definition."""
        source = """
class MyClass:
    def method(self):
        pass
"""
        tree = parse_code(source)
        assert len(tree.body) == 1
        assert isinstance(tree.body[0], ast.ClassDef)


class TestGetFunctions:
    """Tests for get_functions function."""

    def test_extract_single_function(self):
        """Extract a single function with arguments."""
        source = """
def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n - 1) + fibonacci(n - 2)
"""
        functions = get_functions(parse_code(source))
        assert len(functions) == 1
        assert functions[0]["name"] == "fibonacci"
        assert functions[0]["args_count"] == 1

    def test_extract_multiple_functions(self):
        """Extract multiple functions."""
        source = """
def foo(a, b, c):
    return a + b + c

def bar(x):
    return x * 2

def baz():
    pass
"""
        functions = get_functions(parse_code(source))
        assert len(functions) == 3
        names = [f["name"] for f in functions]
        assert "foo" in names
        assert "bar" in names
        assert "baz" in names

    def test_extract_function_args_count(self):
        """Extract correct argument count."""
        source = """
def func(a, b, c, d, e):
    return a + b + c + d + e
"""
        functions = get_functions(parse_code(source))
        assert functions[0]["args_count"] == 5

    def test_extract_function_body_complexity(self):
        """Extract correct body complexity."""
        source = """
def simple():
    return 1
"""
        functions = get_functions(parse_code(source))
        # Simple function has minimal nodes
        assert functions[0]["body_complexity"] >= 1


class TestGetClasses:
    """Tests for get_classes function."""

    def test_extract_single_class(self):
        """Extract a single class definition."""
        source = """
class MyClass:
    def method(self):
        pass
"""
        classes = get_classes(parse_code(source))
        assert len(classes) == 1
        assert classes[0]["name"] == "MyClass"

    def test_extract_multiple_classes(self):
        """Extract multiple class definitions."""
        source = """
class Foo:
    pass

class Bar:
    pass
"""
        classes = get_classes(parse_code(source))
        assert len(classes) == 2

    def test_extract_class_with_bases(self):
        """Extract class with base classes."""
        source = """
class MyClass(Parent1, Parent2):
    pass
"""
        classes = get_classes(parse_code(source))
        assert "Parent1" in classes[0]["bases"]
        assert "Parent2" in classes[0]["bases"]


class TestGetOperations:
    """Tests for get_operations function."""

    def test_extract_addition(self):
        """Extract addition operation."""
        source = """
x = a + b
"""
        operations = get_operations(parse_code(source))
        assert len(operations) == 1
        assert operations[0]["operator"] == "Add"

    def test_extract_subtraction(self):
        """Extract subtraction operation."""
        source = """
x = a - b
"""
        operations = get_operations(parse_code(source))
        assert operations[0]["operator"] == "Sub"

    def test_extract_multiplication(self):
        """Extract multiplication operation."""
        source = """
x = a * b
"""
        operations = get_operations(parse_code(source))
        assert operations[0]["operator"] == "Mult"

    def test_extract_division(self):
        """Extract division operation."""
        source = """
x = a / b
"""
        operations = get_operations(parse_code(source))
        assert operations[0]["operator"] == "Div"

    def test_extract_multiple_operations(self):
        """Extract multiple operations from complex expression."""
        source = """
x = (a + b) * (c - d) / e
"""
        operations = get_operations(parse_code(source))
        # Should have: Add, Sub, Mult, Div
        operators = [op["operator"] for op in operations]
        assert len(operators) == 4


class TestGetRecursionDepth:
    """Tests for get_recursion_depth function."""

    def test_simple_function_no_recursion(self):
        """Calculate depth for non-recursive function."""
        source = """
def simple():
    return 1
"""
        tree = parse_code(source)
        depth = get_recursion_depth(tree)
        assert depth == 1

    def test_recursive_function(self):
        """Calculate depth for recursive function."""
        source = """
def factorial(n):
    if n <= 1:
        return 1
    return n * factorial(n - 1)
"""
        tree = parse_code(source)
        depth = get_recursion_depth(tree)
        # Function with if statement should have depth > 1
        assert depth >= 2

    def test_nested_functions(self):
        """Calculate depth for nested functions."""
        source = """
def outer():
    def inner():
        pass
"""
        tree = parse_code(source)
        depth = get_recursion_depth(tree)
        # Outer function containing inner should have depth > 1
        assert depth >= 2

    def test_class_with_methods(self):
        """Calculate depth for class with methods."""
        source = """
class MyClass:
    def method(self):
        if True:
            pass
"""
        tree = parse_code(source)
        depth = get_recursion_depth(tree)
        assert depth >= 2
