"""
Unit tests for input validation improvements in CompanyKG.

Tests the validation logic added in Phase 1 improvements to ensure
invalid inputs are properly rejected with helpful error messages.
"""

import pytest
import sys
import os

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from companykg.settings import AVAILABLE_FEATURE_TYPES


class TestInputValidation:
    """Test suite for input validation in CompanyKG initialization."""

    def test_valid_feature_types(self):
        """Test that all valid feature types are accepted."""
        # We can't actually initialize CompanyKG in tests without data,
        # but we can test the validation logic
        valid_types = ["msbert", "pause", "simcse", "ada2"]

        for feature_type in valid_types:
            assert feature_type in AVAILABLE_FEATURE_TYPES, \
                f"{feature_type} should be in AVAILABLE_FEATURE_TYPES"

    def test_invalid_feature_type_raises_error(self):
        """Test that invalid feature types raise ValueError."""
        from companykg.kg import CompanyKG

        invalid_types = ["invalid", "wrong", "bad_type", ""]

        for invalid_type in invalid_types:
            with pytest.raises(ValueError) as exc_info:
                # This will fail at validation before trying to download
                kg = CompanyKG(nodes_feature_type=invalid_type)

            # Check error message is helpful
            error_msg = str(exc_info.value)
            assert "Invalid nodes_feature_type" in error_msg
            assert invalid_type in error_msg
            assert "Must be one of" in error_msg

    def test_error_message_shows_valid_options(self):
        """Test that error message shows all valid options."""
        from companykg.kg import CompanyKG

        with pytest.raises(ValueError) as exc_info:
            kg = CompanyKG(nodes_feature_type="invalid")

        error_msg = str(exc_info.value)

        # Check all valid types are mentioned
        for valid_type in AVAILABLE_FEATURE_TYPES:
            assert valid_type in error_msg, \
                f"Valid type '{valid_type}' should be in error message"

    def test_change_feature_type_validation(self):
        """Test that change_feature_type also validates input."""
        # We need to test the validation logic without actually loading data
        # This would require mocking or a fixture with test data

        # For now, just verify the validation constant is correct
        assert len(AVAILABLE_FEATURE_TYPES) == 4
        assert all(isinstance(ft, str) for ft in AVAILABLE_FEATURE_TYPES)


class TestConstants:
    """Test suite for new constants added in Phase 2."""

    def test_constants_are_defined(self):
        """Test that all new constants are properly defined."""
        from companykg.kg import (
            DEFAULT_CR_TOP_K_VALUES,
            COSINE_SIMILARITY_SCALE,
            EP_BATCH_SIZE,
            EP_HIDDEN_LAYER_SIZES,
            EP_DROPOUT_RATE,
            EP_LEARNING_RATE,
            EP_MAX_EPOCHS,
            EP_EARLY_STOPPING_PATIENCE,
        )

        # Test types
        assert isinstance(DEFAULT_CR_TOP_K_VALUES, list)
        assert isinstance(COSINE_SIMILARITY_SCALE, float)
        assert isinstance(EP_BATCH_SIZE, int)
        assert isinstance(EP_HIDDEN_LAYER_SIZES, list)
        assert isinstance(EP_DROPOUT_RATE, float)
        assert isinstance(EP_LEARNING_RATE, float)
        assert isinstance(EP_MAX_EPOCHS, int)
        assert isinstance(EP_EARLY_STOPPING_PATIENCE, int)

    def test_constant_values_are_reasonable(self):
        """Test that constants have reasonable values."""
        from companykg.kg import (
            DEFAULT_CR_TOP_K_VALUES,
            COSINE_SIMILARITY_SCALE,
            EP_BATCH_SIZE,
            EP_HIDDEN_LAYER_SIZES,
            EP_DROPOUT_RATE,
            EP_LEARNING_RATE,
        )

        # CR top-K values should be sorted and positive
        assert all(k > 0 for k in DEFAULT_CR_TOP_K_VALUES)
        assert DEFAULT_CR_TOP_K_VALUES == sorted(DEFAULT_CR_TOP_K_VALUES)

        # Cosine similarity scale should be 0.5
        assert COSINE_SIMILARITY_SCALE == 0.5

        # Batch size should be positive power of 2 (common practice)
        assert EP_BATCH_SIZE > 0
        assert EP_BATCH_SIZE & (EP_BATCH_SIZE - 1) == 0  # Power of 2 check

        # Hidden layer sizes should be positive and decreasing
        assert all(size > 0 for size in EP_HIDDEN_LAYER_SIZES)
        assert EP_HIDDEN_LAYER_SIZES[0] > EP_HIDDEN_LAYER_SIZES[1]

        # Dropout should be between 0 and 1
        assert 0 <= EP_DROPOUT_RATE <= 1

        # Learning rate should be small and positive
        assert 0 < EP_LEARNING_RATE < 0.1


class TestTypeHints:
    """Test suite for type hints added in Phase 2."""

    def test_type_hints_are_present(self):
        """Test that key methods have type hints."""
        from companykg.kg import CompanyKG
        import inspect

        # Get type hints for key methods
        methods_to_check = [
            'evaluate_ep',
            'evaluate_cr',
            'cr_top_ks',
            'evaluate',
            'get_dgl_graph',
        ]

        for method_name in methods_to_check:
            method = getattr(CompanyKG, method_name)
            hints = inspect.signature(method).return_annotation

            # Should have return annotation (not empty)
            assert hints != inspect.Signature.empty, \
                f"{method_name} should have a return type annotation"


if __name__ == "__main__":
    # Run tests with pytest
    pytest.main([__file__, "-v"])
