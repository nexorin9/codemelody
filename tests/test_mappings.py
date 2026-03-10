"""
Unit tests for the mappings module.
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from src.mappings import (
    NAME_TO_PITCH,
    ARGS_TO_INSTRUMENT,
    COMPLEXITY_TO_RHYTHM,
    BINOP_TO_INTERVAL,
    CLASS_TO_INSTRUMENT_FAMILY,
    DEFAULT_PITCH,
    DEFAULT_INSTRUMENT,
    DEFAULT_RHYTHM,
    DEFAULT_INTERVAL,
    get_pitch_for_function,
    get_instrument_for_args,
    get_rhythm_for_depth,
    get_interval_for_operator,
    get_instrument_family_for_class,
    TEST_MAPPINGS,
)


class TestNameToPitch:
    """Tests for NAME_TO_PITCH mapping."""

    def test_known_function_fibonacci(self):
        assert NAME_TO_PITCH["fibonacci"] == 60

    def test_known_function_factorial(self):
        assert NAME_TO_PITCH["factorial"] == 62

    def test_known_function_generate(self):
        assert NAME_TO_PITCH["generate"] == 72

    def test_default_pitch_value(self):
        assert DEFAULT_PITCH == 60


class TestArgsToInstrument:
    """Tests for ARGS_TO_INSTRUMENT mapping."""

    def test_zero_args_piano(self):
        assert ARGS_TO_INSTRUMENT[0] == "Piano"

    def test_one_arg_cello(self):
        assert ARGS_TO_INSTRUMENT[1] == "Cello"

    def test_two_args_violin(self):
        assert ARGS_TO_INSTRUMENT[2] == "Violin"

    def test_three_args_flute(self):
        assert ARGS_TO_INSTRUMENT[3] == "Flute"

    def test_four_args_clarinet(self):
        assert ARGS_TO_INSTRUMENT[4] == "Clarinet"

    def test_five_args_saxophone(self):
        assert ARGS_TO_INSTRUMENT[5] == "Saxophone"


class TestComplexityToRhythm:
    """Tests for COMPLEXITY_TO_RHYTHM mapping."""

    def test_depth_0_free(self):
        assert COMPLEXITY_TO_RHYTHM[0] == "free"

    def test_depth_1_slow(self):
        assert COMPLEXITY_TO_RHYTHM[1] == "slow"

    def test_depth_2_moderate(self):
        assert COMPLEXITY_TO_RHYTHM[2] == "moderate"

    def test_depth_3_fast(self):
        assert COMPLEXITY_TO_RHYTHM[3] == "fast"

    def test_depth_4_rapid(self):
        assert COMPLEXITY_TO_RHYTHM[4] == "rapid"


class TestBinOpToInterval:
    """Tests for BINOP_TO_INTERVAL mapping."""

    def test_add_unison(self):
        assert BINOP_TO_INTERVAL["Add"] == 0

    def test_sub_perfect_fourth_down(self):
        assert BINOP_TO_INTERVAL["Sub"] == -5

    def test_mult_perfect_fifth_up(self):
        assert BINOP_TO_INTERVAL["Mult"] == 7

    def test_div_major_third_up(self):
        assert BINOP_TO_INTERVAL["Div"] == 4


class TestFunctionGetPitchForFunction:
    """Tests for get_pitch_for_function()."""

    def test_known_function_returns_correct_pitch(self):
        assert get_pitch_for_function("fibonacci") == 60
        assert get_pitch_for_function("generate") == 72

    def test_unknown_function_uses_fallback(self):
        pitch = get_pitch_for_function("unknown_function_xyz")
        # Should be within reasonable MIDI range (0-127)
        assert 0 <= pitch <= 127

    def test_default_pitch_in_range(self):
        assert DEFAULT_PITCH == 60


class TestFunctionGetInstrumentForArgs:
    """Tests for get_instrument_for_args()."""

    def test_zero_args_returns_piano(self):
        assert get_instrument_for_args(0) == "Piano"

    def test_one_arg_returns_cello(self):
        assert get_instrument_for_args(1) == "Cello"

    def test_two_args_returns_violin(self):
        assert get_instrument_for_args(2) == "Violin"

    def test_many_args_returns_ensemble(self):
        # Test with more than 5 args
        assert get_instrument_for_args(10) == "Ensemble"


class TestFunctionGetRhythmForDepth:
    """Tests for get_rhythm_for_depth()."""

    def test_zero_depth_returns_free(self):
        assert get_rhythm_for_depth(0) == "free"

    def test_one_depth_returns_slow(self):
        assert get_rhythm_for_depth(1) == "slow"

    def test_two_depth_returns_moderate(self):
        assert get_rhythm_for_depth(2) == "moderate"

    def test_three_depth_returns_fast(self):
        assert get_rhythm_for_depth(3) == "fast"

    def test_four_depth_returns_rapid(self):
        assert get_rhythm_for_depth(4) == "rapid"

    def test_higher_depth_caps_to_max(self):
        # Test with depth > 4
        result = get_rhythm_for_depth(10)
        assert result == COMPLEXITY_TO_RHYTHM[4]


class TestFunctionGetIntervalForOperator:
    """Tests for get_interval_for_operator()."""

    def test_add_returns_zero(self):
        assert get_interval_for_operator("Add") == 0

    def test_sub_returns_negative(self):
        assert get_interval_for_operator("Sub") == -5

    def test_mult_returns_positive(self):
        assert get_interval_for_operator("Mult") == 7

    def test_div_returns_positive(self):
        assert get_interval_for_operator("Div") == 4


class TestFunctionGetInstrumentFamilyForClass:
    """Tests for get_instrument_family_for_class()."""

    def test_oscillator_returns_electronic(self):
        assert get_instrument_family_for_class("Oscillator") == "Electronic"

    def test_harmonic_returns_string(self):
        assert get_instrument_family_for_class("Harmonic") == "String"

    def test_sequence_returns_percussive(self):
        assert get_instrument_family_for_class("Sequence") == "Percussive"

    def test_generator_returns_wind(self):
        assert get_instrument_family_for_class("Generator") == "Wind"

    def test_unknown_class_returns_standard(self):
        assert get_instrument_family_for_class("UnknownClass") == "Standard"


class TestTestMappings:
    """Tests for TEST_MAPPINGS constant."""

    def test_test_mappings_contains_expected_keys(self):
        assert "test_func" in TEST_MAPPINGS
        assert "add_numbers" in TEST_MAPPINGS
        assert "calculate_sum" in TEST_MAPPINGS

    def test_test_mappings_values_are_valid_pitches(self):
        for pitch in TEST_MAPPINGS.values():
            assert 0 <= pitch <= 127
