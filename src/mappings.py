"""
Music Mapping Rules Module for CodeMelody.

This module defines the mapping rules that transform AST structures into musical parameters.
It includes rules for function names to pitch, arguments to instrumentation,
and code structure to rhythm.
"""

# Mapping from function names to MIDI note values (C4 = 60)
# Function names are hashed and mapped to a chromatic scale within one octave
NAME_TO_PITCH: dict[str, int] = {
    "fibonacci": 60,      # C4
    "factorial": 62,      # D4
    "sum": 64,            # E4
    "average": 65,        # F4
    "calculate": 67,      # G4
    "process": 69,        # A4
    "render": 71,         # B4
    "generate": 72,       # C5
    "transform": 74,      # D5
    "analyze": 76,        # E5
    "validate": 77,       # F5
    "parse": 79,          # G5
    "execute": 81,        # A5
    "compute": 83,        # B5
    "evaluate": 84,       # C6
}

# Default pitch if function name is not in the mapping
DEFAULT_PITCH = 60  # C4

# Mapping from argument count to instrument selection
ARGS_TO_INSTRUMENT: dict[int, str] = {
    0: "Piano",
    1: "Cello",
    2: "Violin",
    3: "Flute",
    4: "Clarinet",
    5: "Saxophone",
}

# Default instrument if argument count is not in the mapping
DEFAULT_INSTRUMENT = "Piano"

# Mapping from nesting depth (complexity) to rhythm/tempo density
COMPLEXITY_TO_RHYTHM: dict[int, str] = {
    0: "free",        # No nesting - long notes, slow tempo
    1: "slow",        # Simple function - quarter notes, 60 BPM
    2: "moderate",    # One level of nesting - eighth notes, 90 BPM
    3: "fast",        # Two levels - sixteenth notes, 120 BPM
    4: "rapid",       # Three levels - thirty-second notes, 160 BPM
}

# Default rhythm if complexity is not in the mapping
DEFAULT_RHYTHM = "moderate"

# Mapping from binary operators to musical intervals (in semitones)
BINOP_TO_INTERVAL: dict[str, int] = {
    "Add": 0,         # + : Unison (0 semitones)
    "Sub": -5,        # - : Perfect fourth (down 5 semitones)
    "Mult": 7,        # * : Perfect fifth (up 5 semitones)
    "Div": 4,         # / : Major third (up 4 semitones)
}

# Default interval if operator is not in the mapping
DEFAULT_INTERVAL = 0

# Mapping from class names to instrument families
CLASS_TO_INSTRUMENT_FAMILY: dict[str, str] = {
    "Oscillator": "Electronic",
    "Harmonic": "String",
    "Sequence": "Percussive",
    "Generator": "Wind",
}


def get_pitch_for_function(func_name: str) -> int:
    """
    Get MIDI pitch for a function name.

    Args:
        func_name: The function name to map.

    Returns:
        MIDI note value (0-127).
    """
    if func_name in NAME_TO_PITCH:
        return NAME_TO_PITCH[func_name]
    # Hash-based fallback for unknown function names
    hash_val = hash(func_name) % 12
    return DEFAULT_PITCH + (hash_val * 2)  # Spread across octaves


def get_instrument_for_args(args_count: int) -> str:
    """
    Get instrument name based on argument count.

    Args:
        args_count: Number of arguments in the function definition.

    Returns:
        Instrument name string.
    """
    if args_count in ARGS_TO_INSTRUMENT:
        return ARGS_TO_INSTRUMENT[args_count]
    # For >5 arguments, use ensemble
    return "Ensemble"


def get_rhythm_for_depth(depth: int) -> str:
    """
    Get rhythm style based on nesting depth.

    Args:
        depth: Maximum nesting depth of the function.

    Returns:
        Rhythm description string.
    """
    if depth in COMPLEXITY_TO_RHYTHM:
        return COMPLEXITY_TO_RHYTHM[depth]
    # Cap at maximum defined level
    return COMPLEXITY_TO_RHYTHM[max(COMPLEXITY_TO_RHYTHM.keys())]


def get_interval_for_operator(op_name: str) -> int:
    """
    Get musical interval in semitones for a binary operator.

    Args:
        op_name: Name of the binary operator class (Add, Sub, Mult, Div).

    Returns:
        Number of semitones (can be negative).
    """
    if op_name in BINOP_TO_INTERVAL:
        return BINOP_TO_INTERVAL[op_name]
    return DEFAULT_INTERVAL


def get_instrument_family_for_class(class_name: str) -> str:
    """
    Get instrument family for a class name.

    Args:
        class_name: Name of the class.

    Returns:
        Instrument family string.
    """
    if class_name in CLASS_TO_INSTRUMENT_FAMILY:
        return CLASS_TO_INSTRUMENT_FAMILY[class_name]
    return "Standard"


# Test mappings for unit testing
TEST_MAPPINGS = {
    "test_func": 60,
    "add_numbers": 72,
    "calculate_sum": 84,
}
