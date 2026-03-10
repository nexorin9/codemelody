"""
Unit tests for the CLI module.
"""

import pytest
import sys
import os
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from click.testing import CliRunner
from src.cli import cli


@pytest.fixture
def runner():
    """Create a test runner."""
    return CliRunner()


@pytest.fixture
def simple_code_file():
    """Create a temporary file with simple Python code."""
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

    yield filepath
    os.unlink(filepath)


@pytest.fixture
def complex_code_file():
    """Create a temporary file with complex Python code."""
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

output = main()
"""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(code)
        filepath = f.name

    yield filepath
    os.unlink(filepath)


class TestParseCommand:
    """Tests for the parse command."""

    def test_parse_basic_file(self, runner, simple_code_file):
        """Test parsing a basic Python file."""
        result = runner.invoke(cli, ['parse', simple_code_file])

        assert result.exit_code == 0
        assert "MusicXML saved" in result.output

        # Check that output file was created
        base_name = os.path.splitext(simple_code_file)[0]
        xml_file = base_name + ".xml"
        assert os.path.exists(xml_file)
        os.unlink(xml_file)

    def test_parse_with_output_option(self, runner, simple_code_file):
        """Test parsing with custom output file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = os.path.join(tmpdir, "custom.xml")
            result = runner.invoke(cli, ['parse', simple_code_file, '-o', output_path])

            assert result.exit_code == 0
            assert os.path.exists(output_path)

    def test_parse_with_verbose(self, runner, simple_code_file):
        """Test parsing with verbose option."""
        result = runner.invoke(cli, ['parse', simple_code_file, '-v'])

        assert result.exit_code == 0
        assert "Parsing" in result.output
        assert "Functions found:" in result.output
        assert "Classes found:" in result.output


class TestGenerateCommand:
    """Tests for the generate command."""

    def test_generate_basic_file(self, runner, simple_code_file):
        """Test generating dual-format file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = os.path.join(tmpdir, "dual.py")
            result = runner.invoke(cli, ['generate', simple_code_file])

            assert result.exit_code == 0
            assert "Dual-format file saved" in result.output

    def test_generate_with_custom_output(self, runner, simple_code_file):
        """Test generating with custom output path."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = os.path.join(tmpdir, "my_dual.py")
            result = runner.invoke(cli, ['generate', simple_code_file, '-o', output_path])

            assert result.exit_code == 0


class TestExecuteCommand:
    """Tests for the execute command."""

    def test_execute_basic_function(self, runner):
        """Test executing basic Python code."""
        code = "x = 42\nprint('Result:', x)"
        result = runner.invoke(cli, ['execute', '--code', code])

        assert result.exit_code == 0
        assert "Execution successful" in result.output
        assert "Result: 42" in result.output

    def test_execute_with_file(self, runner, simple_code_file):
        """Test executing a file."""
        result = runner.invoke(cli, ['execute', simple_code_file])

        assert result.exit_code == 0
        assert "Execution successful" in result.output
        # fibonacci(5) = 5
        assert "result" in result.output.lower() or "5" in result.output

    def test_execute_with_syntax_error(self, runner):
        """Test executing code with syntax error."""
        code = "def broken("
        result = runner.invoke(cli, ['execute', '--code', code])

        assert result.exit_code != 0
        assert "Execution failed" in result.output


class TestPlayCommand:
    """Tests for the play command."""

    def test_play_basic_file(self, runner, simple_code_file):
        """Test playing music from a file."""
        result = runner.invoke(cli, ['play', simple_code_file])

        # Should complete without error (music generation may fail but shouldn't crash)
        assert result.exit_code == 0
        assert "Music generation successful" in result.output or "Failed to generate music" in result.output

    def test_play_with_options(self, runner, simple_code_file):
        """Test playing with custom pitch and rhythm."""
        result = runner.invoke(cli, ['play', simple_code_file, '-p', '72', '-r', 'fast'])

        assert result.exit_code == 0


class TestInfoCommand:
    """Tests for the info command."""

    def test_info_basic_file(self, runner, simple_code_file):
        """Test showing info for a basic file."""
        result = runner.invoke(cli, ['info', simple_code_file])

        assert result.exit_code == 0
        assert "CodeMelody Analysis" in result.output
        assert "Functions:" in result.output
        assert "fibonacci" in result.output

    def test_info_complex_file(self, runner, complex_code_file):
        """Test showing info for a complex file."""
        result = runner.invoke(cli, ['info', complex_code_file])

        assert result.exit_code == 0
        assert "Classes:" in result.output
        assert "DataProcessor" in result.output


class TestHelpAndVersion:
    """Tests for help and version flags."""

    def test_help_flag(self, runner):
        """Test that --help works."""
        result = runner.invoke(cli, ['--help'])

        assert result.exit_code == 0
        assert "Usage:" in result.output or "Options:" in result.output

    def test_version_flag(self, runner):
        """Test that --version works."""
        result = runner.invoke(cli, ['--version'])

        assert result.exit_code == 0
        assert "0.1.0" in result.output


class TestIntegration:
    """Integration tests for CLI commands."""

    def test_full_workflow(self, runner, simple_code_file):
        """Test complete workflow: parse -> info."""
        # First parse
        result = runner.invoke(cli, ['parse', simple_code_file])
        assert result.exit_code == 0

        # Then info
        base_name = os.path.splitext(simple_code_file)[0]
        xml_file = base_name + ".xml"

        result = runner.invoke(cli, ['info', simple_code_file])
        assert result.exit_code == 0
        os.unlink(xml_file)

    def test_execute_then_play(self, runner, complex_code_file):
        """Test executing then playing."""
        # Execute first
        exec_result = runner.invoke(cli, ['execute', complex_code_file])
        assert exec_result.exit_code == 0

        # Then play
        play_result = runner.invoke(cli, ['play', complex_code_file])
        assert play_result.exit_code == 0
