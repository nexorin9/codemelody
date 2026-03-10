"""
CodeMelody Example: Fibonacci Sequence

This file demonstrates the dual-semantic nature of CodeMelody - it is both
valid Python code AND generates meaningful musical notation when parsed.

The fibonacci function maps to C4 (pitch 60) in the NAME_TO_PITCH mapping.
"""

def fibonacci(n):
    """Calculate the nth Fibonacci number recursively."""
    if n <= 1:
        return n
    return fibonacci(n - 1) + fibonacci(n - 2)


def main():
    """Main function to demonstrate Fibonacci calculation."""
    # Calculate first 10 Fibonacci numbers
    result = []
    for i in range(10):
        result.append(fibonacci(i))

    print("Fibonacci sequence (first 10):")
    print(result)
    return result


if __name__ == "__main__":
    main()

# === MUSICAL INTERPRETATION ===
# When parsed by CodeMelody, this code generates:
# - Main melody: fibonacci function mapped to C4 (pitch 60)
# - Binary operations (+) mapped to perfect fifth intervals (7 semitones)
# - Recursion depth of 2 maps to "moderate" rhythm
# - Instrument: Piano (0 arguments for the recursive calls)
