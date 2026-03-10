"""
Unit tests for the dual-semantic interpreter module.
"""

import pytest
import sys
import os
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from src.interpreter import (
    DualInterpreter,
    parse_dual_file,
    execute_code_from_file,
    generate_and_play_music,
)


class TestDualInterpreter:
    """Tests for DualInterpreter class."""

    def test_initialization(self):
        """Test that interpreter initializes with empty state."""
        interpreter = DualInterpreter()
        assert interpreter.code_namespace == {}
        assert interpreter.music_context is None
        assert interpreter.ast_node is None
        assert interpreter.source_code == ""

    def test_parse_dual_file_with_valid_python(self):
        """Test parsing a valid Python file."""
        code = """
def hello():
    return "world"

x = 42
"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            filepath = f.name

        try:
            interpreter = parse_dual_file(filepath)
            assert interpreter.source_code == code
            assert interpreter.ast_node is not None
        finally:
            os.unlink(filepath)

    def test_parse_dual_file_with_syntax_error(self):
        """Test that parsing invalid Python raises ValueError."""
        code = """
def hello(
    return "missing closing paren"
"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            filepath = f.name

        try:
            interpreter = parse_dual_file(filepath)
            assert False, "Should have raised ValueError"
        except ValueError:
            pass
        finally:
            os.unlink(filepath)


class TestExecuteCode:
    """Tests for execute_code() method."""

    def test_execute_simple_function(self):
        """Test executing a simple function definition."""
        code = """
def add(a, b):
    return a + b

result = add(2, 3)
"""
        interpreter = DualInterpreter()
        interpreter.source_code = code
        interpreter.ast_node = __import__('ast').parse(code)

        result = interpreter.execute_code()

        assert result["success"] is True
        assert "result" in result["variables"]
        assert result["variables"]["result"] == 5

    def test_execute_print_statement(self):
        """Test executing code with print statements."""
        code = """
print("Hello")
print(42)
"""
        interpreter = DualInterpreter()
        interpreter.source_code = code
        interpreter.ast_node = __import__('ast').parse(code)

        result = interpreter.execute_code()

        assert result["success"] is True
        assert "Hello" in result["output"]
        assert "42" in result["output"]

    def test_execute_with_error(self):
        """Test executing code that raises an error."""
        code = """
x = 1 / 0  # Division by zero
"""
        interpreter = DualInterpreter()
        interpreter.source_code = code
        interpreter.ast_node = __import__('ast').parse(code)

        result = interpreter.execute_code()

        assert result["success"] is False
        assert result["error"] is not None

    def test_execute_empty_code(self):
        """Test executing empty code."""
        code = ""
        interpreter = DualInterpreter()
        interpreter.source_code = code
        interpreter.ast_node = __import__('ast').parse(code)

        result = interpreter.execute_code()

        # Empty code should still succeed (no syntax error)
        assert result["success"] is True


class TestPlayMusic:
    """Tests for play_music() method."""

    def test_play_music_with_valid_ast(self):
        """Test playing music with a valid AST."""
        code = """
def fibonacci(n):
    return n
"""
        interpreter = DualInterpreter()
        interpreter.source_code = code
        interpreter.ast_node = __import__('ast').parse(code)

        # This should not raise an exception
        result = interpreter.play_music()

        # Note: We can't actually play music in tests, but we can check
        # that the method doesn't crash and returns a boolean
        assert isinstance(result, bool)

    def test_play_music_with_no_ast(self):
        """Test that playing music without AST handles gracefully."""
        interpreter = DualInterpreter()

        result = interpreter.play_music()

        assert result is False


class TestSynchronize:
    """Tests for synchronize() method."""

    def test_synchronize_with_valid_code(self):
        """Test synchronization with valid code."""
        code = """
def process(data):
    return [x * 2 for x in data]

result = process([1, 2, 3])
"""
        interpreter = DualInterpreter()
        interpreter.source_code = code
        interpreter.ast_node = __import__('ast').parse(code)

        result = interpreter.synchronize()

        assert "timing_aligned" in result
        assert "execution_time_ms" in result
        assert "music_duration_qn" in result
        assert "notes_count" in result
        assert result["execution_time_ms"] >= 0

    def test_synchronize_with_no_ast(self):
        """Test synchronization without AST."""
        interpreter = DualInterpreter()

        result = interpreter.synchronize()

        # Should return dict with default values
        assert result["timing_aligned"] is False
        assert result["execution_time_ms"] == 0


class TestConvenienceFunctions:
    """Tests for module-level convenience functions."""

    def test_execute_code_from_file(self):
        """Test execute_code_from_file function."""
        code = """
x = 100
y = 200
z = x + y
"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            filepath = f.name

        try:
            result = execute_code_from_file(filepath)

            assert result["success"] is True
            assert result["variables"]["z"] == 300
        finally:
            os.unlink(filepath)

    def test_generate_and_play_music(self):
        """Test generate_and_play_music function."""
        code = """
def test():
    pass
"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            filepath = f.name

        try:
            result = generate_and_play_music(filepath)

            # Should return boolean without crashing
            assert isinstance(result, bool)
        finally:
            os.unlink(filepath)


class TestIntegration:
    """Integration tests for the interpreter module."""

    def test_full_interpreter_workflow(self):
        """Test complete workflow: parse -> execute -> play."""
        code = """
def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)

result = fibonacci(5)
"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            filepath = f.name

        try:
            # Parse the file
            interpreter = parse_dual_file(filepath)

            # Execute code
            exec_result = interpreter.execute_code()
            assert exec_result["success"] is True
            assert exec_result["variables"]["result"] == 5

            # Play music (should not crash)
            play_result = interpreter.play_music()
            assert isinstance(play_result, bool)

        finally:
            os.unlink(filepath)

    def test_interpreter_with_complex_code(self):
        """Test interpreter with more complex code structure."""
        code = """
class DataProcessor:
    def __init__(self):
        self.data = []

    def add(self, item):
        self.data.append(item)
        return len(self.data)

def main():
    processor = DataProcessor()
    processor.add(10)
    processor.add(20)
    return processor.data

# Execute main to get result
output = main()
"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            filepath = f.name

        try:
            interpreter = parse_dual_file(filepath)
            result = interpreter.execute_code()

            assert result["success"] is True
            assert "output" in result["variables"]
            assert result["variables"]["output"] == [10, 20]

        finally:
            os.unlink(filepath)
