# CodeMelody Examples

This directory contains example files demonstrating the dual-semantic nature of CodeMelody. Each file is both valid Python code and generates meaningful musical notation when parsed.

## Usage

To generate MusicXML from any example:

```bash
codemelody parse examples/fibonacci.py -o output.xml
```

To execute the Python code:

```bash
codemelody execute examples/fibonacci.py
```

To show information about a file:

```bash
codemelody info examples/fibonacci.py
```

## Examples

### 1. fibonacci.py

**Description**: A classic recursive implementation of the Fibonacci sequence.

**Musical Mapping**:
- Function name `fibonacci` maps to **C4** (pitch 60)
- Binary operation `+` creates a **perfect fifth interval** (7 semitones)
- Recursion depth of 2 maps to **moderate rhythm**
- Instrument: **Piano** (no arguments in recursive calls)

**Python Features**:
- Recursive function with base case
- Simple arithmetic operations

### 2. recursion_harmony.py

**Description**: Demonstrates arpeggio-like patterns through nested recursion.

**Musical Mapping**:
- Function `harmonic_sum` maps to **E4** (pitch 64)
- Function `arpeggio_sequence` maps to **D4** (pitch 62)
- Binary operations create **major third** (4 semitones) and **perfect fifth** (7 semitones) intervals
- Complex nesting maps to **moderate rhythm**

**Python Features**:
- Nested recursive functions
- List comprehensions
- Modular arithmetic

### 3. classical_oscillator.py

**Description**: A classical harmonic oscillator with ensemble support.

**Musical Mapping**:
- Class `HarmonicOscillator` maps to **Violin** instrument family
- Method `calculate_displacement` maps to **E4** (pitch 64)
- Class `OscillatorEnsemble` maps to **String Ensemble**
- Method `create_chord` generates **C Major triad** notes (C4, E4, G4)
- Physical simulation maps to rhythmic patterns with **moderate rhythm**

**Python Features**:
- Object-oriented design with classes
- Mathematical calculations using `math` module
- Coupled oscillator system

## MusicXML Validation

All examples have been validated to generate valid MusicXML using music21. You can verify by:

```python
from src.parser import parse_code
from src.music_generator import generate_score, add_part, add_measure_from_ast

code = open('examples/fibonacci.py').read()
ast_node = parse_code(code)
score = generate_score(ast_node)
part = add_part(score, 'Piano')
add_measure_from_ast(part, ast_node, pitch_value=60, rhythm_style='moderate')
```

## Creating Your Own Examples

To create a CodeMelody work:

1. Write valid Python code with functions and classes
2. Use function names that map to musical pitches (see `src/mappings.py`)
3. Include binary operations (+, -, *, /) for interval effects
4. Use recursion or nested structures for rhythmic complexity
5. Test with `codemelody parse yourfile.py` to generate MusicXML

## Technical Notes

The dual-semantic mapping works as follows:

| Code Element | Musical Parameter |
|--------------|-------------------|
| Function name | Pitch (MIDI note) |
| Argument count | Instrument selection |
| Nesting depth | Rhythm density |
| Binary operators | Interval (semitones) |
| Class definition | Instrument family |

For a complete list of mappings, see `src/mappings.py`.
