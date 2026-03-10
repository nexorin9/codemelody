"""
CodeMelody Example: Classical Oscillator

This file demonstrates a harmonic oscillator with musical output.
The oscillator class generates periodic wave patterns that map to
musical rhythms and pitches.

Physical inspiration: A simple harmonic oscillator follows y'' + omega^2 * y = 0
Musical interpretation: The oscillation frequency maps to tempo, amplitude to volume
"""

import math


class HarmonicOscillator:
    """
    Represents a classical harmonic oscillator.
    Maps to violin family instruments due to smooth oscillating nature.
    """

    def __init__(self, omega=1.0, amplitude=1.0, phase=0.0):
        """
        Initialize oscillator with physical parameters.

        Args:
            omega: Angular frequency (radians/second)
            amplitude: Peak displacement
            phase: Initial phase angle
        """
        self.omega = omega
        self.amplitude = amplitude
        self.phase = phase
        self.time = 0.0

    def calculate_displacement(self, time):
        """Calculate displacement at given time."""
        return self.amplitude * math.cos(self.omega * time + self.phase)

    def calculate_velocity(self, time):
        """Calculate velocity at given time."""
        return -self.amplitude * self.omega * math.sin(self.omega * time + self.phase)

    def energy(self):
        """
        Calculate total mechanical energy.
        Maps to musical intensity/loudness.
        E = 1/2 * m * v^2 + 1/2 * k * x^2
        """
        velocity = self.calculate_velocity(self.time)
        displacement = self.calculate_displacement(self.time)
        # Simplified energy calculation for demonstration
        return 0.5 * (velocity ** 2 + displacement ** 2)

    def step(self, dt=0.1):
        """Advance time by dt."""
        self.time += dt

    def reset(self):
        """Reset oscillator to initial state."""
        self.time = 0.0


class OscillatorEnsemble:
    """
    Ensemble of coupled oscillators.
    Maps to string orchestra with multiple instruments.
    """

    def __init__(self):
        """Initialize ensemble with default oscillators."""
        self.oscillators = []

    def add_oscillator(self, omega, amplitude=1.0, phase=0.0):
        """Add an oscillator to the ensemble."""
        osc = HarmonicOscillator(omega, amplitude, phase)
        self.oscillators.append(osc)

    def get_superposition(self, time):
        """
        Calculate superposition of all oscillators.
        Maps to chord synthesis in music.
        """
        result = 0.0
        for osc in self.oscillators:
            result += osc.calculate_displacement(time)
        return result

    def create_chord(self, base_freq=261.63):
        """
        Create a chord from oscillator frequencies.
        Maps to musical chords (C major: C-E-G).
        """
        ratios = [1.0, 1.2599, 1.4983]  # Major third and perfect fifth
        return [base_freq * r for r in ratios]


def simulate_oscillation(steps=10):
    """
    Simulate oscillator motion.
    Maps to musical phrase generation.
    """
    osc = HarmonicOscillator(omega=2.0, amplitude=1.0, phase=0.0)
    samples = []

    for _ in range(steps):
        displacement = osc.calculate_displacement(osc.time)
        samples.append(displacement)
        osc.step(dt=0.5)

    return samples


def main():
    """Main function demonstrating oscillator functionality."""
    print("Simple Harmonic Oscillator:")
    print("=" * 40)

    # Create and simulate oscillator
    osc = HarmonicOscillator(omega=1.57, amplitude=2.0, phase=0.0)  # pi/2 frequency

    for i in range(8):
        displacement = osc.calculate_displacement(osc.time)
        energy_val = osc.energy()
        print(f"Step {i}: displacement={displacement:.4f}, energy={energy_val:.4f}")
        osc.step(dt=0.5)

    # Demonstrate ensemble
    print("\nOscillator Ensemble (C Major Chord):")
    ensemble = OscillatorEnsemble()
    chord_freqs = ensemble.create_chord(base_freq=261.63)  # C4
    for i, freq in enumerate(chord_freqs):
        print(f"  Note {i+1}: {freq:.2f} Hz")

    print("\nSimulated Oscillation (8 steps):")
    samples = simulate_oscillation(8)
    print(samples)


if __name__ == "__main__":
    main()

# === MUSICAL INTERPRETATION ===
# - HarmonicOscillator class: Maps to Violin instrument family
# - calculate_displacement: Main melody pitch (E4 = 64)
# - OscillatorEnsemble class: Maps to String ensemble
# - create_chord method: Generates C Major triad notes (C4, E4, G4)
# - simulate_oscillation: Creates rhythmic pattern with "moderate" rhythm
# - Binary operations (*, +): Perfect fifth intervals (7 semitones)
