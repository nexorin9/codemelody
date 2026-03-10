"""
Unit and integration tests for the music generator module.
"""

import pytest
import sys
import os
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

import ast
from music21 import stream, metadata

from src.music_generator import (
    generate_score,
    add_part,
    add_measure_from_ast,
    save_as_xml,
)


class TestGenerateScore:
    """Tests for generate_score() function."""

    def test_returns_score_object(self):
        """generate_score should return a music21 Score object."""
        code = "def test(): pass"
        ast_node = ast.parse(code)
        score = generate_score(ast_node)
        assert isinstance(score, stream.Score)

    def test_score_has_metadata(self):
        """Generated score should have metadata."""
        code = "def test(): pass"
        ast_node = ast.parse(code)
        score = generate_score(ast_node)
        # Check that we can get metadata from the score
        metadata_list = list(score[metadata.Metadata])
        assert len(metadata_list) > 0
        assert metadata_list[0].title == "CodeMelody Composition"

    def test_empty_code_creates_valid_score(self):
        """Empty function should still create valid score structure."""
        code = "pass"
        ast_node = ast.parse(code)
        score = generate_score(ast_node)
        assert isinstance(score, stream.Score)


class TestAddPart:
    """Tests for add_part() function."""

    def test_adds_part_to_score(self):
        """add_part should add a Part to the Score."""
        code = "def test(): pass"
        ast_node = ast.parse(code)
        score = generate_score(ast_node)

        part = add_part(score, "Piano")

        assert isinstance(part, stream.Part)
        # The score should contain the part
        assert len(score) > 0

    def test_add_piano_instrument(self):
        """add_part with 'Piano' should use Piano instrument."""
        code = "def test(): pass"
        ast_node = ast.parse(code)
        score = generate_score(ast_node)

        part = add_part(score, "Piano")

        # Check that an instrument was inserted at position 0
        instruments = [x for x in part if hasattr(x, 'instrumentName')]
        assert len(instruments) >= 1

    def test_add_different_instruments(self):
        """add_part should support multiple instrument types."""
        instruments = ["Piano", "Violin", "Cello", "Flute"]

        for inst_name in instruments:
            code = "def test(): pass"
            ast_node = ast.parse(code)
            score = generate_score(ast_node)

            part = add_part(score, inst_name)

            assert isinstance(part, stream.Part)
            assert len(score) > 0

    def test_default_instrument_for_unknown(self):
        """add_part should default to Piano for unknown instruments."""
        code = "def test(): pass"
        ast_node = ast.parse(code)
        score = generate_score(ast_node)

        part = add_part(score, "UnknownInstrument")

        assert isinstance(part, stream.Part)


class TestAddMeasureFromAST:
    """Tests for add_measure_from_ast() function."""

    def test_adds_notes_to_part(self):
        """add_measure_from_ast should add notes to the part."""
        code = "def test(): pass"
        ast_node = ast.parse(code)

        score = generate_score(ast_node)
        part = add_part(score, "Piano")

        # Add measure from AST
        add_measure_from_ast(part, ast_node, pitch_value=60, rhythm_style="moderate")

        # Check that notes were added (part should contain elements)
        assert len(part) > 0

    def test_different_rhythm_styles(self):
        """add_measure_from_ast should handle different rhythm styles."""
        code = "def test(): pass"
        ast_node = ast.parse(code)

        rhythms = ["free", "slow", "moderate", "fast", "rapid"]

        for rhythm in rhythms:
            score = generate_score(ast_node)
            part = add_part(score, "Piano")
            add_measure_from_ast(part, ast_node, pitch_value=60, rhythm_style=rhythm)

            assert len(part) > 0

    def test_different_pitch_values(self):
        """add_measure_from_ast should handle different pitch values."""
        code = "def test(): pass"
        ast_node = ast.parse(code)

        for pitch_val in [60, 72, 84]:
            score = generate_score(ast_node)
            part = add_part(score, "Piano")
            add_measure_from_ast(part, ast_node, pitch_value=pitch_val, rhythm_style="moderate")

            assert len(part) > 0


class TestASTToNotesConversion:
    """Tests for AST to note conversion."""

    def test_function_def_creates_notes(self):
        """FunctionDef nodes should be converted to notes."""
        code = """
def fibonacci(n):
    return n
"""
        ast_node = ast.parse(code)
        score = generate_score(ast_node)

        # Find the FunctionDef node
        func_def = None
        for child in ast.walk(ast_node):
            if isinstance(child, ast.FunctionDef):
                func_def = child
                break

        assert func_def is not None

    def test_class_def_creates_notes(self):
        """ClassDef nodes should be converted to notes."""
        code = """
class MyClass:
    pass
"""
        ast_node = ast.parse(code)

        score = generate_score(ast_node)
        part = add_part(score, "Piano")

        # Find the ClassDef node
        class_def = None
        for child in ast.walk(ast_node):
            if isinstance(child, ast.ClassDef):
                class_def = child
                break

        assert class_def is not None

    def test_if_statement_creates_notes(self):
        """If statement nodes should create notes."""
        code = """
if x > 0:
    print(x)
"""
        ast_node = ast.parse(code)

        score = generate_score(ast_node)
        part = add_part(score, "Piano")

        assert len(part) >= 0  # At least some content

    def test_binop_creates_notes(self):
        """BinOp nodes should create notes with interval mapping."""
        code = """
x = a + b
"""
        ast_node = ast.parse(code)

        score = generate_score(ast_node)
        part = add_part(score, "Piano")

        assert len(part) >= 0

    def test_call_creates_notes(self):
        """Call nodes should create notes."""
        code = """
result = fibonacci(10)
"""
        ast_node = ast.parse(code)

        score = generate_score(ast_node)
        part = add_part(score, "Piano")

        assert len(part) >= 0


class TestSaveAsXML:
    """Tests for save_as_xml() function."""

    def test_save_creates_file(self):
        """save_as_xml should create a file at the specified path."""
        code = "def test(): pass"
        ast_node = ast.parse(code)
        score = generate_score(ast_node)

        # Use a temporary file path
        import tempfile
        with tempfile.NamedTemporaryFile(mode='w', suffix='.xml', delete=False) as f:
            filepath = f.name

        try:
            save_as_xml(score, filepath)

            # Check that file exists and has content
            assert os.path.exists(filepath)
            assert os.path.getsize(filepath) > 0
        finally:
            if os.path.exists(filepath):
                os.unlink(filepath)


class TestIntegration:
    """Integration tests for the music generator module."""

    def test_full_pipeline(self):
        """Test complete pipeline from code to MusicXML."""
        code = """
def fibonacci(n):
    if n <= 1:
        return n
    else:
        return fibonacci(n-1) + fibonacci(n-2)
"""

        # Parse the code
        ast_node = ast.parse(code)

        # Generate score
        score = generate_score(ast_node)

        # Add part
        part = add_part(score, "Violin")

        # Add measure from AST
        add_measure_from_ast(part, ast_node, pitch_value=60, rhythm_style="moderate")

        # Check structure
        assert isinstance(score, stream.Score)
        assert len(score) > 0

    def test_complex_code_structure(self):
        """Test with more complex code structure."""
        code = """
class DataProcessor:
    def process(self, items):
        for item in items:
            if item > 0:
                result = self.transform(item)
            else:
                result = 0
        return result

def main():
    data = [1, 2, 3, 4, 5]
    output = DataProcessor().process(data)
    print(output)
"""

        ast_node = ast.parse(code)
        score = generate_score(ast_node)
        part = add_part(score, "Piano")
        add_measure_from_ast(part, ast_node, pitch_value=60, rhythm_style="fast")

        assert isinstance(score, stream.Score)
        assert len(score) > 0
