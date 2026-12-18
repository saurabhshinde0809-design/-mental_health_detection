"""
Compatibility bridge: maps legacy `InferenceEngine` import to `NeuralInferenceEngine`.

Older scripts (e.g. test_all_scenarios.py) import:
    from logic.inference_engine import InferenceEngine

This module provides that class as an alias so those scripts continue to work
without modification, while the actual scoring logic lives in neural_inference_engine.py.
"""

from logic.neural_inference_engine import NeuralInferenceEngine

# Alias for backward compatibility
InferenceEngine = NeuralInferenceEngine

__all__ = ["InferenceEngine"]
