"""
CodeMelody Example: Recursion Harmony

This file demonstrates recursive functions that generate arpeggio-like patterns
when converted to musical notation. The nested recursion creates rising pitch
patterns similar to ascending arpeggios.
"""

def harmonic_sum(n, base=60):
    """
    Calculate a harmonic sum with recursive pattern.
    Maps to arpeggio-like structure in music terms.
    """
    if n <= 0:
        return base

    # Recursive calls create arpeggio pattern
    upper = harmonic_sum(n - 1, base + 4)   # Major third up
    lower = harmonic_sum(n - 1, base - 3)   # Minor third down

    return base + upper + lower


def arpeggio_sequence(length):
    """
    Generate an arpeggio sequence using recursive pattern.
    Each level adds harmony notes creating a chord progression effect.
    """
    def recurse(depth, position):
        if depth <= 0:
            return [position]

        # Create harmonic relationships (triadic harmony)
        current = position
        third_up = position + 4   # Major third
        fifth = position + 7      # Perfect fifth

        notes = [current]
        if depth > 1:
            notes.extend(recurse(depth - 1, third_up))
        if depth > 2:
            notes.extend(recurse(depth - 1, fifth))

        return notes

    return recurse(length, 60)  # Start at C4


def process_music_data(data):
    """
    Process music data with recursive filtering.
    Demonstrates how code structure maps to musical complexity.
    """
    if not data:
        return []

    def filter_harmonic(value):
        """Filter values that fit in C major scale."""
        c_major = {0, 2, 4, 5, 7, 9, 11}
        return value % 12 in c_major

    # Recursive processing with filtering
    result = []
    for item in data:
        if filter_harmonic(item):
            result.append(item)
        else:
            # Find nearest harmonic note
            nearest = min(range(12), key=lambda x: abs((item % 12) - x))
            result.append(nearest)

    return result


# Main execution
if __name__ == "__main__":
    print("Arpeggio Sequence (length=5):")
    seq = arpeggio_sequence(5)
    print(seq)

    print("\nHarmonic Sum (n=4, base=60):")
    harmonic_result = harmonic_sum(4, 60)
    print(harmonic_result)

    print("\nProcessed Music Data:")
    data = [60, 61, 62, 63, 64, 65, 66, 67]
    processed = process_music_data(data)
    print(processed)

# === MUSICAL INTERPRETATION ===
# - arpeggio_sequence: Maps to D4 (pitch 62) with "moderate" rhythm
# - harmonic_sum: Maps to E4 (pitch 64) with "slow" rhythm for base case
# - process_music_data: Maps to F4 (pitch 65) with recursive complexity
# - Binary operations (+) create intervals: major third (4 semitones), perfect fifth (7)
