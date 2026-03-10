"""
CLI Interface for CodeMelody.

This module provides a command-line tool with proper argument parsing using
the click library. The CLI supports parsing, generating MusicXML, executing
code, and playing music.
"""

import os
import sys
import click

# Add src directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.parser import parse_code, get_functions, get_classes, get_operations
from src.mappings import (
    get_pitch_for_function,
    get_instrument_for_args,
    get_rhythm_for_depth,
)
from src.music_generator import generate_score, add_part, add_measure_from_ast, save_as_xml
from src.interpreter import DualInterpreter


# Version information
VERSION = "0.1.0"


@click.group()
@click.version_option(version=VERSION, prog_name="codemelody")
def cli():
    """CodeMelody CLI - A dual-semantic language that is both valid musical notation (MusicXML) and executable Python code."""
    pass


# Create a custom exit exception for Click commands
class CliExit(Exception):
    """Custom exception to exit with specific code in Click."""
    def __init__(self, code=0):
        self.code = code


@cli.command()
@click.argument('filepath', type=click.Path(exists=True))
@click.option('-o', '--output', 'output_file', help='Output file path for MusicXML')
@click.option('-v', '--verbose', is_flag=True, help='Enable verbose output')
def parse(filepath, output_file, verbose):
    """Parse a Python file and output its structure as MusicXML."""
    if verbose:
        click.echo(f"Parsing {filepath}...")

    # Parse the code
    with open(filepath, 'r', encoding='utf-8') as f:
        code = f.read()

    ast_node = parse_code(code)

    # Generate MusicXML score
    score = generate_score(ast_node)
    part = add_part(score, "Piano")
    add_measure_from_ast(part, ast_node, pitch_value=60, rhythm_style="moderate")

    # Determine output file
    if output_file is None:
        base_name = os.path.splitext(filepath)[0]
        output_file = base_name + ".xml"

    # Save the MusicXML
    save_as_xml(score, output_file)

    if verbose:
        click.echo(f"Functions found: {len(get_functions(ast_node))}")
        click.echo(f"Classes found: {len(get_classes(ast_node))}")
        click.echo(f"Operations found: {len(get_operations(ast_node))}")

    click.echo(f"MusicXML saved to {output_file}")


@cli.command()
@click.argument('filepath', type=click.Path(exists=True))
@click.option('-o', '--output', 'output_file', help='Output file path for dual-format file')
def generate(filepath, output_file):
    """Generate a dual-format file from Python code."""
    # Convert filepath to string (handles WindowsPath objects)
    filepath_str = str(filepath)

    with open(filepath_str, 'r', encoding='utf-8') as f:
        code = f.read()

    ast_node = parse_code(code)

    # Generate MusicXML
    score = generate_score(ast_node)
    part = add_part(score, "Piano")
    add_measure_from_ast(part, ast_node, pitch_value=60, rhythm_style="moderate")

    # Determine output file
    if output_file is None:
        base_name = os.path.splitext(filepath_str)[0]
        output_file = base_name + "_dual.py"
    else:
        # Convert output_file to string too
        output_file = str(output_file)

    # Create dual-format file with embedded MusicXML comment
    xml_path = score.write(fmt='musicxml')
    with open(xml_path, 'r', encoding='utf-8') as f:
        xml_content = f.read().strip()
    os.unlink(xml_path)  # Clean up temporary XML file
    dual_code = f"""# CodeMelody Dual-Format File
# This file contains both executable Python code and musical notation

{code}

# === MUSIC XML NOTATION ===
# The following MusicXML represents the musical interpretation of the above code:
# (For full MusicXML, use: codemelody parse {filepath_str} -o output.xml)
"""
    # Save dual-format file
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(dual_code)

    click.echo(f"Dual-format file saved to {output_file}")


@cli.command()
@click.argument('filepath', type=click.Path(exists=True), required=False)
@click.option('-c', '--code', 'code_string', help='Execute a code string instead of file')
@click.pass_context
def execute(ctx, filepath, code_string):
    """Execute the Python code portion of a dual-semantic file."""
    interpreter = DualInterpreter()

    # Convert filepath to string (handles WindowsPath objects)
    if filepath:
        filepath_str = str(filepath)
    else:
        filepath_str = None

    try:
        if code_string:
            # Execute provided code string
            interpreter.source_code = code_string
            interpreter.ast_node = parse_code(code_string)
        elif filepath_str:
            # Parse and execute file
            with open(filepath_str, 'r', encoding='utf-8') as f:
                code = f.read()
            interpreter.source_code = code
            interpreter.ast_node = parse_code(code)
        else:
            click.echo("Error: Either FILEPATH or --code must be provided", err=True)
            ctx.exit(1)
    except SyntaxError as e:
        # Handle syntax errors explicitly - exit with error code
        result = {"success": False, "error": f"SyntaxError: {e}"}
        click.echo(f"Execution failed: {result['error']}", err=True)
        ctx.exit(1)
    else:
        result = interpreter.execute_code()

    if result["success"]:
        click.echo("Execution successful!")
        if result.get("output"):
            click.echo("Output:")
            click.echo(result["output"])

        if result.get("variables"):
            click.echo("\nVariables:")
            for key, value in result["variables"].items():
                # Limit output for large objects
                val_str = str(value)
                if len(val_str) > 100:
                    val_str = val_str[:97] + "..."
                click.echo(f"  {key} = {val_str}")
    else:
        click.echo(f"Execution failed: {result['error']}", err=True)


@cli.command()
@click.argument('filepath', type=click.Path(exists=True))
@click.option('-p', '--pitch', default=60, help='Base pitch (MIDI note value)')
@click.option('-r', '--rhythm', 'rhythm_style', default="moderate",
              type=click.Choice(['free', 'slow', 'moderate', 'fast', 'rapid']),
              help='Rhythm style')
def play(filepath, pitch, rhythm_style):
    """Play the music portion of a dual-semantic file."""
    with open(filepath, 'r', encoding='utf-8') as f:
        code = f.read()

    interpreter = DualInterpreter()
    interpreter.source_code = code
    interpreter.ast_node = parse_code(code)

    click.echo("Generating music from AST...")
    success = interpreter.play_music()

    if success:
        click.echo("Music generation successful!")
        click.echo("Note: Actual audio playback requires system dependencies (e.g., FluidSynth).")
        click.echo("Use 'codemelody parse' to generate MusicXML for external playback.")
    else:
        click.echo("Failed to generate music.", err=True)


@cli.command()
@click.argument('filepath', type=click.Path(exists=True))
def info(filepath):
    """Show information about a CodeMelody file."""
    with open(filepath, 'r', encoding='utf-8') as f:
        code = f.read()

    ast_node = parse_code(code)

    functions = get_functions(ast_node)
    classes = get_classes(ast_node)
    operations = get_operations(ast_node)
    recursion_depth = get_operations.__globals__.get('get_recursion_depth')
    if recursion_depth is None:
        import src.parser as parser_module
        recursion_depth = parser_module.get_recursion_depth(ast_node)

    click.echo(f"CodeMelody Analysis: {filepath}")
    click.echo("=" * 40)
    click.echo(f"Functions: {len(functions)}")
    for func in functions:
        pitch = get_pitch_for_function(func['name'])
        click.echo(f"  - {func['name']}(args={func['args_count']}) -> pitch={pitch}")

    click.echo(f"\nClasses: {len(classes)}")
    for cls in classes:
        click.echo(f"  - {cls['name']} (bases: {', '.join(cls['bases']) or 'none'})")

    click.echo(f"\nOperations: {len(operations)}")
    for op in operations:
        click.echo(f"  - Line {op['lineno']}: {op['operator']}")

    click.echo(f"\nRecursion depth: {recursion_depth}")


if __name__ == "__main__":
    cli()
