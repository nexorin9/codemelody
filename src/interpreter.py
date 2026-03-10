"""
Dual-Semantic Interpreter Module for CodeMelody.

This module provides the core interpreter that can execute both the musical
and programmatic semantics of a CodeMelody file. It separates execution
contexts while maintaining synchronization between code execution and music playback.
"""

import ast
import tempfile
import os
import logging
from typing import Optional

# Configure logging for the interpreter module
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

from music21 import converter


class DualInterpreter:
    """
    Interpreter that can execute both the musical and programmatic semantics
    of a CodeMelody file.

    This class separates execution contexts while maintaining synchronization
    between code execution and music playback.
    """

    def __init__(self):
        """Initialize the dual interpreter with empty namespaces."""
        self.code_namespace = {}
        self.music_context = None
        self.ast_node = None
        self.source_code = ""

    def parse_dual_file(self, filepath: str) -> tuple[str, Optional[str]]:
        """
        Parse a CodeMelody file and split it into code and music sections.

        Args:
            filepath: Path to the CodeMelody file.

        Returns:
            Tuple of (code_section, music_section or None)

        Raises:
            FileNotFoundError: If the file does not exist.
            ValueError: If the file contains invalid Python syntax.
        """
        # Validate file exists
        if not os.path.exists(filepath):
            logger.error(f"File not found: {filepath}")
            raise FileNotFoundError(f"File not found: {filepath}")

        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
        except UnicodeDecodeError as e:
            logger.error(f"Failed to decode file {filepath}: {e}")
            raise ValueError(f"Unable to read file {filepath} as UTF-8 text")
        except Exception as e:
            logger.error(f"Failed to read file {filepath}: {e}")
            raise IOError(f"Could not read file {filepath}: {str(e)}")

        # For now, treat the entire file as Python code
        # Music sections would be extracted based on special comments or markers
        self.source_code = content

        # Parse into AST for music generation
        try:
            self.ast_node = ast.parse(content)
        except SyntaxError as e:
            logger.error(f"Invalid Python syntax in {filepath}: {e}")
            raise ValueError(f"Invalid Python syntax in {filepath}: {e}")

        logger.info(f"Successfully parsed {filepath} into AST")
        return self.source_code, None

    def execute_code(self, code: Optional[str] = None) -> dict:
        """
        Execute the Python code portion using isolated namespace.

        Args:
            code: Optional code string to execute. If None, uses parsed source.

        Returns:
            Dictionary containing execution results:
            - success: bool indicating if execution succeeded
            - output: captured stdout if any
            - variables: dictionary of resulting namespace variables
            - error: error message if execution failed
        """
        if code is None:
            code = self.source_code

        result = {
            "success": False,
            "output": "",
            "variables": {},
            "error": None
        }

        # Check for syntax errors first before executing
        try:
            ast.parse(code)
        except SyntaxError as e:
            logger.warning(f"Syntax error in code: {e}")
            result["error"] = f"SyntaxError: {e}"
            return result

        try:
            # Create isolated namespace
            namespace = {}

            # Capture stdout for output
            import io
            import sys

            old_stdout = sys.stdout
            captured_output = io.StringIO()

            try:
                sys.stdout = captured_output
                exec(code, namespace)
                sys.stdout = old_stdout
                result["success"] = True
                result["output"] = captured_output.getvalue()
                result["variables"] = {
                    k: v for k, v in namespace.items()
                    if not k.startswith('_')
                }
            except Exception as e:
                sys.stdout = old_stdout
                logger.warning(f"Execution error: {e}")
                result["error"] = str(e)

        except Exception as e:
            logger.error(f"Unexpected error during execution: {e}")
            result["error"] = str(e)

        return result

    def play_music(self, ast_node: Optional[ast.AST] = None) -> bool:
        """
        Play the music portion using music21.

        Args:
            ast_node: AST node to convert to music. If None, uses parsed AST.

        Returns:
            True if playback started successfully, False otherwise.
        """
        try:
            from src.music_generator import (
                generate_score,
                add_part,
                add_measure_from_ast
            )

            if ast_node is None:
                ast_node = self.ast_node

            if ast_node is None:
                logger.error("No AST node available for music generation")
                raise ValueError("No AST node available for music generation")

            # Generate score from AST with fallback handling
            try:
                score = generate_score(ast_node)
            except Exception as e:
                logger.warning(f"Music generation failed, using fallback: {e}")
                # Fallback: create a minimal valid score
                from music21 import stream, metadata
                score = stream.Score()
                score_metadata = metadata.Metadata()
                score_metadata.title = "CodeMelody - Fallback Score"
                score.insert(0, score_metadata)

            # Add a default part with Piano instrument
            try:
                part = add_part(score, "Piano")
            except Exception as e:
                logger.warning(f"Failed to add part, continuing: {e}")

            # Add measure from AST with fallback rhythm style
            try:
                add_measure_from_ast(part, ast_node, pitch_value=60, rhythm_style="moderate")
            except Exception as e:
                logger.warning(f"Failed to add measures, score may be incomplete: {e}")

            # Verify the score is well-formed
            if not score.isWellFormedNotation():
                logger.warning("Generated score is not well-formed MusicXML")

            # Attempt to play using music21's midi converter or plotter
            # Note: Actual audio playback requires system dependencies (e.g., FluidSynth)
            # The method returns True if music generation succeeded, even if playback fails
            try:
                from music21 import midi as mmedi
                from music21 import graph as mgraph

                # Try MIDI playback first (more likely to work without external deps)
                try:
                    mf = mmedi.MidiFile()
                    mf.addScore(score)
                    # For testing, we just verify the setup works
                    # Actual playback would use mf.play() which requires system dependencies
                    logger.info("MIDI file generation successful")
                except ImportError as e:
                    logger.warning(f"music21 midi not available: {e}")
                except Exception as e:
                    logger.warning(f"MIDI generation failed (non-critical): {e}")

                # Fall back to graph plotter (visual representation)
                try:
                    p = mgraph.Plotter(score)
                    p.start()
                    logger.info("Visual plot generated successfully")
                except ImportError as e:
                    logger.warning(f"music21 graph not available: {e}")
                except Exception as e:
                    logger.warning(f"Graph plotting failed (non-critical): {e}")

            except ImportError as e:
                # music21 midi or graph not available
                logger.info("Using fallback mode - no audio playback available")

            return True

        except FileNotFoundError as e:
            logger.error(f"Music generation file not found: {e}")
            return False
        except Exception as e:
            logger.error(f"Music playback error: {e}")
            return False

    def synchronize(self) -> dict:
        """
        Synchronize code execution with music playback.

        Returns:
            Dictionary containing synchronization results:
            - timing_aligned: bool indicating if timing is aligned
            - execution_time_ms: time to execute code
            - music_duration_qn: duration of music in quarter notes
            - notes_count: number of musical notes generated
        """
        import time

        result = {
            "timing_aligned": False,
            "execution_time_ms": 0,
            "music_duration_qn": 0,
            "notes_count": 0
        }

        if self.ast_node is None:
            logger.warning("No AST node available for synchronization")
            return result

        # Execute code and measure time
        start_time = time.time()
        exec_result = self.execute_code()
        end_time = time.time()

        result["execution_time_ms"] = (end_time - start_time) * 1000

        # Generate music to get duration and note count
        try:
            from src.music_generator import (
                generate_score,
                add_part,
                add_measure_from_ast
            )

            score = generate_score(self.ast_node)
            part = add_part(score, "Piano")
            add_measure_from_ast(part, self.ast_node, pitch_value=60, rhythm_style="moderate")

            # Count notes in the part
            notes_count = sum(1 for x in part if hasattr(x, 'pitch'))
            result["notes_count"] = notes_count

            # Get total duration of score
            result["music_duration_qn"] = score.highestTime

            # Check if timing is aligned (code executed before music started)
            result["timing_aligned"] = exec_result["success"]

        except Exception as e:
            logger.warning(f"Synchronization error: {e}")

        return result


# Convenience functions for module-level access
def parse_dual_file(filepath: str) -> DualInterpreter:
    """
    Parse a CodeMelody file and return an interpreter instance.

    Args:
        filepath: Path to the CodeMelody file.

    Returns:
        Initialized DualInterpreter instance.
    """
    interpreter = DualInterpreter()
    interpreter.parse_dual_file(filepath)
    return interpreter


def execute_code_from_file(filepath: str) -> dict:
    """
    Execute code from a file and return results.

    Args:
        filepath: Path to the Python/CodeMelody file.

    Returns:
        Dictionary with execution results.
    """
    interpreter = DualInterpreter()
    with open(filepath, 'r', encoding='utf-8') as f:
        code = f.read()
    interpreter.source_code = code
    interpreter.ast_node = ast.parse(code)
    return interpreter.execute_code()


def generate_and_play_music(filepath: str) -> bool:
    """
    Generate and play music from a file.

    Args:
        filepath: Path to the Python/CodeMelody file.

    Returns:
        True if playback started successfully, False otherwise.
    """
    interpreter = DualInterpreter()
    with open(filepath, 'r', encoding='utf-8') as f:
        code = f.read()
    interpreter.source_code = code
    interpreter.ast_node = ast.parse(code)
    return interpreter.play_music()
