"""
Validation Module for CodeMelody.

This module provides validation functions for dual-semantic files,
ensuring both Python code and MusicXML notation are syntactically correct.
"""

import ast
import os
from typing import Tuple, Optional, List


class ValidationResult:
    """Result of a validation operation."""

    def __init__(self, valid: bool, errors: Optional[List[str]] = None, warnings: Optional[List[str]] = None):
        self.valid = valid
        self.errors = errors if errors else []
        # Keep warnings as None if not provided (for backward compatibility)
        self.warnings = warnings  # Keep original behavior - only set when explicitly provided

    def add_error(self, message: str) -> "ValidationResult":
        """Add an error to the result."""
        self.errors.append(message)
        self.valid = False
        return self

    def add_warning(self, message: str) -> "ValidationResult":
        """Add a warning to the result."""
        if self.warnings is None:
            self.warnings = []
        self.warnings.append(message)
        return self


def validate_python_syntax(code: str) -> ValidationResult:
    """
    Validate that code is valid Python syntax.

    Args:
        code: Python source code string to validate.

    Returns:
        ValidationResult indicating success or failure with error messages.
    """
    try:
        ast.parse(code)
        return ValidationResult(valid=True)
    except SyntaxError as e:
        return ValidationResult(
            valid=False,
            errors=[f"SyntaxError at line {e.lineno}: {e.msg}"]
        )
    except Exception as e:
        return ValidationResult(
            valid=False,
            errors=[f"Unexpected error during syntax validation: {str(e)}"]
        )


def validate_musicxml(filepath: str) -> ValidationResult:
    """
    Validate that a MusicXML file is well-formed.

    Args:
        filepath: Path to the MusicXML file to validate.

    Returns:
        ValidationResult indicating success or failure with error messages.
    """
    try:
        from music21 import converter

        # Attempt to parse the MusicXML file
        try:
            score = converter.parse(filepath)
            if not score.isWellFormedNotation():
                return ValidationResult(
                    valid=False,
                    errors=["MusicXML file is not well-formed"]
                )
            return ValidationResult(valid=True)
        except Exception as e:
            return ValidationResult(
                valid=False,
                errors=[f"Failed to parse MusicXML: {str(e)}"]
            )

    except ImportError:
        # music21 not available, skip validation
        return ValidationResult(
            valid=True,
            warnings=["music21 not installed, skipping MusicXML validation"]
        )
    except Exception as e:
        return ValidationResult(
            valid=False,
            errors=[f"Unexpected error during MusicXML validation: {str(e)}"]
        )


def validate_musicxml_content(filepath: str) -> Tuple[bool, List[str]]:
    """
    Validate the content of a MusicXML file for CodeMelody requirements.

    Args:
        filepath: Path to the MusicXML file to validate.

    Returns:
        Tuple of (is_valid, error_messages).
    """
    errors = []
    warnings = []

    # Check if file exists
    if not os.path.exists(filepath):
        return False, [f"File not found: {filepath}"]

    # Check file extension
    if not filepath.lower().endswith('.xml'):
        warnings.append("File does not have .xml extension")

    # Validate MusicXML structure using music21
    validation_result = validate_musicxml(filepath)
    if not validation_result.valid:
        return False, validation_result.errors

    # Additional content checks
    try:
        from music21 import converter

        score = converter.parse(filepath)

        # Check for parts in the score
        if not hasattr(score, 'parts') or len(score.parts) == 0:
            errors.append("MusicXML file contains no parts/instruments")

        # Check for measures
        if score.parts:
            first_part = score.parts[0]
            if not hasattr(first_part, 'getMeasures') and not hasattr(first_part, 'flatten'):
                warnings.append("Could not verify measure structure in MusicXML")

    except ImportError:
        warnings.append("music21 not available, skipping content validation")
    except Exception as e:
        errors.append(f"Error checking MusicXML content: {str(e)}")

    return len(errors) == 0, errors + warnings


def validate_dual_file(filepath: str) -> ValidationResult:
    """
    Validate a dual-semantic CodeMelody file.

    Args:
        filepath: Path to the dual-semantic file.

    Returns:
        ValidationResult indicating overall validity.
    """
    errors = []
    warnings = []

    # Check if file exists
    if not os.path.exists(filepath):
        return ValidationResult(
            valid=False,
            errors=[f"File not found: {filepath}"]
        )

    # Read the file content
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
    except UnicodeDecodeError:
        return ValidationResult(
            valid=False,
            errors=["File is not valid UTF-8 encoded text"]
        )
    except Exception as e:
        return ValidationResult(
            valid=False,
            errors=[f"Failed to read file: {str(e)}"]
        )

    # Validate Python syntax
    py_result = validate_python_syntax(content)
    if not py_result.valid:
        errors.extend(py_result.errors)

    # Check for basic structure indicators
    if 'def ' not in content and 'class ' not in content:
        warnings.append("File contains no function or class definitions")

    if '# === MUSIC XML NOTATION ===' in content:
        warnings.append("File appears to be a dual-format file with embedded MusicXML")
    elif len(content) > 1000:  # Large files without explicit markers
        warnings.append("Large file without explicit music notation marker")

    return ValidationResult(
        valid=len(errors) == 0,
        errors=errors,
        warnings=warnings
    )


def validate_cli_args(filepath: str, command: str) -> Tuple[bool, Optional[str]]:
    """
    Validate CLI arguments before executing a command.

    Args:
        filepath: Path to the file being processed.
        command: The CLI command being executed.

    Returns:
        Tuple of (is_valid, error_message).
    """
    # Check if file exists
    if not os.path.exists(filepath):
        return False, f"File not found: {filepath}"

    # Validate based on command type
    if command in ('parse', 'execute', 'play'):
        # These commands need valid Python syntax
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            ast.parse(content)
        except SyntaxError as e:
            return False, f"Invalid Python syntax at line {e.lineno}: {e.msg}"
    elif command == 'play':
        # For play command, also check if file is not too large
        try:
            size = os.path.getsize(filepath)
            if size > 10 * 1024 * 1024:  # 10MB limit
                return True, f"Warning: File is large ({size / 1024 / 1024:.1f} MB)"
        except Exception:
            pass

    return True, None


def validate_output_path(filepath: str) -> Tuple[bool, Optional[str]]:
    """
    Validate that a file path is valid for output.

    Args:
        filepath: Path to validate.

    Returns:
        Tuple of (is_valid, error_message).
    """
    # Check for empty path
    if not filepath or filepath.strip() == '':
        return False, "Output path cannot be empty"

    # Check for invalid characters in Windows
    # Note: We need to handle drive letters like C:\ properly
    if os.name == 'nt':
        # Remove drive letter before checking for invalid chars
        path_without_drive = filepath[2:] if len(filepath) > 2 and filepath[1] == ':' else filepath
        invalid_chars = set('<>:"|?*')
        if any(c in path_without_drive for c in invalid_chars):
            return False, f"Invalid characters in path: {filepath}"

    # Check if directory exists
    dir_path = os.path.dirname(filepath)
    if dir_path and not os.path.isdir(dir_path):
        return False, f"Directory does not exist: {dir_path}"

    return True, None
